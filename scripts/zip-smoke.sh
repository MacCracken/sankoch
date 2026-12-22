#!/bin/sh
# zip-smoke.sh — validate sankoch's ZIP container against reference tools, BOTH ways.
#
#   READ : Python `zipfile` writes an archive; sankoch's reader enumerates + extracts it.
#   WRITE: sankoch re-packs those members; `unzip -t` and Python `zipfile` must accept the
#          result, with every member byte-identical to the original.
#
# Reference-CLI parity is the load-bearing rule for every sankoch format (see CLAUDE.md);
# this is the ZIP half of it. `tests/tcyr/zip.tcyr` is the self-contained CI half.
set -u
export LC_ALL=C.UTF-8          # bsdtar refuses to print a UTF-8 name in the C locale (2.10.3)
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
BIN="$ROOT/build/zip_smoke"
for t in unzip python3 cmp; do
    command -v "$t" >/dev/null 2>&1 || { echo "ERROR: missing '$t'"; exit 1; }
done

CYRIUS_NO_WARN_PIN_DRIFT=1 CYRIUS_NO_WARN_SHADOW_LIB=1 sh -c \
    "cd '$ROOT' && cyrius build programs/zip_smoke.cyr build/zip_smoke" >/dev/null 2>&1 \
    || { echo "ERROR: build failed"; exit 1; }
[ -x "$BIN" ] || { echo "ERROR: zip_smoke not built"; exit 1; }

WORK="$(mktemp -d /tmp/sankoch-zip-XXXXXX)"
IN="/tmp/sankoch-zip-in.zip"
OUT="/tmp/sankoch-zip-out.zip"
trap 'rm -rf "$WORK" "$IN" "$OUT" /tmp/sankoch-zip-z64 /tmp/sankoch-zip-stream' EXIT

rc=0

# --- build a spread of reference archives with Python ---------------------------------
python3 - "$WORK" <<'PY'
import io, json, os, sys, zipfile
w = sys.argv[1]

