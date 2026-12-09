#!/bin/sh
# lz4f-smoke.sh — differential check of sankoch's LZ4F decoders (batch, and streaming in one write,
# 1-byte and 13-byte writes) against the reference `lz4 -d`. Local only (not CI): needs `lz4` and
# python3. Builds programs/lz4f_smoke.cyr, builds a seeded corpus with scripts/lz4f-smoke.py (valid
# CLI frames, concatenated and skippable frames, trailing bytes, truncations, mutated checksum-free
# frames, hand-built blocks around LZ4's end-of-block rules, cross-frame matches, legacy frames; about 5,000
# cases), records `lz4 -dc`'s verdict and bytes for each, decodes each with sankoch, and compares.
# Every decode must agree with `lz4 -d`: the same bytes, or both reject. Exit 0 when all agree.
# Failing cases are written to build/lz4f-smoke/fail/.
# The encode direction (2.9.19, audit A3-6): every input through lz4f_compress and the streaming
# encoder at each block maximum, with and without block checksums; `lz4 -dc` must decode each frame
# to its input, and every compressed block must keep LZ4's end conditions.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
for t in lz4 python3; do
    command -v "$t" >/dev/null 2>&1 || { echo "ERROR: missing '$t'"; exit 1; }
done
echo "reference: $(lz4 --version 2>&1 | head -1)"
# A floor (2.9.16): lz4 before 1.11.0 reads some frames (legacy after LZ4F, the 2.9.14 cases)
# differently, which ADR 0005's allowed differences do not cover.
LV="$(lz4 --version 2>&1 | head -1 | sed -n 's/.* v\([0-9][0-9.]*\).*/\1/p')"
[ -n "$LV" ] && [ "$(printf '%s\n%s\n' 1.11.0 "$LV" | sort -V | head -1)" = 1.11.0 ] \
    || { echo "ERROR: lz4 ${LV:-?} is older than 1.11.0, whose verdicts this differential is measured against"; exit 1; }
mkdir -p build/lz4f-smoke
rm -rf build/lz4f-smoke/fail
CYRIUS_NO_WARN_PIN_DRIFT=1 CYRIUS_NO_WARN_SHADOW_LIB=1 cyrius build programs/lz4f_smoke.cyr build/lz4f_smoke >/dev/null 2>&1 \
    || { echo "ERROR: build failed"; exit 1; }
python3 -I scripts/lz4f-smoke.py gen || exit 1
./build/lz4f_smoke || { echo "ERROR: driver exited $?"; exit 1; }
python3 -I scripts/lz4f-smoke.py check
dec=$?
python3 -I scripts/lz4f-smoke.py enccheck
enc=$?
[ "$dec" -eq 0 ] && [ "$enc" -eq 0 ]
