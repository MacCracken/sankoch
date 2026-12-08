// crc32_arm3.S — three interleaved CRC32X chains, merged with PMULL, behind sankoch's _crc32_arm3
// (src/checksum.cyr, 2.9.12).
//
// This file is the whole asm block: scripts/simd-asm.sh assembles it (GNU as, -march=armv8-a+crc+crypto) and
// emits the bytes between the BEGIN / END crc32_arm3.S markers, and each `#@` line becomes that
// Cyrius line (param_load: the compiler loads the parameter from its frame slot).
//
//   x0 = crc      running CRC-32 register (reflected 0xEDB88320, pre-inversion), low 32 bits
//   x1 = data     input, no alignment needed: ngroups x 1,536 bytes
//   x2 = ngroups  >= 1
//   x3 = out      8 bytes: the register after the groups
//
// One CRC32X chain waits on the instruction's latency (2-3 cycles) for every 8 bytes. A group splits
// its 1,536 bytes into three runs of 512, A, B and C, and runs a chain on each (A from the running
// register, B and C from 0), so three instructions are in flight. The register over A || B || C is
//   shift(rA, 1,024) ^ shift(rB, 512) ^ rC,
// where shift(r, n) is the register after n zero bytes (CRC-32 is linear in its register). In the
// reflected domain a shift is one carry-less multiply and one CRC32X:
//   shift(r, n) = crc32x(0, pmull(r, k_n)),   k_n = bit-reverse32(x^(8n - 33) mod P),
// since crc32x(0, d) is d·x^32 mod P and pmull of two bit-reversed 32-bit values is the reversed
// 63-bit product; one crc32x takes both products XORed. k_1024 = 0xbbf2f6d6, k_512 = 0x0c30f51d
// (scripts/crc32-arm3-k.py derives them and checks a merged group against zlib). The constants are
// immediates, so nothing is shared between threads (a table built on first use would need ordering
// that aarch64's weak memory model does not give for free). PMULL (64 x 64 -> 128) is part of the AES
// extension: the caller runs this only where ID_AA64ISAR0_EL1.AES >= 2 (or on macOS); a Cortex-A72
// keeps the single chain (crc32_arm.S).
//
// Touches x0..x9 (caller-saved on every aarch64 ABI) and v0..v2, never x18, x29, x30, sp or v8..v15.
// The single load register x9 is reused: an out-of-order core renames it, so the chains stay
// independent. It uses vector registers, so SANKOCH_NO_SIMD compiles it out.

        .text
        .globl  crc32_arm3
crc32_arm3:
#@ param_load(x0, 0);
#@ param_load(x1, 1);
#@ param_load(x2, 2);
1:
        add     x4, x1, #512            // run B
        add     x5, x1, #1024           // run C
        mov     w6, #0                  // rB
        mov     w7, #0                  // rC
        mov     x8, #32                 // 32 passes of 16 bytes a run
2:
        ldr     x9, [x1], #8
        crc32x  w0, w0, x9
        ldr     x9, [x4], #8
        crc32x  w6, w6, x9
        ldr     x9, [x5], #8
        crc32x  w7, w7, x9
        ldr     x9, [x1], #8
        crc32x  w0, w0, x9
        ldr     x9, [x4], #8
        crc32x  w6, w6, x9
        ldr     x9, [x5], #8
        crc32x  w7, w7, x9
        subs    x8, x8, #1
        b.ne    2b
        mov     w8, #0xf6d6             // k_1024 = 0xbbf2f6d6
        movk    w8, #0xbbf2, lsl #16
        fmov    d1, x8
        fmov    d0, x0
        pmull   v0.1q, v0.1d, v1.1d     // rA · k_1024
        mov     w8, #0xf51d             // k_512 = 0x0c30f51d
        movk    w8, #0x0c30, lsl #16
        fmov    d1, x8
        fmov    d2, x6
        pmull   v2.1q, v2.1d, v1.1d     // rB · k_512
        eor     v0.16b, v0.16b, v2.16b
        fmov    x9, d0
        crc32x  w0, wzr, x9             // shift(rA, 1,024) ^ shift(rB, 512)
        eor     w0, w0, w7              // ^ rC: the running register over the whole group
        mov     x1, x5                  // run C's pointer has reached the group's end
        subs    x2, x2, #1
        b.ne    1b
#@ param_load(x3, 3);
        str     x0, [x3]                // no ret: the Cyrius function epilogue follows
