# 006 — sankoch's machine code: where the bytes come from, and what each routine may touch

`src/checksum.cyr` carries five routines as raw bytes inside `asm { }` blocks, because Cyrius has no
SSE or NEON mnemonics. Nothing in the compiler checks them. Read this before editing any of them, a
probe, a dispatch site, or the constants they read. The decisions are ADR 0003 (the PCLMULQDQ fold,
2.8.5), ADR 0006 (CRC32X on aarch64, 2.9.4) and ADR 0007 (the SSSE3 Adler-32 kernel, 2.9.4). This note
was the fold's alone until 2.9.4 (hence the file name, which never changes).

| Routine | Arch | Source | Registers | What it does |
|---|---|---|---|---|
| `_checksum_cpuid` | x86_64 | `docs/sources/cpu/checksum_cpuid.S` | gpr | CPUID leaf → EBX, ECX |
| `_crc32_clmul` | x86_64 | `docs/sources/crc32-pclmul/crc32_fold.S` | simd | the PCLMULQDQ CRC-32 fold |
| `_adler32_ssse3` | x86_64 | `docs/sources/adler32-simd/adler32_ssse3.S` | simd | Adler-32 sums of 32-byte blocks |
| `_checksum_isar0` | aarch64 | `docs/sources/cpu/checksum_isar0.S` | gpr | reads ID_AA64ISAR0_EL1 |
| `_crc32_arm` | aarch64 | `docs/sources/crc32-arm/crc32_arm.S` | gpr | CRC-32 with CRC32X |

## The bytes come from the assembler, never from hand

Each source is the **whole** asm block, pushes and pops included (2.9.4; until then the fold's
pushes, pops and `param_load` lines were typed into `src/`). A `#@ <line>` in a source becomes that
Cyrius line in the block: `param_load(reg, i)`, which the compiler turns into a load of parameter `i`
from its frame slot. To change a routine:

1. edit its source;
2. `bash scripts/simd-asm.sh <name>` and replace the lines between its `# BEGIN <name>.S` /
   `# END <name>.S` markers in `src/checksum.cyr`;
3. `bash scripts/simd-asm.sh --check` must pass (below);
4. `cyrius test tests/tcyr/checksum.tcyr`, the `fuzz_crc32` and `fuzz_adler32` harnesses, and for an
   aarch64 routine the same suite and `fuzz_crc32` cross-built and run under `qemu-aarch64`.

A new routine gets a row in the script's table (name, arch, source, file, `simd` or `gpr`) and in the
table above. The script needs binutils with an aarch64 assembler, and gcc for the x86 native checks;
it is local, except `--no-simd`, which CI runs.

## What a routine may touch

- **x86_64 registers**: rax / rbx / rcx / rdx / rsi / rdi / r8 and xmm0..xmm5. A function containing
  `asm` never gets Cyrius's register allocator, but its *callers* may keep locals in rbx and
  r12..r14, and r15 is parked on Mach-O and AGNOS. Win64 makes xmm6..15, rdi and rsi callee-saved:
  every block that writes rdi or rsi pushes and pops them inside its source, and none uses xmm6+.
  `cpuid` writes rbx, so the CPUID block pushes it.
- **aarch64 registers**: x0..x9, caller-saved on every ABI. Not x18 (the platform register on macOS
  and Windows), x19..x28, x29, x30 or sp.
- **No `ret`**: a block falls through to its function's epilogue. The native checks append one.
- **Arguments** arrive only through `param_load`, never hard-coded frame offsets (which broke sigil
  when a prologue changed). `--check` proves where they land: x86_64 `[rbp - 8(i+1)]`, aarch64
  `[x29, #-8(i+1)]`.
- **Memory**: the fold and the kernels load data with `movdqu` / `ldp` / `ldr`, so data needs no
  alignment. The SSSE3 kernel's constants are read as memory operands of `pmaddubsw` / `pmaddwd`, which
  require 16-byte alignment: `_adler32_keys()` places them at the first 16-byte boundary of a 64-byte
  BSS buffer.

