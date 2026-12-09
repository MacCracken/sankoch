#!/usr/bin/env python3
"""xz-filter-vectors.py -- rebuild tests/data/xz/filters/: .xz streams through every filter `xz` writes
before LZMA2 (2.9.22).

    python3 -I scripts/xz-filter-vectors.py           # write the streams and MANIFEST.tsv
    python3 -I scripts/xz-filter-vectors.py --check   # rebuild in memory; exit 1 if a committed file differs

Dev-time only (needs `xz` 5.6+ for RISC-V, stdlib Python); CI never runs it: tests/tcyr/xz_decompress.tcyr
reads the committed files and MANIFEST.tsv. Each input is synthetic (seeded), dense in what its filter
converts: x86 CALL / JMP with displacements whose top byte is 00 or FF among random bytes, ARM BL,
ARM-Thumb BL pairs, PowerPC B with LK, SPARC CALL, IA-64 bundles of every branch template, ARM64 BL /
ADRP, RISC-V JAL and AUIPC pairs (real, and the rd x0 / x2 forms), and bytes for Delta. Each stream is
`xz`'s own (`--<filter>[=start=N] --lzma2=preset=0`, CRC-32), and MANIFEST.tsv gives the length and
CRC-32 of `xz -dc`'s output, so the vectors carry the reference's verdict. Start offsets near 2^32 test
the u32 wrap; --block-size streams test the per-block restart of each filter's state.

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
OUT = os.path.join(ROOT, 'tests', 'data', 'xz', 'filters')


def w32le(v):
    return struct.pack('<I', v & 0xFFFFFFFF)


def w32be(v):
    return struct.pack('>I', v & 0xFFFFFFFF)


def words(rng, n, f):
    out = bytearray()
    while len(out) < n:
        out += f()
    return bytes(out[:n])


def inputs(rng):
    r = rng.randrange
    b = rng.getrandbits
    # x86: CALL / JMP with near displacements, and E8 / E9 / 00 / FF crowded together, so the mask of
    # the five bytes before each opcode takes every state the filter tells apart.
    x86 = bytearray()
    while len(x86) < 4096:
        k = r(6)
        if k == 0:
            x86 += bytes([0xE8 if r(2) else 0xE9]) + w32le(r(1 << 16) if r(2) else (0 - r(1 << 16)))
        elif k == 1:
            x86 += bytes([0xE8]) + bytes(r(256) for _ in range(3)) + bytes([r(2) * 255])
        elif k == 2:
            x86 += bytes(rng.choice([0xE8, 0xE9, 0x00, 0xFF, r(256)]) for _ in range(1 + r(9)))
        else:
            x86 += bytes(r(256) for _ in range(1 + r(4)))
    return {
        'x86': bytes(x86[:4096]),
        'arm': words(rng, 4096, lambda: bytes([r(256), r(256), r(256), 0xEB]) if r(5) < 2 else w32le(b(32))),
        'armthumb': words(rng, 4096, lambda: bytes([r(256), 0xF0 | r(8), r(256), 0xF8 | r(8)]) if r(5) < 2
                          else bytes([r(256), r(256)])),
        'powerpc': words(rng, 4096, lambda: w32be((0x12 << 26) | (b(24) << 2) | 1) if r(5) < 2 else w32be(b(32))),
        'sparc': words(rng, 4096, lambda: w32be(0x40000000 | b(22) | (0x3FC00000 if r(2) else 0)) if r(5) < 2
                       else w32be(b(32))),
        'ia64': words(rng, 4096, lambda: ia64_bundle(rng)),
        'arm64': words(rng, 4096, lambda: w32le((0x25 << 26) | b(26)) if r(10) < 3 else
                       (w32le(0x90000000 | (b(2) << 29) | (b(19) << 5) | r(32)) if r(10) < 3 else w32le(b(32)))),
        'riscv': words(rng, 4096, lambda: rng.choice([
            lambda: bytes([0xEF, rng.choice([0x00, 0x02, 0x01, 0x05]) | (r(16) << 4), r(256), r(256)]),
            lambda: w32le(0x17 | (r(32) << 7) | (b(20) << 12)) + w32le(3 | (r(32) << 2) | (r(32) << 15) | (b(17) << 20)),
            lambda: (lambda rd: w32le(0x17 | (rd << 7) | (b(20) << 12)) + w32le(r(4) | (r(32) << 2) | (rd << 15) | (b(17) << 20)))(r(32)),
            lambda: w32le(0x17 | (rng.choice([0, 2]) << 7) | (b(20) << 12)) + w32le(b(32)),
            lambda: w32le(0x3117 | (r(32) << 15) | (b(14) << 18)) + w32le(b(32)),
            lambda: bytes([r(256), r(256)]),
        ])()),
        'bytes': bytes((i * 7 + (i >> 4) + r(3)) & 255 for i in range(4096)),
    }


def ia64_bundle(rng):
    """A 16-byte IA-64 bundle: a template (every branch template among them), each slot random with,
    half the time, the opcode (bits 37-40) 5 and btype (9-11) 0 a branch slot needs."""
    tpl = rng.choice([16, 17, 18, 19, 22, 23, 24, 25, 28, 29, rng.randrange(32)])
    v = tpl
    for slot in range(3):
        ins = rng.getrandbits(41)
        if rng.randrange(2):
            ins = (ins & ~(0xF << 37) & ~(7 << 9)) | (5 << 37)
        v |= ins << (5 + 41 * slot)
    return v.to_bytes(16, 'little')


ALIGN = {'x86': 1, 'powerpc': 4, 'ia64': 16, 'arm': 4, 'armthumb': 2, 'sparc': 4, 'arm64': 4, 'riscv': 2}


def build():
    rng = random.Random(2922)
    ins = inputs(rng)
    rows = []

    def add(name, data, args):
        r = subprocess.run(['xz', '-c', '-q', '--check=crc32', *args, '--lzma2=preset=0'], input=data,
                           capture_output=True)
        assert r.returncode == 0, (name, r.stderr)
        d = subprocess.run(['xz', '-dc'], input=r.stdout, capture_output=True)
        assert d.returncode == 0 and d.stdout == data, name
        rows.append((name + '.xz', r.stdout, len(d.stdout), zlib.crc32(d.stdout)))

    for f, al in ALIGN.items():
        add(f, ins[f], ['--' + f])
        add(f + '_start', ins[f], ['--%s=start=%d' % (f, al * 4099)])
        add(f + '_wrap', ins[f], ['--%s=start=%d' % (f, 0x100000000 - al * 256)])
        add(f + '_blocks', ins[f], ['--' + f, '--block-size=999'])
    for d in (1, 4, 256):
        add('delta%d' % d, ins['bytes'], ['--delta=dist=%d' % d])
    add('x86_delta2', ins['x86'], ['--x86', '--delta=dist=2'])
    add('delta1_arm64_arm', ins['arm64'], ['--delta=dist=1', '--arm64', '--arm'])
    add('x86_short7', ins['x86'][:7], ['--x86'])
    add('riscv_short9', ins['riscv'][:9], ['--riscv'])
    return rows


def manifest(rows):
    lines = ['# tests/data/xz/filters: name, output length, CRC-32 of `xz -dc` 5.8.5 output (scripts/xz-filter-vectors.py)']
    for name, _, n, crc in rows:
        lines.append('%s\t%d\t%08x' % (name, n, crc))
    return '\n'.join(lines) + '\n'


def main():
    rows = build()
    man = manifest(rows)
    if len(sys.argv) > 1 and sys.argv[1] == '--check':
        bad = 0
        for name, blob, _, _ in rows:
            p = os.path.join(OUT, name)
            if not os.path.exists(p) or open(p, 'rb').read() != blob:
                print('differs:', name)
                bad = 1
        if open(os.path.join(OUT, 'MANIFEST.tsv')).read() != man:
            print('differs: MANIFEST.tsv')
            bad = 1
        sys.exit(bad)
    os.makedirs(OUT, exist_ok=True)
    for name, blob, _, _ in rows:
        open(os.path.join(OUT, name), 'wb').write(blob)
    open(os.path.join(OUT, 'MANIFEST.tsv'), 'w').write(man)
    print('%d streams, %d bytes' % (len(rows), sum(len(b) for _, b, _, _ in rows)))


if __name__ == '__main__':
    main()
