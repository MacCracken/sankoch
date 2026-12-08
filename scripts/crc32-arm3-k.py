#!/usr/bin/env python3
# crc32-arm3-k.py — the PMULL merge constants of docs/sources/crc32-arm/crc32_arm3.S (2.9.12), derived and
# checked. Local only (no Python in CI).
#
# A group of crc32_arm3 runs three CRC32X chains over runs A, B, C of 512 bytes and merges them as
#   shift(rA, 1024) ^ shift(rB, 512) ^ rC,   shift(r, n) = crc32x(0, pmull(r, k_n)),
#   k_n = bit-reverse32(x^(8n - 33) mod P),  P = 0x104C11DB7 (CRC-32, the polynomial zlib reflects).
# This prints k_512 and k_1024, checks shift() against feeding n zero bytes for random registers, and
# checks three merged groups plus a tail against zlib.crc32. Exit 0 when every check holds.
import random, sys, zlib

T = []
for i in range(256):
    c = i
    for _ in range(8):
        c = (c >> 1) ^ (0xEDB88320 if c & 1 else 0)
    T.append(c)

def feed(c, bs):                      # the register (pre-inversion) after bytes bs
    for b in bs:
        c = T[(c ^ b) & 255] ^ (c >> 8)
    return c

def crc32x(c, d):                     # one CRC32X: 8 bytes, little-endian
    return feed(c, d.to_bytes(8, 'little'))

def clmul(a, b):                      # carry-less product (PMULL's low 64 bits suffice: inputs < 2^32)
    r = 0
    while b:
        if b & 1:
            r ^= a
        a <<= 1
        b >>= 1
    return r & ((1 << 64) - 1)

def xpow(e):                          # x^e mod P, normal bit order
    r = 1
    for _ in range(e):
        r <<= 1
        if r >> 32:
            r ^= 0x104C11DB7
    return r

def rev32(v):
    return int(format(v, '032b')[::-1], 2)

ok = True
k = {n: rev32(xpow(8 * n - 33)) for n in (512, 1024)}
rng = random.Random(2912)
for n in (512, 1024):
    good = all(crc32x(0, clmul(v, k[n])) == feed(v, bytes(n)) for v in (rng.getrandbits(32) for _ in range(500)))
    print(f"k_{n} = 0x{k[n]:08x}  shift check: {'ok' if good else 'FAIL'}")
    ok &= good
data = bytes(rng.getrandbits(8) for _ in range(3 * 1536 + 77))
c, p = 0xFFFFFFFF, 0
for _ in range(3):
    ra = feed(c, data[p:p + 512])
    rb = feed(0, data[p + 512:p + 1024])
    rc = feed(0, data[p + 1024:p + 1536])
    c = crc32x(0, clmul(ra, k[1024]) ^ clmul(rb, k[512])) ^ rc
    p += 1536
c = feed(c, data[p:]) ^ 0xFFFFFFFF
good = c == zlib.crc32(data)
print(f"three merged groups + a 77-byte tail == zlib.crc32: {'ok' if good else 'FAIL'}")
ok &= good
sys.exit(0 if ok else 1)
