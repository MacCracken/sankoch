# 0007 — Adler-32 on x86_64 runs an SSSE3 kernel; AVX2 was measured and not taken

- **Status**: Accepted
- **Date**: 2026-12-07
- **Deciders**: sankoch maintainers

## Context

selah's inflate filing (2026-11-14) found Adler-32 most of a highly compressible PNG's
`zlib_decompress` once 2.9.0 made inflate itself fast: 2.7 of the 1080p screenshot's 4.4 ms. 2.9.0's
SWAR core (eight byte lanes summed per `load64`) is portable and runs everywhere, including code that
may not use vector state. The roadmap's 2.9.4 asked for an SSSE3 / AVX2 kernel (`pmaddubsw` / `psadbw`,
as zlib-ng and simd-adler32 do) through 2.8.5's asm process, with SWAR as the portable path.

## Decision

**An SSSE3 kernel sums 32-byte blocks with `psadbw` (the byte sum) and `pmaddubsw` + `pmaddwd` (the
sum weighted 32..1), and keeps the prefix sums in a third register; Cyrius combines the three into
(s1, s2). SWAR stays the path everywhere else. No AVX2 kernel.**

- **In scope**:
  - `_adler32_ssse3` (`docs/sources/adler32-simd/adler32_ssse3.S`): 1..173 blocks per call (173 =
    ADLER_NMAX / 32, so no 32-bit lane can overflow; `_adler32_core` already splits its input at NMAX
    for the modulo). xmm0..xmm5 only; rsi and rdi pushed (Win64).
  - The weights and ones are memory operands, which legacy SSE requires to be 16-byte aligned:
    `_adler32_keys()` writes them at the first 16-byte boundary of a 64-byte BSS buffer, on every
    call (the same values; no setup, no race).
  - The gate: CPUID.1:ECX bit 9, then a known answer against a bytewise sum on 173 blocks of 0xFF
    (the lane bound) and on 31 blocks of a pattern at an odd address. `_adler32_hw` is the switch.
  - From 64 bytes of a block (`_ADLER32_SIMD_MIN`): measured 251 → 91 ns at 64 B, 183 → 110 ns at 128 B.
- **Out of scope**: AVX2 (below); NEON on aarch64 (SWAR stays there; the capability question is ADR
  0006's, and NEON is near-universal on aarch64 Linux, but it was not built for this release).

## Consequences

- **Positive** — measured in one binary, SWAR against SSSE3 (thread CPU time, best of 7, a loaded
  machine; instructions from `perf_event_open`): Adler-32 of 1 MiB of screenshot data 1,031 → 85 µs
  (8.7 M → 0.75 M instructions, about 12 GB/s), 4 KiB 3.6 → 0.31 µs; `zlib_decompress` of the 1 MiB
  screenshot stream 1.68 → 0.78 ms, of 1 MiB of text 10.6 → 8.6 ms. Adler-32 goes from most of a
  compressible PNG's inflate to about a ninth of it.
- **Negative** — 29 more instructions of machine code that only the provenance script keeps honest,
  and a second vector routine `SANKOCH_NO_SIMD` must remove (CI checks it does).
- **Neutral** — SSSE3 is on every x86_64 CPU since 2006 (Core 2) except early AMD parts before
  Bulldozer, which keep SWAR.

## Alternatives considered

- **An AVX2 kernel (64 bytes a step, `vpmaddubsw` / `vpsadbw`) beside or instead of SSSE3.** Measured
  against the remaining cost, not taken: after SSSE3 the screenshot's Adler-32 is 85 µs of a 775 µs
  `zlib_decompress`, so twice the throughput would save at most about 40 µs (5 %). It would need a
  second gate (CPUID.7:EBX bit 5, plus OSXSAVE and XGETBV to know the OS saves ymm state, which the
  stdlib's `simd_has_avx2` does not check), `vzeroupper` before returning to SSE code, and a third
  vector routine for `SANKOCH_NO_SIMD`. If inflate gets fast enough for the 40 µs to matter, this is
  the first thing to revisit.
- **Keep SWAR only.** Lost: 12× on the filed shape.
- **Constants built in registers inside the kernel** (to drop the alignment requirement). Lost: it
  needs registers the Win64 rule (xmm0..5) does not have; aligned memory operands cost nothing.

## References

- `src/checksum.cyr` (`_adler32_ssse3`, `_adler32_simd`, `_adler32_keys`, `_adler32_hw_probe`,
  `_adler32_core`); `docs/sources/adler32-simd/` (the `.S` and `check.c`); `scripts/simd-asm.sh`;
  `tests/tcyr/checksum.tcyr`, `fuzz/fuzz_adler32.fcyr`; [architecture 006](../architecture/006-crc32-pclmul-asm.md).
- zlib-ng `arch/x86/adler32_ssse3.c`; RFC 1950 § 2.2 (Adler-32).
- `docs/development/issues/archived/2026-11-14-inflate-is-most-of-a-png-decode.md` (selah's filing).
