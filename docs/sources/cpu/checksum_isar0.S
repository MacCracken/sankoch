// checksum_isar0.S — read ID_AA64ISAR0_EL1 for sankoch's checksum dispatch: _checksum_isar0
// (src/checksum.cyr, 2.9.4). The whole asm block; scripts/simd-asm.sh emits it between the BEGIN / END
// checksum_isar0.S markers.
//
//   x1 = out   8 bytes: ID_AA64ISAR0_EL1 (CRC32 in bits 16..19, AES / PMULL in bits 4..7)
//
// At EL0 the read traps, and Linux 4.11 and later emulate it with the sanitised value (the kernel's
// "CPU feature registers" emulation; qemu-user does the same). On an older Linux kernel, and on macOS,
// it is SIGILL: the caller reads it only on Linux, after uname(2) shows 4.11 or later.

        .text
        .globl  checksum_isar0
checksum_isar0:
#@ param_load(x1, 0);
        mrs     x0, ID_AA64ISAR0_EL1
        str     x0, [x1]
