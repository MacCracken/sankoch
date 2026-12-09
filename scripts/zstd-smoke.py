#!/usr/bin/env python3
"""zstd-smoke.py -- differential corpus for sankoch's zstd decoder against `zstd -d` (2.9.17).

    python3 -I scripts/zstd-smoke.py gen      # build build/zstd-smoke/corpus.bin + expect.bin
    python3 -I scripts/zstd-smoke.py gen N    # the same with another seed (default 2917)
    python3 -I scripts/zstd-smoke.py check    # compare build/zstd-smoke/results.bin with expect.bin

Dev-time only, stdlib Python; CI never runs it. scripts/zstd-smoke.sh runs gen, the driver
(programs/zstd_smoke.cyr, which decodes every case with zstd_decompress) and check. A case's verdict
is `zstd -d -c`'s (exit status and output). A case passes when sankoch and the reference both accept
with the same bytes, or both reject. The recorded differences (ADR 0013), each recognized from the
stream's own bytes, never from the verdict alone:
  cli window    a frame whose Window_Descriptor declares more than 2^27 bytes: the `zstd` CLI refuses
                it without --long ("Frame requires too much memory", the library's default
                windowLogMax); sankoch decodes in one shot into the caller's buffer, where the window
                costs nothing, and accepts the format's maximum, 2^31 plus mantissa.
  huffman end   a Huffman literal stream that does not end exactly at its first bit (bits left over,
                or read past its start): RFC 8878 forbids it and sankoch refuses it; zstd 1.6.0's fast
                four-stream path, taken for large literal sections, checks only the symbol count and
                decodes it (its single-stream and fallback paths refuse it, and its next release's
                fast path does too). Recognized by the driver's second decode with only that check
                off, which must succeed with the reference's length. Its bytes are the reference's
                when the stream left bits over; one read past its start decodes bits the format
                leaves undefined, which sankoch reads as zeros and that fast path takes from the
                bytes before the stream, so there the bytes may differ.
  window        (crafted only) a match offset past the frame's Window_Size: the format forbids it and
                sankoch refuses it (a decoder enforces what an encoder's stream declares); the CLI's
                streaming decoder decodes it while the bytes are still in its buffer.
  other format  a gzip, xz, .lzma or LZ4 stream where the zstd frames end: the `zstd` CLI decodes it
                too and appends its output; sankoch is a zstd decoder and refuses the bytes after the
                last frame (2.10.0, ADR 0013). Recognized by walking the frames' headers and blocks.
A single-segment frame's Window_Size is its content size, so one declaring more than 2^27 (or an
unknown size, all ones) is a `cli window` frame too (2.10.0).

Cases (seeded, so a run is reproducible for a given `zstd`), in groups:
  valid     `zstd` output at levels 1, 3, 9 and 19, with and without the checksum and the content
            size, small windows (--zstd=wlog=10..17) so frames carry Window_Descriptors and many
            blocks, --long, concatenated frames, frames after and between skippable frames, a lone
            skippable frame, an empty input's frame.
  crafted   frames built by hand: Repeat after each mode, matches into the previous frame, bytes
            after a frame, reserved bits (header, modes), a Dictionary_ID, oversized blocks,
            literals and windows, Number_of_Sequences 0 in both forms, leftover and over-read bits,
            Huffman weights the format forbids, a 2^63 and an unknown content size.
  dict      frames compressed against a raw dictionary, with and without its ID (sankoch has no
            dictionaries: refused, as the reference refuses them without one).
  mutate    valid frames with 1-3 bits flipped or bytes set, cut, or with bytes appended.

SPDX-License-Identifier: GPL-3.0-only
"""
import os
import random
import struct
import subprocess
import sys
import zlib

sys.dont_write_bytecode = True

ROOT = os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
W = os.path.join(ROOT, 'build', 'zstd-smoke')
MAGIC = b'\x28\xb5\x2f\xfd'


def zc(data, args):
    r = subprocess.run(['zstd', '-q', '-c', *args], input=data, capture_output=True)
    assert r.returncode == 0, (args, r.stderr)
    return r.stdout


def ref(blob):
    r = subprocess.run(['zstd', '-q', '-d', '-c'], input=blob, capture_output=True)
    return r.returncode, r.stdout


# ---- hand-built frames (the predefined tables of RFC 8878 §3.1.1.3.2.2) ----
LL_DIST = [4, 3, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 2, 1, 1, 1, 2, 2, 2, 2, 2, 2, 2, 2, 2, 3, 2, 1, 1, 1, 1, 1,
           -1, -1, -1, -1]