## The contracts with their callers

- `_crc32_clmul` requires `len >= 64` (`_CRC32_CLMUL_MIN`; mutation-verified: at 63 the suite crashes).
  It leaves a remainder R with `CRC_reg(data) == CRC_0(R || tail)`; `_crc32_fold_hw` finishes on the
  table **from register 0**. Its four constants live in `_crc32_k`, written by `crc32_init_table()`.
- `_crc32_arm` consumes `len - len % 8` bytes from the running register and stores the register after
  them; `_crc32_fold_arm` finishes the last `len % 8` bytes on the table from that register.
- `_adler32_ssse3` takes 1..173 blocks of 32 bytes (173 = ADLER_NMAX / 32 keeps every lane in range)
  and returns three sums as vector lanes; `_adler32_simd` adds them to (s1, s2). `_adler32_core` calls
  it only within one NMAX block, so the modulo stays in Cyrius.
- **Probes**: `_crc32_hw` and `_adler32_hw` start at -1 and are decided at first use: the CPU has the
  instruction (CPUID on x86_64; ID_AA64ISAR0_EL1 on Linux aarch64 after uname(2) shows 4.11+, since an
  older kernel does not emulate the read and it would be SIGILL; always on macOS aarch64), **and** a
  known answer computed by that path equals the portable one. Either failing keeps the portable path.
  Both flags are BSS (alloc_reset() leaves them) and are the test switches: 0 forces the portable path,
  -1 re-probes. Forcing 1 on a CPU without the instruction is SIGILL; tests force it only where the
  probe said yes.

## SANKOCH_NO_SIMD (2.9.4, C-40)

Defined (`cyrius build -D SANKOCH_NO_SIMD`, or `#define SANKOCH_NO_SIMD` before including a bundle),
every routine marked `simd` is compiled out: its asm block, its probe and its dispatch sit under
`#ifndef SANKOCH_NO_SIMD`, so the bytes are absent from the image even without DCE, and slice-by-8 and
SWAR do everything. The `gpr` routines stay (CPUID, CRC32X: no vector state). It is a compile-time
switch because a run-time one (`_crc32_hw = 0`) leaves the instructions in the image, which code that
may not use SIMD state (the AGNOS kernel, ring 0) cannot carry. A new `simd` routine must sit under
the same guard; CI's no-SIMD step catches one that does not.

## How it is checked

| Layer | What it proves |
|---|---|
| `simd-asm.sh --check` 1 | `src/` carries exactly what each source assembles to |
| `simd-asm.sh --check` 2 | each block, its `param_load`s assembled as the frame loads they must compile to, occurs byte for byte in a binary cyrius builds from `src/lib.cyr` for its arch: the compiler emitted the bytes unchanged and the parameters land where the routine reads them (C-41) |
| `simd-asm.sh --check` 3 | the math, natively: `crc32-pclmul/check.c` (fold + table == bitwise CRC-32), `adler32-simd/check.c` (the kernel's sums == bytewise Adler-32) |
| `simd-asm.sh --no-simd` (CI) | no `simd` routine's bytes are in a `-D SANKOCH_NO_SIMD` image |
| the probes' known answers | on *this* CPU, each fast path agrees with the portable one, or is not used |
| `checksum.tcyr` | each probe is on exactly when the CPU says so; fast vs portable over every length 0..1,100 (CRC) / 0..700 (Adler) at every alignment, NMAX boundaries, all-0xFF, chunked updates; the same suite in the no-SIMD build (CI) and under `qemu-aarch64` (CI) |
| `fuzz_crc32` / `fuzz_adler32` | 6,000 / 5,000 random cases against the portable path (`fuzz_crc32` also under `qemu-aarch64` in CI) |

A corrupted instruction trips its probe (the path turns itself off) and fails the suite and the
fuzzers when forced on: mutation-checked for each routine at 2.9.4 (a weight, a lane register, a
`crc32x` turned into `crc32cx`).