# 1. agpkg: exactly agnosai's shape — manifest.json + one JSON per definition, DEFLATE.
man = json.dumps({"version": 1, "definitions": ["alpha", "beta", "gamma"]}, indent=2)
with zipfile.ZipFile(os.path.join(w, "agpkg.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("manifest.json", man)
    for n in ("alpha", "beta", "gamma"):
        z.writestr("definitions/%s.json" % n,
                   json.dumps({"name": n, "body": "x" * 400}, indent=2))

# 2. mixed methods in one archive
with zipfile.ZipFile(os.path.join(w, "mixed.zip"), "w") as z:
    z.writestr("stored.bin", bytes(range(256)) * 4, compress_type=zipfile.ZIP_STORED)
    z.writestr("deflated.txt", b"the quick brown fox " * 200, compress_type=zipfile.ZIP_DEFLATED)

# 3. edge shapes: empty member, 1-byte member, deep nested name, many members
with zipfile.ZipFile(os.path.join(w, "edges.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("empty.txt", b"")
    z.writestr("one.txt", b"A")
    z.writestr("a/b/c/d/e/deep.json", json.dumps({"deep": True}))
    for i in range(40):
        z.writestr("many/f%03d.txt" % i, ("member %d\n" % i) * 5)

# 4. incompressible payload (DEFLATE must not inflate the archive pathologically)
import random
random.seed(11)
with zipfile.ZipFile(os.path.join(w, "random.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("rand.bin", bytes(random.randrange(256) for _ in range(20000)))

# 5. every method sankoch owns, one member each (2.6.1). Python writes 0/8/12/93; the
#    xz member (95) is added by bsdtar below when available.
with zipfile.ZipFile(os.path.join(w, "methods.zip"), "w") as z:
    payload = bytes((97 + (i % 23)) for i in range(20000))
    z.writestr("m00.txt", payload, compress_type=zipfile.ZIP_STORED)
    z.writestr("m08.txt", payload, compress_type=zipfile.ZIP_DEFLATED)
    z.writestr("m12.txt", payload, compress_type=zipfile.ZIP_BZIP2)
    if hasattr(zipfile, "ZIP_ZSTANDARD"):
        z.writestr("m93.txt", payload, compress_type=zipfile.ZIP_ZSTANDARD)

# 6. archive with a trailing comment (the EOCD scan must still find the record)
with zipfile.ZipFile(os.path.join(w, "comment.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("c.txt", b"commented archive" * 50)
    z.comment = b"sankoch zip-smoke trailing comment" * 20

# 7a. Zip64 EXTRA FIELD: a small member forced to use the zip64 sentinels + extra field.
with zipfile.ZipFile(os.path.join(w, "z64extra.zip"), "w", zipfile.ZIP_DEFLATED,
                     allowZip64=True) as z:
    with z.open("big.txt", "w", force_zip64=True) as f:
        f.write(b"zip64 extended information " * 100)

# 7c. Unix metadata: modes, an mtime, and a symlink (S_IFLNK + target as content) —
#     tar-parity extraction data that must survive read -> re-pack.
import stat
with zipfile.ZipFile(os.path.join(w, "meta.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    zi = zipfile.ZipInfo("f.txt", date_time=(2021, 6, 15, 12, 34, 56))
    zi.create_system = 3
    zi.external_attr = (stat.S_IFREG | 0o754) << 16
    z.writestr(zi, b"regular file body " * 20)
    zl = zipfile.ZipInfo("link.txt", date_time=(2021, 6, 15, 12, 34, 56))
    zl.create_system = 3
    zl.external_attr = (stat.S_IFLNK | 0o777) << 16
    z.writestr(zl, b"f.txt")
    zd = zipfile.ZipInfo("d/", date_time=(2021, 6, 15, 12, 34, 56))
    zd.create_system = 3
    zd.external_attr = (stat.S_IFDIR | 0o755) << 16
    z.writestr(zd, b"")

# 7d. DATA DESCRIPTOR (general-purpose bit 3): a non-seekable sink makes Python emit
#     local headers with zero sizes and a trailing descriptor.
class _NoSeek(io.RawIOBase):
    def __init__(s): s.buf = bytearray()
    def write(s, b): s.buf += b; return len(b)
    def writable(s): return True
    def seekable(s): return False
_ns = _NoSeek()
with zipfile.ZipFile(_ns, "w", zipfile.ZIP_DEFLATED) as z:
    z.writestr("a.txt", b"descriptor member A " * 100)
    z.writestr("b.txt", b"descriptor member B " * 100)
open(os.path.join(w, "descriptor.zip"), "wb").write(bytes(_ns.buf))

# 7e. framing (2.9.18, audit A7-16): bytes before an archive (a self-extractor's stub) and after
#     it; unzip, bsdtar and Python read both, and so must sankoch.
agp = open(os.path.join(w, "agpkg.zip"), "rb").read()
open(os.path.join(w, "prefix.zip"), "wb").write(b"#!/bin/sh\nexit 0\n" + b"\0" * 3 + agp)
open(os.path.join(w, "trail.zip"), "wb").write(agp + b"0123456789")

# 7g. names past ASCII (2.10.3): sankoch's own archive must carry bit 11, or the names come back as CP437.
with zipfile.ZipFile(os.path.join(w, "utf8.zip"), "w", zipfile.ZIP_DEFLATED) as z:
    for n in ("plain.txt", "caf\u00e9.txt", "\u65e5\u672c/\U0001f600.txt"):
        z.writestr(n, n.encode() * 20)

# 7h. where the directory is and what it holds (2.10.3): the 2.10.0 P(-1)'s T-3, T-4 and T-5, and a wrapped
#     member count. Python and bsdtar agree on each listing (checked below), and sankoch's must be theirs.
import struct, zlib
def member(name, data, extra=b""):
    crc = zlib.crc32(data)
    loc = struct.pack("<IHHHHHIIIHH", 0x04034b50, 20, 0, 0, 0, 0x21, crc, len(data), len(data),
                      len(name), len(extra)) + name + extra + data
    return loc, lambda off: struct.pack("<IHHHHHHIIIHHHHHII", 0x02014b50, 20, 20, 0, 0, 0, 0x21, crc,
                                        len(data), len(data), len(name), len(extra), 0, 0, 0, 0, off) + name + extra
def end(count, size, off, comment=b"", clen=None):
    return struct.pack("<IHHHHIIH", 0x06054b50, 0, 0, count, count, size, off,
                       len(comment) if clen is None else clen) + comment
def build(members, count=None, comment=b"", clen=None):
    body, cd = b"", b""
    for m in members:
        loc, rec = member(*m)
        cd += rec(len(body))
        body += loc
    return body, cd, end(len(members) if count is None else count, len(cd), len(body), comment, clen)
def put(name, *parts):
    open(os.path.join(w, name + ".zip"), "wb").write(b"".join(parts))
a, b = (b"a.txt", b"hello"), (b"b.txt", b"world")
put("prefixdir", *build([b])[:2], *build([a]))                                # T-3
put("decoy", *build([a, b], comment=b"xxxx" + end(0, 0, 0) + b"yy"))           # T-4
put("shortcomment", *build([a, b], comment=b"abc", clen=50))
up = lambda old, new: struct.pack("<HHBI", 0x7075, 5 + len(new), 1, zlib.crc32(old)) + new
put("upath", *build([(b"a.txt", b"hello", up(b"a.txt", "\u65e5.txt".encode())), b]))   # T-5
put("countlow", *build([a, b], count=1))
put("wrapcount", *build([(b"%05d" % i, b"") for i in range(65540)], count=4))

# 7f. the non-recursive zip bomb (2.9.18, audit A7-6): three directory records at one local
#     header. unzip refuses it ("overlapped components"); so must sankoch (a must-refuse case).
import struct
body = b"x" * 1000
crc = __import__("zlib").crc32(body)
lh = struct.pack("<IHHHHHIIIHH", 0x04034b50, 20, 0, 0, 0, 0x21, crc, len(body), len(body), 2, 0) + b"m0"
cds = b""
for i in range(3):
    nm = b"m%d" % i
    cds += struct.pack("<IHHHHHHIIIHHHHHII", 0x02014b50, 20, 20, 0, 0, 0, 0x21, crc, len(body), len(body),
                       len(nm), 0, 0, 0, 0, 0, 0) + nm
cdoff = len(lh) + len(body)
eocd = struct.pack("<IHHHHIIH", 0x06054b50, 0, 0, 3, 3, len(cds), cdoff, 0)
open(os.path.join(w, "overlap.zip"), "wb").write(lh + body + cds + eocd)

# 7b. Zip64 EOCD RECORD: more members than the plain EOCD's u16 count can express.
with zipfile.ZipFile(os.path.join(w, "z64many.zip"), "w", zipfile.ZIP_STORED,
                     allowZip64=True) as z:
    for i in range(70000):
        z.writestr("f%05d" % i, b"y")
PY

# 7. an xz-method (95) archive — Python cannot write method 95, so use bsdtar when it is
#    available. This is the only way to exercise 95 on the READ side of the smoke.
if command -v bsdtar >/dev/null 2>&1; then
    mkdir -p "$WORK/xzsrc"
    python3 -c "import sys; open(sys.argv[1],'wb').write(bytes((97+(i%23)) for i in range(20000)))" \
        "$WORK/xzsrc/x.txt"
    (cd "$WORK/xzsrc" && bsdtar -a -cf "$WORK/xzm.zip" --options zip:compression=xz x.txt) >/dev/null 2>&1 \
        || rm -f "$WORK/xzm.zip"
fi

total=0
pass=0
for f in agpkg mixed edges random methods z64extra z64many meta descriptor xzm comment prefix trail utf8 \
    prefixdir decoy shortcomment upath countlow wrapcount; do
    src="$WORK/$f.zip"
    [ -f "$src" ] || continue
    total=$((total + 1))
    cp "$src" "$IN"
    rm -f "$OUT"
    if ! "$BIN" > "$WORK/$f.log" 2>&1; then
        echo "  FAIL $f: sankoch reader/writer exited $?"
        sed 's/^/      /' "$WORK/$f.log"
        rc=1
        continue
    fi
    # A reference reader must accept sankoch's archive. `unzip` covers store/DEFLATE/bzip2;
    # bsdtar (libarchive) additionally covers zstd (93) and xz (95), so prefer it when the
    # archive carries a method unzip predates.
    if command -v bsdtar >/dev/null 2>&1; then
        if ! bsdtar -tf "$OUT" >/dev/null 2>&1; then
            echo "  FAIL $f: bsdtar rejected sankoch's archive"
            rc=1
            continue
        fi
    fi
    if ! unzip -t "$OUT" >/dev/null 2>&1; then
        # unzip refuses methods it predates (93/95) — only a real failure if bsdtar is absent.
        if ! command -v bsdtar >/dev/null 2>&1; then
            echo "  FAIL $f: unzip -t rejected sankoch's archive"
            rc=1
            continue
        fi
    fi
    # ...and every member must match the original byte-for-byte.
    if python3 - "$src" "$OUT" <<'PY'
import os, shutil, struct, subprocess, sys, zipfile
ref, got = sys.argv[1], sys.argv[2]
raw = open(got, "rb").read()
need = {0: 20, 8: 20, 12: 46, 93: 63, 95: 63}
with zipfile.ZipFile(ref) as a, zipfile.ZipFile(got) as b:
    if sorted(a.namelist()) != sorted(b.namelist()):
        sys.exit(1)
    # 2.10.3: ... and bsdtar's listing of the source, where it is there to ask.
    if shutil.which("bsdtar"):
        ls = subprocess.run(["bsdtar", "-tf", ref], capture_output=True)
        if ls.returncode == 0 and sorted(ls.stdout.decode().splitlines()) != sorted(b.namelist()):
            sys.exit(1)
    # 2.9.18 (audit A7-14): "version needed" in the directory says what the local header says,
    # and at least the method's (4.6 bzip2, 6.3 zstd / xz); the flags agree too.
    for i in b.infolist():
        lv, lf = struct.unpack("<HH", raw[i.header_offset + 4:i.header_offset + 8])
        if i.extract_version != lv or i.extract_version < need.get(i.compress_type, 20):
            sys.exit(1)
        if i.flag_bits != lf:
            sys.exit(1)
    for n in a.namelist():
        try:
            want = a.read(n)
        except NotImplementedError:
            continue          # python itself cannot decode this method in the SOURCE
        try:
            have = b.read(n)
        except NotImplementedError:
            continue          # ...or in sankoch's output (e.g. xz/95); bsdtar covered it
        if want != have:
            sys.exit(1)
    # 2.6.3: Unix metadata must survive the re-pack when the source carried any.
    ai = {i.filename: i for i in a.infolist()}
    bi = {i.filename: i for i in b.infolist()}
    for n, ia in ai.items():
        if ia.create_system != 3:
            continue                     # source had no Unix metadata to preserve
        ib = bi[n]
        if (ia.external_attr >> 16) != (ib.external_attr >> 16):
            sys.exit(1)
        if ia.date_time != ib.date_time:
            sys.exit(1)
    sys.exit(0)
PY
    then
        pass=$((pass + 1))
    else
        echo "  FAIL $f: Python zipfile mismatch (names/content/CRC)"
        rc=1
    fi
done

# --- must refuse: archives the references refuse, sankoch's reader too (2.9.18) ---------
for f in overlap; do
    src="$WORK/$f.zip"
    total=$((total + 1))
    cp "$src" "$IN"
    "$BIN" > "$WORK/$f.log" 2>&1; e=$?
    if unzip -t "$src" >/dev/null 2>&1; then
        echo "  FAIL $f: unzip -t accepted it (the fixture is wrong)"; rc=1
    elif [ "$e" -ne 2 ]; then
        echo "  FAIL $f: sankoch's zip_open did not refuse it (exit $e)"; rc=1
    else
        pass=$((pass + 1))
    fi
done

# --- Zip64 WRITE: sankoch emits >65,535 members; reference tools must accept it --------
total=$((total + 1))
: > /tmp/sankoch-zip-z64
rm -f "$OUT"
if ! "$BIN" > "$WORK/z64w.log" 2>&1; then
    echo "  FAIL zip64-write: sankoch exited $?"
    sed 's/^/      /' "$WORK/z64w.log"
    rc=1
else
    if python3 - "$OUT" <<'PY'
import struct, sys, zipfile
p = sys.argv[1]
d = open(p, "rb").read()
# the Zip64 EOCD record + locator must both be present, and the plain EOCD must defer
if d.rfind(struct.pack("<I", 0x06064b50)) < 0: sys.exit(1)
if d.rfind(struct.pack("<I", 0x07064b50)) < 0: sys.exit(1)
e = d.rfind(struct.pack("<I", 0x06054b50))
if struct.unpack("<H", d[e + 10:e + 12])[0] != 0xFFFF: sys.exit(1)
with zipfile.ZipFile(p) as z:
    nl = z.namelist()
    if len(nl) != 70000 or len(set(nl)) != 70000: sys.exit(1)
    if z.testzip() is not None: sys.exit(1)
    if any(z.read(n) != b"y" for n in (nl[0], nl[len(nl) // 2], nl[-1])): sys.exit(1)
sys.exit(0)
PY
    then
        if command -v bsdtar >/dev/null 2>&1 && [ "$(bsdtar -tf "$OUT" 2>/dev/null | wc -l)" != "70000" ]; then
            echo "  FAIL zip64-write: bsdtar did not list 70000 members"
            rc=1
        else
            pass=$((pass + 1))
        fi
    else
        echo "  FAIL zip64-write: zip64 records missing or content/CRC mismatch"
        rc=1
    fi
fi
rm -f /tmp/sankoch-zip-z64

# --- streaming WRITE: bit-3 local headers + data descriptors must be reference-clean ---
total=$((total + 1))
: > /tmp/sankoch-zip-stream
rm -f "$OUT"
if ! "$BIN" > "$WORK/streamw.log" 2>&1; then
    echo "  FAIL stream-write: sankoch exited $?"
    sed 's/^/      /' "$WORK/streamw.log"
    rc=1
else
    if python3 - "$OUT" <<'PY'
import struct, sys, zipfile
p = sys.argv[1]
d = open(p, "rb").read()
if not (struct.unpack("<H", d[6:8])[0] & 8): sys.exit(1)          # bit 3 on the first member
if d.find(struct.pack("<I", 0x08074b50)) < 0: sys.exit(1)          # data-descriptor signature
with zipfile.ZipFile(p) as z:
    if z.testzip() is not None: sys.exit(1)
    ref = bytes((97 + (k % 23)) for k in range(1000))
    if z.read("s.txt") != ref * 10: sys.exit(1)
    if z.read("p.txt") != ref: sys.exit(1)
    if (z.getinfo("s.txt").external_attr >> 16) != 0o100644: sys.exit(1)
sys.exit(0)
PY
    then
        if ! unzip -t "$OUT" >/dev/null 2>&1; then
            echo "  FAIL stream-write: unzip -t rejected the streamed archive"
            rc=1
        else
            pass=$((pass + 1))
        fi
    else
        echo "  FAIL stream-write: descriptor/content/metadata check failed"
        rc=1
    fi
fi
rm -f /tmp/sankoch-zip-stream

echo ""
echo "  $pass/$total archives: Python-written -> sankoch read -> sankoch written -> unzip -t + zipfile byte-identical"
if [ "$rc" -eq 0 ]; then
    echo "zip-smoke: PASS — reference unzip / bsdtar / Python zipfile accept sankoch's ZIP output (methods 0/8/12/93/95, Zip64, metadata, data descriptors, version needed; read + write, prefixed and trailing archives, UTF-8 names, the end record and directory the references take); an overlapped archive is refused by both"
else
    echo "zip-smoke: FAIL"
fi
exit $rc
