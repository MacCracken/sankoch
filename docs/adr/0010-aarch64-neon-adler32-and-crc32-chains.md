# 0010 — aarch64 checksums: a NEON Adler-32 kernel, and three CRC32X chains merged by PMULL

- **Status**: Accepted
- **Date**: 2026-12-07
- **Deciders**: sankoch maintainers

## Context

2.9.4 gave aarch64 CRC32X (ADR 0006) and left Adler-32 on the portable SWAR core. Measured on hardware
at 2.9.5 and again here (per-thread CPU time; a Raspberry Pi 4's Cortex-A72 at load ~0.5, an Apple M5
Pro at load ~2):

- SWAR Adler-32 runs 1 MiB in about 5.3-5.7 ms on the A72 (190 MB/s) and 0.7-1.3 ms on the M5, against
  CRC32X's 0.16-0.21 ms and 0.085 ms: Adler-32 took 28-33x CRC-32's time on the A72 and 8-15x on the
  M5, and a zlib decode pays it on every byte (on the A72, 36 % of `zlib_decompress` on 1 MiB of text).
- One CRC32X chain waits on the instruction's latency for every 8 bytes: about 12 GB/s on the M5, where
  three independent chains reach about 32 GB/s on 64 KiB.
- x86_64 has both answers since 2.9.4 (the SSSE3 kernel, the PCLMULQDQ fold), each from a source under
  `docs/sources/` through `scripts/simd-asm.sh` (architecture 006).

## Decision

**aarch64 Linux and macOS run Adler-32's 32-byte blocks through a NEON kernel, and where the CPU has
PMULL, CRC-32's 1,536-byte groups through three interleaved CRC32X chains merged by two carry-less
multiplies by constants. Both are `simd` routines (compiled out by `SANKOCH_NO_SIMD`), from sources
under `docs/sources/`, behind known-answer probes.**

- **NEON Adler-32** (`docs/sources/adler32-simd/adler32_neon.S`): the SSSE3 kernel's arithmetic
  (`_adler32_simd` merges S1, S2 and S3 into the running sums as before) with `uaddlp` / `uadalp` for
  the byte sums, `umull` / `umlal` (and their high halves) against the weights 32..1 for the weighted
  sums, four u32 lanes each, at most 173 blocks a call (lane bounds in the source). The weighted sums
  use two accumulators: one `uadalp` per block on each chain instead of two on one, which took the M5
  from 52 to 32 µs a MiB (the A72 is bound by its NEON pipes either way). On for aarch64 Linux and
  macOS without a feature read: their LP64 ABI passes floating point in the vector registers, so the
  CPU has them; AGNOS, Windows and cx keep SWAR.
- **Three CRC32X chains** (`docs/sources/crc32-arm/crc32_arm3.S`): a group's 1,536 bytes as three runs of
  512, a chain on each (the first from the running register, the others from 0), merged as
  `shift(rA, 1024) ^ shift(rB, 512) ^ rC`, where `shift(r, n) = crc32x(0, pmull(r, k_n))` and
  `k_n = bit-reverse32(x^(8n - 33) mod P)` (`scripts/crc32-arm3-k.py` derives the two constants and
  checks merged groups against zlib). Where ID_AA64ISAR0_EL1.AES >= 2 (Linux 4.11+, read as for CRC32)
  or on macOS; the probe's known answer covers two groups, and a mismatch falls back to one chain.
- **The A72 keeps one chain**: it has CRC32X but not PMULL.

## Consequences

- **Positive**
  - Adler-32 on the A72: 1 MiB 5.7 → 0.41 ms (14x), 64 KiB 281 → 26 µs, 4 KiB 16.5 → 1.8 µs;
    `zlib_decompress` of 1 MiB of text 13.2 → 8.4 ms. On the M5: 64 KiB 45.1 → 2.05 µs (22x), 4 KiB
    2.77 → 0.11 µs; `zlib_decompress` 1.81 → 1.12 ms.
  - CRC-32 on the M5: three chains against one, 64 KiB 5.35 → 2.03 µs (2.6x, about one CRC32X a
    cycle), 4 KiB 344 → 182 ns, 1 MiB 85 → 42-56 µs (the data then comes from L2).
  - No shared table and no new feature register beyond the one the CRC32 probe already reads.
- **Negative**
  - Two more routines of raw bytes to keep (architecture 006's checks hold them: transcription, the
    block found in a built binary, the probes' known answers, the suite and both fuzzers under qemu in
    CI, and here natively on both machines).
  - Inputs under 1,536 bytes keep one chain; under 64 bytes Adler-32 keeps SWAR.
  - `simd-asm.sh --no-simd` now needs binutils-aarch64-linux-gnu (CI installs it).
- **Neutral**
  - gzip decode moved little on the M5 (1.17 → 1.12 ms a MiB): CRC-32 was already a small part of it.

## Alternatives considered

- **Merge tables instead of PMULL** (shift(r, n) is a linear map of r's 32 bits: four 256-entry tables
  per shift, 8 KiB built at first use): general-purpose registers only, so it would also have run in
  `SANKOCH_NO_SIMD` builds and on the A72. Lost: the tables are shared mutable data, and on aarch64 a
  thread that sees the probe's "ready" flag is not guaranteed to see the table's stores without a
  barrier on both sides; the PMULL merge's constants are immediates in the code.
- **PMULL folding of the whole input** (as x86_64's PCLMULQDQ fold): more code, and CRC32X already runs
  at the unit's rate with three chains on the M5; the A72 has neither PMULL nor a reason.
- **More chains, or longer runs**: at 64 KiB the M5 is at about one CRC32X a cycle with three; 512-byte
  runs keep the merge (two PMULLs, one CRC32X) at a few percent of a group.
- **Reading ID_AA64PFR0_EL1.AdvSIMD before enabling NEON**: Linux and macOS aarch64 userland has NEON by
  ABI; the known answer still guards a wrong result.

## References

- `src/checksum.cyr` (`_adler32_neon`, `_adler32_simd`, `_crc32_arm3`, `_crc32_fold_arm`, the probes);
  `docs/sources/adler32-simd/adler32_neon.S`, `docs/sources/crc32-arm/crc32_arm3.S`;
  `scripts/crc32-arm3-k.py`; architecture [006](../architecture/006-crc32-pclmul-asm.md).
- ADR [0006](0006-aarch64-crc32-instructions.md) (CRC32X, the ID-register read), [0007](0007-ssse3-adler32-kernel.md)
  (the SSSE3 kernel, the sums the NEON kernel shares).
- Arm Architecture Reference Manual: CRC32X, PMULL, UADALP, UMLAL; AAPCS64 (v8..v15 callee-saved).
- `docs/benchmarks/2026-12-07-2.9.12.md`.
