#!/bin/sh
# tar-smoke.sh — validate sankoch's tar cursor against real archives in every envelope it sniffs:
# plain .tar, .tar.gz, .tar.xz, .tar.bz2, .tar.zst, pzstd's .tar.zst (a skippable frame before each
# frame), .tar.lz4 (LZ4 frames, and `lz4 -l`'s legacy frames), and GNU tar's pax (PAX 'x' headers),
# gnu ('L' long names) and incremental (old-GNU atime / ctime in the prefix's bytes, directories as
# 'D' dumpdir entries) formats gzip'd. For each, tar_smoke extracts to build/tar-smoke/out and we `diff -r`
# against the original tree (files, nested dirs, a symlink, a path past 100 bytes), byte for byte; a
# gzip archive is also walked by the streaming cursor (tar_open_gzip) against the in-memory one.
set -u
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN="$ROOT/build/tar_smoke"
for t in tar gzip xz bzip2 zstd pzstd lz4 diff; do command -v "$t" >/dev/null 2>&1 || { echo "ERROR: missing '$t'"; exit 1; }; done

CYRIUS_NO_WARN_PIN_DRIFT=1 CYRIUS_NO_WARN_SHADOW_LIB=1 sh -c "cd '$ROOT' && cyrius build programs/tar_smoke.cyr build/tar_smoke" >/dev/null 2>&1 || { echo "ERROR: build failed"; exit 1; }
[ -x "$BIN" ] || { echo "ERROR: tar_smoke not built"; exit 1; }

cd "$ROOT" || exit 1
# Work files under build/tar-smoke/ (2.9.16; outside the repo before): tar_smoke reads and writes
# repo-relative paths.
WORK="$ROOT/build/tar-smoke/work"
TAR="$ROOT/build/tar-smoke/test.tar"
OUT="$ROOT/build/tar-smoke/out"
rm -rf "$ROOT/build/tar-smoke"
mkdir -p "$WORK"
trap 'rm -rf "$ROOT/build/tar-smoke"' EXIT

SRC="$WORK/tree"
mkdir -p "$SRC/bin" "$SRC/etc/conf.d" "$SRC/usr/lib"
printf 'AGNOS base\n'          > "$SRC/etc/os-release"
printf 'key=value\n'           > "$SRC/etc/conf.d/app.conf"
printf '#!/bin/agnsh\necho\n'  > "$SRC/bin/hello"; chmod 755 "$SRC/bin/hello"
head -c 1300000 /dev/urandom   > "$SRC/usr/lib/libbig.so"    # multi-block file
ln -s /bin/agnsh "$SRC/bin/sh"                               # symlink
LONG="usr/share/$(printf 'd%.0s' $(seq 1 90))"                   # a 161-byte path: prefix + name in ustar
mkdir -p "$SRC/$LONG"
head -c 70000 /dev/urandom > "$SRC/$LONG/$(printf 'f%.0s' $(seq 1 60))"

rc=0
for mode in tar gz xz bz2 zst pzst lz4 lz4l pax gnu inc; do
    case "$mode" in
        tar) ( cd "$SRC" && tar --format=ustar -cf  "$TAR" . ) ;;
        gz)  ( cd "$SRC" && tar --format=ustar -czf "$TAR" . ) ;;
        xz)  ( cd "$SRC" && tar --format=ustar -cJf "$TAR" . ) ;;
        bz2) ( cd "$SRC" && tar --format=ustar -cjf "$TAR" . ) ;;
        zst) rm -f "$TAR"; ( cd "$SRC" && tar --format=ustar -cf - . | zstd -q -19 -o "$TAR" ) ;;
        # 2.9.18 (audit A10-3): pzstd writes a skippable frame before every frame; lz4 an LZ4
        # frame, and with -l the legacy frame.
        pzst) rm -f "$TAR"; ( cd "$SRC" && tar --format=ustar -cf - . | pzstd -q -p 2 -o "$TAR" ) ;;
        lz4) rm -f "$TAR"; ( cd "$SRC" && tar --format=ustar -cf - . | lz4 -q -z - "$TAR" ) ;;
        lz4l) rm -f "$TAR"; ( cd "$SRC" && tar --format=ustar -cf - . | lz4 -q -l -z - "$TAR" ) ;;
        pax) ( cd "$SRC" && tar --format=pax   -czf "$TAR" . ) ;;
        gnu) ( cd "$SRC" && tar --format=gnu   -czf "$TAR" . ) ;;
        # GNU incremental (2.9.16, audit A7-1): old-GNU headers with atime / ctime at offset 345,
        # where a POSIX header keeps its prefix; each directory a 'D' dumpdir entry whose data
        # lists its names (2.9.18, audit A7-25: read as the directory, its data passed over).
        inc) rm -f "$WORK/snap"; ( cd "$SRC" && tar --format=gnu --listed-incremental="$WORK/snap" -czf "$TAR" . ) ;;
    esac
    rm -rf "$OUT"; mkdir -p "$OUT"
    "$BIN"; e=$?
    if [ "$e" -ne 0 ]; then echo "  FAIL [$mode]: tar_smoke exit $e"; rc=1; continue; fi
    # --no-dereference: the symlink target (/bin/agnsh) is dangling on the host, so plain diff -r
    # would try to follow it. Compare symlink-as-symlink, then verify the target separately.
    ok=1
    if ! diff -r --no-dereference "$SRC" "$OUT" >"$WORK/diff.$mode" 2>&1; then ok=0; fi
    lnk="$(readlink "$OUT/bin/sh" 2>/dev/null)"
    [ "$lnk" = "/bin/agnsh" ] || { ok=0; echo "  (symlink target wrong: '$lnk')" >>"$WORK/diff.$mode"; }
    if [ "$ok" -eq 1 ]; then
        echo "  PASS [$mode]: extracted tree identical to source ($(find "$OUT" -type f | wc -l) files, symlink -> $lnk)"
    else
        echo "  FAIL [$mode]: tree differs:"; sed 's/^/    /' "$WORK/diff.$mode" | head -12; rc=1
    fi
done

echo ""
[ "$rc" -eq 0 ] && echo "tar-smoke: PASS — sankoch tar cursor extracts ustar/pax/gnu/incremental from plain/gz/xz/bz2/zst/pzstd/lz4, byte-identical incl. symlinks; the streaming cursor agrees on every .tar.gz" || echo "tar-smoke: FAIL"
exit $rc
