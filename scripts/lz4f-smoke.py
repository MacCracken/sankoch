#!/usr/bin/env python3
"""lz4f-smoke.py -- differential corpus for sankoch's LZ4F decoders against the reference `lz4 -d`.

    python3 -I scripts/lz4f-smoke.py gen      # build build/lz4f-smoke/corpus.bin + expect.bin
    python3 -I scripts/lz4f-smoke.py check    # compare build/lz4f-smoke/results.bin with expect.bin

Dev-time only, stdlib Python; CI never runs it. scripts/lz4f-smoke.sh runs gen, the driver
(programs/lz4f_smoke.cyr) and check. Every case is decoded by `lz4 -dc` (its exit status and output
are the verdict); the driver decodes it with lz4f_decompress and with the streaming decoder in one
write, 1-byte writes and 13-byte writes. A case passes when every sankoch decode agrees with `lz4 -d`:
both accept with the same bytes, or both reject. Three deliberate exceptions, each recognized by
walking the stream's structure (`walk`), never by the verdict alone, and counted apart:
  empty          `lz4 -d` accepts an empty input as no frames; sankoch rejects it (no stream).
  offset 0       the block format calls a match at offset 0 corrupt; sankoch rejects it, `lz4 -d`
                 writes zeros.
  end conditions a block whose last literals are fewer than 5, or whose last match starts less than
                 12 bytes before its end, breaks the format's end conditions, which a decoder may
                 enforce; `lz4 -d` rejects some such blocks and accepts others (it depends on which
                 of its decode loops reaches the end of the block), and sankoch accepts them. A block
                 that ends on a match both reject.

Cases (seeded, so a run is reproducible for a given `lz4`), in groups:
  valid     `lz4` CLI frames: block maxima 64K..4M, linked and independent blocks, block checksums,
            content size and checksum on and off, levels --fast..12, inputs 0 B..1.1 MB.
  concat    2-5 frames back to back with skippable frames (every magic 0x184D2A50..5F, 0-600 B)
            before, between and after them; frames with different block maxima in one stream.
  skip      streams of skippable frames only.
  trailing  a valid stream plus bytes that are not a whole frame: 1-12 random bytes, zeros, a
            partial magic, a skippable frame cut in its size or its data, a next frame cut short.
  truncate  multi-frame streams cut at random points (a cut at a frame boundary is valid).
  mutate    checksum-free frames (so a change reaches the block decoder) with 1-4 bytes changed in
            the blocks, or a descriptor byte changed and the header checksum rewritten.
  blocks    hand-built blocks around LZ4's end-of-block rules: the last literals (0..8 bytes),
            a block that ends on a match, length extensions near the end, offsets past the history,
            and output within a few bytes of the block maximum.
  history   a linked frame whose first block matches back into the frame before it.
  legacy    (2.9.14) legacy frames (`lz4 -l`, magic 0x184C2102): CLI output at several levels,
            one input over 8 MiB (two blocks); legacy frames before and after LZ4F and skippable
            frames (after an LZ4F frame `lz4 -d` 1.11.1 refuses one); a bare magic, a zero size, a
            size word cut short, a size over LZ4_COMPRESSBOUND(8 MiB) that is not a magic, a block
            cut short; cuts and mutated blocks; hand-built blocks around the end rules and around
            the 8 MiB block limit.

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
W = os.path.join(ROOT, 'build', 'lz4f-smoke')
MAGIC = 0x184D2204
SKIP0 = 0x184D2A50
LEGACY = 0x184C2102
BOUND = 8421520   # LZ4_COMPRESSBOUND(8 MiB): a legacy size word above it is the next frame's magic

P1, P2, P3, P4, P5 = 2654435761, 2246822519, 3266489917, 668265263, 374761393
M32 = 0xFFFFFFFF


def _rotl(x, r):
    return ((x << r) | (x >> (32 - r))) & M32


def xxh32(b, seed=0):
    n, i = len(b), 0
    if n >= 16:
        v = [(seed + P1 + P2) & M32, (seed + P2) & M32, seed, (seed - P1) & M32]
        while i + 16 <= n:
            for k in range(4):
                lane = struct.unpack_from('<I', b, i + 4 * k)[0]
                v[k] = _rotl((v[k] + lane * P2) & M32, 13) * P1 & M32
            i += 16
        h = (_rotl(v[0], 1) + _rotl(v[1], 7) + _rotl(v[2], 12) + _rotl(v[3], 18)) & M32
    else:
        h = (seed + P5) & M32
    h = (h + n) & M32
    while i + 4 <= n:
        h = _rotl((h + struct.unpack_from('<I', b, i)[0] * P3) & M32, 17) * P4 & M32
        i += 4
    while i < n:
        h = _rotl((h + b[i] * P5) & M32, 11) * P1 & M32
        i += 1
    h ^= h >> 15
    h = h * P2 & M32
    h ^= h >> 13
    h = h * P3 & M32
    h ^= h >> 16
    return h


def header(flg, bd=0x40, content_size=None):
    d = bytes([flg, bd])
    if content_size is not None:
        d += struct.pack('<Q', content_size)
    return struct.pack('<I', MAGIC) + d + bytes([(xxh32(d) >> 8) & 255])


def frame(flg, blocks, bd=0x40):
    """A frame of LZ4 blocks (raw ones given as (b'raw', bytes)) with no checksums."""
    out = header(flg, bd)
    for b in blocks:
        if isinstance(b, tuple):
            out += struct.pack('<I', len(b[1]) | 0x80000000) + b[1]
        else:
            out += struct.pack('<I', len(b)) + b
    return out + b'\0\0\0\0'


def skippable(rng, n=None):
    if n is None:
        n = rng.choice([0, 1, 4, 17, 200, 600])
    return struct.pack('<II', SKIP0 + rng.randrange(16), n) + bytes(rng.randrange(256) for _ in range(n))


def seq(lits, off=None, mlen=None):
    """One LZ4 sequence: literals, then a match of mlen >= 4 at offset off (none for the last)."""
    ll = len(lits)
    ml = 0 if off is None else mlen - 4
    out = bytearray([(min(ll, 15) << 4) | min(ml, 15)])
    if ll >= 15:
        r = ll - 15
        while r >= 255:
            out.append(255)
            r -= 255
        out.append(r)
    out += lits
    if off is not None:
        out += struct.pack('<H', off)
        if ml >= 15:
            r = ml - 15
            while r >= 255:
                out.append(255)
                r -= 255
            out.append(r)
    return bytes(out)


def inputs(rng):
    words = b'the of and to in is it for on with as was at by an be this from or have not are but'.split()
    text = b' '.join(rng.choice(words) for _ in range(60000))
    rnd = bytes(rng.randrange(256) for _ in range(300000))
    recs = b''.join(b'%06d,%s,%d\n' % (i, rng.choice(words), rng.randrange(10 ** 6)) for i in range(30000))
    mixed = b''.join([text[:200000], rnd[:150000], bytes(250000), recs[:300000], text[:200000]])
    return {'empty': b'', 'one': b'A', 'tiny': b'hello, frames', 'text4k': text[:4096],
            'text64k': text[:65536], 'text64k1': text[:65537], 'random70k': rnd[:70000],
            'zeros300k': bytes(300000), 'records': recs[:400000], 'mixed': mixed}


FLAGS = [[], ['-BD'], ['-B5'], ['-B6', '-BD'], ['-B7'], ['-BX'], ['--content-size'], ['--no-frame-crc'],
         ['-BD', '-BX', '--content-size'], ['-9'], ['--fast=5'], ['-12', '-BD'], ['-B4', '-BD', '--no-frame-crc']]


def legacy(blocks):
    """A legacy frame of the given LZ4 blocks (bytes each)."""
    return struct.pack('<I', LEGACY) + b''.join(struct.pack('<I', len(b)) + b for b in blocks)


def lit_block(n, ch=b'a'):
    """One literal-only LZ4 block of n bytes."""
    return seq(ch * n)


def lz4c(data, flags):
    p = os.path.join(W, 'tmp.in')
    with open(p, 'wb') as f:
        f.write(data)
    r = subprocess.run(['lz4', '-c', '-q', *flags, p], capture_output=True)
    assert r.returncode == 0, (flags, r.stderr)
    return r.stdout


def lz4d(blob):
    r = subprocess.run(['lz4', '-dc', '-q'], input=blob, capture_output=True)
    return r.returncode, r.stdout


def _block(b):
    """(offset 0, breaks an end condition) for one LZ4 block, parsed as far as it goes."""
    sp = out = 0
    last_match = None
    while sp < len(b):
        t = b[sp]
        sp += 1
        ll = t >> 4
        if ll == 15:
            while sp < len(b):
                e = b[sp]
                sp += 1
                ll += e
                if e != 255:
                    break
        sp += ll
        out += ll
        if sp >= len(b):
            return False, last_match is not None and (ll < 5 or out - last_match < 12)
        if sp + 2 > len(b):
            return False, False
        off = b[sp] | b[sp + 1] << 8
        sp += 2
        if off == 0:
            return True, False
        ml = (t & 15) + 4
        if ml == 19:
            while sp < len(b):
                e = b[sp]
                sp += 1
                ml += e
                if e != 255:
                    break
        last_match = out
        out += ml
    return False, False   # ends on a match: both decoders reject


def walk(blob):
    """(some block has a match at offset 0, some block breaks an end condition), over the frames of a
    stream as sankoch parses them (skippable frames passed over; checksums not verified; legacy
    frames until an LZ4F frame has been read)."""
    off0 = broken = False
    sp = 0
    framed = False
    while sp + 4 <= len(blob):
        magic = struct.unpack_from('<I', blob, sp)[0]
        if magic == LEGACY and not framed:
            sp += 4
            while sp + 4 <= len(blob):
                n = struct.unpack_from('<I', blob, sp)[0]
                if n > BOUND:
                    break
                sp += 4
                if n == 0:
                    break
                o, b = _block(blob[sp:sp + n])
                off0, broken = off0 or o, broken or b
                sp += n
            continue
        if sp + 8 > len(blob):
            break
        if magic & 0xFFFFFFF0 == SKIP0:
            sp += 8 + struct.unpack_from('<I', blob, sp + 4)[0]
            continue
        if magic != MAGIC or sp + 7 > len(blob):
            break
        framed = True
        flg = blob[sp + 4]
        p = sp + 7 + (8 if flg & 8 else 0) + (4 if flg & 1 else 0)
        while p + 4 <= len(blob):
            w = struct.unpack_from('<I', blob, p)[0]
            p += 4
            if w == 0:
                break
            n = w & 0x7FFFFFFF
            if not w >> 31:
                o, b = _block(blob[p:p + n])
                off0, broken = off0 or o, broken or b
            p += n + (4 if flg & 16 else 0)
        sp = p + (4 if flg & 4 else 0)
    return off0, broken


def gen():
    rng = random.Random(2093)
    os.makedirs(W, exist_ok=True)
    cases = []   # (group, bytes)
    ins = inputs(rng)

    # valid: every flag set on a spread of inputs (the large ones under a few flag sets only).
    pool = []
    for name, data in ins.items():
        sets = FLAGS if len(data) <= 70000 else [[], ['-BD'], ['-B7', '-BX'], ['-B5', '--content-size']]
        for fl in sets:
            f = lz4c(data, fl)
            cases.append(('valid', f))
            if len(f) < 120000:
                pool.append(f)

    small = [f for f in pool if len(f) < 40000]
    for _ in range(250):
        parts = []
        for _ in range(rng.randrange(2, 6)):
            if rng.random() < 0.35:
                parts.append(skippable(rng))
            parts.append(rng.choice(small))
        if rng.random() < 0.3:
            parts.append(skippable(rng))
        cases.append(('concat', b''.join(parts)))
    # Block maxima that differ between frames, and frames repeated (same buffer reused).
    big = lz4c(ins['mixed'][:600000], ['-B7'])
    b4 = lz4c(ins['text64k1'], ['-B4', '-BD'])
    cases.append(('concat', big + b4 + big))
    cases.append(('concat', b4 + big + skippable(rng, 3) + b4))

    for _ in range(20):
        cases.append(('skip', b''.join(skippable(rng) for _ in range(rng.randrange(1, 4)))))

    tails = [lambda: bytes(rng.randrange(256) for _ in range(rng.randrange(1, 13))),
             lambda: bytes(4),
             lambda: struct.pack('<I', MAGIC)[:rng.randrange(1, 4)],
             lambda: struct.pack('<I', SKIP0 + rng.randrange(16)) + bytes(rng.randrange(0, 4)),
             lambda: struct.pack('<II', SKIP0, 50) + bytes(rng.randrange(0, 50)),
             lambda: rng.choice(small)[:rng.randrange(1, 30)]]
    for _ in range(250):
        base = rng.choice(small)
        if rng.random() < 0.4:
            base += skippable(rng) + rng.choice(small)
        cases.append(('trailing', base + rng.choice(tails)()))

    for _ in range(300):
        s = b''.join(rng.choice(small) if rng.random() < 0.8 else skippable(rng) for _ in range(rng.randrange(1, 4)))
        cases.append(('truncate', s[:rng.randrange(0, len(s) + 1)]))

    # mutate: checksum-free frames, so a changed byte reaches the block decoder.
    clean = []
    for k in range(40):
        data = rng.choice([ins['text4k'], ins['records'][:3000], ins['random70k'][:500],
                           ins['text64k'][:rng.randrange(20, 9000)]])
        clean.append(lz4c(data, rng.choice([['--no-frame-crc'], ['--no-frame-crc', '-BD'], ['--no-frame-crc', '-9']])))
    for _ in range(2000):
        f = bytearray(rng.choice(clean))
        if rng.random() < 0.85:
            for _ in range(rng.randrange(1, 5)):
                i = rng.randrange(7, len(f))
                f[i] = rng.randrange(256) if rng.random() < 0.5 else f[i] ^ (1 << rng.randrange(8))
        else:
            f[rng.choice([4, 5])] ^= 1 << rng.randrange(8)
            f[6] = (xxh32(bytes(f[4:6])) >> 8) & 255
        cases.append(('mutate', bytes(f)))

    # blocks: hand-built sequences around the end-of-block rules.
    for _ in range(900):
        out_len = 0
        blk = b''
        for _ in range(rng.randrange(0, 5)):
            ll = rng.choice([0, 1, 2, 5, 14, 15, 16, 40, 300]) if out_len else rng.choice([1, 5, 15, 40])
            lits = bytes(rng.randrange(97, 123) for _ in range(ll))
            out_len += ll
            if out_len == 0:
                break
            off = rng.choice([1, 2, 7, out_len, out_len + 1]) if rng.random() < 0.9 else rng.randrange(1, 70000)
            off = max(1, min(off, 65535))
            ml = rng.choice([4, 5, 18, 19, 20, 274, 275, 600])
            blk += seq(lits, off, ml)
            out_len += ml
        tail = rng.choice([0, 1, 2, 3, 4, 5, 6, 8, 12, 15, 16])
        if rng.random() < 0.12 and blk:
            pass   # end on a match: no last sequence
        else:
            blk += seq(bytes(rng.randrange(97, 123) for _ in range(tail)))
        if rng.random() < 0.2 and blk:
            b = bytearray(blk)
            b[rng.randrange(max(0, len(b) - 10), len(b))] ^= 1 << rng.randrange(8)
            blk = bytes(b)
        cases.append(('blocks', frame(rng.choice([0x40, 0x60]), [blk])))
    # Output within a few bytes of the 64 KiB block maximum: 1 literal, a run, then the last literals.
    for run in range(65531 - 14, 65532 + 2):
        for last in (4, 5, 6, 12, 13):
            if 1 + run + last <= 65536 + 1:
                cases.append(('blocks', frame(0x60, [seq(b'a', 1, run) + seq(b'b' * last)])))
    for lit_end in range(65536 - 16, 65537):
        lits = bytes(rng.randrange(97, 123) for _ in range(lit_end))
        cases.append(('blocks', frame(0x60, [seq(lits, 1, 4) + seq(b'z' * 5)])))
        cases.append(('blocks', frame(0x60, [seq(lits)])))

    # history: a linked frame whose first block matches back into the frame before it.
    for _ in range(20):
        first = rng.choice(small)
        back = seq(b'', rng.randrange(1, 9), rng.randrange(4, 30)) + seq(b'tail!')
        cases.append(('history', first + frame(0x40, [back])))
        cases.append(('history', first + frame(0x40, [seq(b'q', 1, 8) + seq(b'tail!')])))

    # A declared content size of 0 is unknown (2.9.19, audit A3-1): liblz4 decodes the frame whatever
    # it holds; a wrong non-zero size is refused.
    blk = seq(b'hello world!')
    for cs in (0, 12, 5):
        cases.append(('history', header(0x68, 0x40, cs) + struct.pack('<I', len(blk)) + blk + b'\0\0\0\0'))
    cases.append(('history', header(0x68, 0x40, 0) + b'\0\0\0\0'))

    # legacy (2.9.14): `lz4 -l` output, alone and next to other frames.
    leg = []
    for name, data in ins.items():
        for fl in ([], ['-9'], ['--fast=3'], ['-12']) if len(data) <= 70000 else ([], ['-9']):
            f = lz4c(data, ['-l', *fl])
            cases.append(('legacy', f))
            if len(f) < 40000:
                leg.append(f)
    nine = (ins['mixed'] * 9)[:9 * 1024 * 1024 + 777]
    big_leg = lz4c(nine, ['-l'])
    cases.append(('legacy', big_leg))
    for _ in range(150):
        parts = []
        for _ in range(rng.randrange(1, 5)):
            r = rng.random()
            parts.append(rng.choice(leg) if r < 0.5 else skippable(rng) if r < 0.75 else rng.choice(small))
            if rng.random() < 0.15 and parts[-1][:4] == struct.pack('<I', LEGACY):
                parts.append(bytes(4))   # a zero size ends the legacy frame
        cases.append(('legacy', b''.join(parts)))
    lb = rng.choice(leg)
    for tail in (b'', bytes(4), b'\x01', b'ab', b'abc', struct.pack('<I', 0x12345678),
                 struct.pack('<I', BOUND), struct.pack('<I', BOUND + 1), struct.pack('<I', 100) + b'x' * 10,
                 struct.pack('<I', 0) + lb[4:], struct.pack('<I', 0) + bytes(4), struct.pack('<I', 0) + skippable(rng, 3) + lb,
                 rng.choice(small) + lb, rng.choice(small) + skippable(rng, 2) + lb, lb + lb + rng.choice(small) + lb):
        cases.append(('legacy', lb + tail))
    for start in (b'', skippable(rng, 5)):
        cases.append(('legacy', start + struct.pack('<I', LEGACY)))
        for k in (1, 2, 3):
            cases.append(('legacy', start + struct.pack('<I', LEGACY) + b'\x07' * k))
        cases.append(('legacy', start + struct.pack('<I', LEGACY) + bytes(4)))
        cases.append(('legacy', start + struct.pack('<I', LEGACY) + bytes(4) + lb))
    for _ in range(150):
        s2 = rng.choice(leg) + (rng.choice(leg) if rng.random() < 0.3 else b'')
        cases.append(('legacy', s2[:rng.randrange(0, len(s2) + 1)]))
    legm = [f for f in leg if len(f) > 8]
    for _ in range(400):
        f = bytearray(rng.choice(legm))
        for _ in range(rng.randrange(1, 4)):
            i = rng.randrange(8, len(f))
            f[i] = rng.randrange(256) if rng.random() < 0.5 else f[i] ^ (1 << rng.randrange(8))
        cases.append(('legacy', bytes(f)))
    for _ in range(300):
        out_len = 0
        blk = b''
        for _ in range(rng.randrange(0, 4)):
            ll = rng.choice([0, 1, 5, 15, 16, 40]) if out_len else rng.choice([1, 5, 40])
            lits = bytes(rng.randrange(97, 123) for _ in range(ll))
            out_len += ll
            off = max(1, min(rng.choice([1, 3, out_len, out_len + 1]), 65535))
            ml = rng.choice([4, 18, 19, 275])
            blk += seq(lits, off, ml)
            out_len += ml
        if rng.random() < 0.9 or not blk:
            blk += seq(bytes(rng.randrange(97, 123) for _ in range(rng.choice([0, 1, 4, 5, 12]))))
        blocks = [blk] + ([blk] if rng.random() < 0.3 else [])
        cases.append(('legacy', legacy(blocks)))
    # The 8 MiB block limit: a block decoding to exactly 8 MiB, and to one byte more; a match across
    # two blocks (independent: refused); a size-1 empty block.
    cases.append(('legacy', legacy([lit_block(8 * 1024 * 1024)])))
    cases.append(('legacy', legacy([lit_block(8 * 1024 * 1024 + 1)])))
    cases.append(('legacy', legacy([seq(b'a', 1, 8 * 1024 * 1024 - 6) + seq(b'bcdef')])))
    cases.append(('legacy', legacy([seq(b'a', 1, 8 * 1024 * 1024 - 5) + seq(b'bcdef')])))
    cases.append(('legacy', legacy([seq(b'history'), seq(b'', 3, 4) + seq(b'tail!')])))
    cases.append(('legacy', legacy([seq(b'history'), seq(b'', 3, 20) + seq(b'0123456789abcdef')])))
    cases.append(('legacy', legacy([seq(b'history'), seq(b'xy', 5, 20) + seq(b'0123456789abcdef')])))
    cases.append(('legacy', legacy([b'\x00'])))
    cases.append(('legacy', legacy([b'\x10'])))

    cases.append(('empty', b''))

    exp = bytearray()
    corpus = bytearray()
    for _, blob in cases:
        rc, out = lz4d(blob)
        exp += struct.pack('<qqq', rc, len(out), zlib.crc32(out))
        corpus += struct.pack('<Q', len(blob)) + blob
    with open(os.path.join(W, 'corpus.bin'), 'wb') as f:
        f.write(corpus)
    with open(os.path.join(W, 'expect.bin'), 'wb') as f:
        f.write(exp)
    with open(os.path.join(W, 'groups.txt'), 'w') as f:
        f.write('\n'.join(g for g, _ in cases) + '\n')
    print(f'lz4f-smoke: {len(cases)} cases, {len(corpus):,} bytes')
    # The encode direction (2.9.19, audit A3-6): inputs for sankoch's encoders, whose frames
    # `lz4 -dc` must decode to them (the driver writes enc-out.bin).
    rng = random.Random(20261219)
    ins = list(inputs(rng).values())
    ins += [bytes(rng.randrange(256) for _ in range(n)) for n in (5, 12, 13, 16, 300, 2900, 65535, 65537)]
    ins += [bytes(rng.randrange(144, 256) for _ in range(70000))]
    ins += [(b'abcdefgh' * 9000)[:n] for n in (13, 17, 64, 1100000)]
    enc = bytearray()
    for b in ins:
        enc += struct.pack('<Q', len(b)) + b
    with open(os.path.join(W, 'enc-in.bin'), 'wb') as f:
        f.write(enc)


def check():
    groups = open(os.path.join(W, 'groups.txt')).read().split()
    exp = open(os.path.join(W, 'expect.bin'), 'rb').read()
    res = open(os.path.join(W, 'results.bin'), 'rb').read()
    corpus = open(os.path.join(W, 'corpus.bin'), 'rb').read()
    n = len(groups)
    assert len(exp) == 24 * n and len(res) == 64 * n, (len(exp), len(res), n)
    blobs, p = [], 0
    while p < len(corpus):
        k = struct.unpack_from('<Q', corpus, p)[0]
        blobs.append(corpus[p + 8:p + 8 + k])
        p += 8 + k
    stats, bad, codes = {}, [], 0
    allowed = {'empty': 0, 'offset 0': 0, 'end conditions': 0}
    os.makedirs(os.path.join(W, 'fail'), exist_ok=True)
    for i in range(n):
        rc, olen, ocrc = struct.unpack_from('<qqq', exp, 24 * i)
        r = struct.unpack_from('<8q', res, 64 * i)
        g = groups[i]
        st = stats.setdefault(g, [0, 0, 0])
        st[0] += 1
        st[1 if rc == 0 else 2] += 1
        why, ok_as = None, None
        off0, broken = walk(blobs[i])
        for k, label in enumerate(('batch', 'stream', 'stream/1', 'stream/13')):
            v, c = r[2 * k], r[2 * k + 1]
            if rc == 0 and v < 0 and len(blobs[i]) == 0:
                ok_as = 'empty'
            elif rc == 0 and v < 0 and off0:
                ok_as = 'offset 0'
            elif rc != 0 and v >= 0 and broken:
                ok_as = 'end conditions'
            elif rc == 0 and (v != olen or (olen > 0 and c != ocrc)):
                why = f'{label}: lz4 -d accepts ({olen} B), sankoch {v}'
            elif rc != 0 and v >= 0:
                why = f'{label}: lz4 -d rejects (exit {rc}), sankoch accepts ({v} B)'
            if why:
                break
            if k > 0 and v < 0 and r[0] < 0 and v != r[0]:
                codes += 1
        if ok_as and not why:
            allowed[ok_as] += 1
        if why:
            bad.append((i, g, why))
            with open(os.path.join(W, 'fail', f'{i:05d}-{g}.lz4'), 'wb') as f:
                f.write(blobs[i])
    for g, (t, ok, rej) in stats.items():
        print(f'  {g:9s} {t:5d} cases ({ok} accepted, {rej} rejected by lz4 -d)')
    print('  deliberate differences: ' + ', '.join(f'{k} {v}' for k, v in allowed.items()))
    print(f'  streaming error codes that differ from batch (both reject): {codes}')
    for i, g, why in bad[:40]:
        print(f'  MISMATCH {i:5d} [{g}] {why}')
    print(f'lz4f-smoke: {n} compared, {len(bad)} mismatches (cases in build/lz4f-smoke/fail/)')
    return 1 if bad else 0


ENC_CONFIGS = ['lz4f_compress'] + [f'B{i}{"+BX" if c else ""}' for i in range(4, 8) for c in (0, 1)]


def _end_ok(blk, total):
    """An LZ4 block of `total` decoded bytes keeps the format's end conditions: every match starts 12
    bytes or more before the end, and the last 5 bytes (all of a shorter block) are literals."""
    sp = out = 0
    while sp < len(blk):
        t = blk[sp]; sp += 1
        ll = t >> 4
        if ll == 15:
            while True:
                e = blk[sp]; sp += 1; ll += e
                if e != 255:
                    break
        sp += ll; out += ll
        if sp >= len(blk):
            return ll >= min(5, total)
        sp += 2
        if out > total - 12:
            return False
        ml = (t & 15) + 4
        if ml == 19:
            while True:
                e = blk[sp]; sp += 1; ml += e
                if e != 255:
                    break
        out += ml
    return False


def enccheck():
    """Every frame sankoch's encoders wrote (enc-out.bin: per input, the ENC_CONFIGS frames) decodes
    with `lz4 -dc` to its input, and every compressed block keeps the end conditions."""
    ins_b = open(os.path.join(W, 'enc-in.bin'), 'rb').read()
    out_b = open(os.path.join(W, 'enc-out.bin'), 'rb').read()
    ins, p = [], 0
    while p < len(ins_b):
        k = struct.unpack_from('<Q', ins_b, p)[0]
        ins.append(ins_b[p + 8:p + 8 + k]); p += 8 + k
    frames, p = [], 0
    while p < len(out_b):
        k = struct.unpack_from('<Q', out_b, p)[0]
        frames.append(out_b[p + 8:p + 8 + k]); p += 8 + k
    assert len(frames) == len(ins) * len(ENC_CONFIGS), (len(frames), len(ins))
    bad = ends = blocks = 0
    for i, fr in enumerate(frames):
        src = ins[i // len(ENC_CONFIGS)]
        cfg = ENC_CONFIGS[i % len(ENC_CONFIGS)]
        rc, out = lz4d(fr)
        if rc != 0 or out != src:
            bad += 1
            print(f'  ENCODE MISMATCH input {i // len(ENC_CONFIGS)} ({len(src)} B) {cfg}: lz4 -dc exit {rc}')
            continue
        flg, bd = fr[4], fr[5]
        bm = 65536 << (2 * (((bd >> 4) & 7) - 4))
        sp, done = 7, 0
        while True:
            w = struct.unpack_from('<I', fr, sp)[0]; sp += 4
            if w == 0:
                break
            raw, bs = w >> 31, w & 0x7fffffff
            dn = min(bm, len(src) - done)
            if not raw:
                blocks += 1
                if not _end_ok(fr[sp:sp + bs], dn):
                    ends += 1
            sp += bs + (4 if flg & 16 else 0)
            done += dn
    print(f'lz4f-smoke encode: {len(frames)} frames ({len(ins)} inputs x {len(ENC_CONFIGS)} encoders), '
          f'{bad} lz4 -dc mismatches, {ends} of {blocks} blocks breaking the end conditions')
    return 1 if bad or ends else 0


if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'gen':
        gen()
    elif cmd == 'check':
        sys.exit(check())
    elif cmd == 'enccheck':
        sys.exit(enccheck())
    else:
        print(__doc__)
        sys.exit(2)
