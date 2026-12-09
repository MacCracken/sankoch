#!/bin/sh
# zstd-smoke.sh — differential check of sankoch's zstd decoder against the reference `zstd` (2.9.17;
# through 2.9.16 it round-tripped 40 valid frames under /tmp). Local only (not CI): needs `zstd` and
# python3. Builds programs/zstd_smoke.cyr, builds a seeded corpus with scripts/zstd-smoke.py (`zstd`
# output across levels, checksums, content sizes, windows and concatenations; frames built by hand
# for every rule the format sets; dictionary frames; about 3,000 mutated frames), records
# `zstd -d -c`'s verdict and bytes for each, decodes each with sankoch, and compares. Every decode must
# agree: the same bytes, or both reject (the recorded exceptions are in the .py and ADR 0013).
# Exit 0 when all agree. Failing cases are written to build/zstd-smoke/fail/. ZSTD_SMOKE_SEED=N runs
# another seed's corpus (the default is the recorded one).
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
for t in zstd python3; do
    command -v "$t" >/dev/null 2>&1 || { echo "ERROR: missing '$t'"; exit 1; }
done
echo "reference: $(zstd --version 2>&1 | head -1)"
# A floor: 1.6.0 is the release this corpus's verdicts and ADR 0013's differences are measured
# against (1.5.6 began refusing reserved mode bits; 1.6.0 ships the RFC 8878 errata this follows).
ZV="$(zstd --version 2>&1 | head -1 | sed -n 's/.* v\([0-9][0-9.]*\).*/\1/p')"
[ -n "$ZV" ] && [ "$(printf '%s\n%s\n' 1.6.0 "$ZV" | sort -V | head -1)" = 1.6.0 ] \
    || { echo "ERROR: zstd ${ZV:-?} is older than 1.6.0, whose verdicts this differential is measured against"; exit 1; }
mkdir -p build/zstd-smoke
rm -rf build/zstd-smoke/fail
CYRIUS_NO_WARN_PIN_DRIFT=1 CYRIUS_NO_WARN_SHADOW_LIB=1 cyrius build programs/zstd_smoke.cyr build/zstd_smoke >/dev/null 2>&1 \
    || { echo "ERROR: build failed"; exit 1; }
python3 -I scripts/zstd-smoke.py gen ${ZSTD_SMOKE_SEED:-} || exit 1
./build/zstd_smoke || { echo "ERROR: driver exited $?"; exit 1; }
python3 -I scripts/zstd-smoke.py check
