#!/bin/sh
# xz-smoke.sh — differential check of sankoch's .xz and .lzma decoders against the reference `xz`
# (2.9.14). Local only (not CI): needs `xz` and python3. Builds programs/xz_smoke.cyr, builds a seeded
# corpus with scripts/xz-smoke.py (`xz` output with every check including SHA-256, `xz --format=lzma`
# output across presets and lc / lp / pb / dict, known sizes with and without the end marker, short
# dictionaries, bad headers, cuts, changed bytes; about 2,000 cases), records `xz -dc` /
# `xz --format=lzma -dc`'s verdict and bytes for each, decodes each with sankoch, and compares. Every
# decode must agree: the same bytes, or both reject (the recorded exceptions are in the .py; BCJ and Delta
# chains decode since 2.9.22).
# Exit 0 when all agree. Failing cases are written to build/xz-smoke/fail/.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 1
for t in xz python3; do
    command -v "$t" >/dev/null 2>&1 || { echo "ERROR: missing '$t'"; exit 1; }
done
echo "reference: $(xz --version 2>&1 | head -1)"
# A floor, not an exact pin (2.9.16): older xz releases decode some streams differently from 5.8.5,
# which this corpus's verdicts and ADR 0012's recorded difference are measured against.
XV="$(xz --version 2>&1 | head -1 | awk '{print $NF}')"
[ "$(printf '%s\n%s\n' 5.8.5 "$XV" | sort -V | head -1)" = 5.8.5 ] \
    || { echo "ERROR: xz $XV is older than 5.8.5, whose verdicts this differential is measured against"; exit 1; }
mkdir -p build/xz-smoke
rm -rf build/xz-smoke/fail
CYRIUS_NO_WARN_PIN_DRIFT=1 CYRIUS_NO_WARN_SHADOW_LIB=1 cyrius build programs/xz_smoke.cyr build/xz_smoke >/dev/null 2>&1 \
    || { echo "ERROR: build failed"; exit 1; }
python3 -I scripts/xz-smoke.py gen || exit 1
./build/xz_smoke || { echo "ERROR: driver exited $?"; exit 1; }
python3 -I scripts/xz-smoke.py check
