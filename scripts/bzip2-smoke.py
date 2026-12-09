#!/usr/bin/env python3
"""bzip2-smoke.py -- differential corpus for sankoch's bzip2 decoder and encoder against `bzip2` (2.9.20).

    python3 -I scripts/bzip2-smoke.py gen      # build build/bzip2-smoke/corpus.bin + expect.bin
    python3 -I scripts/bzip2-smoke.py check    # compare build/bzip2-smoke/results.bin (+ enc.bin)

Dev-time only, stdlib Python; CI never runs it. scripts/bzip2-smoke.sh runs gen, the driver
(programs/bzip2_smoke.cyr) and check. A decode case's verdict is `bzip2 -dc`'s (exit status and
output): a case passes when sankoch and `bzip2 -dc` both accept with the same bytes, or both
reject. An encode case is an input and a level: the driver compresses it with sankoch's encoder and
writes the stream to enc.bin, and the check decodes each with `bzip2 -dc` and compares the bytes with
the input. No difference is recorded: every case must agree.

Decode cases (seeded, so a run is reproducible for a given `bzip2`), in groups:
  ref       `bzip2 -1` .. `-9` output of text, random, zeros, records, runs of four, periodic and
            mixed inputs from 0 bytes to 2 MB (multi-block), and streams of different levels
            concatenated.
  crafted   blocks built here (audit A6-1..A6-4): selector counts 0, 18,002, 18,003, 32,767 and a bad
            selector past the 18,002 kept; nGroups 1, 2, 6, 7; origPtr at nblock - 1 and nblock; a
            block ending in a run of four with no count byte, and with counts 0 and 255; a level-1
            block of 100,000 bytes and of 100,001; randomised blocks (a count byte among the bytes
            the mask flips); trailing bytes after a stream ('B', 'BZ', 'BZh', 'BZh9', 'BZh0', other).
  mutate    reference streams with bits flipped, a byte changed, cut, or bytes appended.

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
W = os.path.join(ROOT, 'build', 'bzip2-smoke')

# libbzip2's BZ2_rNums (randtable.c), for building randomised blocks.
RNUMS = [
    619, 720, 127, 481, 931, 816, 813, 233, 566, 247, 985, 724, 205, 454, 863, 491,
    741, 242, 949, 214, 733, 859, 335, 708, 621, 574, 73, 654, 730, 472, 419, 436,
    278, 496, 867, 210, 399, 680, 480, 51, 878, 465, 811, 169, 869, 675, 611, 697,
    867, 561, 862, 687, 507, 283, 482, 129, 807, 591, 733, 623, 150, 238, 59, 379,
    684, 877, 625, 169, 643, 105, 170, 607, 520, 932, 727, 476, 693, 425, 174, 647,
    73, 122, 335, 530, 442, 853, 695, 249, 445, 515, 909, 545, 703, 919, 874, 474,
    882, 500, 594, 612, 641, 801, 220, 162, 819, 984, 589, 513, 495, 799, 161, 604,
    958, 533, 221, 400, 386, 867, 600, 782, 382, 596, 414, 171, 516, 375, 682, 485,
    911, 276, 98, 553, 163, 354, 666, 933, 424, 341, 533, 870, 227, 730, 475, 186,
    263, 647, 537, 686, 600, 224, 469, 68, 770, 919, 190, 373, 294, 822, 808, 206,
    184, 943, 795, 384, 383, 461, 404, 758, 839, 887, 715, 67, 618, 276, 204, 918,
    873, 777, 604, 560, 951, 160, 578, 722, 79, 804, 96, 409, 713, 940, 652, 934,
    970, 447, 318, 353, 859, 672, 112, 785, 645, 863, 803, 350, 139, 93, 354, 99,
    820, 908, 609, 772, 154, 274, 580, 184, 79, 626, 630, 742, 653, 282, 762, 623,
    680, 81, 927, 626, 789, 125, 411, 521, 938, 300, 821, 78, 343, 175, 128, 250,
    170, 774, 972, 275, 999, 639, 495, 78, 352, 126, 857, 956, 358, 619, 580, 124,
    737, 594, 701, 612, 669, 112, 134, 694, 363, 992, 809, 743, 168, 974, 944, 375,
    748, 52, 600, 747, 642, 182, 862, 81, 344, 805, 988, 739, 511, 655, 814, 334,
    249, 515, 897, 955, 664, 981, 649, 113, 974, 459, 893, 228, 433, 837, 553, 268,
    926, 240, 102, 654, 459, 51, 686, 754, 806, 760, 493, 403, 415, 394, 687, 700,
    946, 670, 656, 610, 738, 392, 760, 799, 887, 653, 978, 321, 576, 617, 626, 502,
    894, 679, 243, 440, 680, 879, 194, 572, 640, 724, 926, 56, 204, 700, 707, 151,
    457, 449, 797, 195, 791, 558, 945, 679, 297, 59, 87, 824, 713, 663, 412, 693,
    342, 606, 134, 108, 571, 364, 631, 212, 174, 643, 304, 329, 343, 97, 430, 751,
    497, 314, 983, 374, 822, 928, 140, 206, 73, 263, 980, 736, 876, 478, 430, 305,
    170, 514, 364, 692, 829, 82, 855, 953, 676, 246, 369, 970, 294, 750, 807, 827,
    150, 790, 288, 923, 804, 378, 215, 828, 592, 281, 565, 555, 710, 82, 896, 831,
    547, 261, 524, 462, 293, 465, 502, 56, 661, 821, 976, 991, 658, 869, 905, 758,
    745, 193, 768, 550, 608, 933, 378, 286, 215, 979, 792, 961, 61, 688, 793, 644,
    986, 403, 106, 366, 905, 644, 372, 567, 466, 434, 645, 210, 389, 550, 919, 135,
    780, 773, 635, 389, 707, 100, 626, 958, 165, 504, 920, 176, 193, 713, 857, 265,
    203, 50, 668, 108, 645, 990, 626, 197, 510, 357, 358, 850, 858, 364, 936, 638,
]


_T = []
for _i in range(256):
    _c = _i << 24
    for _ in range(8):
        _c = ((_c << 1) ^ 0x04C11DB7) & 0xFFFFFFFF if _c & 0x80000000 else (_c << 1) & 0xFFFFFFFF
    _T.append(_c)


def crc_bz(data):
    c = 0xFFFFFFFF
    for b in data:
        c = ((c << 8) & 0xFFFFFFFF) ^ _T[((c >> 24) ^ b) & 255]
    return c ^ 0xFFFFFFFF


class BW:
    def __init__(self):
        self.bits = []

    def put(self, n, v):
        for i in range(n - 1, -1, -1):
            self.bits.append((v >> i) & 1)

    def bytes(self):
        b = self.bits + [0] * ((-len(self.bits)) % 8)
        out = bytearray()
        for i in range(0, len(b), 8):
            v = 0
            for k in range(8):
                v = (v << 1) | b[i + k]
            out.append(v)
        return bytes(out)


def rle1_enc(data):
    out = bytearray()
    i = 0
    while i < len(data):
        b = data[i]
        r = 1
        while i + r < len(data) and data[i + r] == b and r < 255:
            r += 1
        out += bytes([b] * 4) + bytes([r - 4]) if r >= 4 else bytes([b] * r)
        i += r
    return bytes(out)


def rle1_dec(B):
    out = bytearray()
    last, run = -1, 0
    for b in B:
        if run == 4:
            out += bytes([last]) * b
            run, last = 0, -1
        else:
            out.append(b)
            if b == last:
                run += 1
            else:
                last, run = b, 1
    return bytes(out)


def bwt(B):
    n = len(B)
    if len(set(B)) == 1:
        return bytes(B), 0
    rots = sorted(range(n), key=lambda i: B[i:] + B[:i])
    return bytes(B[(i - 1) % n] for i in rots), rots.index(0)


def mtf_rle2(L, seq):
    unseq = {b: i for i, b in enumerate(seq)}
    yy = list(range(len(seq)))
    out = []
    z = 0

    def flush(z):
        z -= 1
        while True:
            out.append(1 if (z & 1) else 0)
            if z < 2:
                break
            z = (z - 2) // 2
    for b in L:
        s = unseq[b]
        pos = yy.index(s)
        yy.pop(pos)
        yy.insert(0, s)
        if pos == 0:
            z += 1
        else:
            if z > 0:
                flush(z)
                z = 0
            out.append(pos + 1)
    if z > 0:
        flush(z)
    out.append(len(seq) + 1)
    return out


def block(B, crc=None, orig=None, ngroups=2, rand=0, nsel=None, badsel=None):
    """The bits of one block over RLE1 data B: every symbol coded at a flat length, two or more
    identical tables, selectors all 0 (one, at index badsel, of value nGroups: invalid)."""
    L, o = bwt(B)
    if orig is not None:
        o = orig
    seq = sorted(set(L))
    syms = mtf_rle2(L, seq)
    alpha = len(seq) + 2
    ln = max(1, (alpha - 1).bit_length())
    w = BW()
    w.put(24, 0x314159)
    w.put(24, 0x265359)
    if crc is None:
        crc = crc_bz(rle1_dec(B))
    w.put(32, crc)
    w.put(1, rand)
    w.put(24, o)
    used = [0] * 16
    for b in seq:
        used[b >> 4] = 1
    w.put(16, sum(used[i] << (15 - i) for i in range(16)))
    for i in range(16):
        if used[i]:
            w.put(16, sum((1 << (15 - j)) for j in range(16) if (i * 16 + j) in seq))
    if nsel is None:
        nsel = max(1, -(-len(syms) // 50))
    w.put(3, ngroups)
    w.put(15, nsel & 0x7FFF)
    for i in range(nsel):
        if i == badsel:
            w.put(ngroups + 1, (1 << (ngroups + 1)) - 2)
        else:
            w.put(1, 0)
    for _ in range(ngroups):
        w.put(5, ln)
        for _ in range(alpha):
            w.put(1, 0)
    for s in syms:
        w.put(ln, s)
    return w.bits, crc


def stream(blocks, level=9):
    w = BW()
    for c in b'BZh':
        w.put(8, c)
    w.put(8, 0x30 + level)
    comb = 0
    for bits, crc in blocks:
        w.bits += bits
        comb = (((comb << 1) | (comb >> 31)) & 0xFFFFFFFF) ^ crc
    w.put(24, 0x177245)
    w.put(24, 0x385090)
    w.put(32, comb)
    return w.bytes()


def randomise(B):
    out = bytearray(B)
    togo, tpos = 0, 0
    for i in range(len(out)):
        if togo == 0:
            togo = RNUMS[tpos]
            tpos = (tpos + 1) % 512
        togo -= 1
        if togo == 1:
            out[i] ^= 1
    return bytes(out)


def bzc(data, level):
    r = subprocess.run(['bzip2', f'-{level}', '-c'], input=data, capture_output=True)
    assert r.returncode == 0, r.stderr
    return r.stdout


def ref(blob):
    r = subprocess.run(['bzip2', '-dc'], input=blob, capture_output=True)
    return r.returncode, r.stdout


def inputs(rng):
    words = b'the of and to in is it for on with as was at by an be this from or have not are but'.split()
    text = b' '.join(rng.choice(words) for _ in range(260000))
    rnd = bytes(rng.randrange(256) for _ in range(960000))
    recs = b''.join(b'%06d,%s,%d\n' % (i, rng.choice(words), rng.randrange(10 ** 6)) for i in range(20000))
    runs4 = b''.join(bytes([97 + (i % 3)]) * 4 for i in range(30000))
    return {'empty': b'', 'one': b'A', 'tiny': b'hello, bzip2', 'text10k': text[:10000],
            'text1m': text[:1200000], 'random50k': rnd[:50000], 'random950k': rnd[:950000],
            'zeros2m': bytes(2000000), 'records': recs[:300000], 'runs4': runs4,
            'periodic': b'ab' * 1000 + b'abc' * 997, 'mixed': text[:150000] + rnd[:40000] + bytes(100000)}


def gen():
    rng = random.Random(2920)
    os.makedirs(W, exist_ok=True)
    cases = []   # (group, kind, bytes): kind 0 decode, 1..9 encode at that level
    ins = inputs(rng)
    ref_streams = []
    for name, data in ins.items():
        levels = (1, 2, 3, 4, 5, 6, 7, 8, 9) if len(data) <= 50000 else (1, 5, 9)
        for lv in levels:
            s = bzc(data, lv)
            cases.append(('ref', 0, s))
            if len(s) < 40000:
                ref_streams.append(s)
            cases.append(('encode', lv, data))
    small = [s for s in ref_streams if len(s) < 8000]
    for _ in range(30):
        cases.append(('ref', 0, b''.join(rng.choice(small) for _ in range(rng.randrange(2, 5)))))

    H = rle1_enc(b'hello, world\n')
    good = stream([block(H)])
    for ns in (0, 1, 18002, 18003, 32767):
        cases.append(('crafted', 0, stream([block(H, nsel=ns)])))
    cases.append(('crafted', 0, stream([block(H, nsel=18003, badsel=18002)])))
    cases.append(('crafted', 0, stream([block(H, nsel=18002, badsel=18001)])))
    for ng in (1, 2, 6, 7):
        cases.append(('crafted', 0, stream([block(H, ngroups=ng)])))
    for o in (len(H) - 1, len(H)):
        cases.append(('crafted', 0, stream([block(H, orig=o)])))
    for B in (b'abcXXXX', b'XXXX', b'abcXXXX\x00', b'abcXXXX\xff', b'XXXX\x05Y', b'abXXXXYYYY'):
        cases.append(('crafted', 0, stream([block(B, crc=crc_bz(rle1_dec(B)))])))
    cases.append(('crafted', 0, stream([block(b'\xfb' * 100000)], level=1)))
    cases.append(('crafted', 0, stream([block(b'\xfb' * 100001)], level=1)))
    words = b'alpha beta gamma delta epsilon zeta eta theta iota kappa lambda mu nu xi omicron pi rho '
    D1 = (words * 8)[:613] + b'Z' * 10 + (words * 20)[:2400]
    D2 = bytes((i * 37 + (i >> 3)) & 255 for i in range(5000))
    for D in (D1, D2, ins['text10k'][:3000]):
        cases.append(('crafted', 0, stream([block(randomise(rle1_enc(D)), crc=crc_bz(D), rand=1)])))
        cases.append(('crafted', 0, stream([block(rle1_enc(D), crc=crc_bz(D), rand=1)])))
    cases.append(('crafted', 0, stream([block(H, rand=1)])))
    for t in (b'B', b'BZ', b'BZh', b'BZh9', b'BZh0', b'BZh1\x31', b'xy', b'\x00', b'BZx', b'Bx', b'BZh0123'):
        cases.append(('crafted', 0, good + t))
    cases.append(('crafted', 0, good + stream([block(rle1_enc(b'second'))], level=1) + good))

    for _ in range(3000):
        s = bytearray(rng.choice(ref_streams))
        m = rng.randrange(4)
        if m == 0:
            for _ in range(rng.randint(1, 3)):
                p = rng.randrange(len(s))
                s[p] ^= 1 << rng.randrange(8)
        elif m == 1:
            s[rng.randrange(len(s))] = rng.randrange(256)
        elif m == 2:
            s = s[:rng.randrange(1, len(s))] if len(s) > 1 else s
        else:
            s += bytes(rng.randrange(256) for _ in range(rng.randint(1, 6)))
        cases.append(('mutate', 0, bytes(s)))

    exp = bytearray()
    corpus = bytearray()
    for _, kind, blob in cases:
        if kind == 0:
            rc, out = ref(blob)
        else:
            rc, out = 0, blob
        exp += struct.pack('<qqq', rc, len(out), zlib.crc32(out))
        corpus += struct.pack('<QQ', kind, len(blob)) + blob
    with open(os.path.join(W, 'corpus.bin'), 'wb') as f:
        f.write(corpus)
    with open(os.path.join(W, 'expect.bin'), 'wb') as f:
        f.write(exp)
    with open(os.path.join(W, 'groups.txt'), 'w') as f:
        f.write('\n'.join(g for g, _, _ in cases) + '\n')
    print(f'bzip2-smoke: {len(cases)} cases, {len(corpus):,} bytes')


def check():
    groups = open(os.path.join(W, 'groups.txt')).read().split()
    exp = open(os.path.join(W, 'expect.bin'), 'rb').read()
    res = open(os.path.join(W, 'results.bin'), 'rb').read()
    enc = open(os.path.join(W, 'enc.bin'), 'rb').read()
    n = len(groups)
    assert len(exp) == 24 * n and len(res) == 16 * n, (len(exp), len(res), n)
    stats, bad = {}, []
    ep = 0
    ratio = [0, 0]
    os.makedirs(os.path.join(W, 'fail'), exist_ok=True)
    for i in range(n):
        rc, olen, ocrc = struct.unpack_from('<qqq', exp, 24 * i)
        v, c = struct.unpack_from('<qq', res, 16 * i)
        g = groups[i]
        st = stats.setdefault(g, [0, 0, 0])
        st[0] += 1
        why = None
        if g == 'encode':
            k = struct.unpack_from('<Q', enc, ep)[0]
            s = enc[ep + 8:ep + 8 + k]
            ep += 8 + k
            if v < 0:
                why = f'the encoder failed ({v})'
            else:
                drc, out = ref(s)
                if drc != 0 or len(out) != olen or zlib.crc32(out) != ocrc:
                    why = f'bzip2 -d of the encoder\'s stream: exit {drc}, {len(out)} B (want {olen})'
                    with open(os.path.join(W, 'fail', f'{i:05d}-enc.bz2'), 'wb') as f:
                        f.write(s)
                else:
                    st[1] += 1
                    ratio[0] += len(s)
            if why:
                bad.append((i, g, why))
            continue
        st[1 if rc == 0 else 2] += 1
        if rc == 0 and (v != olen or (olen > 0 and (c & 0xFFFFFFFF) != ocrc)):
            why = f'bzip2 accepts ({olen} B), sankoch {v}'
        elif rc != 0 and v >= 0:
            why = f'bzip2 rejects (exit {rc}), sankoch accepts ({v} B)'
        if why:
            bad.append((i, g, why))
    for g, (t, ok, rej) in stats.items():
        if g == 'encode':
            print(f'  {g:7s} {t:5d} cases ({ok} decoded by bzip2 -d to their input; {ratio[0]:,} bytes of streams)')
        else:
            print(f'  {g:7s} {t:5d} cases ({ok} accepted, {rej} rejected by bzip2)')
    for i, g, why in bad[:40]:
        print(f'  MISMATCH {i:5d} [{g}] {why}')
    print(f'bzip2-smoke: {n} compared, {len(bad)} mismatches (cases in build/bzip2-smoke/fail/)')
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
