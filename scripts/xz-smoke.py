#!/usr/bin/env python3
"""xz-smoke.py -- differential corpus for sankoch's .xz and .lzma decoders against `xz` (2.9.14).

    python3 -I scripts/xz-smoke.py gen      # build build/xz-smoke/corpus.bin + expect.bin
    python3 -I scripts/xz-smoke.py check    # compare build/xz-smoke/results.bin with expect.bin

Dev-time only, stdlib Python; CI never runs it. scripts/xz-smoke.sh runs gen, the driver
(programs/xz_smoke.cyr) and check. The driver decodes each case with xz_decompress or lzma_decompress.
A .xz case's verdict is `xz -dc`'s (exit status and output). A .lzma case's is liblzma's own
lzma_alone_decoder (Python's lzma.LZMADecompressor, FORMAT_ALONE: the stream must end, with no byte
after it, as the CLI requires); `xz --format=lzma -dc` is asked too, and where it differs from the
library the difference must be the one below. A case passes when sankoch and the verdict both accept
with the same bytes, or both reject. The recorded differences, each recognized from the stream's own
header, never from the verdict alone:
  unsupported check   a .xz stream whose check ID is reserved (2, 3, 5-9, 11-15): `xz -d` decodes it
                      with a warning (exit 2, "Unsupported type of integrity check"); sankoch refuses it
                      (SANKOCH_ERR_UNSUPPORTED_FORMAT), since it cannot verify it.
  cli header          (.lzma; the CLI against the library, sankoch with the library) a dictionary size
                      that is not 2^n, 2^n + 2^(n-1) or UINT32_MAX: `xz` refuses the header ("File
                      format not recognized", the heuristic its format detection uses against false
                      positives, applied under --format=lzma too); liblzma's decoder, and sankoch,
                      decode the stream with that dictionary.

Cases (seeded, so a run is reproducible for a given `xz`), in groups:
  xz        `xz` output with every check (none, CRC32, CRC64, SHA-256) at several presets, multi-block,
            streams of different checks concatenated with stream padding; SHA-256 streams with a
            check byte, a data byte or a header byte changed, and cut; reserved check IDs.
  lzma      `xz --format=lzma` output at several presets and lc / lp / pb / dict settings.
  size      the same with the header's size filled in: right (the end marker then follows the size),
            one more or one less, zero.
  noeopm    LZMA streams with a known size and no end marker (an LZMA2 chunk's payload under a .lzma
            header), right, short, long, and with the size unknown.
  dict      a stream whose matches reach 70,000 bytes back under headers declaring smaller dictionaries.
  header    properties over 224, lc + lp over 4, a range coder whose first byte is not 0, headers cut
            short, bytes after the stream, streams cut, bytes changed.
  filters   (2.9.22) every BCJ filter and Delta `xz` writes, over random bytes, synthetic instruction
            streams and real x86-64 / ARM64 code from the build, at start offsets (aligned, and near
            2^32), 0-40 byte inputs, 3,001-byte blocks, chains of two and three. Through 2.9.21 such a
            chain was refused, the differential's second recorded difference.
  struct    (2.9.20, audit A4-15) edits behind recomputed CRCs, which the mutations above never reach:
            Stream Padding before a stream or alone, non-minimal integers in every field, Indexes
            rebuilt with other records (swapped, moved sizes, a CRC-32 collision), reserved check IDs
            with no block, filter chains well formed and not, LZMA2 at every lc / lp / pb in .xz,
            streams at odd output offsets, one-byte chunks each resetting the state.

SPDX-License-Identifier: GPL-3.0-only
"""
import lzma
import os
import random
import struct
import subprocess
import sys
import zlib

sys.dont_write_bytecode = True

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W = os.path.join(ROOT, 'build', 'xz-smoke')


def xzc(data, args):
    r = subprocess.run(['xz', '-c', '-q', *args], input=data, capture_output=True)
    assert r.returncode == 0, (args, r.stderr)
    return r.stdout


