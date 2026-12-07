// crc32_arm.S — the aarch64 CRC32-instruction loop behind sankoch's _crc32_arm (src/checksum.cyr, 2.9.4).
//
// This file is the whole asm block: scripts/simd-asm.sh assembles it (GNU as, -march=armv8-a+crc) and
// emits the bytes between the BEGIN / END crc32_arm.S markers, and each `#@` line becomes that
// Cyrius line (param_load: the compiler loads the parameter from its frame slot).
//
//   x0 = crc   running CRC-32 register (reflected 0xEDB88320, pre-inversion), low 32 bits
//   x1 = data  input, no alignment needed
//   x2 = len   bytes available; the routine consumes len - (len % 8)
//   x3 = out   8 bytes: the register after them
//
// CRC32X folds 8 bytes into the register with the CRC-32 polynomial 0x04C11DB7, reflected: the same
// CRC zlib, gzip and ZIP use, and the same register the slice-by-8 table keeps, so the caller finishes
// the last len % 8 bytes on the table. One chain, 32 bytes a pass, then single words. Touches x0..x9
// only (caller-saved on every aarch64 ABI; x18, the platform register on macOS and Windows, is not
// used), and neither x29, x30 nor sp. CRC32X is optional in ARMv8.0 and mandatory from ARMv8.1: the
// caller runs this only where ID_AA64ISAR0_EL1.CRC32 says the instruction exists.

        .text
        .globl  crc32_arm
crc32_arm:
#@ param_load(x0, 0);
#@ param_load(x1, 1);
#@ param_load(x2, 2);
#@ param_load(x3, 3);
        lsr     x5, x2, #5              // 32-byte passes
        cbz     x5, 2f
1:
        ldp     x6, x7, [x1], #16
        ldp     x8, x9, [x1], #16
        crc32x  w0, w0, x6
        crc32x  w0, w0, x7
        crc32x  w0, w0, x8
        crc32x  w0, w0, x9
        subs    x5, x5, #1
        b.ne    1b
2:
        ubfx    x5, x2, #3, #2          // the 0..3 words left: bits 3..4 of len
        cbz     x5, 4f
3:
        ldr     x6, [x1], #8
        crc32x  w0, w0, x6
        subs    x5, x5, #1
        b.ne    3b
4:
        str     x0, [x3]                // no ret: the Cyrius function epilogue follows the asm block