ML_DIST = [1, 4, 3, 2, 2, 2, 2, 2, 2] + [1] * 37 + [-1] * 7
OF_DIST = [1, 1, 1, 1, 1, 1, 2, 2, 2] + [1] * 15 + [-1] * 5


def spread(dist, log):
    tsize = 1 << log
    mask = tsize - 1
    step = (tsize >> 1) + (tsize >> 3) + 3
    sym = [None] * tsize
    high = tsize - 1
    for s, p in enumerate(dist):
        if p == -1:
            sym[high] = s
            high -= 1
    pos = 0
    for s, p in enumerate(dist):
        for _ in range(max(p, 0)):
            sym[pos] = s
            pos = (pos + step) & mask
            while pos > high:
                pos = (pos + step) & mask
    return sym


def st(dist, log, code):
    """The FSE state that decodes to `code` (its first slot in the spread table)."""
    return spread(dist, log).index(code)


def bstream(fields):
    """A backward bitstream: fields are written in decode order, the marker bit last."""
    v = 1
    for val, n in fields:
        assert 0 <= val < (1 << n) or (n == 0 and val == 0), (val, n)
        v = (v << n) | val
    return v.to_bytes((v.bit_length() + 7) // 8, 'little')


def write_ncount(norm, log):
    acc = 0
    nb = 0

    def add(val, n):
        nonlocal acc, nb
        acc |= (val & ((1 << n) - 1)) << nb
        nb += n
    add(log - 5, 4)
    tsize = 1 << log
    remaining = tsize + 1
    threshold = tsize
    nbits = log + 1
    symbol = 0
    prev0 = False
    alpha = len(norm)
    while symbol < alpha and remaining > 1:
        if prev0:
            start = symbol
            while symbol < alpha and norm[symbol] == 0:
                symbol += 1
            while symbol >= start + 24:
                start += 24
                add(0xFFFF, 16)
            while symbol >= start + 3:
                start += 3
                add(3, 2)
            add(symbol - start, 2)
        count = norm[symbol]
        symbol += 1
        mx = (2 * threshold - 1) - remaining
        remaining -= abs(count)
        count += 1
        if count >= threshold:
            count += mx
        add(count, nbits - (1 if count < mx else 0))
        prev0 = (count == 1)
        while remaining < threshold:
            nbits -= 1
            threshold >>= 1
    assert remaining == 1
    return acc.to_bytes((nb + 7) // 8, 'little')


def raw_lits(b):
    n = len(b)
    if n <= 31:
        return bytes([n << 3]) + b
    return bytes([0x04 | ((n & 15) << 4), n >> 4]) + b


def huff_lits(n, header, fields):
    """One-stream Huffman literals of n symbols: a tree description, then the stream."""
    s = bstream(fields)
    comp = len(header) + len(s)
    v = 2 | (0 << 2) | (n << 4) | (comp << 14)
    return v.to_bytes(3, 'little') + header + s


def block(last, btype, content, size=None):
    sz = len(content) if size is None else size
    h = last | (btype << 1) | (sz << 3)
    return h.to_bytes(3, 'little') + content


def frame(blocks, fcs, fhd_extra=0, did=b'', tail=b''):
    """A single-segment frame declaring content size fcs."""
    if fcs < 256:
        fhd, fb = 0x20, bytes([fcs])
    elif fcs < 65792:
        fhd, fb = 0x60, (fcs - 256).to_bytes(2, 'little')
    else:
        fhd, fb = 0xA0, fcs.to_bytes(4, 'little')
    return MAGIC + bytes([fhd | fhd_extra]) + did + fb + b''.join(blocks) + tail


def framew(blocks, wd=0x00, fhd_extra=0, did=b'', tail=b''):
    """A frame with a Window_Descriptor (default 1 KiB) and no content size."""
    return MAGIC + bytes([fhd_extra, wd]) + did + b''.join(blocks) + tail


def seqs1(modes, tables, fields):
    return bytes([1, modes]) + tables + bstream(fields)


def crafted():
    out = []
    ll4, ml1 = st(LL_DIST, 6, 4), st(ML_DIST, 6, 1)
    of2, of0 = st(OF_DIST, 5, 2), st(OF_DIST, 5, 0)
    ll0 = st(LL_DIST, 6, 0)

    def pd(llst, ofst, mlst, extra):
        return [(llst, 6), (ofst, 5), (mlst, 6)] + extra
    b1 = block(0, 2, raw_lits(b'abcd') + seqs1(0x00, b'', pd(ll4, of2, ml1, [(3, 2)])))
    b2p = block(1, 2, raw_lits(b'efgh') + seqs1(0x00, b'', pd(ll4, of0, ml1, [])))
    out.append(('predef_predef', frame([b1, b2p], 16)))
    out.append(('repeat_after_predef', frame([b1, block(1, 2, raw_lits(b'efgh') + seqs1(0xFC, b'', pd(ll4, of0, ml1, [])))], 16)))
    r1 = block(0, 2, raw_lits(b'abcd') + seqs1(0x54, bytes([4, 2, 1]), [(3, 2)]))
    out.append(('repeat_after_rle', frame([r1, block(1, 2, raw_lits(b'efgh') + seqs1(0xFC, b'', [(3, 2)]))], 16)))
    out.append(('repeat_first', frame([block(1, 2, raw_lits(b'abcd') + seqs1(0xFC, b'', pd(ll4, of2, ml1, [(3, 2)])))], 8)))
    nll, nof, nml = [0, 16, 16], [16, 0, 16], [0, 16, 16]
    tabs = write_ncount(nll, 5) + write_ncount(nof, 5) + write_ncount(nml, 5)
    f1 = block(0, 2, raw_lits(b'ab') + seqs1(0xA8, tabs, [(st(nll, 5, 2), 5), (st(nof, 5, 2), 5), (st(nml, 5, 1), 5), (1, 2)]))
    f2 = block(0, 2, raw_lits(b'cd') + seqs1(0x54, bytes([2, 0, 1]), []))
    out.append(('fse_rle_repeat', frame([f1, f2, block(1, 2, raw_lits(b'ef') + seqs1(0xFC, b'', []))], 18)))
    fbody = block(1, 2, raw_lits(b'') + seqs1(0x00, b'', pd(ll0, of2, ml1, [(3, 2)])))
    out.append(('cross_frame_match', framew([block(1, 0, b'abcd')]) + framew([fbody])))
    out.append(('same_frame_match', framew([block(0, 0, b'abcd'), fbody])))
    out.append(('seq_leftover_bits', framew([b1, block(1, 2, raw_lits(b'efgh') + seqs1(0x00, b'', pd(ll4, of0, ml1, [(5, 3)])))])))
    out.append(('nseq0', framew([block(1, 2, raw_lits(b'abcd') + b'\x00')])))
    out.append(('nseq0_extra', framew([block(1, 2, raw_lits(b'abcd') + b'\x00\xff\xff')])))
    out.append(('nseq0_2byte', framew([block(1, 2, raw_lits(b'abcdefgh') + b'\x80\x00')])))
    out.append(('nseq0_2byte_extra', framew([block(1, 2, raw_lits(b'abcdefgh') + b'\x80\x00\x00')])))
    out.append(('modes_reserved', framew([block(1, 2, raw_lits(b'abcd') + seqs1(0x01, b'', pd(ll4, of2, ml1, [(3, 2)])))])))
    out.append(('modes_reserved2', framew([block(1, 2, raw_lits(b'abcd') + seqs1(0x02, b'', pd(ll4, of2, ml1, [(3, 2)])))])))
    bits8 = [(0, 1), (1, 1)] * 4
    out.append(('huff_w1', framew([block(1, 2, huff_lits(8, b'\x80\x10', bits8) + b'\x00')])))
    out.append(('huff_rank1_zero', framew([block(1, 2, huff_lits(8, b'\x80\x20', bits8) + b'\x00')])))
    out.append(('huff_leftover_not_pow2', framew([block(1, 2, huff_lits(4, b'\x81\x31', [(1, 1)] * 4) + b'\x00')])))
    out.append(('huff_leftover_bits', framew([block(1, 2, huff_lits(8, b'\x80\x10', [(0, 3)] + bits8) + b'\x00')])))
    out.append(('huff_short_stream', framew([block(1, 2, huff_lits(8, b'\x80\x10', bits8[:-2]) + b'\x00')])))
    out.append(('reserved_fhd_bit', framew([block(1, 0, b'abcd')], fhd_extra=0x08)))
    out.append(('dict_id', framew([block(1, 0, b'abcd')], fhd_extra=0x01, did=b'\x07')))
    out.append(('dict_id_zero', framew([block(1, 0, b'abcd')], fhd_extra=0x01, did=b'\x00')))
    out.append(('trailing_garbage', framew([block(1, 0, b'abcd')]) + b'garbage!'))
    out.append(('trailing_zeros', framew([block(1, 0, b'abcd')]) + b'\x00\x00'))
    import gzip as _gz
    import lzma as _lz
    out.append(('then_gzip', framew([block(1, 0, b'abcd')]) + _gz.compress(b'xyz', mtime=0)))
    out.append(('then_xz', framew([block(1, 0, b'abcd')]) + _lz.compress(b'xyz')))
    out.append(('bad_checksum', framew([block(1, 0, b'abcd')], fhd_extra=0x04, tail=b'\0\0\0\0')))
    out.append(('window_log_41', MAGIC + bytes([0x00, 31 << 3]) + block(1, 0, b'abcd')))
    out.append(('window_log_31', MAGIC + bytes([0x00, 21 << 3]) + block(1, 0, b'abcd')))
    out.append(('rle_block_200k', framew([block(1, 1, b'x', size=200000)], wd=10 << 3)))
    out.append(('rle_block_128k', framew([block(1, 1, b'x', size=131072)], wd=10 << 3)))
    v = 1 | (3 << 2) | (200000 << 4)
    out.append(('rle_literals_200k', framew([block(1, 2, v.to_bytes(3, 'little') + b'y' + b'\x00')], wd=10 << 3)))
    v = 1 | (3 << 2) | (131072 << 4)
    out.append(('rle_literals_128k', framew([block(1, 2, v.to_bytes(3, 'little') + b'y' + b'\x00')], wd=10 << 3)))
    big = bytes((i * 7) & 255 for i in range(131073))
    out.append(('raw_block_131073', frame([block(1, 0, big)], 131073)))
    out.append(('raw_block_2048_in_1k', framew([block(1, 0, big[:2048])])))
    out.append(('raw_block_1024_in_1k', framew([block(1, 0, big[:1024])])))
    out.append(('fcs_short', frame([block(1, 0, b'abcd')], 10)))
    out.append(('fcs_unknown', MAGIC + bytes([0xC0, 0x00]) + b'\xff' * 8 + block(1, 0, b'abcd')))
    out.append(('fcs_2_63', MAGIC + bytes([0xC0, 0x00]) + (1 << 63).to_bytes(8, 'little') + block(1, 0, b'abcd')))
    out.append(('skippable_only', b'\x50\x2a\x4d\x18' + struct.pack('<I', 5) + b'hello'))
    out.append(('skippable_cut', b'\x50\x2a\x4d\x18' + struct.pack('<I', 9) + b'hello'))
    out.append(('empty', b''))
    out.append(('magic_only', MAGIC))
    # A match 1,100 bytes back in a 1 KiB window: 1,024 bytes raw, then a block copying 4 bytes
    # from offset 1,100 (the format allows at most Window_Size).
    pre = bytes((i * 31 + 7) & 255 for i in range(1100))
    ofv = 1100 + 3
    ofc = ofv.bit_length() - 1
    win = block(1, 2, raw_lits(b'') + seqs1(0x54, bytes([0, ofc, 1]), [(ofv - (1 << ofc), ofc)]))
    out.append(('window_offset_1100_in_1k', MAGIC + bytes([0x00, 0x00]) + block(0, 0, pre[:1000]) + block(0, 0, pre[1000:]) + win))
    out.append(('window_offset_1100_in_2k', MAGIC + bytes([0x00, 1 << 3]) + block(0, 0, pre[:1000]) + block(0, 0, pre[1000:]) + win))
    return out


def inputs(rng):
    words = b'the of and to in is it for on with as was at by an be this from or have not are but'.split()
    text = b' '.join(rng.choice(words) for _ in range(40000))
    rnd = bytes(rng.randrange(256) for _ in range(40000))
    recs = b''.join(b'%06d,%s,%d\n' % (i, rng.choice(words), rng.randrange(10 ** 6)) for i in range(12000))
    ints = b' '.join(b'%d' % i for i in range(30000))
    return {'empty': b'', 'one': b'A', 'tiny': b'hello, zstd', 'text10k': text[:10000],
            'text150k': text[:150000], 'random40k': rnd, 'zeros300k': bytes(300000),
            'records': recs[:250000], 'ints': ints[:150000],
            'mixed': text[:100000] + rnd[:30000] + bytes(60000) + recs[:100000]}


def has_big_window(blob):
    """Does any zstd frame header in blob declare a Window_Size over 2^27?"""
    i = 0
    while True:
        i = blob.find(MAGIC, i)
        if i < 0 or i + 6 > len(blob):
            return False
        fhd = blob[i + 4]
        if not (fhd >> 5) & 1:
            wd = blob[i + 5]
            wlog = 10 + (wd >> 3)
            if wlog > 27 or (wlog == 27 and (wd & 7) != 0):
                return True
        else:   # single segment: the content size is the window (2.10.0)
            did = (0, 1, 2, 4)[fhd & 3]
            fcs = (1, 2, 4, 8)[fhd >> 6]
            at = i + 5 + did
            if at + fcs <= len(blob):
                v = int.from_bytes(blob[at:at + fcs], 'little') + (256 if fcs == 2 else 0)
                if v > 1 << 27:
                    return True
        i += 1


OTHER_MAGICS = (b'\x1f\x8b', b'\xfd7zXZ\x00', b'\x5d\x00\x00', b'\x04\x22\x4d\x18', b'\x02\x21\x4c\x18')


def frames_end(blob):
    """Where a run of zstd and skippable frames from offset 0 ends, by their headers and block
    sizes (None if a header or block runs past the input)."""
    i = 0
    while i + 4 <= len(blob):
        m = int.from_bytes(blob[i:i + 4], 'little')
        if m & 0xFFFFFFF0 == 0x184D2A50:
            if i + 8 > len(blob):
                return None
            i += 8 + int.from_bytes(blob[i + 4:i + 8], 'little')
            continue
        if blob[i:i + 4] != MAGIC or i + 5 > len(blob):
            return i
        fhd = blob[i + 4]
        single = (fhd >> 5) & 1
        did = (0, 1, 2, 4)[fhd & 3]
        fcs = (0 if not single else 1, 2, 4, 8)[fhd >> 6]
        j = i + 5 + (0 if single else 1) + did + fcs
        while True:
            if j + 3 > len(blob):
                return None
            bh = int.from_bytes(blob[j:j + 3], 'little')
            btype = (bh >> 1) & 3
            j += 3 + (1 if btype == 1 else bh >> 3)
            if bh & 1:
                break
        if (fhd >> 2) & 1:
            j += 4
        if j > len(blob):
            return None
        i = j
    return i


def other_format_after(blob):
    """Does a gzip, xz, .lzma or LZ4 stream begin where the zstd frames end?"""
    e = frames_end(blob)
    return e is not None and 0 < e < len(blob) and blob[e:].startswith(OTHER_MAGICS)


def gen(seed=2917):
    rng = random.Random(seed)
    os.makedirs(W, exist_ok=True)
    cases = []   # (group, bytes)
    ins = inputs(rng)
    valid = []
    for name, data in ins.items():
        for lvl in ('-1', '-3', '-9', '-19'):
            for extra in ([], ['--no-check'], ['--no-content-size'], ['--no-check', '--no-content-size']):
                if lvl in ('-9', '-19') and extra and len(data) > 100000:
                    continue
                valid.append(zc(data, [lvl, *extra]))
        for wlog in (10, 12, 17):
            valid.append(zc(data, ['-3', f'--zstd=wlog={wlog}']))
        if len(data) > 100000:
            valid.append(zc(data, ['-19', '--long=24', '--no-check']))
    skip = b'\x50\x2a\x4d\x18' + struct.pack('<I', 7) + b'skipped'
    valid.append(skip + zc(ins['text10k'], ['-3']))
    valid.append(zc(ins['tiny'], ['-1']) + skip + zc(ins['records'][:5000], ['-9']))
    valid.append(zc(ins['text10k'], ['-1']) + zc(ins['random40k'], ['-3']) + zc(b'', ['-3']))
    cases += [('valid', v) for v in valid]
    cases += [('crafted:' + n, b) for n, b in crafted()]
    dct = ins['text10k'][:6000]
    with open(os.path.join(W, 'dict.bin'), 'wb') as f:
        f.write(dct)
    for extra in ([], ['--no-dictID'], ['--no-dictID', '--no-check']):
        cases.append(('dict', zc(ins['text10k'][3000:9000], ['-3', '-D', os.path.join(W, 'dict.bin'), *extra])))
    cases.append(('dict', zc(dct, ['-3', '--no-check']) +
                  zc(ins['text10k'][3000:9000], ['-3', '--no-check', '--no-dictID', '-D', os.path.join(W, 'dict.bin')])))
    for _ in range(3000):
        f = bytearray(rng.choice(valid))
        kind = rng.randrange(10)
        if kind < 6 and f:
            for _ in range(rng.randrange(1, 4)):
                pos = rng.randrange(len(f))
                if rng.randrange(2):
                    f[pos] ^= 1 << rng.randrange(8)
                else:
                    f[pos] = rng.getrandbits(8)
        elif kind < 8 and len(f) > 1:
            f = f[:rng.randrange(1, len(f))]
        elif kind < 9:
            f += bytes(rng.getrandbits(8) for _ in range(rng.randrange(1, 9)))
        elif f:
            pos = rng.randrange(len(f))
            f[pos:pos] = bytes(rng.getrandbits(8) for _ in range(rng.randrange(1, 4)))
        cases.append(('mutate', bytes(f)))
    corpus = bytearray()
    exp = bytearray()
    for group, blob in cases:
        rc, out = ref(blob)
        flag = 1 if has_big_window(blob) else 0
        exp += struct.pack('<qqqq', rc, len(out), zlib.crc32(out), flag)
        g = group.encode()
        corpus += struct.pack('<QQ', len(g), len(blob)) + g + blob
    with open(os.path.join(W, 'corpus.bin'), 'wb') as f:
        f.write(corpus)
    with open(os.path.join(W, 'expect.bin'), 'wb') as f:
        f.write(exp)
    print(f'zstd-smoke: {len(cases)} cases ({len(valid)} valid, {len(crafted())} crafted, 3000 mutated)')


def check():
    os.makedirs(os.path.join(W, 'fail'), exist_ok=True)
    exp = open(os.path.join(W, 'expect.bin'), 'rb').read()
    res = open(os.path.join(W, 'results.bin'), 'rb').read()
    corpus = open(os.path.join(W, 'corpus.bin'), 'rb').read()
    n = len(exp) // 32
    if len(res) != 32 * n:
        print(f'zstd-smoke: FAIL results has {len(res) // 32} records, expected {n}')
        return 1
    p = 0
    bad = 0
    allowed = {'cli window': 0, 'huffman end': 0, 'window': 0, 'other format': 0}
    errs = {}
    for i in range(n):
        gl, bl = struct.unpack_from('<QQ', corpus, p)
        group = corpus[p + 16:p + 16 + gl].decode()
        blob = corpus[p + 16 + gl:p + 16 + gl + bl]
        p += 16 + gl + bl
        rc, olen, ocrc, flag = struct.unpack_from('<qqqq', exp, 32 * i)
        v, c, v2, c2 = struct.unpack_from('<qqqq', res, 32 * i)
        if v < 0:
            errs[v] = errs.get(v, 0) + 1
        ok = (rc == 0 and v == olen and c == ocrc) or (rc != 0 and v < 0)
        if not ok and flag == 1 and rc != 0 and v >= 0:
            allowed['cli window'] += 1
            ok = True
        if not ok and rc == 0 and v < 0 and v2 == olen:
            allowed['huffman end'] += 1
            ok = True
        if not ok and group.startswith('crafted:window_offset') and rc == 0 and v < 0:
            allowed['window'] += 1
            ok = True
        if not ok and rc == 0 and v < 0 and other_format_after(blob):
            allowed['other format'] += 1
            ok = True
        if not ok:
            bad += 1
            with open(os.path.join(W, 'fail', f'{i:05d}_{group.replace(":", "_")}.zst'), 'wb') as f:
                f.write(blob)
            if bad <= 20:
                print(f'  MISMATCH {i} [{group}] zstd -d rc={rc} len={olen} | sankoch {v}')
    print(f'  recorded differences: cli window {allowed["cli window"]}; huffman end {allowed["huffman end"]}; '
          f'window {allowed["window"]}; other format {allowed["other format"]}')
    print('  sankoch error codes: ' + ', '.join(f'{-k}x{errs[k]}' for k in sorted(errs, reverse=True)))
    print(f'zstd-smoke: {n} compared, {bad} mismatches (cases in build/zstd-smoke/fail/)')
    return 1 if bad else 0


if __name__ == '__main__':
    if len(sys.argv) not in (2, 3) or sys.argv[1] not in ('gen', 'check'):
        print(__doc__)
        sys.exit(2)
    if sys.argv[1] == 'gen':
        sys.exit(gen(int(sys.argv[2])) if len(sys.argv) == 3 else gen())
    sys.exit(check())