def ref(kind, blob):
    args = ['xz', '-dc'] if kind == 0 else ['xz', '--format=lzma', '-dc']
    r = subprocess.run(args, input=blob, capture_output=True)
    return r.returncode, r.stdout, r.stderr


def lib_alone(blob):
    """liblzma's lzma_alone_decoder on a whole .lzma input: (0, output) or (1, b'')."""
    d = lzma.LZMADecompressor(format=lzma.FORMAT_ALONE)
    try:
        out = d.decompress(blob)
    except (lzma.LZMAError, MemoryError):
        return 1, b''
    if not d.eof or d.unused_data:
        return 1, b''
    return 0, out


def on_grid(d):
    """A dictionary size `xz` accepts in a .lzma header: 2^n, 2^n + 2^(n-1), or UINT32_MAX."""
    if d == 0xFFFFFFFF:
        return True
    if d == 0:
        return False
    x = d - 1
    for sh in (2, 3, 4, 8, 16):
        x |= x >> sh
    return x + 1 == d


def inputs(rng):
    words = b'the of and to in is it for on with as was at by an be this from or have not are but'.split()
    text = b' '.join(rng.choice(words) for _ in range(60000))
    rnd = bytes(rng.randrange(256) for _ in range(60000))
    recs = b''.join(b'%06d,%s,%d\n' % (i, rng.choice(words), rng.randrange(10 ** 6)) for i in range(20000))
    mixed = b''.join([text[:150000], rnd[:40000], bytes(100000), recs[:200000]])
    return {'empty': b'', 'one': b'A', 'tiny': b'hello, lzma', 'text10k': text[:10000],
            'text200k': text[:200000], 'random50k': rnd[:50000], 'zeros300k': bytes(300000),
            'records': recs[:300000], 'mixed': mixed}


def crc32le(b):
    return struct.pack('<I', zlib.crc32(b) & 0xFFFFFFFF)


def set_check(xzs, cid):
    """A single-stream .xz with its header and footer check IDs set to cid (CRCs rewritten)."""
    b = bytearray(xzs)
    b[7] = cid
    b[8:12] = crc32le(bytes(b[6:8]))
    f = len(b) - 12
    b[f + 9] = cid
    b[f:f + 4] = crc32le(bytes(b[f + 4:f + 10]))
    return bytes(b)


def lzma2_chunk(data, preset):
    """The payload of a raw LZMA2 stream that is exactly one LZMA chunk with properties: (props,
    unpacked size, packed bytes), or None."""
    raw = xzc(data, ['--format=raw', f'--lzma2=preset={preset},dict=1MiB'])
    if len(raw) < 7 or raw[0] < 0xE0:
        return None
    un = ((raw[0] & 31) << 16 | raw[1] << 8 | raw[2]) + 1
    pk = (raw[3] << 8 | raw[4]) + 1
    if un != len(data) or len(raw) != 6 + pk + 1 or raw[-1] != 0:
        return None
    return raw[5], un, raw[6:6 + pk]


def ev(v):
    o = bytearray()
    while v >= 128:
        o.append((v & 127) | 128)
        v >>= 7
    o.append(v)
    return bytes(o)


def ev_long(v):
    """v as a non-minimal multibyte integer: one more byte than needed, the last 0x00."""
    e = bytearray(ev(v))
    e[-1] |= 128
    return bytes(e) + b'\0'


def raw2(data, lc=3, lp=0, pb=2, dict_size=1 << 20):
    return lzma.compress(data, format=lzma.FORMAT_RAW,
                         filters=[{'id': lzma.FILTER_LZMA2, 'lc': lc, 'lp': lp, 'pb': pb, 'dict_size': dict_size}])


def x_sh(check):
    return b'\xfd7zXZ\0' + bytes([0, check]) + crc32le(bytes([0, check]))


