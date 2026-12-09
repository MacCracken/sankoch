#!/bin/sh
# bzip2-smoke.sh — differential check of sankoch's bzip2 decoder and encoder against the reference
# `bzip2` (2.9.20, audit A6-7). Local only (not CI): needs `bzip2` and python3. Builds
# programs/bzip2_smoke.cyr, builds a seeded corpus with scripts/bzip2-smoke.py (`bzip2 -1` .. `-9`
# output of inputs to 2 MB, concatenated streams, crafted blocks: selector counts, nGroups, origPtr,
# RLE1 tails, randomised blocks, level-1 block sizes, trailing bytes; mutants; about 3,250 cases),
# records `bzip2 -dc`'s verdict and bytes for each, decodes each with sankoch, and compresses the
# inputs with sankoch's encoder at the same levels for `bzip2 -dc` to decode. Every case must agree.
# Exit 0 when all agree. Failing cases are written to build/bzip2-smoke/fail/.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
for t in bzip2 python3; do
    command -v "$t" >/dev/null 2>&1 || { echo "ERROR: missing '$t'"; exit 1; }
done
echo "reference: $(bzip2 --version 2>&1 < /dev/null | head -1)"
mkdir -p build/bzip2-smoke
rm -rf build/bzip2-smoke/fail
CYRIUS_NO_WARN_PIN_DRIFT=1 CYRIUS_NO_WARN_SHADOW_LIB=1 cyrius build programs/bzip2_smoke.cyr build/bzip2_smoke >/dev/null 2>&1 \
    || { echo "ERROR: build failed"; exit 1; }
python3 -I scripts/bzip2-smoke.py gen || exit 1
./build/bzip2_smoke || { echo "ERROR: driver exited $?"; exit 1; }
python3 -I scripts/bzip2-smoke.py check
