#!/usr/bin/env bash
# optimized-gate.sh — sankoch in cyrius's optimized build gives what it gives in the plain one (2.10.8).
#
# From cyrius 6.8.8 a program can ask for an optimized build: `cyrius build --release`, CYRIUS_RELEASE=1, or
# `release = true` under [build] in its manifest (x86_64 Linux, Intel macOS, AGNOS). sankoch is compiled into
# the program, so it is the program's switch and sankoch is optimized with it. This gate runs:
#   1. programs/output_digest.cyr built both ways. The two programs must differ, or the toolchain does not
#      know the switch and everything below would test the plain build twice. What they print must be the
#      same: every encoder's output and every decoder's result, on damaged streams too.
#   2. every suite in tests/tcyr/ with CYRIUS_RELEASE=1.
#   3. every harness in fuzz/ with CYRIUS_RELEASE=1, each within 60 seconds.
#
#   bash scripts/optimized-gate.sh            # all three (CI)
#   bash scripts/optimized-gate.sh --digest   # the first alone
#
# Exit 0 all the same and green, 1 otherwise. Writes only under build/. No Python (CI rule).
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p build

fail() { echo "optimized-gate: FAIL: $*"; exit 1; }

CYRIUS_RELEASE=0 cyrius build programs/output_digest.cyr build/od-plain
CYRIUS_RELEASE=1 cyrius build programs/output_digest.cyr build/od-optimized
if cmp -s build/od-plain build/od-optimized; then
    fail "the optimized build is the plain one, byte for byte: this toolchain does not know CYRIUS_RELEASE"
fi
build/od-plain > build/od-plain.out || fail "the plain digest program exits $?"
build/od-optimized > build/od-optimized.out || fail "the optimized digest program exits $?"
[ -s build/od-plain.out ] || fail "the digest program prints nothing"
diff build/od-plain.out build/od-optimized.out || fail "the lines above differ between the two builds"
echo "optimized-gate: $(wc -l < build/od-plain.out) digest lines the same in both builds"
if [ "${1:-}" = "--digest" ]; then exit 0; fi

export CYRIUS_RELEASE=1
n=0
for f in tests/tcyr/*.tcyr; do
    case "$f" in tests/tcyr/_*) continue ;; esac
    echo "=== $f (optimized) ==="
    cyrius test "$f" || fail "$f"
    n=$((n + 1))
done
[ "$n" -ge 1 ] || fail "no suite found"
m=0
for f in fuzz/*.fcyr; do
    name=$(basename "$f" .fcyr)
    cyrius build "$f" "build/$name-optimized"
    timeout 60 "build/$name-optimized" || fail "$name"
    echo "  $name (optimized): ok"
    m=$((m + 1))
done
[ "$m" -ge 1 ] || fail "no fuzz harness found"
echo "optimized-gate: $n suites and $m fuzz harnesses pass in the optimized build"