def x_ft(isz, check):
    body = struct.pack('<I', isz // 4 - 1) + bytes([0, check])
    return crc32le(body) + body + b'YZ'


L2 = (ev(0x21), b'\x14')   # LZMA2, a 1 MiB dictionary


def x_block(lz2, data, filters=None, sizes=None):
    """A block with a CRC-32 check: (bytes, (unpadded, uncompressed)). sizes = (csize field, usize
    field), each already encoded, or None."""
    filters = filters or [L2]
    flags = len(filters) - 1
    body = bytearray()
    if sizes and sizes[0] is not None:
        flags |= 64
        body += sizes[0]
    if sizes and sizes[1] is not None:
        flags |= 128
        body += sizes[1]
    for fid, props in filters:
        body += fid + ev(len(props)) + props
    h = bytearray([0, flags]) + body
    while len(h) % 4:
        h.append(0)
    h[0] = (len(h) + 4) // 4 - 1
    h = bytes(h) + crc32le(bytes(h))
    b = h + lz2
    unp = len(b) + 4
    while len(b) % 4:
        b += b'\0'
    return b + crc32le(data), (unp, len(data))


def x_index(recs, count=None, fields=None):
    ix = bytearray(b'\0') + (count if count is not None else ev(len(recs)))
    if fields is not None:
        ix += fields
    else:
        for a, b in recs:
            ix += ev(a) + ev(b)
    while len(ix) % 4:
        ix.append(0)
    return bytes(ix) + crc32le(bytes(ix))


def x_stream(blocks, check=1, ix=None):
    if ix is None:
        ix = x_index([r for _, r in blocks])
    return x_sh(check) + b''.join(b for b, _ in blocks) + ix + x_ft(len(ix), check)


def lzma_hdr(props, dict_size, size):
    return bytes([props]) + struct.pack('<I', dict_size) + struct.pack('<Q', size & 0xFFFFFFFFFFFFFFFF)


def gen():
    rng = random.Random(2914)
    os.makedirs(W, exist_ok=True)
    cases = []   # (group, kind, bytes)
    ins = inputs(rng)

    # xz: every check at a few presets; multi-block; concatenations.
    sha = []
    for name, data in ins.items():
        for check in ('none', 'crc32', 'crc64', 'sha256'):
            for pre in (['-0'], ['-6'], ['-9e']) if len(data) <= 50000 else (['-6'],):
                s = xzc(data, [f'--check={check}', *pre])
                cases.append(('xz', 0, s))
                if check == 'sha256' and len(s) < 200000:
                    sha.append(s)
    for bs in (4096, 65536):
        cases.append(('xz', 0, xzc(ins['mixed'], ['--check=sha256', f'--block-size={bs}'])))
    small = [s for s in sha if len(s) < 30000]
    for _ in range(40):
        parts = []
        for _ in range(rng.randrange(2, 5)):
            parts.append(rng.choice(small) if rng.random() < 0.6 else
                         xzc(rng.choice([ins['tiny'], ins['text10k']]), [f'--check={rng.choice(["none", "crc32", "crc64"])}']))
            if rng.random() < 0.3:
                parts.append(bytes(4 * rng.randrange(1, 3)))
        cases.append(('xz', 0, b''.join(parts)))
    for _ in range(300):
        s = bytearray(rng.choice(sha))
        r = rng.random()
        if r < 0.35:      # a byte of the last block's check field (just before the Index)
            # Index starts after the last block; find it from the footer's Backward Size.
            back = (struct.unpack_from('<I', s, len(s) - 8)[0] + 1) * 4
            idx = len(s) - 12 - back
            k = idx - 1 - rng.randrange(32)
            s[k] ^= 1 << rng.randrange(8)
        elif r < 0.7:     # a data byte
            i = rng.randrange(12, len(s) - 12)
            s[i] ^= 1 << rng.randrange(8)
        else:             # cut
            s = s[:rng.randrange(0, len(s))]
        cases.append(('xz', 0, bytes(s)))
    for cid, base in ((2, 'crc32'), (3, 'crc32'), (5, 'crc64'), (9, 'crc64'), (11, 'sha256'), (15, 'none')):
        if base == 'none':
            continue
        cases.append(('xz', 0, set_check(xzc(ins['text10k'], [f'--check={base}']), cid)))

    # lzma: presets and lc / lp / pb / dict.
    alone = []
    for name, data in ins.items():
        for pre in ('0', '6', '9'):
            s = xzc(data, ['--format=lzma', f'-{pre}'])
            cases.append(('lzma', 1, s))
            alone.append((s, data))
    for lc, lp, pb in ((0, 0, 0), (4, 0, 2), (0, 4, 4), (2, 2, 1), (3, 1, 0), (1, 3, 3), (0, 0, 4)):
        for data in (ins['text200k'], ins['records'], ins['random50k']):
            s = xzc(data, ['--format=lzma', f'--lzma1=preset=6,lc={lc},lp={lp},pb={pb}'])
            cases.append(('lzma', 1, s))
            alone.append((s, data))
    for d in ('4KiB', '64KiB', '100000', '1MiB', '3MiB'):
        s = xzc(ins['mixed'], ['--format=lzma', f'--lzma1=preset=6,dict={d}'])
        cases.append(('lzma', 1, s))

    # size: the header's size filled in.
    for s, data in alone:
        n = len(data)
        for size in (n, n + 1, n - 1, 0):
            if size < 0:
                continue
            cases.append(('size', 1, s[:5] + struct.pack('<Q', size) + s[13:]))

    # noeopm: LZMA2 chunk payloads under .lzma headers.
    for data in (ins['tiny'], ins['text10k'], ins['text200k'][:60000], ins['records'][:100000],
                 ins['zeros300k'], ins['one']):
        for pre in (0, 6, 9):
            c = lzma2_chunk(data, pre)
            if c is None:
                continue
            props, un, payload = c
            for size, tail in ((un, b''), (un - 1, b''), (un + 1, b''), (-1, b''), (un, b'\0'), (un, b'x')):
                if size < -1:
                    continue
                cases.append(('noeopm', 1, lzma_hdr(props, 1 << 20, size) + payload + tail))

    # dict: matches 70,000 bytes back.
    blockr = bytes(rng.randrange(256) for _ in range(70000))
    far = blockr + blockr + blockr[:1000]
    s = xzc(far, ['--format=lzma', '--lzma1=preset=6,dict=1MiB'])
    for d in (4096, 65536, 69983, 69984, 69985, 69999, 70000, 70001, 70015, 70016, 98304, 131072, 0,
              0xFFFFFFFF):
        cases.append(('dict', 1, s[:1] + struct.pack('<I', d) + s[5:]))

    # header: properties, the range coder's first byte, cuts, trailing bytes, changed bytes.
    base = xzc(ins['text10k'], ['--format=lzma'])
    for p in (224, 225, 255, 0x5D, 9 * 5 + 5, (4 * 5 + 1) * 9 + 4, 4 * 9 + 1 * 9 + 4):
        cases.append(('header', 1, bytes([p]) + base[1:]))
    b = bytearray(base)
    b[13] = 1
    cases.append(('header', 1, bytes(b)))
    for k in range(0, 19):
        cases.append(('header', 1, base[:k]))
    for tail in (b'\0', b'\0' * 4, b'abc', base):
        cases.append(('header', 1, base + tail))
    for _ in range(300):
        s, _ = rng.choice(alone)
        cases.append(('header', 1, s[:rng.randrange(0, len(s))]))
    for _ in range(600):
        s, _ = rng.choice(alone)
        b = bytearray(s)
        for _ in range(rng.randrange(1, 4)):
            i = rng.randrange(13, len(b)) if len(b) > 13 else rng.randrange(len(b))
            b[i] = rng.randrange(256) if rng.random() < 0.5 else b[i] ^ (1 << rng.randrange(8))
        cases.append(('header', 1, bytes(b)))

    # struct: edits behind recomputed CRCs (2.9.20).
    text = ins['text10k']
    good = x_stream([x_block(raw2(text), text)])
    for k in (4, 8, 12, 16):
        cases.append(('struct', 0, bytes(k) + good))
        cases.append(('struct', 0, bytes(k)))
    cases.append(('struct', 0, bytes(1) + good))
    cases.append(('struct', 0, good + bytes(4) + good))
    cases.append(('struct', 0, good + bytes(4) + bytes(4) + good + bytes(8)))
    cases.append(('struct', 0, good + bytes(3)))
    for name, data in (('tiny', ins['tiny']), ('text10k', text), ('records', ins['records'][:70000])):
        lz = raw2(data)
        blk = x_block(lz, data)
        unp, unc = blk[1]
        cases.append(('struct', 0, x_stream([blk], ix=x_index([blk[1]], count=ev_long(1)))))
        cases.append(('struct', 0, x_stream([blk], ix=x_index([blk[1]], fields=ev_long(unp) + ev(unc)))))
        cases.append(('struct', 0, x_stream([blk], ix=x_index([blk[1]], fields=ev(unp) + ev_long(unc)))))
        cases.append(('struct', 0, x_stream([x_block(lz, data, sizes=(ev_long(len(lz)), None))])))
        cases.append(('struct', 0, x_stream([x_block(lz, data, sizes=(None, ev_long(len(data))))])))
        cases.append(('struct', 0, x_stream([x_block(lz, data, sizes=(ev(len(lz)), ev(len(data))))])))
        cases.append(('struct', 0, x_stream([x_block(lz, data, filters=[(ev_long(0x21), b'\x14')])])))
        cases.append(('struct', 0, x_stream([x_block(lz, data, filters=[(ev(0x21), b'\x14')])])[:13]
                      + b''))   # cut in the block header
    # Indexes listing other records: swapped, sizes moved between records, the CRC-32 collision.
    parts = [ins['text10k'][:3000], ins['records'][:9000], ins['tiny'], ins['text10k'][:5000]]
    blks = [x_block(raw2(d), d) for d in parts]
    recs = [r for _, r in blks]
    cases.append(('struct', 0, x_stream(blks)))
    cases.append(('struct', 0, x_stream(blks, ix=x_index([recs[1], recs[0]] + recs[2:]))))
    moved = [list(r) for r in recs]
    moved[0][1] += 7
    moved[1][1] -= 7
    cases.append(('struct', 0, x_stream(blks, ix=x_index([tuple(r) for r in moved]))))
    moved = [list(r) for r in recs]
    moved[0][0] += 4
    moved[2][0] -= 4
    cases.append(('struct', 0, x_stream(blks, ix=x_index([tuple(r) for r in moved]))))
    cases.append(('struct', 0, x_stream(blks, ix=x_index(recs[:3]))))
    cases.append(('struct', 0, x_stream(blks, ix=x_index(recs + [recs[2]]))))
    sizes = [21845, 43690, 21845, 43690, 21845, 43690]
    zb = [x_block(raw2(bytes(n)), bytes(n)) for n in sizes]
    zr = [list(r) for _, r in zb]

    def msg(rs):
        return b''.join(struct.pack('<QQ', a, b) for a, b in rs)

    def lin(m):
        return zlib.crc32(m, 0xFFFFFFFF) ^ zlib.crc32(bytes(len(m)), 0xFFFFFFFF)
    basis, sol = {}, None
    for pi in range(0, 6, 2):
        x = zr[pi][1] ^ zr[pi + 1][1]
        for k in range(64):
            if not (x >> k) & 1:
                continue
            d = [[0, 0] for _ in zr]
            d[pi][1] = d[pi + 1][1] = 1 << k
            v, ss = lin(msg(d)), {(pi, k)}
            while v:
                hb = v.bit_length() - 1
                if hb not in basis:
                    basis[hb] = (v, ss)
                    break
                v ^= basis[hb][0]
                ss = ss ^ basis[hb][1]
            if v == 0 and sol is None:
                sol = ss
    new = [list(r) for r in zr]
    for pi, k in sol:
        new[pi][1] ^= 1 << k
        new[pi + 1][1] ^= 1 << k
    assert lin(msg(new)) == lin(msg(zr)) and new != zr
    cases.append(('struct', 0, x_stream(zb, ix=x_index([tuple(r) for r in new]))))
    # Reserved check IDs with no block, and the defined ones.
    for cid in range(16):
        cases.append(('struct', 0, x_sh(cid) + x_index([]) + x_ft(8, cid)))
    # Filter chains: what `xz` writes, then built ones, well formed and not.
    for flt in (['--x86'], ['--arm'], ['--armthumb'], ['--arm64'], ['--powerpc'], ['--ia64'], ['--sparc'],
                ['--riscv'], ['--delta=dist=4'], ['--x86', '--delta=dist=2']):
        r = subprocess.run(['xz', '-c', '-q', '--check=crc32', *flt, '--lzma2=preset=6'], input=text,
                           capture_output=True)
        if r.returncode == 0:
            cases.append(('struct', 0, r.stdout))
    lz = raw2(text)
    for fl in ([(ev(4), b''), L2], [(ev(4), b'\0\0\0\0'), L2], [(ev(3), b'\x00'), L2],
               [(ev(0x0C), b''), L2], [(ev(0x0B), b''), L2], [(ev(4), b''), (ev(3), b'\x00'), (ev(7), b''), L2],
               [L2, (ev(4), b'')], [(ev(4), b'')], [(ev(3), b'\x00')], [(ev(3), b'\x00\x00'), L2],
               [(ev(4), b'\x00'), L2], [(ev(4), b'\0\0'), L2], [(ev(0x21), b'\x14\x00')], [(ev(1 << 62), b''), L2],
               [L2, L2], [(ev(3), b'\x00'), (ev(4), b'')], [(ev(0x0C), b''), (ev(0x21), b'\x14\x00')],
               [(ev(0x21), b'')], [(ev(0x21), b'\x29')], [(ev(0x21), b'\x28')]):
        cases.append(('struct', 0, x_stream([x_block(lz, text, filters=fl)])))
    # LZMA2 at every lc / lp / pb (lc + lp <= 4), in .xz.
    for lc in range(5):
        for lp in range(5 - lc):
            for pb in (0, 2, 4):
                cases.append(('struct', 0, x_stream([x_block(raw2(text, lc, lp, pb), text)])))
    # Streams at odd output offsets, pb = 2 and lp = 2 or 4.
    for first in (b'a', b'abc', b'abcde', text[:777]):
        s2 = x_stream([x_block(raw2(text, 0, 2, 2), text)])
        s4 = x_stream([x_block(raw2(ins['records'][:20000], 0, 4, 2), ins['records'][:20000])])
        cases.append(('struct', 0, x_stream([x_block(raw2(first), first)]) + s2 + s4))
    # One-byte chunks, each a state reset (the first with properties lc), the literal 'A'.
    for lc, nch in ((0, 1), (0, 300), (4, 300), (2, 1000)):
        pay = bytes.fromhex('00207ffc0000')
        lz = bytes([0xE0, 0, 0, 0, 5, lc]) + pay + (bytes([0xA0, 0, 0, 0, 5]) + pay) * (nch - 1) + b'\0'
        cases.append(('struct', 0, x_stream([x_block(lz, b'A' * nch)])))

    # filters: what `xz` writes through each BCJ filter and Delta (2.9.22).
    def words(n, f):
        out = bytearray()
        while len(out) < n:
            out += f()
        return bytes(out[:n])
    r_, b_ = rng.randrange, rng.getrandbits
    w32le = lambda v: struct.pack('<I', v & 0xFFFFFFFF)
    w32be = lambda v: struct.pack('>I', v & 0xFFFFFFFF)
    syn = {
        'x86': bytes(rng.choice([0xE8, 0xE9, 0x00, 0xFF, r_(256), r_(256)]) for _ in range(20000)),
        'arm': words(20000, lambda: bytes([r_(256), r_(256), r_(256), 0xEB]) if r_(5) < 2 else w32le(b_(32))),
        'armthumb': words(20000, lambda: bytes([r_(256), 0xF0 | r_(8), r_(256), 0xF8 | r_(8)]) if r_(5) < 2
                          else bytes([r_(256), r_(256)])),
        'powerpc': words(20000, lambda: w32be((0x12 << 26) | (b_(24) << 2) | 1) if r_(5) < 2 else w32be(b_(32))),
        'sparc': words(20000, lambda: w32be(0x40000000 | b_(22) | (0x3FC00000 if r_(2) else 0)) if r_(5) < 2
                       else w32be(b_(32))),
        'ia64': bytes(r_(256) for _ in range(20000)),
        'arm64': words(20000, lambda: w32le((0x25 << 26) | b_(26)) if r_(10) < 3 else
                       (w32le(0x90000000 | (b_(2) << 29) | (b_(19) << 5) | r_(32)) if r_(10) < 3 else w32le(b_(32)))),
        'riscv': words(20000, lambda: rng.choice([
            lambda: bytes([0xEF, rng.choice([0x00, 0x02, 0x01, 0x05]) | (r_(16) << 4), r_(256), r_(256)]),
            lambda: (lambda rd: w32le(0x17 | (rd << 7) | (b_(20) << 12)) + w32le(r_(4) | (r_(32) << 2) | (rd << 15)
                                                                          | (b_(17) << 20)))(r_(32)),
            lambda: w32le(0x17 | (rng.choice([0, 2]) << 7) | (b_(20) << 12)) + w32le(b_(32)),
            lambda: w32le(0x3117 | (r_(32) << 15) | (b_(14) << 18)) + w32le(b_(32)),
            lambda: bytes([r_(256), r_(256)]),
        ])()),
    }
    code = []
    for path in ('build/sankoch-aarch64', 'build/xz_smoke'):
        p = os.path.join(ROOT, path)
        if os.path.exists(p):
            code.append(open(p, 'rb').read()[4096:84096])
    align = {'x86': 1, 'powerpc': 4, 'ia64': 16, 'arm': 4, 'armthumb': 2, 'sparc': 4, 'arm64': 4, 'riscv': 2}
    for f, al in align.items():
        for data in [syn[f], ins['random50k'][:20000]] + code:
            for start in (0, al * 1024, 0x100000000 - al * 64):
                opt = '--' + f if start == 0 else '--%s=start=%d' % (f, start)
                cases.append(('filters', 0, xzc(data, ['--check=crc32', opt, '--lzma2=preset=0'])))
        for n in list(range(0, 41)) + [127, 1000, 4097]:
            cases.append(('filters', 0, xzc(syn[f][:n], ['--' + f, '--lzma2=preset=0'])))
        cases.append(('filters', 0, xzc(syn[f], ['--' + f, '--lzma2=preset=0', '--block-size=3001'])))
    for d in (1, 2, 3, 4, 7, 16, 100, 255, 256):
        cases.append(('filters', 0, xzc(ins['records'][:20000], ['--delta=dist=%d' % d, '--lzma2=preset=0'])))
    for chain in (['--x86', '--delta=dist=4'], ['--delta=dist=2', '--x86'], ['--arm64', '--arm'],
                  ['--x86', '--delta=dist=1', '--armthumb'], ['--powerpc', '--sparc', '--ia64']):
        for data in code or [syn['x86']]:
            cases.append(('filters', 0, xzc(data[:50000], chain + ['--lzma2=preset=0'])))

    exp = bytearray()
    corpus = bytearray()
    for _, kind, blob in cases:
        rc, out, err = ref(kind, blob)
        flag = 0
        if kind == 0:
            flag = 1 if (rc == 2 and b'Unsupported type of integrity check' in err) else 0
        else:
            lrc, lout = lib_alone(blob)
            hdr = len(blob) >= 13 and not on_grid(struct.unpack_from('<I', blob, 1)[0])
            if (lrc == 0) != (rc == 0) or (lrc == 0 and lout != out):
                # The CLI and the library disagree: only the header heuristic may explain it.
                flag = 2 if (hdr and rc != 0 and b'File format not recognized' in err and lrc == 0) else 3
            rc, out = lrc, lout
        exp += struct.pack('<qqqq', rc, len(out), zlib.crc32(out), flag)
        corpus += struct.pack('<QQ', kind, len(blob)) + blob
    with open(os.path.join(W, 'corpus.bin'), 'wb') as f:
        f.write(corpus)
    with open(os.path.join(W, 'expect.bin'), 'wb') as f:
        f.write(exp)
    with open(os.path.join(W, 'groups.txt'), 'w') as f:
        f.write('\n'.join(g for g, _, _ in cases) + '\n')
    print(f'xz-smoke: {len(cases)} cases, {len(corpus):,} bytes')


def check():
    groups = open(os.path.join(W, 'groups.txt')).read().split()
    exp = open(os.path.join(W, 'expect.bin'), 'rb').read()
    res = open(os.path.join(W, 'results.bin'), 'rb').read()
    corpus = open(os.path.join(W, 'corpus.bin'), 'rb').read()
    n = len(groups)
    assert len(exp) == 32 * n and len(res) == 16 * n, (len(exp), len(res), n)
    blobs, p = [], 0
    while p < len(corpus):
        kind, k = struct.unpack_from('<QQ', corpus, p)
        blobs.append(corpus[p + 16:p + 16 + k])
        p += 16 + k
    stats, bad = {}, []
    allowed = 0
    heur = 0
    os.makedirs(os.path.join(W, 'fail'), exist_ok=True)
    for i in range(n):
        rc, olen, ocrc, flag = struct.unpack_from('<qqqq', exp, 32 * i)
        warn = flag == 1
        v, c = struct.unpack_from('<qq', res, 16 * i)
        g = groups[i]
        st = stats.setdefault(g, [0, 0, 0])
        st[0] += 1
        st[1 if rc == 0 else 2] += 1
        why = None
        blob = blobs[i]
        reserved = len(blob) >= 8 and blob[:6] == b'\xfd7zXZ\x00' and blob[7] not in (0, 1, 4, 10)
        if flag == 2:
            heur += 1
        if flag == 3:
            why = 'the xz CLI and liblzma disagree beyond the header heuristic'
        elif warn and reserved and v < 0:
            allowed += 1
        elif rc == 0 and (v != olen or (olen > 0 and c != ocrc)):
            why = f'xz accepts ({olen} B), sankoch {v}'
        elif rc != 0 and v >= 0:
            why = f'xz rejects (exit {rc}), sankoch accepts ({v} B)'
        if why:
            bad.append((i, g, why))
            with open(os.path.join(W, 'fail', f'{i:05d}-{g}.bin'), 'wb') as f:
                f.write(blob)
    for g, (t, ok, rej) in stats.items():
        print(f'  {g:7s} {t:5d} cases ({ok} accepted, {rej} rejected by xz)')
    print(f'  deliberate differences: unsupported check {allowed}; cli header (lzma, sankoch with the library) {heur}')
    for i, g, why in bad[:40]:
        print(f'  MISMATCH {i:5d} [{g}] {why}')
    print(f'xz-smoke: {n} compared, {len(bad)} mismatches (cases in build/xz-smoke/fail/)')
    return 1 if bad else 0


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'gen':
        gen()
    elif cmd == 'check':
        sys.exit(check())
    else:
        print(__doc__)
        sys.exit(2)
