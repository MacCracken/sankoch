/* check.c — native proof of the SIMD Adler-32 kernels (run by scripts/simd-asm.sh --check).
 * Links adler32_ssse3.S (and adler32_avx2.S when built with -DAVX2; each with a trailing ret appended)
 * and checks, for 20,000 random buffers of 1 to 173 blocks of 32 bytes (all-0xFF buffers among them,
 * the lane-bound worst case) from random starting sums, that s1 += S1 and s2 += 32·n·s1 + 32·S3 + S2
 * reproduce a bytewise Adler-32 (RFC 1950) over the same bytes. Needs SSSE3 (and AVX2 for -DAVX2).
 * SPDX-License-Identifier: GPL-3.0-only */
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#ifdef AVX2
#define KERNEL adler32_avx2
#define BLOCK 64
#define MAXN 86
#else
#define KERNEL adler32_ssse3
#define BLOCK 32
#define MAXN 173
#endif
void KERNEL(const uint8_t *data, uint64_t nblocks, const uint8_t *keys, uint64_t *out);
int main(void) {
    static uint8_t keys[128] __attribute__((aligned(32)));
    for (int i = 0; i < BLOCK; i++) keys[i] = (uint8_t)(BLOCK - i);   /* weights BLOCK..1 */
    uint16_t *ones = (uint16_t *)(keys + BLOCK);
    for (int i = 0; i < BLOCK / 2; i++) ones[i] = 1;
    uint8_t *buf = malloc(MAXN * BLOCK);
    uint64_t out[12];
    srand(11);
    long bad = 0, n = 0;
    for (int t = 0; t < 20000; t++) {
        uint64_t nb = 1 + (uint64_t)(rand() % MAXN);
        if (t % 97 == 0) nb = MAXN;
        for (uint64_t i = 0; i < nb * BLOCK; i++) buf[i] = (t % 13 == 0) ? 0xFF : (uint8_t)rand();
        uint64_t s1 = (uint64_t)(rand() % 65521), s2 = (uint64_t)(rand() % 65521);
        uint64_t w1 = s1, w2 = s2;
        for (uint64_t i = 0; i < nb * BLOCK; i++) { w1 += buf[i]; w2 += w1; }
        memset(out, 0, sizeof out);
        KERNEL(buf, nb, keys, out);
        uint64_t S1 = out[0] + out[1];
        uint64_t S2 = 0;
        for (int l = 0; l < BLOCK / 8; l++) S2 += ((uint32_t *)(out + 2))[l];
        uint64_t S3 = out[2 + BLOCK / 16] + out[3 + BLOCK / 16];
        uint64_t g1 = s1 + S1, g2 = s2 + BLOCK * nb * s1 + BLOCK * S3 + S2;
        if (g1 != w1 || g2 != w2) {
            if (bad < 5) printf("MISMATCH nb=%llu got %llu/%llu want %llu/%llu\n", (unsigned long long)nb,
              (unsigned long long)g1, (unsigned long long)g2, (unsigned long long)w1, (unsigned long long)w2);
            bad++;
        }
        n++;
    }
    printf("%ld cases, %ld mismatches\n", n, bad);
    return bad != 0;
}
