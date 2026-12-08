#!/bin/sh
# size-gate.sh — the bench's SIZE rows against tests/bcyr/size-baseline.txt (2.9.16).
#
# Every encoder's output size on the bench's fixed inputs is pinned: LZ4 / LZ4F, DEFLATE / zlib / gzip
# (batch and streaming), zstd, xz, bzip2 and Brotli. A change to any of them fails this gate until the
# baseline is rewritten in the same change, with the reason in that release's CHANGELOG entry.
# Through 2.9.15 the rows were compared with the previous release by hand at each cut.
#
#   scripts/size-gate.sh [BENCH_OUTPUT]            compare (runs `cyrius bench` when no file is given)
#   scripts/size-gate.sh --update [BENCH_OUTPUT]   rewrite the baseline from the bench's rows
#
# Exit 0 identical (or updated), 1 a row differs, 2 the bench failed or printed no SIZE rows.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT" || exit 2
BASE=tests/bcyr/size-baseline.txt
mode=check
if [ "${1:-}" = "--update" ]; then
    mode=update
    shift
fi
out="${1:-}"
mkdir -p build
if [ -z "$out" ]; then
    out=build/size-gate.bench
    cyrius bench tests/bcyr/sankoch.bcyr > "$out" 2>&1 || { echo "size-gate: the bench failed"; exit 2; }
fi
grep '^SIZE ' "$out" > build/size-gate.rows
n=$(wc -l < build/size-gate.rows)
if [ "$n" -eq 0 ]; then
    echo "size-gate: no SIZE rows in $out"
    exit 2
fi
if [ "$mode" = "update" ]; then
    cp build/size-gate.rows "$BASE"
    echo "size-gate: baseline rewritten, $n rows"
    exit 0
fi
if diff -u "$BASE" build/size-gate.rows; then
    echo "size-gate: $n SIZE rows identical to $BASE"
    exit 0
fi
echo "size-gate: FAIL: the rows above differ from $BASE. If the change is intended, run"
echo "  bash scripts/size-gate.sh --update $out"
echo "and say why in the CHANGELOG."
exit 1
