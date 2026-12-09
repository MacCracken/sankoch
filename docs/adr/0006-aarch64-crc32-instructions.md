# 0006 — CRC-32 on aarch64 uses the CRC32X instruction, found by reading ID_AA64ISAR0_EL1 where Linux 4.11+ emulates the read

- **Status**: Accepted; "not PMULL" revisited by [0010](0010-aarch64-neon-adler32-and-crc32-chains.md) (2.9.12), which merges three CRC32X chains with PMULL where the CPU has it
- **Date**: 2026-12-07
- **Deciders**: sankoch maintainers

## Context

2.8.5 gave x86_64 a PCLMULQDQ CRC-32 fold (ADR 0003) and left aarch64 on the slice-by-8 table, because
the instructions that would speed it up are optional in ARMv8.0 (CRC32 became mandatory in ARMv8.1;
PMULL, part of the crypto extension, never did) and the supported way for userland to ask, AT_HWCAP,
lives in the auxiliary vector, which the stdlib reads from `/proc/self/auxv`. `src/` does no file I/O
(CI's security scan rejects `sys_open` there). Executing an absent instruction is SIGILL, which no
known-answer check can catch. The roadmap's 2.9.4 named two ways out: Linux's userland emulation of
`mrs ID_AA64ISAR0_EL1`, or a caller-supplied capability flag. `qemu-aarch64` was available locally,
and emulates the read as Linux does (measured: the `max` and `cortex-a53` models both report
CRC32 = 1, AES/PMULL = 2).

## Decision

**On aarch64, runs of 16 bytes or more go through a CRC32X loop when the probe finds the instruction:
on Linux, uname(2) shows kernel 4.11 or later and ID_AA64ISAR0_EL1.CRC32 >= 1; on macOS, always. The
same known-answer check as the x86 fold then decides.** Everywhere else (AGNOS, Windows, cx, Linux
before 4.11, a CPU without the instruction) the table does everything.

- **In scope**:
  - `_crc32_arm` (`docs/sources/crc32-arm/crc32_arm.S`): 32 bytes a pass (two `ldp`, four `crc32x`),
    then single words; the table finishes the last `len % 8` bytes from the register CRC32X leaves.
    CRC32X computes the reflected CRC-32 (0x04C11DB7) on the running register: exactly the value the
    table keeps, so the paths compose without any conversion. x0..x9 only.
  - `_checksum_isar0` (`docs/sources/cpu/checksum_isar0.S`): `mrs x0, ID_AA64ISAR0_EL1`.
  - `_checksum_linux_idregs`: uname(2) and the release field's major.minor. Linux added the emulation
    of EL0 ID-register reads (HWCAP_CPUID) in 4.11; before it the `mrs` traps to SIGILL. This is the
    first syscall `src/` makes directly; it reads no file.
  - macOS needs no question: every Apple arm64 CPU is ARMv8.4 or later, where CRC32 is mandatory. It
    does not emulate the read (the `mrs` would be SIGILL), so it is not asked.
  - `_crc32_hw` keeps its meaning (the hardware path for this arch) and its role as the test switch.
- **Out of scope**: a PMULL fold (the x86 fold's twin), and CRC32X lanes interleaved and merged with
  PMULL; NEON Adler-32 (the SSSE3 kernel's twin, ADR 0007). AGNOS and Windows on aarch64.

## Consequences

- **Positive** — CRC-32 (gzip, ZIP) on aarch64 Linux and macOS folds 8 bytes per instruction instead
  of eight table lookups. The path is gated twice: the instruction's presence, then a known answer.
  It uses no vector state, so `SANKOCH_NO_SIMD` leaves it in.
- **Negative** — the speed-up is not measured on hardware: there was no aarch64 machine, and qemu
  times its translator, not the core. What is measured is correctness (the checksum suite, the gzip
  suite and 6,000 fuzz cases under `qemu-aarch64`, in CI too) and that a wrong instruction is caught
  (a `crc32x` turned into `crc32cx` trips the probe and fails the forced-on cells). A single CRC32X
  chain is latency-bound (2–3 cycles per 8 bytes on common cores); interleaving would be faster.
  macOS aarch64 is enabled by the architecture argument, not by a run on a Mac.
- **Neutral** — a Linux kernel older than 4.11 (Debian 9's 4.9, say) gets the table, not SIGILL.

## Alternatives considered

- **Read AT_HWCAP from `/proc/self/auxv`, as sigil does.** Lost: file I/O in `src/`, which the
  security scan forbids and AGNOS does not have; a policy change bigger than this item.
- **A caller-supplied capability flag** (the consumer reads AT_HWCAP and passes it in). Lost as the
  default: a speed-up nobody gets unless every consumer knows to ask. It stays possible later
  without undoing this.
- **`mrs` without the kernel check.** Lost: SIGILL on 4.9 and older kernels, still in some long-term
  distributions.
- **PMULL folding.** Lost for now: PMULL is in the crypto extension, absent on parts that have CRC32
  (the Raspberry Pi 4's Cortex-A72, for one), and needs the same `.S`, constants and checks as the x86
  fold. CRC32X needed four instructions in a loop.
- **Treat aarch64 as always having CRC32.** Lost: ARMv8.0 cores without it exist, and the cost of
  being wrong is a crash, not a slow path.

## References

- `src/checksum.cyr` (`_crc32_arm`, `_checksum_isar0`, `_checksum_linux_idregs`, `_crc32_fold_arm`,
  `_crc32_hw_probe`); `docs/sources/crc32-arm/`, `docs/sources/cpu/`; `scripts/simd-asm.sh`;
  [architecture 006](../architecture/006-crc32-pclmul-asm.md); ADR 0003 (the x86 fold).
- Arm ARM: ID_AA64ISAR0_EL1.CRC32, FEAT_CRC32 (mandatory from Armv8.1-A); CRC32X.
- Linux `Documentation/arch/arm64/cpu-feature-registers.rst` (the EL0 emulation, 4.11).
