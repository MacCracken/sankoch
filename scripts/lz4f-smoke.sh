#!/bin/sh
# lz4f-smoke.sh — differential check of sankoch's LZ4F decoders (batch, and streaming in one write,
# 1-byte and 13-byte writes) against the reference `lz4 -d`. Local only (not CI): needs `lz4` and
# python3. Builds programs/lz4f_smoke.cyr, builds a seeded corpus with scripts/lz4f-smoke.py (valid
# CLI frames, concatenated and skippable frames, trailing bytes, truncations, mutated checksum-free
# frames, hand-built blocks around LZ4's end-of-block rules, cross-frame matches, legacy frames; about 5,000
# cases), records `lz4 -dc`'s verdict and bytes for each, decodes each with sankoch, and compares.
# Every decode must agree with `lz4 -d`: the same bytes, or both reject. Exit 0 when all agree.
# Failing cases are written to build/lz4f-smoke/fail/.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
for t in lz4 python3; do
    command -v "$t" >/dev/null 2>&1 || { echo "ERROR: missing '$t'"; exit 1; }
done
echo "reference: $(lz4 --version 2>&1 | head -1)"
mkdir -p build/lz4f-smoke
rm -rf build/lz4f-smoke/fail
CYRIUS_NO_WARN_PIN_DRIFT=1 CYRIUS_NO_WARN_SHADOW_LIB=1 cyrius build programs/lz4f_smoke.cyr build/lz4f_smoke >/dev/null 2>&1 \
    || { echo "ERROR: build failed"; exit 1; }
python3 -I scripts/lz4f-smoke.py gen || exit 1
./build/lz4f_smoke || { echo "ERROR: driver exited $?"; exit 1; }
python3 -I scripts/lz4f-smoke.py check
