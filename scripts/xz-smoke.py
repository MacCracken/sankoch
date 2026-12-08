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
