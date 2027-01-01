---
name: Sankoch State
description: Living state of the sankoch repo — version, sizes, test totals, in-flight slots, consumers. Refreshed every release.
type: state
---

# Sankoch State

> **Last refresh**: 2027-01-01 (**v2.10.8 — cyrius 6.8.8 and its optimized build**: the pin 6.8.6 → 6.8.8; a program built with `cyrius build --release` has sankoch optimized, with the same bytes, which `scripts/optimized-gate.sh` and `programs/output_digest.cyr` hold in CI, and the same bytes on aarch64 and riscv64 under qemu; zstd's raw and RLE runs decode through memcpy and memset; `simd-asm.sh` searches a build that holds the library's code again; the roadmap's ladder is 2.10.9 – 2.10.15). Previous: 2026-12-29 (**v2.10.7 — cyrius 6.8.6**: the pin 6.8.4 → 6.8.6 with no source change, every bundle the same but for its version line; the CI and release step that looks for a compiler warning says `CYRIUS_DCE=0` and matches `warning:` anywhere in a line, for 6.8.6 leaves dead code out by default and prints the first warning behind `compile … ->`; the roadmap's ladder is 2.10.8 – 2.10.14). Previous: 2026-12-26 (**v2.10.6 — the arena guard in cyrius's poison mode**: under `CYRIUS_POISON` the guard learns of an `alloc_reset()` from `lib/poison.cyr`'s count and leaves the old canary alone, whose page cyrius 6.8.5's mode closes; a build without the flag byte-identical on every target; a CI step runs `arena_reset` with the flag; the pin 6.8.1 → 6.8.4; the roadmap's ladder is 2.10.7 – 2.10.13). Previous: 2026-12-23 (**v2.10.5 — an architecture the code does not name, and cyrius 6.8.1**: thirteen ladders had an x86_64 and an aarch64 arm and gave riscv64 nothing; the read entries' acquire barrier now stands on every architecture but x86_64, the forced Adler-32 switch is right with no kernel, the rest say what answers; tests and fuzzers name mprotect and the clock by x86_64's number everywhere; the pin 6.8.0 → 6.8.1; compiled code byte-identical on every other target; the roadmap's ladder is 2.10.6 – 2.10.12). Previous: 2026-12-23 (**v2.10.4 — the lock takes its mutex on AGNOS**: `_sankoch_lock` / `_sankoch_unlock` had no mutex there since 2.4.4, and AGNOS 1.58.0's threads run at the same time under cyrius 6.8.1 (HIGH, AGNOS only); every other target's code byte-identical; the cyrius pin stays 6.8.0; new suite `concurrent_codecs`, a mutex row in the link gate; the roadmap's ladder is 2.10.5 – 2.10.11). Previous: 2026-12-22 (**v2.10.3 — cyrius 6.8.0, the allocation scope, and the ZIP and tar readers' parity**: the pin 6.7.18 → 6.8.0 with no source change; what the library keeps no longer comes from a caller's `alloc_push` scope (HIGH; the toolchain floor is 6.7.19); `zip_open` lists every member the directory holds (HIGH); the 2.10.0 P(-1)'s T-3, T-4, T-5 and Z-6; tar's end, malformed PAX records, short inputs and "BZh" names; bit 11; the static-data gate judged without `CYRIUS_DCE`; the roadmap's ladder is 2.10.4 – 2.10.10). Previous: 2026-12-15 (**v2.10.2 — the arena guard's comments name the heap cyrius 6.7.21 grows**: a fold patch for cyrius 6.7.21; no code change, the cyrius pin stays 6.7.18; the roadmap's ▶ Next — the P(-1)'s four findings, named 2.10.2 there — takes the next number). Previous: 2026-12-10 (**v2.10.1 — a tarball past 16 MiB**: `tar_open_auto_capped`, `xz_decompress_capped` and `bzip2_decompress_capped`, for takumi; an `.xz` archive opened in one buffer of its exact size; the roadmap's slots moved up one, ▶ Next 2.10.2). Previous: 2026-12-09 (**v2.10.0 — the 2.10.x line's P(-1)**: five adversarial reviews of what 2.9.17–2.9.22 changed after the cap's audit, and the gates over the whole tree (dossier `docs/audit/2026-12-09-2.10.0-p1.md`: 1 HIGH, 8 MEDIUM, 12 LOW, 1 INFO). Fixed: GNU sparse PAX members read as plain files (the HIGH); the symlink ledgers' case fold refusing Linux packages (exact now, `tar_set_casefold` / `zip_set_casefold` on request, ADR 0016); Brotli's IMTF runs costing up to 44x their steps; gzip after the last member as `gzip -d` reads it (ADR 0015); zstd's offset codes 29–31 and empty Huffman streams (ADR 0013 amended); 69 public entries that faulted on a NULL buffer with a length; bzip2's doubling working sets; tar's volume label; the build's static-data warning (the xz memos in arena scratch; CI now fails on a warning). The roadmap is forward-only with a 3.0.0 backlog; ▶ Next then was the four findings left (ZIP reader parity, zstd's in-block limit). Previous: 2026-12-08, **v2.9.22 — xz's BCJ and Delta filters, and the line's closing documentation pass**: the xz decoder decodes Delta and the eight BCJ filters `xz` writes (x86, PowerPC, IA-64, ARM, ARM-Thumb, SPARC, ARM64, RISC-V), up to three before LZMA2, in place over each block's output as liblzma does, so ADR 0012's second recorded difference retires; checked byte for byte against `xz` 5.8.5 (39 `xz`-made streams in `tests/data/xz/filters`, 475 cases in `xz-smoke.sh`, 0 mismatches; a BCJ filter costs 32-41 instructions a byte); the xz, bzip2 and zstd encoders refuse a NULL buffer with a length and `stream_write` a negative length; the closing pass read CLAUDE.md, README, SECURITY, this file, the roadmap, the CHANGELOG, doc-health, the usage guide and the ADR and architecture indexes against the code and corrected what had drifted. Previous: 2026-12-08, **v2.9.21 — Brotli and the runtime**: a Brotli context map under a one-symbol code is filled at once and a run of one IMTF index is one rotation, so the audit's chained meta-blocks cost 59-79 % fewer instructions (2,779 → 612 ns an input byte at 128 trees, at or under libbrotlidec's); the decoder's tree caps derived from its workspace layout, its dictionary check reads the embed's length first; the encoder's test seam, dead depth rebuild, ladder buffer, pool OOM and declined-candidate model fixed, outputs identical; `decompress` / `compress_level` refuse a NULL buffer with a length for every format; `simd-asm.sh --check` runs the aarch64 math under qemu; the profile, header and constant comments corrected; the rate estimate's stash bound stated (architecture 009 §4) and checked. Previous: 2026-12-08, **v2.9.20 — xz, bzip2 and the stream dispatch**: the xz decoder refuses what `xz -d` refuses behind valid CRCs (padding before a stream, non-minimal integers, an Index listing other records: a SHA-256 digest now, a reserved check ID with no block) and reads a filter chain whole, a BCJ / Delta chain `UNSUPPORTED_FORMAT` (ADR 0012's second difference), a malformed one corrupt; its state reset writes what the chunk's lc / lp read (2.4 µs a one-byte chunk at lc = 0, was 19.2); the xz encoder fits any `dst` its stream fits and is 7-53 % cheaper, same bytes (the relaxation run; 4 price rows of 16); the bzip2 decoder reads what bzip2 1.0.8 reads (more than 18,002 selectors, randomised blocks) and refuses what it refuses (a run of four with no count, a header cut short), a byte MTF list (hostile input 4.9x, random 3.6x fewer instructions), working sets sized to the call (a 10-byte encode 45.3 MB → 375 KB of arena); the buffered stream mode refuses an unknown format at init and closes at finish; new local `bzip2-smoke.sh` (3,214 cases) and `xz-smoke.sh`'s edits behind recomputed CRCs (142), 0 mismatches. Previous: 2026-12-08, **v2.9.19 — the DEFLATE family and LZ4**: every DEFLATE encoder writes a block stored when smaller and has a bound (`deflate_compress_bound`, zlib's and gzip's; architecture 010), random input within 5 bytes a 16 KB block of its size (it grew 5-12 %); the lazy parse's self-chain gone (levels 2-3 4.5 % smaller, 10.6 % fewer instructions); a gzip member's back-references held to the member and `gzip -d`'s rule after the last member, the default ceiling over the whole stream; zlib's dictionary only under FDICT and hashed at init; a raw stream's end counted exactly, `deflate_decompress_consumed`; levels mapped (-1 = 6); LZ4F raw blocks at exact capacity and the bounds, content size 0 unknown, OOM as OOM, negative lengths refused; `scripts/core-gate.sh` (the kernel-safe modules: no alloc / syscall / mutex, in CI); LZ4 decode's word copies (24-92 % fewer instructions a byte); `lz4f-smoke.sh`'s encode direction. Previous: 2026-12-08, **v2.9.18 — tar and ZIP**: the tar cursor reads what GNU tar writes (base-256 numbers, `D` dumpdirs, signed checksums, type `7`) and refuses a PAX global path / linkpath / size as bsdtar 3.8.10 does (ADR 0014); both symlink ledgers seeded and case-folded (8,192 chosen collisions no longer one probe run); `tar_close`; ZIP members decoded into their declared size (17 MiB members in every method extract; a forged size writes nothing past itself), the non-recursive zip bomb refused, prefixed / trailing archives read, local and central headers compared, the writer's sentinel values, version needed, flags and 4 GiB stream limit, `zip_bound_member_streamed`; `detect_format` / `tar_open_auto` sniff LZ4 frames and skippable-frame-led streams. Previous: 2026-12-08, **v2.9.17 — zstd conformance**: the zstd decoder accepts and refuses what `zstd -d` 1.6.0 does (ADR 0013): frames independent, Block_Maximum_Size, the window, exact stream ends, Number_of_Sequences by value, reserved bits, Huffman weight rules, dictionary frames and trailing bytes refused; `SANKOCH_ERR_*` codes (a full dst grows `tar_open_auto`'s buffer), the 16 MB ceiling with `zstd_decompress_capped` and a ratio cap; a standing verdict differential (`scripts/zstd-smoke.sh`, 0 mismatches over 12,860 cases, three recorded differences); the Huffman OOM latch, the encoder's epoch after an OOM, the journal's cut-off, the content-size overflow and the integer level ladder at 7–9 fixed. Previous: 2026-12-08, **v2.9.16 — the 2.9.x cap**: a deep P(-1) of the whole library ([dossier](../audit/2026-12-08-2.9.x-closeout.md): ten reviews, each finding verified by a second reviewer, external research; 7 HIGH · 22 MEDIUM · 35 LOW · 57 INFO) and its HIGHs fixed: zstd's Repeat tables after Predefined / RLE and its unchecked content size and checksum (a private XXH64), the tar cursor's old-GNU prefix, the drain decoder's give-back at a full ring, the code-length order table after `alloc_reset()`, the checksum entries' locking (lock-free when the guard has nothing to do: a 1 KB CRC-32 122 ns, 182 with the lock) and table publication; every encoder SIZE-gated in CI (60 rows); the rest of the findings pinned to 2.9.17–2.9.21. Previous: 2026-12-08, **v2.9.15 — encoder speed and the Brotli encoder's literal modeling**: DEFLATE's dynamic blocks walk the symbols they use, not the 286- and 30-symbol alphabets (a 64-byte `zlib_compress` 9.35 → 6.49 µs, 20 RFC 7692 messages 282 → 211 µs, output-identical); the Brotli encoder's fixed costs gone with the same bytes (the clusterer's copy and pair scan, quality 10 / 11's 8.1 MiB hash copies, the dictionary search past the longest copy, the parse's losing offers); and its ratio: codes from RLE-smoothed counts where cheaper, a 2,048-input per-type literal model from quality 9, a flat-priced candidate at 10 and 11: no stream larger, the font at 11 +3.5 → +1.4 % of `brotli -q 11`, quality 10 under `brotli -q 10` on text, quality 10 / 11 24-75 % more work. Previous: 2026-12-08, **v2.9.14 — format completeness**: the LZ4 legacy frame read as `lz4 -d` 1.11.1 reads it (batch, kernel-safe, and streaming), xz's SHA-256 check verified by a private inline SHA-256 (48.5 MB/s), and `.lzma` decoded (`lzma_decompress`, `FORMAT_LZMA`) as liblzma's decoder reads it; ADR 0012; a new local `scripts/xz-smoke.sh` (1,682 cases) and a legacy group in `lz4f-smoke.sh` (5,031 cases), no mismatch. Previous: 2026-12-08, **v2.9.13 — the tar cursor's allocator and a `.tar.gz` of any size**: `tar_open_via` / `tar_open_auto_via` take every allocation from a caller allocator, and `tar_open_gzip` walks a gzip archive through a drain decoder (ADR 0011), reading data with the new `tar_read`: a 33.5 MiB tar in the 38,656 heap bytes one small entry takes, 44.5 → 27.1 ms on 8 MiB of records against inflating it whole; the cursor's first suite (`tar.tcyr`) and fuzzer (`fuzz_tar`, both cursors in lockstep). Previous: 2026-12-07, **v2.9.12 — aarch64 checksums**: a NEON Adler-32 kernel on aarch64 Linux and macOS (A72 14x, M5 22x the SWAR core; `zlib_decompress` of 1 MiB 13.2 → 8.4 ms on the Pi 4) and three CRC32X chains merged by PMULL where the CPU has it (M5 2.6x one chain at 64 KiB; the A72 keeps one), measured on both machines; ADR 0010. Previous: 2026-12-07, **v2.9.11 — streaming encoder memory**: the LZ77 hash head and chain as 4-byte entries under a 2^31 epoch (renormalized past it, output-identical) and 4-byte pending-symbol records: a DEFLATE / zlib / gzip encoder context 723,664 → 395,984 B, the batch path's first-call tables 544,320 → 282,176 B, every output unchanged and every encode 2-5 % faster. Previous: 2026-12-07, **v2.9.10 — a block's rate estimate for mabda's texture encoders**: `sankoch_cost_*` (ADR 0009) prices a candidate block in Q16 bits under zstd or DEFLATE models by an optimal parse of the history's last 16 bytes and the block, leaving no trace; 0.94-1.07x of `zstd -9` summed over 16-byte commits on text, BC1 blocks and binaries (records 1.56x, recorded); 4.7 / 3.2 µs a 16-byte candidate; opened on the maintainer's call before mabda filed a shape. Previous: 2026-12-07, **v2.9.9 — encoder polish**: zstd's fixed cost per call gone (64 B at level 1 392 → 9 µs; an epoch base and a head journal, output identical; C-38), xz stores what LZMA cannot shrink as uncompressed chunks (random input no longer grows 1.38 %; C-39), DEFLATE's tables their real size (6,592 B off every image) and its dynamic header priced without a scratch write, the Brotli ratio candidates measured (NPOSTFIX / NDIRECT and an exact merge pass not worth it); a new 2.9.15 for what was measured and left, the cap at 2.9.16. Previous: 2026-12-07, **v2.9.8 — the Brotli encoder's static-dictionary references**: from quality 4 a copy may name one of RFC 7932's 13,504 words under its transforms (prefixes, suffixes, cuts, capitals), each match checked against the decoder's own expansion; never larger than 2.9.7, alice29 -3.4 % and one meta-block of source -2.1 % at 11; q11 vs `brotli -q 11`: alice29 +5.0 → +1.5 %, source +4.1 → +2.8 %, mixed now smaller. The Brotli ratio steps are done. Previous: 2026-12-07, **v2.9.7 — the Brotli encoder's block splitting**: from quality 4 literals, commands and distances switch among block types with their own codes (google/brotli's greedy splitter; at 10 and 11 its block DP too), literals and distances context-modeled per type, each category written split only when that costs fewer bits counted exactly; never larger than 2.9.6, json -10 to -22 %, records -17 to -25 %, numbers to -69 %; quality 9 at or under `brotli -q 9` on every fixture but ELF and source, quality 11 beating `brotli -q 11` on json / records / numbers. Previous: 2026-12-07, **v2.9.6 — the Brotli encoder's optimal parse**: qualities 10 and 11 run google/brotli's Zopfli shortest path on sankoch's hash, priced by the code lengths of the block written before, two paths per position, each meta-block keeping the smaller of it and quality 9's parse (q11 vs `brotli -q 11`: ELF +13.2 → +3.0 %, JSON +16.2 → -4.7 %, source +8.0 → +4.2 %); the 2.9.x cap scheduled as a deep P(-1) sweep with its repairs. Previous: 2026-12-07, **v2.9.5 — streaming contexts own their state**: per-context tables and a per-call lock (RFC 7692 both directions, C-11), a drain mode for DEFLATE / zlib / gzip (mela), `_via` inits for every streaming family and a block pool for the plain inits (INFO-D's streaming half: a `zlib_enc_init` cycle keeps 240 B, was 65,728), the batch inflate loop in the streaming decoder (6×); the suites native on macOS arm64 and a Pi 4, and 2.9.4's checksum claims measured there. Previous: 2026-12-07, **v2.9.4 — checksum dispatch**: an SSSE3 Adler-32 kernel (12× SWAR on 1 MiB), CRC32X on aarch64 (Linux 4.11+, macOS), `SANKOCH_NO_SIMD` (C-40), every asm block from its source and found in a built binary (C-41), the exact stranded-canary test on macOS / Windows (C-42), INFO-C closed (kept); CI actions on current majors, a no-SIMD step and an aarch64-under-qemu step. Previous: 2026-12-07, **v2.9.3 — LZ4F frame streams and decoder placement**: concatenated and skippable LZ4F frames, batch and streaming, as `lz4 -d` reads them (C-43); one output rule for raw and compressed blocks; a block that ends on a match is corrupt (ADR 0005); the local `lz4f-smoke.sh` differential; every decoder placed against guard pages in CI (new `decoder_placement.tcyr`, placed fuzzers). Previous: 2026-12-07, **v2.9.2 — bounded work per input byte**; earlier refresh narratives live in CHANGELOG.)
>
> Per [first-party-documentation.md § Development Docs](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-documentation.md#development-docs-docsdevelopment), this file holds the **volatile** state. Durable rules live in [`../../CLAUDE.md`](../../CLAUDE.md); release narrative lives in [`../../CHANGELOG.md`](../../CHANGELOG.md); forward ladder lives in [`roadmap.md`](roadmap.md).

---

## Version

- **`VERSION`**: `2.10.8` — single source of truth. 2.10.8 = **cyrius 6.8.8 and its optimized build** (a fold patch: the pin, the optimized build tested and measured, zstd's whole runs copied a word a step; no output, API or verdict changes); 2.10.7 = **cyrius 6.8.6** (a fold patch: the pin, and the CI step that 6.8.6 made blind; no code changes); 2.10.6 = **the arena guard in cyrius's poison mode** (a fold patch for cyrius 6.8.5, whose poison mode closes the pages a reset leaves behind; no other build's code changes); 2.10.5 = **an architecture the code does not name, and cyrius 6.8.1** (a fold patch for cyrius 6.8.2: riscv64; no other target's code changes); 2.10.4 = **the lock takes its mutex on AGNOS** (a fold patch for cyrius 6.8.1, whose AGNOS threads run at the same time; no other target changes); 2.10.3 = **cyrius 6.8.0, the allocation scope, and the ZIP and tar readers' parity** (two reviews on 6.8.0: 2 HIGH, 9 MEDIUM, 2 LOW, and a third HIGH from the check of the fixes, all fixed; the 2.10.0 P(-1)'s last four among them); 2.10.2 = **the arena guard's comments name the heap cyrius 6.7.21 grows** (a fold patch, no code change: past the reserve on macOS / Windows a spill chunk since cyrius 6.7.21, a mapping of its own before); 2.10.1 = **a tarball past 16 MiB** (the capped tar open, the xz and bzip2 capped calls, an `.xz` sized from its own indexes); 2.10.0 = **the 2.10.x line's P(-1)** (the review of 2.9.17–2.9.22: the sparse HIGH, the case-fold and IMTF regressions, gzip's and zstd's verdicts, the NULL class, bzip2's growth, the build warning; ADRs 0015, 0016); 2.9.22 = **xz's BCJ and Delta filters, and the closing documentation pass** (ADR 0012's second difference retired; the encoders' and `stream_write`'s arguments; the docs read against the code); 2.9.21 = **Brotli and the runtime** (the A8 / A9 / A10 findings: one-symbol context maps and IMTF runs, the tree caps, the dictionary's length; the encoder's seams and model; the dispatch's NULL buffers, `simd-asm.sh`'s aarch64 math, comments, the stash bound); 2.9.20 = **xz, bzip2 and the stream dispatch** (the A4 / A6 findings: `xz -d`'s and `bzip2 -d`'s verdicts behind valid CRCs, BCJ / Delta chains refused as unsupported, ADR 0012 amended; the xz reset and relaxation, the bzip2 MTF and working sets; the buffered stream's format check and close; the bzip2 differential); 2.9.19 = **the DEFLATE family and LZ4** (stored blocks and the bounds, architecture 010; gzip members and trailing bytes, zlib's dictionary, the stream end's count; LZ4F raw blocks, content size 0, the source gate, word copies); 2.9.18 = **tar and ZIP** (ADR 0014: PAX globals; the A7 findings, A10-3's detection); 2.9.17 = **zstd conformance** (ADR 0013: `zstd -d` 1.6.0's verdicts, `SANKOCH_ERR_*` codes, the ceiling, the differential); 2.9.16 = **the 2.9.x cap** (the deep P(-1), its seven HIGHs fixed, the SIZE gate; repairs continue in 2.9.17–2.9.21); 2.9.15 = encoder speed and the Brotli encoder's literal modeling (DEFLATE's used-symbol lists; the Brotli encoder's fixed costs, smoothed codes, larger literal model, flat-priced candidate); 2.9.14 = format completeness (the LZ4 legacy frame, xz's SHA-256 check, `.lzma`; ADR 0012); 2.9.13 = the tar cursor's `_via` and a `.tar.gz` through a drain decoder (`tar_open_gzip`, `tar_read`; ADR 0011); 2.9.12 = aarch64 checksums (NEON Adler-32, three CRC32X chains merged by PMULL; ADR 0010); 2.9.11 = streaming encoder memory (4-byte LZ77 chains and symbol records, output-identical); 2.9.10 = a block's rate estimate (`sankoch_cost_*`, ADR 0009; for mabda's RDO texture encoders); 2.9.9 = encoder polish (zstd's fixed cost, xz's raw chunks, DEFLATE's tables and header pricing; C-38, C-39); 2.9.8 = the Brotli encoder's static-dictionary references (from quality 4); 2.9.7 = the Brotli encoder's block splitting (from quality 4, chosen by exact bits); 2.9.6 = the Brotli encoder's optimal parse at qualities 10 and 11; 2.9.5 = streaming contexts own their state (ADR 0008: per-call lock, drain mode, `_via`, the block pool, the streaming decoder on `_inflate_fast`; C-11, INFO-D's streaming half); 2.9.4 = checksum dispatch (SSSE3 Adler-32, aarch64 CRC32X, `SANKOCH_NO_SIMD`, C-40 to C-42, INFO-C); 2.9.3 = LZ4F frame streams (C-43) + decoder placement coverage; 2.9.2 = bounded work per input byte (C-29, C-30, C-37; output identical); 2.9.1 = DEFLATE compression throughput (output-identical) + the exact-capacity truncation fix; 2.9.0 = cyrius 6.7.18 + the three filings (gzip capped pair, LZ77 epoch tables, the inflate rewrite + SWAR Adler-32) + the public names (`SANKOCH_ERR_*`, `const`, `: bool`, private primitives) + C-28; 2.8.9 = the repairs (per-call memory, INFO-B, tripwire NUL, link-gate host check); 2.8.8 = cyrius 6.7.16 pin + `lib/` re-vendored + the roadmap's repairs slot; 2.8.7 = the encoder's `_bre_err` → `_bre_ovf` (a global shared with niyama); 2.8.6 = **the 2.8.x-closeout P(-1) pass**; 2.8.5 = CRC-32 PCLMULQDQ fold (x86_64); 2.8.4 = Brotli encoder + cyrius 6.7.10 pin; 2.8.3 = cyrius 6.7.5 pin + `[embed]` dictionary + `loop` + `const` knobs (the W2 stdlib wave); 2.8.2 = the `loop` → `more` rename beside cyrius 6.7.5's `loop { … }` statement; 2.8.1 = cyrius 6.6.18 pin + dist/ regenerated (compile-verified sidecars + requires block) + raw-include suites; 2.8.0 = Brotli decoder + the per-profile arena-reset fix + profile link gate; see CHANGELOG.
- **`cyrius.cyml [package].cyrius`**: `6.8.8` — toolchain pin (2.10.8). The move from 6.8.6 needed no source change: the bundles came out byte for byte the same, the 63 SIZE rows and the 12 profiles stand; `scripts/name-census.sh`: 1,980 names, none shared with a 6.8.8 leaf. Speed was measured: `docs/benchmarks/2027-01-01-2.10.8.md`. The move from 6.8.4 to 6.8.6 (2.10.7) needed no source change: the bundles came out byte for byte the same, the 63 SIZE rows and the 12 profiles stand; `scripts/name-census.sh`: 1,980 names, none shared with a 6.8.6 leaf. Speed was not measured again. The move from 6.8.1 to 6.8.4 (2.10.6) needed no source change: the bundles came out byte for byte the same, the 63 SIZE rows and the 12 profiles stand; `scripts/name-census.sh`: 1,980 names (`_sankoch_canary_gen` is the new one), none shared with a 6.8.4 leaf. The bench program itself differs (cyrius's compiler and library moved), and speed was not measured again. The move from 6.8.0 to 6.8.1 (2.10.5) needed no source change: the bundles and the x86_64 bench program came out byte for byte the same, so the SIZE rows and every speed figure stand; the 12 profiles link and run; `scripts/name-census.sh`: 1,979 names, none shared with a 6.8.1 leaf. The move from 6.7.18 to 6.8.0 (2.10.3) needed no source change: every suite, the bundles byte for byte, the 63 SIZE rows and the 12 profiles were the same. **The floor is cyrius 6.7.19** since 2.10.3 (`_alloc_unscoped`, `_alloc_routes` in `lib/alloc.cyr`, the scope stack in `lib/alloc_scope.cyr`): 2.10.5's bundles were built with 6.7.19's compilers and library too. Before: `6.7.18` (2.9.0 – 2.10.2). That move needed no source change; `cyrius deps` re-vendored 10 of the 28 `lib/` leaves (alloc_windows, fmt, fnptr, the aarch64 / Windows / x86_64 syscall peers, thread_agnos, thread_local, thread_macos, vec), and `scripts/name-census.sh` finds none of the bundle's top-level names in another 6.7.18 leaf (1,280 at
2.9.0, 1,841 at 2.9.16, 1,857 at 2.9.17, 1,876 at 2.9.18, 1,897 at 2.9.19, 1,915 at 2.9.20, 1,927 at 2.9.21, 1,946 at 2.9.22, 1,954 at 2.10.0, 1,962 at 2.10.1). 6.7.16 (2.8.8–2.8.9): `cyrius deps` re-vendored 12 of the 28 leaves (alloc, alloc_cx, mmap, the 7 syscall peers, thread, thread_local). The floor through 2.10.2 was 6.7.6: `[embed]` (≥ 6.6.19), `const` (≥ 6.7.2) and `loop { … }` (≥ 6.7.5) need 6.7.5, and a stdlib that folds 2.8.3 or later (declaring `_brotli_dict_bin`) needs 6.7.6's own-fold `[embed]` rule, the fix 2.8.3 waited on. 6.7.10 (2.8.4–2.8.7). 6.7.5 (2.8.3). 6.6.18 (2.8.1–2.8.2): its distlib derives each `.deps` sidecar by compile-verify (no longer copied from `[deps] stdlib`) and writes the bundle's requires block. It was 6.6.4 at 2.8.0; 6.6.4 added `SYS_FLOCK` and `O_DIRECT` / `O_LARGEFILE` / `O_DIRECTORY` / `O_NOFOLLOW` to the stdlib syscall peers, and `lib/` was re-vendored. Historic: 6.6.0 at 2.7.11 → 6.6.2 at 2.7.15 → 6.6.4 at 2.8.0 → 6.6.18 at 2.8.1 → 6.7.5 at 2.8.3 → 6.7.10 at 2.8.4 → 6.7.16 at 2.8.8 → 6.7.18 at 2.9.0 → 6.8.0 at 2.10.3 → 6.8.1 at 2.10.5 → 6.8.4 at 2.10.6 → 6.8.6 at 2.10.7 → 6.8.8 at 2.10.8. ⚠ `cyrius --version` inside the repo echoes the pin; `~/.cyrius/current` is the active binary.
- **Tag**: `2.10.8` (bare semver, no `v` prefix)
- **Released**: 2027-01-01

## Distribution

- **Cyrius stdlib**: shipping as `lib/sankoch.cyr` in Cyrius toolchain releases (full profile). Cyrius **6.8.7 and 6.8.8 carry 2.10.7**, **6.8.5 and 6.8.6 carry 2.10.6**, **6.8.2 to 6.8.4 carry 2.10.5**, **6.8.1 carries 2.10.4** and **6.7.21 to 6.8.0 carry 2.10.2** (each byte-identical to that tag's `dist/sankoch.cyr`); a refold is cyrius's call, and 2.10.3's HIGH (the allocation scope) is in every fold from cyrius 6.7.19 to 6.8.0. 2.10.6 went into the cyrius whose poison mode closes the pages a reset leaves behind, 6.8.5. **6.7.19 and 6.7.20 carry 2.10.1** (refold 6.7.19; cyrius `docs/ecosystem.md`). 6.7.17 and 6.7.18 carry 2.8.9; 6.7.11 through 6.7.16 carry 2.8.7; 6.7.10 carries 2.8.3. ⚠ **2.9.0 renamed the error codes** (`SANKOCH_ERR_*`) and removed public primitives; the 6.7.19 refold carried that change to stdlib consumers (cyrius's `ecosystem-migration.md` and the README's one-line `sed`).
- **Kernel-safe subset**: `dist/sankoch-core.cyr` (LZ4 block + LZ4F frame-stream batch decompress only, legacy frames included since 2.9.14; no alloc / no syscalls / no mutex, held there by `scripts/core-gate.sh` in CI and release since 2.9.19), available since the 2.1.2 cut. ⚠ Unlike the full bundle it is **consumed as a direct dep, not folded into the Cyrius stdlib** — a consumer (the AGNOS initrd loader) declares it and pulls this repo's `dist/` artifact. It is therefore *correct* that `~/.cyrius/lib/` carries `sankoch.cyr` but no `sankoch-core.cyr`; its absence there is not drift and not a packaging gap. Only the full profile folds into the stdlib.
- **Consumers import via**: `include "lib/sankoch.cyr"` — no separate `[deps]` declaration in their `cyrius.cyml`.
- **Stdlib fold-in**: folded into the Cyrius stdlib since 2.0.2 (Cyrius 5.6.34); tracks the toolchain pin in `cyrius.cyml`. Per-version fold-in chronology lives in `CHANGELOG.md`.

## Source

- **Source**: **31,012 lines** across **35** files in `src/`: **25** domain modules + **10** `reset_<profile>.cyr` dispatchers (179 lines). 2.10.8 took `zstd.cyr` 3,515 → 3,509 (five byte loops, now memcpy and memset). 2.10.6 grew `runtime.cyr` 387 → 419 (the count of resets, most of it comments). 2.10.5 grew `checksum.cyr` 1,657 → 1,710 (the ladders' last arms, the bytewise sum) and `runtime.cyr` 386 → 387. 2.10.4 took `runtime.cyr` 388 → 386 and `lib.cyr` 286 → 284 (the AGNOS branch out). 2.10.3 grew `zip.cyr` 1,604 → 1,744 (the directory walk, the end record, the Unicode Path field, bit 11), `tar.cyr` 1,281 → 1,301, `zstd.cyr` 3,501 → 3,515, `deflate.cyr` 4,146 → 4,158 and `runtime.cyr` 331 → 388 (the allocation scope). 2.10.2 grew `runtime.cyr` 323 → 331 (comments only). 2.10.1 grew `tar.cyr` 1,199 → 1,281 (the capped open, `_star_xz_size`), `xz.cyr` 2,955 → 2,970 and `bzip2.cyr` 1,511 → 1,526 (the capped calls). 2.10.0 grew `brotli.cyr` 1,605 → 1,671 (the two-sided run, `_brd_imtf_cycle`), `zip.cyr` 1,573 → 1,604 (`zip_set_casefold`, `_zip_led_fill`, the NULL checks), `tar.cyr` 1,166 → 1,199 (`tar_set_casefold`, the sparse refusal, the volume label), `gzip.cyr` 804 → 827 (the trailing rule), `bzip2.cyr` 1,500 → 1,511 (the growth rule), `zstd.cyr` 3,487 → 3,501, `runtime.cyr` 313 → 323 (`_sankoch_null_buf`, from `lib.cyr`, 294 → 286) and every module with a public buffer entry by a line or two (the NULL checks); `deflate.cyr` and `xz.cyr` also lost a dead function each. 2.9.22 grew `xz.cyr` 2,601 → 2,947 (Delta and the eight BCJ filters, the chain's run, the encoder's NULL check), `stream.cyr` 298 → 301, `zstd.cyr` 3,485 → 3,487, `bzip2.cyr` 1,499 → 1,500 and `zip.cyr` 1,572 → 1,573. 2.9.21 grew `brotli.cyr` 1,514 → 1,605 (the one-symbol fill, `_brd_imtf_run`, the `BRD_CAP_*` caps and their asserts, the dictionary check), `lib.cyr` 282 → 294 (`_sankoch_null_buf`, the header), `brotli_enc.cyr` 5,136 → 5,145, `cost.cyr` 1,327 → 1,334, `types.cyr` 47 → 51, `checksum.cyr` 1,646 → 1,649, `brotli_dict.cyr` 83 → 85 and `runtime.cyr` 312 → 313. 2.9.20 grew `xz.cyr` 2,507 → 2,601 (the filter chain's reader, the SHA-256 Index digest, the partial reset, the relaxation run, the early stop's bound, the memo's generation array), `bzip2.cyr` 1,355 → 1,499 (BZ2_rNums and the derandomising walk, the byte MTF list, the selector clamp, the trailing header rule, the sized working sets), `lib.cyr` 275 → 282 (`_decompress_routes`) and `stream.cyr` 294 → 298 (the format check, the closed state). 2.9.19 grew `deflate.cyr` 3,970 → 4,144 (stored blocks and their pricing, the fixed paths' blocks per buffer, the streaming sub-block start, the bound, the member floor, the stream end's give-back, the level map, `deflate_decompress_consumed`, `_denc_abandon`), `gzip.cyr` 756 → 804, `zlib.cyr` 586 → 602, `lz4_decode.cyr` 317 → 363 (the word copies), `bitwriter.cyr` 146 → 151, `huffman.cyr` 984 → 988, and shrank `lz4.cyr` 1,174 → 1,066 (one block writer, the accumulator helper, `store32`) and `lz77.cyr` 302 → 301. 2.9.18 grew `tar.cyr` 1,045 → 1,166 (base-256, the dumpdir and type `7`, the global refusal, the seeded slot, `tar_close` and the release, the LZ4 / skippable sniff), `zip.cyr` 1,370 → 1,572 (the span sort and overlap check, the prefix delta, the local comparison, the bounded decode, the seeded slot, `_zip_vneed`, the shared add body, `zip_bound_member_streamed`), `lz4_decode.cyr` 301 → 317 (`_lz4f_first_magic`), `lib.cyr` 263 → 275 (LZ4 and skippable detection), and by a few lines `xz.cyr`, `bzip2.cyr` (`out_max`), `deflate.cyr`, `gzip.cyr`, `zlib.cyr` (the constructors' give-back), and shrank `zip_methods.cyr` 153 → 109 (onto the shared body). 2.9.17 grew `zstd.cyr` 3,296 → 3,485 (the decoder's limits and its frame, block and stream rules, the capped and ratio-capped entries, the journal knob, the best-of's shallow candidate). 2.9.16 grew `checksum.cyr` 1,561 → 1,646 (locked entries over `_inner` bodies, the builders published last, the fast path), `zstd.cyr` 3,175 → 3,296 (XXH64, the content checks, the kept Predefined tables), `runtime.cyr` 290 → 312 (`_sankoch_arena_quiet`), `tar.cyr` 1,034 → 1,045, `zlib.cyr` 576 → 581 and `gzip.cyr` 746 → 751 (the rewind check), `brotli_enc.cyr` 5,135 → 5,136, and shrank `deflate.cyr` 3,993 → 3,964 (the give-back in, the lazy header slabs and two dead writers out) and `cost.cyr` 1,335 → 1,327. 2.9.15 grew `deflate.cyr` 3,961 → 3,993 (the used-symbol lists, the header plan's run helpers), `huffman.cyr` 875 → 984 (the list forms and shared length core, the grouped nonzero scan) and `brotli_enc.cyr` 4,673 → 5,135 (the smoothed codes and their plan, the raw-length model, the flat candidate, the hash journal, the literal snapshot, the clusterer's row minima, the larger pool, the pruned dictionary scan, the seams). 2.9.14 grew `checksum.cyr` 1,347 → 1,561 (SHA-256), `xz.cyr` 2,402 → 2,501 (the SHA-256 check, `.lzma`), `lz4.cyr` 1,098 → 1,174 and `lz4_decode.cyr` 256 → 301 (legacy frames), `lib.cyr` 260 → 263 and `types.cyr` 46 → 47 (`FORMAT_LZMA`). 2.9.13 grew `tar.cyr` 710 → 1,034 (the allocator threaded through, the gzip cursor's pull / skip / pad / end / record and its walk, `tar_read`, the shared `_star_entry`). 2.9.12 grew `checksum.cyr` 1,191 → 1,347 (the NEON Adler-32 kernel, the three-chain CRC32X routine, the PMULL probe). 2.9.11 grew `lz77.cyr` 254 → 302 (4-byte entries, the epoch limit, the renormalization) and shrank `deflate.cyr` 3,965 → 3,961 (4-byte symbol records). 2.9.10 added `cost.cyr` (1,335 lines: the rate estimate) and grew `lib.cyr` 258 → 260. 2.9.9 grew `xz.cyr` 2,305 → 2,402 (raw chunks, the rep rewrite), `zstd.cyr` 3,133 → 3,175 (the epoch base, the journal, value-based candidates) and `huffman.cyr` 853 → 875, and shrank `deflate.cyr` 3,998 → 3,965 (the header plan / emit, the pricing scratch gone). 2.9.8 grew `brotli_enc.cyr` 4,091 → 4,673 (the dictionary's word index and matcher, the greedy search, the ladders' entries, the third candidate) and `brotli.cyr` 1,509 → 1,514 (`_brd_dict_into`). 2.9.7 grew `brotli_enc.cyr` 2,508 → 4,091 (block splitting: the greedy splitter, the block DP, a general clusterer, per-type literal and distance models, the switch writer, the exact costs). 2.9.6 grew `brotli_enc.cyr` 1,869 → 2,508 (the optimal parse: ladders, the two-path shortest path, the written-block model, the candidate compare, the hash snapshot). 2.9.5 grew `deflate.cyr` 3,460 → 3,998 (the context swap, the drain ring, the streaming fast phase, the block pool, the `_via` inits), `lz4.cyr` 1,052 → 1,098 and `stream.cyr` 262 → 294 (`_via`, the per-call lock), `gzip.cyr` 710 → 746 and `zlib.cyr` 545 → 576 (drain, `_via`, totals for ISIZE), `checksum.cyr` 1,180 → 1,191 (the state allocators' `_via`). 2.9.4 grew `checksum.cyr` 897 → 1,180 (the SSSE3 Adler-32 kernel and its probe, CRC32X and the ID-register read on aarch64, every asm block regenerated whole, the `SANKOCH_NO_SIMD` guards) and `runtime.cyr` 271 → 290 (`_sankoch_reserve_stranded`, C-42). 2.9.3 grew `lz4_decode.cyr` 212 → 256 (frame streams, skippable frames, the end-on-a-match rule), `lz4.cyr` 1,002 → 1,052 (the streaming decoder's frame boundary and skippable states) and `checksum.cyr` 890 → 897 (`_xxh32_reset`). 2.9.2 grew `xz.cyr` 2,199 → 2,305 (the two memos, `_xze_dst_full`), `brotli.cyr` 1,460 → 1,509 (the two-sided IMTF), and by a few lines `zstd.cyr`, `bzip2.cyr`, `brotli_enc.cyr` (the early exits). 2.9.1 grew `deflate.cyr` 3,376 → 3,460 and `huffman.cyr` 801 → 853, and shrank `lz77.cyr` 275 → 254 and `bitwriter.cyr` 152 → 146 (the encoder rework). 2.9.0 grew `deflate.cyr` 3,004 → 3,376 (the inflate fast / careful phases, `_deflate_read_cl`, word copies), `checksum.cyr` 748 → 890 (SWAR Adler-32, the self-initialising CRC entries and their bitwise fallbacks), `lz77.cyr` 208 → 275 (epoch tables, run insert), `gzip.cyr` 656 → 710 (the capped pair), and by a few lines `types.cyr`, `zip.cyr`, `zip_methods.cyr`, `zstd.cyr`, `lz4_decode.cyr` (renames and wrapped lines); `huffman.cyr` 808 → 801 (the public wrappers gone). 2.8.9 grew `bitreader.cyr` 100 → 108 and `bitwriter.cyr` 145 → 152 (the in-place `_br_init_at` / `_bw_init_at`), `deflate.cyr` 3,000 → 3,004 and `zlib.cyr` 542 → 545 (the INFO-B comments). Earlier growth is in the roadmap's File Summary notes.
- **Per-file breakdown** (moved here from the roadmap at 2.10.0; re-counted with `wc -l` every release):

<!-- PERFILE -->
| File | Lines | Role | Profiles |
|------|------:|------|----------|
| `types.cyr` | 51 | Formats, the `SANKOCH_ERR_*` codes, limits | every profile |
| `xxhash32.cyr` | 95 | xxHash32, batch (kernel-safe) | all but zstd, brotli |
| `checksum.cyr` | 1,710 | Adler-32, CRC-32, CRC-64, CRC-32/BZIP2, incremental xxHash32, xz's SHA-256; the vector paths (SSSE3, PCLMULQDQ, NEON, CRC32X / PMULL) from `docs/sources/` | all but core, zstd, brotli |
| `bitreader.cyr` | 108 | LSB-first bit reader (DEFLATE) | full, zlib, gzip, zip, zipall, tar, woff |
| `bitwriter.cyr` | 151 | LSB-first bit writer (DEFLATE) | full, zlib, gzip, zip, zipall, tar, woff |
| `huffman.cyr` | 988 | Huffman build and decode; fixed and length-limited trees | full, zlib, gzip, zip, zipall, tar, woff |
| `lz77.cyr` | 301 | DEFLATE's match finder (epoch tables); xz's 3-byte hash | full, zlib, gzip, xz, zip, zipall, tar, woff |
| `lz4_decode.cyr` | 365 | LZ4 block, LZ4F frame-stream and legacy-frame decode (kernel-safe) | full, core, tar |
| `lz4.cyr` | 1,068 | LZ4 block and frame encode; the LZ4F streaming contexts | full |
| `deflate.cyr` | 4,158 | DEFLATE de/compress: batch, streaming (drain, dictionary, sync flush), the bound | full, zlib, gzip, zip, zipall, tar, woff |
| `zlib.cyr` | 611 | RFC 1950: wrapper, FDICT, streaming | full, zlib, woff |
| `gzip.cyr` | 827 | RFC 1952: wrapper, members, streaming, the capped pair | full, gzip, tar |
| `xz.cyr` | 2,970 | `.xz` de/compress (LZMA2, range coder, optimal parse, BT4; BCJ and Delta decode) and `.lzma` decode | full, xz, zipall, tar |
| `bzip2.cyr` | 1,526 | `.bz2` de/compress (BWT, MTF / RLE2, Huffman, RLE1) | full, bzip2, zipall, tar |
| `zstd.cyr` | 3,509 | `.zst` de/compress (RFC 8878: FSE, Huffman, the optimal parse) | full, zstd, zipall, tar |
| `brotli.cyr` | 1,671 | Brotli decode (RFC 7932) | full, brotli, woff |
| `brotli_enc.cyr` | 5,145 | Brotli encode (qualities 0-11) | full |
| `brotli_dict.cyr` | 85 | The dictionary's geometry and self-check (its bytes are the `[embed]`) | full, brotli, woff |
| `zip.cyr` | 1,744 | PKZIP reader and writer, Zip64, streaming, Unix metadata | full, zip, zipall |
| `zip_methods.cyr` | 111 | ZIP methods 12, 93, 95 (bzip2, zstd, xz) | full, zipall |
| `tar.cyr` | 1,301 | tar cursors (batch and gzip drain), envelope sniffing, the symlink ledger | full, tar |
| `stream.cyr` | 301 | The `stream_*` dispatch | full |
| `cost.cyr` | 1,334 | The rate estimate (`sankoch_cost_*`) | full |
| `runtime.cyr` | 419 | The lock, the alloc seam, the arena guard | all but core |
| `lib.cyr` | 284 | Include chain, public dispatch, the full bundle's reset | full |
| `reset_<profile>.cyr` ×10 | 179 | Per-profile `_sankoch_reset_tables` dispatchers | one each |
| **Total** | **31,012** | | |

The `[core]` modules (types, xxhash32, lz4_decode) are 511 lines.
<!-- /PERFILE -->

## Test totals

`tests/tcyr/` holds **42 files**: **41 runnable suites** — per-codec ×
direction, the `zip` container and the `tar` cursor, and the cross-cutting `checksum`, `ratio_cap`,
`detect_error`, `stream`, `git_object`, `arena_reset`, `alloc_scope`, `concurrent_codecs`, `output_cap`, `deep_huffman`, `oom_matrix`, `heap_growth`, `deflate_paths`, `deflate_block_boundary`, `deflate_sync_flush`, `bounded_work`, `decoder_placement`, `deflate_stream` and `cost` suites, and the two
`*_raw_include` suites (2.8.1: a bundle included with nothing else; CI also builds them `--no-deps`) — plus the shared
`_harness.tcyr`, which is not itself a suite. 2.8.0 added `brotli_decompress.tcyr`
(4,554 assertions: tables, dictionary, prefix codes, the manifest corpus with guard-page
exact-cap decodes, prefixes, bit flips, caps, transforms, adversarial IMTF), and grew
`arena_reset.tcyr` to 107 (builder guards, stranded canary in both directions, failed arm).
2.8.3 added the `[embed]` length row to `brotli_decompress.tcyr` (4,555) and
`test_zc_optimal_backtrack` to `zstd_compress.tcyr` (135 → 173). 2.8.4 added
`brotli_compress.tcyr` (16 functions, 77 assertions: tables against the decoder's, every prefix-code
shape and context map read back by the decoder, guard-paged round trips at all 12 qualities, dst
bounds, the stored fallback and the ring across it, the 24-bit window, OOM, context modes) and grew
`arena_reset.tcyr` 107 → 119, `detect_error.tcyr` 578 → 597, `sankoch_raw_include.tcyr` 4 → 7.
2.8.5 grew `checksum.tcyr` 209 → 214 (+3 functions: the PCLMULQDQ probe, zlib vectors with the fold
on and off, and the fold-vs-table differential over 19,616 lengths / alignments / registers plus
chunked `crc32_update`).
2.8.6 added `oom_matrix.tcyr` (every allocation of 24 round-trip operations faulted from cold tables,
then a retry without a reset) and grew `deflate_decompress` 2,521 → 2,545, `deflate_compress`
363,655 → 363,657 (the header bound), `lz4f_decompress` 327,774 → 327,824, `xz_decompress` 7,023 → 7,052,
`xz_compress` 110,060 → 110,082, `zip` 253 → 312, `stream` 99 → 179, `zstd_compress` 173 → 193 and
`arena_reset` 119 → 124 (the audit's regression cells, each mutation-checked).
2.8.9 added `heap_growth.tcyr` (2 functions, 394 assertions: every public batch entry on a text and an
incompressible input, one warm-up call then 16 more with no `alloc_used()` growth and identical results;
it failed exactly the 24 DEFLATE-family entries before the fix) and grew `detect_error` 597 → 605
(INFO-B's `dst_cap = dict_len + n` boundary, both dictionary entries).
2.9.0 added `deflate_paths.tcyr` (29 assertions: guard-paged exact-cap inflate at levels 1 / 6 / 9, every
prefix of four streams, a distance × length grid, batch vs streaming, 300 hand-built long-code streams,
the single-code table clear, LZ77 epochs) and grew `output_cap` 27 → 57 (the gzip pair), `checksum`
214 → 216 (the Adler-32 SWAR differential) and `arena_reset` 124 → 130 (C-28).
2.9.1 grew `deflate_paths` 29 → 42 (T8 the 70-output identity table recorded from 2.9.0, T9 the fixed
path's buffer bound, T10 the distance-code table, T11 `bw_write` against a reference writer, T12 the
tree builder against 2.9.0's, T13 exact capacity for every level, zlib, gzip and the streaming
encoder).
2.9.2 added `bounded_work.tcyr` (2 functions, 22 assertions: W1 the xz encoder on zeros with a byte every
3,500 B within 4x text; W2 a 64-byte dst costs at most half a full encode for xz, zstd, bzip2 and Brotli,
and an exact-size dst still gets the same stream)
and grew `brotli_decompress` 4,555 → 4,556 (T12's IMTF budget at its worst index).
2.9.3 added `decoder_placement.tcyr` (5 functions, 296 assertions: every batch decoder (LZ4, LZ4F, gzip,
xz, bzip2, zstd, Brotli) and every streaming decoder (deflate, zlib, gzip, LZ4F) over 128 streams with
the input and the output flush against PROT_NONE pages: exact capacity and one byte short, sampled
prefixes, chunked streaming writes each placed, 16 corruptions of each stream; six injected over-reads
and over-writes each fault it) and grew `lz4f_decompress` 327,824 → 327,907 (frame streams and
skippable frames batch and streaming, trailing bytes, per-frame history, checksum, content size and
block maximum, a block ending on a match, 17 MiB of raw blocks; 13 mutants each fail it) and
`lz4_decompress` 2 → 7 (a block's end).
2.9.4 grew `checksum` 216 → 221 (the SSSE3 probe against CPUID, the kernel forced on against SWAR at every
block count 1..173 and across NMAX, the 2.9.0 differential with SWAR forced and with the probed path; it
also runs in the `-D SANKOCH_NO_SIMD` build and under `qemu-aarch64`, 220 each, in CI) and `arena_reset`
130 → 131 (C-42's predicate over its cases).
2.9.5 added `deflate_stream.tcyr` (14 functions, 1,454 assertions: a stored block after the fast phase,
batch vs streaming at every limit near the end, drain mode for all three formats and every feeding
pattern, a full ring, gzip members with bad CRC-32 / ISIZE, 18 MiB, the ring against a guard page,
duplex RFC 7692 on one thread, interleaved decoders and encoders, the block pool; eight mutants each fail
it) and grew `heap_growth` 394 → 401 (every streaming family through an arena, zero growth; plain-init
cycles keep only their contexts), `arena_reset` 131 → 137 (the pools in the inventory, a pre-reset
context drops its blocks, the macOS reserve cell; the Linux-only brk cells give 135 on macOS) and
`lz4f_compress` (two encoders and a decoder interleaved). The suites now run natively on macOS arm64 and
aarch64 Linux (all 36 pass on an M5 Pro and a Pi 4).
2.9.6 grew `brotli_compress` 77 → 85 (E10: qualities 10 and 11 never larger than 9 on every generated
kind at three sizes, smaller on text and counters and on records at 11, and the hash restore on
three-block text; E11: the second path per position on seven-line records; E6's ring and E8's
workspace fault at 11), `bounded_work` 22 → 27 (W3: the optimal parse's work on sparse zeros at most
1.4x text) and `arena_reset` 137 → 139 (the optimal parse's workspace in the reset inventory).
2.9.7 grew `brotli_compress` 85 → 115 (E12: never longer than unsplit at qualities 4-9 over 36 pairs;
forced splits round-trip on every kind at 4-11 and reach all three categories; a crafted order switches
by every type code; the split's and each category's counted bits equal what the writer writes; E8's
fourth allocation), `bounded_work` 27 → 31 (W4: 64 literal kinds at most 2.5x text at 9 and 11) and
`arena_reset` 139 → 141 (the splitting workspace in the inventory; 139 on macOS). Nine mutants each fail
a cell; one (the split cost without the type codes) fails only the cost identities.
2.9.8 grew `brotli_compress` 115 → 130 (E13: every match the dictionary scan records at every position
of English expands through the decoder to exactly the input, all six kinds of transform seen; the
dictionary makes English smaller from quality 4 and changes nothing below; a dictionary failing its
self-check is never referenced; references past a 24-bit window round-trip) and `arena_reset`
141 → 142 (the index flag in the inventory). Ten mutants each fail a cell.
2.9.9 grew `zstd_compress` 193 → 196 (an input encodes the same whatever was encoded before it, at
levels 1 / 3 / 5 / 7 / 9; a new frame sees no bucket of the last; the journal returns every bucket),
`xz_compress` 110,082 → 110,100 (random stored as uncompressed chunks, growing by headers only; text and
random in three layouts with the chunk rules after a raw chunk checked and round-tripped, including the
inputs that need a short rep and a long rep rewritten) and `deflate_compress` 363,657 → 363,658 (the
3,000 adversarial headers priced to exactly the bits the emit writes). Eight mutants each fail a cell.
2.9.10 added `cost.tcyr` (9 functions, 88 assertions: T1 formats and windows taken and refused, `_via`,
the stated memory, an allocation fault; T2 arguments; T3 the closed-form codes against zstd's and
DEFLATE's own tables and the Q16 log2; T4 a context that costs candidates commits what a shadow that
never does commits, in four formats and windows; T5 commit == block, a long commit its pieces; T6 reset;
T7 every step of every parse real in 256-byte and 1 KiB windows, repeats, continuations, the window,
zstd's repeat offset; T8 accuracy against `zstd -9` / `zlib -9` on five kinds, the records miss held in
place; T9 no allocation after init). T7's path check failed the first cut (13 bad steps), which T4's
consistency cells had passed.
2.9.12 grew `checksum` 221 → 222 on x86_64 (the PMULL probe's expectation) and to 225 on aarch64 with
PMULL (`test_crc32_arm3`: three chains and one against the table at every alignment around one to thirteen
groups, chunked updates across groups); the probes expect NEON on aarch64 Linux and macOS. Natively on a
Pi 4 (222) and an M5 Pro (225), under qemu-aarch64 (225; 221 in the no-SIMD build). Three mutants each
fail three cells.
2.9.11 grew `deflate_paths` 42 → 49 (T14: with the epoch limit lowered to 256 KiB every encoder
renormalizes and a run of batch calls clears, and every output equals the default limit's; the
renormalization's entries; an encoder context under 400,000 B). Four mutants each fail a cell.
2.9.13 added `tar.tcyr` (8 functions, 180 assertions, the cursor's first suite of its own; archives
built block by block: T1 ustar and v7 entries, `tar_read` in pieces; T2 the gzip cursor against the
in-memory one at every read size, skips, two members split mid-file; T3 PAX and GNU long names; T4
the guards on both cursors, sticky errors; T5 a gzip cursor's failures and `max_total` to the byte;
T6 the 1 MiB record cap; T7 memory flat from one entry to 33.5 MiB, 2,000 'g' records and 2,000 long
names, a failed walk's decoder given back; T8 `_via`, nothing from the process heap). Ten mutants each
fail a cell. `oom_matrix` op 21 walks the `.tar.gz` with the gzip cursor too (still 5 verdicts).
2.9.14 grew `lz4f_decompress` 327,907 → 328,007 (the legacy frame's rules batch and streaming at three
chunkings, the 8 MiB block limit, the streaming buffer's growth), `checksum` 222 → 243 (246 on aarch64
with PMULL: SHA-256 against the FIPS examples and `hashlib` at every block-boundary length, split and
uneven updates), `xz_decompress` 7,052 → 7,080 (SHA-256 checks, a reserved check ID refused, `.lzma`
with and without the end marker, known sizes, dictionaries, header errors, an unfinished range decoder)
and `decoder_placement` 296 → 299 (a legacy stream placed). Every non-equivalent mutant of the new code
fails a cell (22 in all).
2.9.15 grew `deflate_paths` 49 → 56 (T15: the used-symbol forms against the full-alphabet forms on
3,000 table pairs, the header plan against a copy of 2.9.14's pass; T16: 1,200 small-block outputs
against a hash recorded from 2.9.14), `brotli_compress` 130 → 155 (E14: smoothed codes never dearer and
all read back; the hash journal exact; the pruned dictionary scan against the full one at every
position of English; the clusterer against a copy of 2.9.14's, ties included; the copy-code boundaries;
the offer pre-check, the literal snapshot, the flat pass and the larger pool each against its seam) and
`arena_reset` 142 → 143 (the literal pool). 11 of 13 DEFLATE and 17 of 18 Brotli mutants fail a cell (the
rest equivalent, or the clusterer's tie rule, never deciding a clustering in the tied sets).
`bounded_work` W4's budget 2.5x → 3.5x (the larger literal model at 9; 3.16x measured).
2.9.16 added `zstd_decompress.tcyr` (2 functions, 12 assertions: Repeat after Predefined, RLE and
FSE_Compressed tables and in a first block; a content size not met, the all-ones size read as unknown
and a 2^63 size refused; a wrong checksum; `zstd --check` frames at 13 lengths from 0 to 100, each
refused with a checksum bit flipped; all against `zstd -d` 1.6.0) and grew
`deflate_stream` 1,454 → 1,467 (the ring's limits, the give-back), `arena_reset` 143 → 157 (an unlocked
`crc32` during a detected reset, concurrent first uses of the three CRC tables, a suspended dynamic
header across `alloc_reset()`, the Predefined tables warmed and in the inventory; 155 on macOS), `tar` 180 → 189
(old-GNU and v7 bytes at 345), `deflate_paths` 56 → 74 (the public bit-stream helpers),
`brotli_compress` 155 → 157 (context maps never dearer with smoothing) and `zip` 311 → 315 (three
accessors). Every test of a fix fails against a mutant of it (the dossier's table; K2, equivalent
under the first all-locked draft, is caught once the fast path makes publication order observable).
`oom_matrix`'s floor 695 → 651 (three slabs gone from every DEFLATE decode, a v7 prefix copy).
2.9.17 grew `zstd_decompress` 12 → 67 (D3 frames: the previous frame, a Dictionary_ID, the reserved
bit, windows, bytes after the last frame, skippable frames, Block_Maximum_Size, a match past the
window; D4 blocks: Number_of_Sequences 0 in both forms, reserved mode bits, sequence bitstreams that
leave bits or read past their start, Huffman weights and streams; D5 errors and limits: a full dst,
the capped and ratio-capped forms, 17 MiB past the default ceiling, `zstd_content_size`'s overflow),
`zstd_compress` 196 → 199 (the epoch after an OOM, the journal against a full copy at every level),
`oom_matrix` 5 → 7 (a Huffman-literal zstd stream in op 18), `heap_growth` 401 → 406 (200 frames of
Predefined and RLE tables) and `tar` 189 → 198 (T9: a `.tar.zst` with no content size). 19 decoder
rules each fail a cell when removed (two are backed by another rule, recorded as equivalent).
2.10.8 grew `zstd_decompress` 87 → 89 (D8: raw and RLE blocks, raw and RLE literals, 1 to 40 bytes each, at every
alignment of input and output, 10,240 frames; five planted faults each fail it, three of them nothing else in the suite).
Every suite passes in the poison mode too: `cost`, the one that did not, gave its BC1 test data too small a buffer. CI runs
all 41 a second time in cyrius's optimized build.
2.10.6 gives `arena_reset` 10 rows that need `CYRIUS_POISON`: 173 with the flag, 163 without it as before (a CI step runs it so).
With the flag every other suite passed too but `cost`, whose test data `_ct_stream` wrote past the end of its own buffer (repaired at 2.10.8).
2.10.5 forces the Adler-32 switch in `checksum` where the build holds no kernel too: 242 → 243 on riscv64 and in the no-SIMD
build; x86_64 keeps its 243, aarch64 with PMULL its 246. Red on 2.10.4's source on riscv64 and cx. All 41 suites and all
12 fuzz harnesses pass for riscv64 under qemu, and `checksum`, `concurrent_codecs`, `arena_reset` and the eleven programs
that map their own guard page on an Orange Pi RV2. On the Orange Pi `bounded_work` fails one row: its W4 (Brotli 9 on 64
literal kinds) costs 4.1x text there (about 2.8x under qemu, where it passes), and 3.5x is allowed. That is speed, not a
wrong answer. The ceiling was measured on x86_64 (3.0x to 3.2x) alone: a Raspberry Pi 4 (3.8x) and an Apple M5 Pro (3.7x)
are over it as well, with 2.10.4's source too. It stays as it is, and CI runs the suite on x86_64 alone. The file takes
268 s on the Orange Pi.
2.10.4 added `concurrent_codecs.tcyr` (3 functions, 33 assertions: four threads in all nine formats with warm tables
and with tables dropped before each round, and in zlib / gzip contexts, each result the bytes one thread makes alone; it
builds for AGNOS, where 2.10.3's bundle fails it, and a call that never returns ends it as a failure after 30 s).
2.10.3 added `alloc_scope.tcyr` (7 functions, 1,040 assertions: every codec, the streaming contexts and the
containers in cyrius's step loop, with the caller's own memory planted and checked, and six contexts opened before
the loop and fed a step at a time; in a file of its own, since `alloc_push` is refused once a thread has started) and grew `zip` 513 → 747 (the end record, a prefix's
directory, the member count, the Unicode Path field, bit 11), `tar` 478 → 852 (T19 malformed PAX, T20 the
zero block, T21 short inputs, T22 the bzip2 magic), `zstd_decompress` 74 → 87 (D7) and `bounded_work` 61 → 65
(W8). Every suite was run against 2.10.2's source (red) and against mutants of its fix.
2.10.0 grew `detect_error` 676 → 803 (the NULL census: 124 public calls), `tar` 317 → 421 (T14 on both
case rules, T15 sparse members, T16 a volume label), `zip` 506 → 513, `gzip_decompress` 1,263 → 1,313
(gzip 1.15's eleven tails at every split), `zstd_decompress` 67 → 74 (D6), `bounded_work` 57 → 61 (W7's
run chains), `heap_growth` 406 → 432 (bzip2's rising sizes and levels) and `arena_reset` 160 → 163 (the
xz memo block). 28 mutants: 27 killed, one equivalent (the CHANGELOG). 2.10.1 grew `tar` 421 → 478 (T17 the capped
open over every envelope, T18 the size an `.xz` declares and what an open holds), `output_cap` 57 → 81 (xz and bzip2)
and `detect_error` 803 → 808. 11 mutants, all killed.
2.9.22 grew `xz_decompress` 7,166 → 7,204 (the chain vectors regenerated to `xz -dc`'s verdicts and
bytes; the 39 `xz`-made filter streams under `tests/data/xz/filters`, each at exact capacity against a
guard page, one byte short refused, the dispatch agreeing) and `detect_error` 671 → 676 (the xz, bzip2
and zstd encoders' and `stream_write`'s arguments). 31 mutants: 29 killed, two equivalent (the CHANGELOG).
`xz_decompress.tcyr` reads `tests/data/xz/filters/` at runtime, so run it from the repo root too.
2.9.21 grew `brotli_decompress` 4,556 → 4,628 (the caps, the dictionary's length, IMTF runs in T12's
differential, T13's one-symbol context maps, three crafted manifest rows), `brotli_compress` 157 → 165
(E15: the split workspace without splitting, quality 9's allocations faulted, a declined candidate),
`detect_error` 667 → 671 (the dispatch's NULL buffers), `cost` 88 → 90 (T11 the provisional bound) and
`bounded_work` 50 → 57 (W7 the chained one-symbol maps). 14 mutants, all caught.
2.9.20 grew `xz_decompress` 7,080 → 7,166 (41 vectors judged by `xz -dc` 5.8.5: padding before and
alone, non-minimal integers, reserved check IDs with no block, BCJ / Delta chains and 15 built ones, the
CRC-32 Index collision, LZMA2 at five lc / lp / pb over a dirty table, a property change without a
dictionary reset, an odd-offset stream, `.lzma` at lp = 4; the reset's exact slots), `xz_compress`
110,100 → 110,126 (exact capacity on random, mixed and text input; four outputs' bytes pinned),
`bzip2_decompress` 6,512 → 6,571 (30 vectors judged by `bzip2 -dc` 1.0.8 and Python's bz2; the ratio cap
across two streams; the randomisation mask; the vector by level), `bzip2_compress` 151,060 → 151,067 (the
working set; runs of four), `stream` 179 → 290 (every routed format through the buffered mode at 300 KB;
the growth's OOM; the formats against `decompress`; close and reopen), `bounded_work` 31 → 50 (W1 at six
spacings, W5 the xz reset, W6 the bzip2 MTF), `decoder_placement` 303 → 308 (multi-block and two-stream
bzip2), `arena_reset` 157 → 160 (`lzma_decompress`); `oom_matrix` 26 → 28 operations, 705 allocations
faulted. 40 mutants: 39 caught, one equivalent (A4-14's position base).
2.9.19 grew `gzip_decompress` 1,220 → 1,263 (a member reaching into the one before, through the
per-symbol path and the fast phase; bytes after the last member, split at a `1f` with FHCRC; the
whole-stream ceiling), `deflate_decompress` 2,545 → 2,946 (the dictionary's arguments; the stream end's
exact count; `deflate_decompress_consumed`), `zlib_decompress` 1,316 → 1,327 (a dictionary without
FDICT, the buffer reused after init), `detect_error` 621 → 667 (the encoder constructors and the
dictionary init under OOM, the encode arguments, an INT64_MAX capacity, the level map), `deflate_paths`
74 → 88 (T8's 27 re-recorded rows; T17 the bounds and stored blocks; T18 guarded exact capacity; T19 a
`_via` encoder across a reset; T20 Kraft sums; T21 a stored block at a lazy parse's waiting match),
`decoder_placement` 299 → 303 (T3d drain mode), `lz4_decompress` 7 → 17 (the ceiling; the word copies
at every offset and length), `lz4f_decompress` 328,007 → 328,021 (content size 0; growth under OOM)
and `lz4f_compress` 3,011,474 → 3,011,492 (exact capacity and the bounds; the arguments; the end
conditions); `oom_matrix` 24 → 26 operations, 691 allocations faulted. 58 of 62 mutants caught (two
equivalent, two 2.9.16's give-back, caught by `deflate_stream`).
2.9.18 grew `tar` 198 → 317 (T10 PAX globals and A7-2's shape; T11 base-256, signed checksums, type
`7`, dumpdirs; T12 drive names; T13 a PAX copy under every allocation failure, both cursors; T14 the
ledger under 8,192 chosen FNV collisions, and case; T15 `tar_close` and failed opens; T16 LZ4,
legacy and skippable-led archives through `tar_open_auto`), `zip` 315 → 506 (17 MiB members in every
method, forged sizes, overlaps and directory order, prefixes and trailing bytes with Zip64, local
mismatches, sentinel values, version needed and flags, the 4 GiB stream limit, the streamed bound, an
arena writer streaming, the ledger flood, case and drive names) and `detect_error` 605 → 621 (LZ4 and
skippable detection, the decoder constructors' pooled blocks). Every new rule fails a cell when
removed; the end record's Zip64 at exactly 0xFFFFFFFF needs a 4 GiB archive (by inspection), one
mutant was equivalent and two checks the mutants showed redundant were removed (the CHANGELOG).
`brotli_decompress.tcyr` reads `tests/data/brotli/` at runtime, so run it from the repo root.

| Suite group                                   | Functions | Assertions |
|-----------------------------------------------|----------:|-----------:|
| `tests/tcyr/*.tcyr` (40 suites)               |       614 |  4,161,001 |
| `tests/tcyr/git_object.tcyr`                  |        10 |    346,583 |
| **Total** (41 runnable suites)                |   **624** | **4,507,584** |

(2.10.2 was 600 functions and 4,505,884 assertions: this table had missed 2.10.1's four functions and 86.)

⚠ **Counting basis (corrected at 2.7.12).** Sum only the summary lines carrying a
`(N total)` suffix — one per runnable suite (36 at 2.9.5). The runner
then prints its own `N passed, 0 failed` line, which counts **files** (the
suites plus `_harness.tcyr`), not assertions; folding it into the sum is what
made every figure through 2.7.11 read **25 high** (`4,495,243` for a true
`4,495,218`). This is the mirror of the error the 2.7.9 sweep fixed, where the
same tally ran 21 *low* by dropping a suite whose line omits the suffix.

Split suites: `checksum`, `lz4_{compress,decompress}`,
`lz4f_{compress,decompress}`, `deflate_{compress,decompress}`,
`zlib_{compress,decompress}`, `gzip_{compress,decompress}`,
`xz_{compress,decompress}`, `bzip2_{compress,decompress}`,
**`zstd_compress`** (2.5.5 store / RLE / Huffman / LZ77+FSE + 2.5.6 FSE literal
weights / repeat offsets / level knob / **malformed-input decode-survival** [the
34-byte raw-overflow repro + truncations] + **2.5.8 priced parse** [
`test_zc_lazy_beats_greedy` — the lazy levels may never lose to greedy level 1 on
ascending-integer text, which 2.5.7 fails 35,710 B vs 21,337 B — and
`test_zc_record_parse` on drifting-offset records]; zstd reference-`zstd -d` interop
is `scripts/zstd-encode-smoke.sh` (15 cases, incl. the 2.5.8 `hjsonrec` / `hasc`
fixtures), and decode robustness is fuzzed by `fuzz/fuzz_zstd.fcyr`), `stream`, `detect_error`, **`ratio_cap`** (2.4.5
batch + 2.4.6 streaming + 2.5.3 xz/bzip2 — 26 tests, 98 assertions), and **`zip`**
(2.6.0 → 2.6.4 — **26 tests / 206 assertions**: round-trip, empty archive/member, all six
zip-slip shapes, ratio cap, CRC-32 on a flipped *stored* byte, malformed/truncated input,
index bounds, writer overrun, Zip64 read+write, streaming write, per-entry metadata; plus
the 2.6.4 P(-1) adversarial set — byte-built hostile Zip64-overflow archives (42/98-byte),
the streaming-abandon deadlock paths, mid-stream-add rejection, cross-entry symlink escape,
and long-name refusal; reference `unzip` / bsdtar / Python `zipfile` parity is
`scripts/zip-smoke.sh`). Run one
with `cyrius test tests/tcyr/<name>.tcyr`, or all with bare `cyrius test`.

> **Counting correction (2.5.8)**: totals through 2.5.7 were tallied with a pattern that
> silently dropped one suite (the only one whose summary line omits the `(N total)`
> suffix), so every historical figure in this row was **21 assertions low**. The 2.5.7
> total was really 4,484,010, not 4,483,989. Figures from 2.5.8 onward are the full tally
> across all 21 suite runs.

The assertion total is heavily inflated by per-byte content-loop checks on streaming round-trips (a single 128 KB round-trip contributes 131,072 assertions through one `while (i < N) assert(load8(d+i) == load8(s+i))` loop). Read as a coverage-**density** number, not a coverage-**breadth** number. See [`guides/cyrius-usage.md`](../guides/cyrius-usage.md#what-assertions-means-here-and-why-the-number-is-so-large) for the full explanation.

## Fuzz totals

Since 2.8.6 every harness ends `return assert_summary();` and clamps a nonzero exit to 1 (before, five
returned 0 on a failed check, and 256 failures would have exited 0), so CI fails on a check, not only
on a crash or the 60 s timeout.

2.9.5: the guard helpers map with `MAP_PRIVATE | MAP_ANONYMOUS` at 64 KiB granularity (a multiple of
every page size), so every harness runs natively on macOS arm64 and aarch64 Linux too; all ten pass on
an M5 Pro and a Pi 4 (the Pi's slowest, `fuzz_zstd`, 167 s, past CI's 60 s x86 budget).

2.10.8: CI runs every harness a second time in cyrius's optimized build. `fuzz_deflate`'s interleaved work no longer
reads memory before its input buffer, so a run is the same every time.

- **82,594 iterations** across **12 files**: 2.9.22's 20,000 BCJ / Delta filter runs in `fuzz_xz` (random or instruction-dense bytes through every filter at an aligned start offset, against a guard page, each run twice for the same bytes), 2.9.21's two `fuzz_brotli` seeds (one-symbol context maps), 2.9.20's 2,000 xz block headers rewritten under a recomputed CRC (each also behind leading zeros) and the randomised bit in half of `fuzz_bzip2`'s corruptions, 2.9.19's 150 drain-mode decodes placed on both sides and 120 dictionary streams interleaved with batch work in `fuzz_deflate` (and `fuzz_lz4`'s frames re-wrapped with content sizes, dictionary ids and linked blocks), 2.9.18's 1,500 placed tar walks and 400 framed, placed ZIP archives, 2.9.17's 300 zstd frame streams with known verdicts, 2.9.14's 1,500 `.lzma` / SHA-256 streams in `fuzz_xz`, 2.9.13's `fuzz_tar` (6,000 walks), 2.9.10's `fuzz_cost` (24,000 operations), 2.9.4's `fuzz_adler32` (5,000) and the 8,609 across 42 harness functions in the six
  pre-2.8.0 files (per-file as they were then: xz 1,000 · deflate 2,109 · bzip2 900 · zip 1,620 · lz4 1,300 · zstd 1,680;
  `fuzz_xz_truncate` and `fuzz_xz_truncate_sweep` share one printed line, and `fuzz_z_roundtrip` prints two),
  plus 2.8.0's `fuzz_brotli` at 5,013, 2.8.4's `fuzz_brotli_enc` at 2,000 and 2.8.5's `fuzz_crc32` at 6,000.
  **2.9.3 placed the decoders against PROT_NONE guard pages** (input and output ends, 64 guard bytes
  before the output): `fuzz_xz`, `fuzz_bzip2` and `fuzz_zstd` place every decode (`_fg_decode`, output
  copied back so each check is unchanged); `fuzz_lz4` gained 600 placed LZ4F frame streams and
  `fuzz_deflate` 300 placed streaming decodes, so with `fuzz_brotli` and `fuzz_brotli_enc` every decoder
  is placed:
  - `fuzz/fuzz_tar.fcyr`: 7,500 (2.9.18: 1,500 walks of input placed against a guard page; 2.9.13 — 3,000 random valid archives (files, directories, symlinks, the ustar prefix, PAX 'x' / 'g', GNU 'L' / 'K') mutated by byte flips with and without the checksum refitted, hostile size fields and cuts, walked by the in-memory and the gzip cursor in lockstep with random read sizes and skips, half as two gzip members split at a random byte; 3,000 mutated streams against `gzip_decompress` + `tar_open`, or failing where it fails. The only allowed differences are ADR 0011's two. ~3 s; six mutants each fail it)
  - `fuzz/fuzz_cost.fcyr`: 24,000 (2.9.10 — the rate estimate: 80 sessions of 300 operations, zstd or DEFLATE with windows from 256 B, six byte distributions; every cost non-negative and the same twice, every step of every parse real, a commit equal to its block call, and a shadow context that never costs a candidate committing the same (no trace); long commits and resets; ~7 s. It fails the first cut's window bound on two checks)
  - `fuzz/fuzz_adler32.fcyr`: 5,000 (2.9.12: on aarch64 Linux and macOS the NEON kernel against SWAR, run under qemu-aarch64 in CI (~30 s there) and natively on a Pi 4 and an M5 Pro; 2.9.4 — the SSSE3 kernel against the SWAR core: 3,000 buffers of 0..4 KiB or up to 1 MiB at any offset in seven distributions (0xFF the lane bound), 2,000 of them again through `adler32_update` in random chunks of 1..20,000; forced on only where CPUID has SSSE3; ~9 s under load)
  - `fuzz/fuzz_crc32.fcyr`: 6,000 (2.9.12: on aarch64 with PMULL every other case runs the three CRC32X chains, the rest one; 2.9.4: on aarch64 it compares CRC32X with the table, and CI runs it under `qemu-aarch64`; 2.8.5 — the PCLMULQDQ fold against the slice-by-8 table: 3,000 random buffers (seven distributions, any offset, up to 1 MiB, random 32-bit registers), 2,000 random `crc32_update` chunkings, 1,000 single-bit flips; the fold forced on only where CPUID has it; ~5 s; ends `return assert_summary();`)
  - `fuzz/fuzz_brotli_enc.fcyr`: 2,000 (2.8.4 — encodes of eight generators, 0..4,096 B and one in ten up to 300,000 B, at random qualities 0..11; src and dst guard-paged, dst at exactly the bound; every stream decoded exactly; every 7th re-encoded into a random shorter cap (ERR_BUFFER_TOO_SMALL) and at the exact length (same bytes); every 11th through the `compress_level` / `decompress` dispatch; ends `return assert_summary();`; ~12 s; 2.9.6: qualities 10 and 11 on a quarter of the large inputs, ~16 s on x86_64, 145 s on the Pi; 2.9.7: every block split forced on one input in five, ~13 s on x86_64, 125 s on the Pi; 2.9.8: an English-words generator, ~17 s on x86_64, 164 s on the Pi; 2.9.15: ~19 s on x86_64 with the flat-priced candidate)
  - `fuzz/fuzz_brotli.fcyr`: 5,015 (2.8.0 — 13 seeds decoded to their manifest CRC-32 (15 since 2.9.21: one-symbol context maps, chained and run-length) + 1,500 random + 2,000 seed mutations + 750 truncations + 750 splices; src flush against a PROT_NONE page on every decode, and accepted inputs re-decoded at exact cap into a guard-paged dst; ~0.2 s)
  - `fuzz/fuzz_lz4.fcyr`: 1,300 (round-trip 500 + malformed 200 + **2.9.3: 600 LZ4F frame streams**, 1-4 frames and skippable frames from both encoders at every block maximum (since 2.9.14 legacy frames of 0-3 `lz4_compress` blocks among them, before the first LZ4F frame), intact / mutated / cut / with trailing junk, batch and streaming in random writes, each placed; the two must agree; the arena is rewound before each context)
  - `fuzz/fuzz_deflate.fcyr`: 2,379 (2.9.19: 150 drain-mode decodes placed on both sides + 120 dictionary streams interleaved with batch work; deflate batch 340 + zlib 160 + gzip 160 + 4 streaming variants 204 + tree-shape 55 + skewed-freq 30 + ratio-cap 240 + ratio-cap malformed 100 + streaming ratio-cap 240 + streaming malformed 100 + **2.7.9 sync-flush round-trips 36** [random flush points and context resets, levels 1/6/9] **+ RFC 7692 framing 24** [per-message flush, trailer stripped and re-appended, replayed through one never-terminated decoder ctx with `deflate_dec_produced` asserted per frame] + output-cap crossover 120 + **2.9.3: 300 placed streaming deflate / zlib / gzip decodes** with gzip batch, each write's chunk and the output flush against guard pages: exact, one byte short, mutated, cut; this line read 1,689 through 2.9.2, missing the output-cap 120)
  - `fuzz/fuzz_xz.fcyr`: 24,500 (random-input 300 + corruption 200 + encode→decode round-trip 300 + ratio-cap 100 + **truncation 100 + an exhaustive prefix sweep of the fixture**, 2.5.10 L-5 — the class that reaches the M-5 check-field OOB site; **2.9.14: 1,500 `.lzma` (size unknown; size known, no end marker) and `xz -C sha256` streams changed or cut, placed, and a prefix sweep of each**: every cut refused, and a SHA-256-checked stream that decodes decodes to its text; **2.9.20: 2,000 block headers rewritten under a recomputed CRC (filter chains, integers), each also behind leading zeros**: a header that decodes gives the fixture's bytes, and zeros before a stream are refused; **2.9.22: 20,000 BCJ / Delta filter runs** against a guard page, each repeated on the same bytes)
  - `fuzz/fuzz_bzip2.fcyr`: 900 (random-input 300 + corruption 200 + encode→decode round-trip 300 + **ratio-cap 100**; 2.9.20: half the corruptions with the randomised bit set)
  - `fuzz/fuzz_zstd.fcyr`: 1,980 (2.9.17 — 300 frame streams: 1-4 frames at random levels between skippable frames, decoded to the inputs joined, a dst one short `BUFFER_TOO_SMALL`, the cap at and under the output, junk after the last frame `CORRUPT_DATA`, the reserved bit and a Dictionary_ID `UNSUPPORTED_FORMAT`; every fuzzed decode returns a length or a `SANKOCH_ERR_*` code; 2.5.6 — decode-survival on random input 400 + encode→decode round-trip across 5 distributions 600 + corruption of valid streams 150; found the decoder-hardening SIGSEGVs; **2.7.3 — +500 DP-optimal-parse (levels 7–9) round-trips**, each distribution × level; **+30 cross-block round-trips** — 20 L6 greedy + 10 L9 optimal — 2.7.4; **2.7.5 restored the L9 half 3 → 10 calls** after the chain-cutoff cut L9 record cost ~2.6 s → ~1.1 s per 2-block input)
  - `fuzz/fuzz_zip.fcyr`: 2,020 (2.9.18: 400 framed, placed archives; **2.6.4** — random 300 + truncation prefix-sweep 120 + corruption 300 + hostile-field 300 [incl. Zip64 injection] + writer round-trip 200 + streaming round-trip 200 + Zip64 hostile-offset 200; reliably SIGSEGV'd the pre-fix i64-overflow path, green post-fix — doubles as the overflow-class regression gate)

## Dist bundles

| Bundle                       | Lines | Role |
|------------------------------|------:|------|
| `dist/sankoch.cyr`           | 30,905 | Full library — LZ4 / LZ4F / DEFLATE / zlib / gzip / xz (BCJ / Delta decoded, 2.9.22) / bzip2 de/compress + `.lzma` decode (2.9.14) + zstd de/compress (encode 2.5.5, competitive 2.5.6–2.5.8) + **Brotli de/compress (decode 2.8.0, encode 2.8.4 — the encoder is in this bundle only)** + tar cursor + the PKZIP container (every method, 2.6.x), batch + streaming, + ratio-capped decompress (DEFLATE family batch + streaming; xz + bzip2 batch, 2.5.3; zstd, 2.9.17) + **the rate estimate (`sankoch_cost_*`, 2.9.10; this bundle only)** |
| `dist/sankoch-core.cyr`      |    525 | **[lib.core]** kernel-safe LZ4 block + LZ4F frame-stream batch decompress only (types + xxhash32 + lz4_decode; frame streams and skippable frames since 2.9.3, legacy frames since 2.9.14); no alloc / syscalls / mutex (AGNOS initrd) |
| `dist/sankoch-zlib.cyr`      |  8,655 | **[lib.zlib]** (2.4.9) — DEFLATE/zlib only (`zlib_compress`/`zlib_decompress`, the `zlib_enc_*` / `zlib_dec_*` streaming contexts + closure); drops LZ4/gzip/xz/bzip2/zstd/tar and the `stream_*` dispatch. Keeps the initialised-global footprint low so a consumer stays under its `max 1024 globals` budget while tracking current sankoch (sit's git read path / thoth's git producer). Runtime helpers via the extracted `src/runtime.cyr` |
| `dist/sankoch-gzip.cyr`      |  8,871 | **[lib.gzip]** (2.5.1) — gzip/DEFLATE decode and encode closure + CRC-32 (the zlib profile with the gzip envelope) |
| `dist/sankoch-xz.cyr`        |  5,596 | **[lib.xz]** (2.5.1) — `.xz` (LZMA2) decode and encode (lz77: the encoder's 3-byte hash) + CRC-32 / CRC-64 / SHA-256 (2.9.14); `.lzma` decode (2.9.14); BCJ / Delta filter chains decoded (2.9.22); + `xz_decompress_with_ratio_cap` (2.5.3, self-contained closure) |
| `dist/sankoch-bzip2.cyr`     |  3,847 | **[lib.bzip2]** (2.5.1) — bzip2 decode and encode (BWT + Huffman + MTF) + CRC-32/BZIP2 + runtime; + `bzip2_decompress_with_ratio_cap` (2.5.3, self-contained closure) |
| `dist/sankoch-zstd.cyr`      |  4,017 | **[lib.zstd]** (2.5.1) — RFC-8878 zstd **de + compress** (decode 2.5.0, hardened 2.5.6; sovereign `zstd_compress` encoder 2.5.5, competitive 2.5.6–2.5.8 — now beats `zstd -3`, zstd's own default, on every fixture — with a 1..9 `zstd_compress_level`), own bit reader / FSE / Huffman; carries `runtime.cyr` since 2.5.9 for the API lock (M-12) and, since 2.5.10, for the `_sankoch_alloc` fault seam (L-5). Multi-frame `.zst` decode + `zstd_content_size` since 2.5.10 (M-2); zero per-call arena growth (M-9/M-10). agnova `base-system.tar.zst` + takumi zstd tarballs; the ZIP method-93 write path (2.6.x) |
| `dist/sankoch-zip.cyr`       |  9,788 | **[lib.zip]** (2.6.0) — PKZIP `.zip` container: in-memory reader + writer, methods 0 (store) / 8 (DEFLATE), CRC-verified, zip-slip guards, per-member ratio cap, 2.6.4 i64-overflow-safe Zip64 bounds. The DEFLATE closure + crc32 + `zip.cyr`; excludes `tar.cyr`. agnosai's `.agpkg` profile |
| `dist/sankoch-zipall.cyr`    | 17,919 | **[lib.zipall]** (2.6.1) — ZIP with EVERY method sankoch owns: 0 / 8 / 12 (bzip2) / 93 (zstd) / 95 (xz), read + write. Adds `zip_methods.cyr` + the xz/bzip2/zstd codecs to the `[lib.zip]` closure. Use `[lib.zip]` when only store + DEFLATE are needed — it is less than half the size |
| `dist/sankoch-tar.cyr`       | 18,560 | **[lib.tar]** (2.5.1) — sovereign tar cursor + every envelope `tar_open_auto` dispatches to (gzip / xz / bzip2 / zstd / LZ4, the last since 2.9.18); since 2.9.13 `_via` and `tar_open_gzip` (a `.tar.gz` through a drain decoder); the "extract any tarball" profile (takumi source tarballs, agnova rootfs) |
| `dist/sankoch-brotli.cyr`    |  2,274 | **[lib.brotli]** (2.8.0) — Brotli decode only: the `[embed]` dictionary module (2.8.3; a generated literal before) + types + dictionary geometry + `brotli.cyr` + runtime + `reset_brotli.cyr`. The only codec profile besides `woff` that carries the 122,784-byte dictionary |
| `dist/sankoch-woff.cyr`      | 10,427 | **[lib.woff]** (2.8.0) — web fonts: the `[lib.zlib]` closure + Brotli, so WOFF 1.0 and WOFF2 come from ONE bundle (one sankoch bundle per program). rekha's profile |

All zero deps. The nine bundles that carry `checksum.cyr` (all but core, zstd, brotli) carry the 2.8.5 PCLMULQDQ fold, since 2.9.4 the SSSE3 Adler-32 kernel and aarch64 CRC32X, and since 2.9.12 the NEON Adler-32 and the three CRC32X chains merged by PMULL; `#define SANKOCH_NO_SIMD` before including one drops the four vector routines (SSSE3 Adler-32, the PCLMULQDQ fold, NEON Adler-32, the PMULL merge). **12 bundles**, one per profile in `cyrius.cyml`; CI and release loop over `scripts/profile-link-gate.sh --list-profiles`, gate drift and tracking on every bundle, and run the link gate (link + run + `alloc_reset` survival + AGNOS reachability) against each.

## In-flight slots

**Open issue queue: 0.** 2.9.0 closed the three filings of 2026-10-28 and 2026-11-14 (mela; selah;
selah + chitra), archived with their resolutions; mela's second ask (bounded-memory inflate) shipped in
2.9.5 as the drain mode (`gzip_dec_init_drain`), with gzip's members, CRC-32 and ISIZE checked, and
2.9.13 put a tar walk over it in the library (`tar_open_gzip`), which mela had written for itself.

**2.8.0 shipped: a link failure that was hiding a memory-safety gap.** The filing reported that
profile bundles would not link. Making them link showed that 2.7.10's reset had never been complete:
- xz BT4 and zstd tables survived `alloc_reset()` and wrote into caller memory;
- unlocked builders had no guard;
- a canary could strand outside the region `alloc_reset()` zeroes;
- on AGNOS the reset was dead code.

**The lesson worth carrying: a gate that checks bytes proves currency, not function.** The dist gate
was green on unlinkable bundles for six releases. 2.8.0's own first link gate was then shown, by
mutation, to miss the AGNOS regression in 9 of 11 profiles. Every new gate in 2.8.0 now ships with a
mutant that fails it.

**2.8.3 (the cyrius W2 wave) found, and recorded for the closeout:** five of the seven fuzz harnesses
exit 0 on a failed assertion (only crashes and timeouts fail CI's fuzz step); the zstd optimal-parse
backtrack had almost no coverage (now pinned by two rows). Both closed at 2.8.6 (xz's parse was checked for the same shape: well covered).

**2.8.4 shipped: the Brotli encoder, on cyrius 6.7.10.** Every quality 0..11 decodes byte-exact
through `brotli -d` 1.2.0 and `brotli_decompress`; `compress(FORMAT_BROTLI)` encodes; the encoder is in
the full bundle only. Its ratio steps (static dictionary, block splitting, an optimal parse for
qualities 10–11, which equal 9 today) are pinned as 2.9.6–2.9.8; the encoder joined the
closeout P(-1) scope. The 2.8.3 closeout item about the raw-include suites' stray header lines was
fixed in passing.

**2.8.5 shipped: CRC-32 folds with PCLMULQDQ on x86_64**, 15–21× faster, bit-identical to the table
(which aarch64, `cx` and CPUs without the instruction keep). The fold is 67 instructions of machine code
whose bytes come from an assembler (`scripts/crc32-clmul-asm.sh --check`); it is in the closeout
P(-1) scope.

**GPU texture compression moved to mabda** (2026-10-13, [ADR 0004](../adr/0004-gpu-texture-compression-in-mabda.md)):
it is lossy and GPU-specific, and mabda owns the formats, loaders and capability masks. It is filed in
mabda (`docs/development/issues/2026-10-13-gpu-texture-compression-encoder.md` + a backlog line) for a
later date. sankoch supplies lossless primitives: KTX2 Zstandard / ZLIB supercompression, and since
2.9.10 a block's rate estimate for an RDO encoder (`sankoch_cost_*`, [ADR 0009](../adr/0009-block-rate-estimate.md)),
shipped on the maintainer's call before mabda filed the shape it needs (its issue still asks for one,
and can now point at the ADR).

**2.9.10 shipped: the rate estimate.** **The lesson worth carrying: a consistency check does not
prove a result is right.** The first cut passed every no-trace and commit-equals-block cell while a
walk in a small window followed a shared chain slot forward to the position itself and priced a "match"
with itself; a check of what each parse step claims (its distance, its bytes) found it. And an exact
refactor is proved by a fingerprint of every output, not by the suite: the cached tail parse went in
only once its fingerprint equalled the uncached one's.

**2.8.6 shipped: the 2.8.x-closeout P(-1) pass** ([dossier](../audit/2026-10-13-2.8.x-closeout.md)).
Six adversarial reviews plus reference differentials found 2 HIGH (the zip streaming writer called
through a byte offset; the API lock could be created twice) and 10 MEDIUM; both HIGHs and 9 MEDIUMs are
fixed, and each deferred finding has a 2.9.x release. **The lesson worth carrying: the codecs survived
direct attack; what they lacked was strictness and lifecycle discipline.** The LZ4F and xz decoders
accepted streams the references reject (found by reading the specs and liblzma against them, then
differentials), and the surface around the codecs (public builders, streaming finish, the lock itself)
was where the HIGH and most MEDIUM findings lived.

**2.8.7 shipped: `_bre_err` → `_bre_ovf`**, a top-level name the encoder shared with niyama, found by
cyrius 6.7.11's distlib census. **2.8.8 shipped: the cyrius 6.7.16 pin**, with no source change. Its
census of the full bundle's 1,036 top-level names and 223 enum members against every other 6.7.16
stdlib leaf found no second declarer, so no other name is shared the way `_bre_err` was.

**2.8.9 shipped: the repairs** placed ahead of 2.9.0 at the 2.8.8 review, none an API change. Batch
inflate and deflate keep their bit reader / writer on the stack (32 B per `zlib_decompress` and 40 B per
`zlib_compress` were kept forever before; sit's filing), and `heap_growth.tcyr` pins every batch entry
at zero growth. INFO-B is on the dictionary entries' comments and pinned; the `core_smoke` NUL is fixed
and both tripwire steps `cmp` its output; the link gate exits 77 where it cannot build AGNOS images; a
stale zstd comment and cyrlint's 8 false deferrals are reworded.

**2.9.0 shipped: the 2.9.x opener.** The cyrius 6.7.18 pin (verified alone first, no source change);
the three filings — `gzip_decompress_capped` / `gzip_dec_init_output_capped` (mela), LZ77 tables that
are never cleared per call (64 B compress 104 → 13.5 µs; selah), and a new batch inflate loop plus a
SWAR Adler-32 (`zlib_decompress` 6.8× on a 1080p screenshot, 9.5× on a photo, now 3.7× fdeflate there;
selah, chitra); the public names as 6.7.x types (⚠ the error codes are `SANKOCH_ERR_*`; the Huffman /
LZ77 primitives and `zstd_set_level` are private; `TAR_*` / `ZIP_*` are `const`; the predicates are
`bool`); and C-28. No compressed output changed. **The lesson worth carrying: in cyrius, where a loop's
variables live is most of its speed.** Five locals per function get registers and parameters never do
(architecture 007); shaping the inflate loop and the Adler-32 chunk around that was worth 20–25 % on
top of the algorithmic work. And the guard-page stress cells caught a fast-phase overread in review
that the round-trip suites did not.

**2.9.1 shipped: DEFLATE compression throughput**, output-identical: 1.6–2.0× at every level on text,
records, binaries and noisy image data (a 1 MiB level-6 text compress 58.5 → 34.8 ms CPU), from a
faster bit writer and an accumulator emitter, one collector call per run, a register-shaped chain walk,
the fixed path through the symbol buffer and a merge-sorted tree builder. The new identity cell (T8)
puts the byte-identity contract in CI. Its exact-capacity cell found a pre-existing silent truncation:
a stream one partial byte longer than `dst_cap` came back as a success without that byte (batch
DEFLATE / zlib / gzip, streaming levels 4–9), fixed in `bw_finish`. **The lesson worth carrying: a
cell that asks the boundary question directly (does exactly-full fit, does one-byte-short fail) found
what every round-trip suite since the bit writer's first version had missed.**

**2.9.2 shipped: bounded work per input byte**, output-identical. The xz encoder's interior-cut check
and its rep-match lengths are memoized per distance (C-29: zeros with a byte every 3.5 KB cost 9x the
time of text at 64 KiB, now 2.0–2.8x); the Brotli decoder's inverse move-to-front shifts the shorter
side, at most 127 bytes a step (C-30: the adversarial stream 4.6x faster, the worst map ~3x); and the
xz, zstd, bzip2 and Brotli encoders stop soon after dst is full, xz at its next window and the others at
their block's end (C-37, which named xz and zstd; bzip2 and Brotli did the same). `bounded_work.tcyr` holds the budgets. **The lesson worth
carrying: an O(n^2) hides behind a quick reject that only fails on typical data.** The xz check's
last-byte reject kept it off every corpus profile; near-uniform input passes it every time. The memo
that replaced the scan had to keep that reject, too: without it text paid up to 6.5 % more
instructions, which the cut's bench caught.

**2.9.3 shipped: LZ4F frame streams and decoder placement.** `lz4f_decompress` (the kernel-safe one
too, still alloc-free) and the streaming decoder read what `lz4 -d` reads: concatenated frames, each
decoded on its own, and skippable frames passed over; trailing bytes that are not a frame fail (C-43).
Raw and compressed blocks share one output rule (the streaming 16 MiB frame-wide cap on raw blocks is
gone). A new local differential, `scripts/lz4f-smoke.sh` (3,960 seeded cases through `lz4 -dc` 1.11.1
and through batch and three streaming chunkings), agrees on every frame-stream case. It also found two
pre-existing block-level differences: sankoch accepted a block that ends on a match, which `lz4 -d`
always rejects (now rejected), and a block breaking the format's other end conditions, which `lz4 -d`
rejects or accepts depending on which of its decode loops reaches the end (sankoch accepts; ADR 0005,
with offset 0, which the format calls corrupt and `lz4 -d` decodes as zeros). Every decoder now runs
against PROT_NONE guard pages in CI (`decoder_placement.tcyr`; the xz, bzip2, zstd fuzzers place every
decode; fuzz_deflate and fuzz_lz4 gained placed streaming sections). **The lesson worth carrying: an
agreement claim is as strong as the differential behind it.** 2.8.6's "accepts and rejects exactly
what `lz4 -d` does" was written from the spec and a few vectors; the first measured run found the
block-level gap within minutes, and that the reference's own accept set there is a property of its
build, not of the format.

**2.9.4 shipped: checksum dispatch.** Adler-32 on x86_64 runs an SSSE3 kernel (`psadbw`,
`pmaddubsw`): 1 MiB 1,031 → 85 µs, and `zlib_decompress` of a 1 MiB screenshot-like stream 1.68 →
0.78 ms, so Adler-32 is no longer most of a compressible PNG's inflate (selah's filing). AVX2 was
measured as not worth its gate (ADR 0007). CRC-32 on aarch64 uses CRC32X where Linux 4.11+ (asked with
uname(2), then `ID_AA64ISAR0_EL1`) or macOS says the CPU has it (ADR 0006), executed in CI under
`qemu-aarch64`. `-D SANKOCH_NO_SIMD` compiles every vector routine out for the AGNOS kernel (C-40),
and CI checks the image. Every asm block now comes whole from its source, and `simd-asm.sh --check`
finds each one byte for byte in a built binary (C-41). C-42's stranded-canary misfire under
`CYRIUS_POISON` is fixed by an exact test, proven by reading and a pure-function cell (no host). INFO-C
is closed, kept. **The lesson worth carrying: check the bytes where they run, not where they are
written.** 2.8.5's provenance stopped at the source file; the binary check is what shows the compiler
emitted each block unchanged and that `param_load` lands where the routine reads, on both arches.

**2.9.5 shipped: streaming contexts own their state** (ADR 0008). A context keeps its own tables and
every call takes the lock for itself, so an RFC 7692 connection's encoder and decoder are open together
on one thread and any number of connections interleave (C-11; AGNOS's no-op lock no longer lets two
contexts share tables). The DEFLATE / zlib / gzip decoders gain a drain mode over a 96 KiB ring (mela's
bounded-memory inflate, tested to 18 MiB with gzip's envelope checked); every streaming family has a
`_via` init; finished plain contexts pool their large blocks; and the streaming decoder runs the batch
inflate loop (alice29 6.1–6.6× fewer instructions; 73.0 → 8.8 ms on a Pi 4). The suites run natively
on macOS arm64 and the Pi, where 2.9.4's checksum claims were measured (CRC32X 74× / 25×). **The lesson
worth carrying: a per-context design multiplies whatever an init allocates by the number of inits.**
The new API's tests (arenas, interleaving) were green while the plain API, which existing consumers
call unchanged, kept 0.7 MB per encoder and 23 KB per decoder for good and ran 16–19 % slower on the
bench; the pool closed both, and only measuring the old API against the previous release showed it.
The same measurement found a table rebuilt on every call, hidden until 2.9.5 called it per write.

**2.9.6 shipped: the Brotli encoder's optimal parse.** Qualities 10 and 11 run google/brotli's Zopfli
shortest path on sankoch's bucket hash (match ladders swept once, a start queue, the distance cache per
start, priced by the code lengths of the block written just before), and each meta-block keeps the
smallest of quality 9's lazy parse and the optimal parses. Against `brotli -q 11` the gap closes from
+13.2 % to +3.0 % on an ELF binary and from +8.0 % to +4.2 % on source, and JSON is now 4.7 % smaller
than the reference. **The lesson worth carrying: a shortest path is only as good as what its nodes
remember.** With one cost per position the parse lost to the lazy parse on record data, by 15 %:
the farther copy that every later line repeats at short code 0 reached its node a little dearer and
was dropped with its ring. Keeping a second path per position (the cheapest with a different last
distance) fixed it; pricing by the written block's real code lengths, and measuring every candidate,
made the parse safe to ship where its estimate is wrong.

**2.9.7 shipped: the Brotli encoder's block splitting.** From quality 4 each category is split
greedily (google/brotli's `BlockSplitter`; at 10 and 11 also its block DP), coded with a code per type
or a context model per type (clustered into at most 256 codes), and written split only when that
costs fewer bits, counted exactly. No fixture is larger than 2.9.6 at any quality; quality 9 is at or
under `brotli -q 9` on every fixture but ELF (+0.4 %) and source (+0.1 %); at 11, json, records and
numbers beat the reference by 14-88 %, and what remains on text is the reference's dictionary (2.9.8).
**The lesson worth carrying: an exact-cost choice is only as exact as its count, and round trips
cannot see a wrong count.** A split cost that left out the type codes decoded perfectly and passed the
never-longer check on every test input; only an identity between what the chooser counts and what the
writer writes caught it. That identity is now a test, for every category.

**2.9.8 shipped: the Brotli encoder's static-dictionary references.** From quality 4 a copy may name
a dictionary word under its transforms; the matcher compares exact cores byte by byte and expands the
upper-cased ones with the decoder's own code, and E13 expands every match it records. Text shrinks
(alice29 -3.4 %, one meta-block of source -2.1 % at 11), nothing grows, and the reference's lead at 11
is down to 1.5-3.5 %. **The lesson worth carrying: an optimal parse priced by a model is only as
stable as that model.** Letting quality 9's parse (which the optimal parse is priced by) take a few
dictionary words moved json's quality 10 by 7.6 % for a 5-byte difference in the model's block; so
the model stays dictionary-free and the dictionary parse is a measured candidate instead.

**2.9.9 shipped: encoder polish.** zstd's 0.37 ms per call was memory traffic: a 512 KiB head-table
reset per frame and a 1 MiB snapshot / restore per block. An epoch base and a journal of replaced head
values remove both, output byte-identical (64 B at level 1: 392 → 9 µs). xz writes LZMA2 uncompressed
chunks for what LZMA cannot shrink, resetting its state after them as the next chunk declares.
**The lesson worth carrying: a plan made before a reset must be re-checked against the state after
it.** The first cut of xz's raw chunks reset the encoder mid-window, and the window's planned rep
matches still named distances only the dropped chunk's ops had set; sankoch's decoder and `xz -d` both
rejected text, random, text. The reference found it before release; the plan's own registers now ride
beside the live ones and a stale rep is rewritten.

**2.9.11 shipped: streaming encoder memory.** bote holds an encoder per connection; each now holds
395,984 B (723,664 before). The 4-byte tables were the roadmapped step; the roadmap's "about 330 KB"
left out the 64 KiB window, and zlib's own 256 KB comes from 2-byte window-relative entries that cost
a rewrite of both tables at every slide, the cost 2.x removed.

**2.9.12 shipped: aarch64 checksums.** **The lesson worth carrying: data a fast path builds at first use
is a publication problem on aarch64.** The first CRC merge used tables built by the probe; a thread that
saw the probe's "ready" flag was not guaranteed to see the tables' stores, which x86's ordering hides.
Constants in the code (PMULL's) have no such window.

**2.9.13 shipped: the tar cursor's allocator and a `.tar.gz` of any size** (ADR 0011). **The lesson
worth carrying: a stream parser that reuses buffers turns every read into a write over something.**
The gzip cursor read a record's padding into the scratch that held the record, so every GNU long name
came out empty; the in-memory cursor parses in place and could not show it, and the first failing cell
also met a real symlink refusal with the same error code, which looked like the whole story. Walking
both cursors in lockstep (`fuzz_tar`) is what keeps two parsers of one format equal, and the memory
cells (a run of PAX records, a stream of 'g' values, rising record sizes) found three more ways the
first cut's memory followed the archive.

**2.9.14 shipped: format completeness** (ADR 0012). **The lesson worth carrying: a reference CLI is a
program, not the format, and sometimes not even its own library.** `lz4` 1.11.1 refuses a legacy frame
after an LZ4F frame and ends one at a zero size, which no format text says; `xz --format=lzma -d`
refuses dictionary sizes that liblzma's decoder accepts, its format-detection heuristic applied after
the format was named. Each was found by probing the reference case by case, then held by a differential
whose verdict source is chosen and written down: `lz4 -d` for LZ4 (no difference), liblzma's decoder
for `.lzma` (the CLI's heuristic the one recorded difference). And the first `.lzma` cells missed an
unfinished range decoder after the end marker: only a mutant showed the gap.

**2.9.15 shipped: encoder speed and the Brotli encoder's literal modeling.** **The lesson worth
carrying: an exact count is only as exact as the place it is taken.** The smoothed codes are chosen
inside `_bre_store_code`, which every exact count and every write go through, so the split decisions'
"counted bits are written bits" held without a new rule; the one bug the work met was the other way
round: the description writer split into a plan and an emit zeroed a one-symbol code-length code's
length before the emit sent it, and only the round trip of every written stream caught it (E2's
one-symbol cell). Two more: on a loaded box only instruction counts told a 3 % change from noise, and
cyrius's stack-machine codegen (~25 instructions a one-load loop iteration) made fewer iterations, not
reshaped loops, the lever every time.

**2.9.16 shipped: the 2.9.x cap** ([dossier](../audit/2026-12-08-2.9.x-closeout.md)). Ten reviews, one per
area, each finding verified by a second reviewer, and external research: 7 HIGH · 22 MEDIUM · 35 LOW ·
57 INFO. All seven HIGHs are fixed; every other finding has a release, 2.9.17–2.9.21. **The lesson
worth carrying: a self-consistent round trip cannot see a decoder that is wrong where its own encoder
never goes, or a check it never makes.** Three HIGHs returned wrong bytes as success, and none was
reachable from sankoch's own output: zstd's Repeat after a Predefined or RLE table (its encoder never
writes Repeat), zstd's unread checksum and content size (its encoder writes neither), the tar cursor
on an old-GNU incremental header (its tests built ustar). Only a reference's verdict on inputs the
reference writes, or a reader of the spec, finds that class; 2.9.17 makes the zstd verdict a standing
differential. Two more: a lock added for safety cost a 1 KB CRC-32 half again until a read-only check
let the common case skip it, and that fast path made an "equivalent" mutant (a table published before
it was filled) real again, which the concurrent-first-use cell then caught: re-run the mutants after
every change to what they guard.

**2.9.17 shipped: zstd conformance** (ADR 0013). The decoder accepts and refuses what `zstd -d` 1.6.0
does, measured by a standing differential (`scripts/zstd-smoke.sh`: the CLI's frames, 43 built by
hand, 3,000 mutated; 0 mismatches over four seeds) with three recorded differences, each recognized
from the stream; its errors are `SANKOCH_ERR_*` codes and its output has the 16 MB ceiling.
**The lesson worth carrying: a reference's verdicts are a release's, not the format's, and the
differential has to tell which is which.** 1.6.0 refuses an over-read Huffman stream on one code path
and decodes it on another (its fast four-stream loop); a rule copied from one probe would have been
wrong on the other. The driver's second decode, with only the disputed check off, is what lets the
checker accept that one difference and nothing else. And a reviewer's reading of the reference ("an
over-read sequence bitstream is accepted") was wrong: the differential found it, and a crafted frame
settled it.

**2.9.18 shipped: tar and ZIP** (ADR 0014). The tar cursor reads what GNU tar writes and refuses a PAX
global path, linkpath or size as bsdtar 3.8.10 does; both symlink ledgers take a seeded hash and fold
ASCII case; ZIP members decode into their declared size, overlapping members are refused, archives
with bytes before or after them read; LZ4 and skippable-frame-led streams are detected. **The lesson
worth carrying: tests built by the library's own writer share its assumptions.** Four mutants survived
a first pass, and each was a shape sankoch's own writer or builder never makes: a directory listed in
another order than the data (the overlap check's sort), a PAX path longer than the gzip cursor's
4 KiB entry area (its OOM path), a name whose second byte is `:` after a digit (the drive rule), a
failed open followed by successful ones (which refilled the pool and hid the leak). And the research
note's reading of bsdtar ("a non-empty global header refused") was wrong for `comment`: measured, it
accepts it, which is what keeps `git archive`'s tarballs reading.

**2.9.19 shipped: the DEFLATE family and LZ4** (architecture 010). Every DEFLATE encoder writes a block
stored when that is smaller and every encode has a bound; a gzip member's history stops at the member
and bytes after the last member follow `gzip -d`; zlib applies a dictionary only under FDICT; a raw
stream's end is counted exactly; LZ4F stores an incompressible block raw at any capacity that fits it,
reads a content size of 0 as unknown, and the kernel-safe modules are gated in CI; LZ4 decode copies
words. **The lesson worth carrying: a gate proves only what its build can see.** The kernel-safe
tripwire linked the `[lib.core]` modules alone and was credited with catching an `alloc`, but
`cyrius build` prepends the stdlib, so `alloc`, `mutex_*` and syscalls resolved and linked; the LZ4
encoder's end conditions held "by construction", and sankoch's own decoder accepts blocks that break
them, so no round trip could see a change. Each claim now has a check that reads what the claim is
about (the modules' source; the blocks, and `lz4 -dc`), and each was shown to fail on a planted
violation. The same held for the tests: random input never puts a lazy parse's waiting match at a
buffer's end beside a stored block, and the mutant that misplaces it survived until the input was
built to.

**2.9.20 shipped: xz, bzip2 and the stream dispatch** (ADR 0012 amended). The xz decoder refuses what
`xz -d` refuses behind valid CRCs and reads a filter chain whole (a BCJ / Delta chain unsupported, a
malformed one corrupt); its reset writes what the chunk can read; the xz encoder fits any `dst` its
stream fits and costs 7-53 % less with the same bytes. The bzip2 decoder reads and refuses what bzip2
1.0.8 does, its MTF list is bytes, and both bzip2 directions size their working set to the call. The
buffered stream mode checks its format at init and closes at finish. **The lesson worth carrying: a
differential sees only what its mutations reach.** `xz-smoke.sh` had compared ~1,700 cases with `xz -d`
since 2.9.14 and found none of the five container differences: its bit flips and cuts all stopped at a
CRC, and every difference sat behind one. Edits made on the structure, with the CRCs recomputed, found
35 mismatches in the 2.9.19 decoder at once, and the first pass of the new bzip2 differential, built
the same way, found 11. The same held for speed: the xz encoder's budget cell measured one spacing,
which was not the worst, and the relaxation loop the audit pointed at was a call a length; making it
a loop of its own cut the worst case from 4.5x text to 2.3x, and every input's cost with it.

**2.9.21 shipped: Brotli and the runtime** (architecture 009 amended). A Brotli context map under a
one-symbol code is filled at once and a run of one IMTF index is one rotation; the decoder's caps come
from its layout and its dictionary check reads the length first; the encoder's seams and model are
fixed with the same bytes; the dispatch refuses NULL buffers with a length; `simd-asm.sh --check` runs
what it claimed; the stash's bound is written down and measured. **The lesson worth carrying: a cost
that hides in a step's constant is still the cost.** 2.9.2 made the IMTF step move at most 127 bytes
and called C-30 closed; the work was linear, every bound held, and the audit still measured the chain
at 3-4x the reference, because what an input byte bought was 60 steps, each a symbol call and a byte
loop. Doing less per step would have bought a third; asking what the steps add up to (a rotation, a
fill) bought the factor. With that, every finding the 2.9.16 sweep made has had its release.

**2.9.22 shipped: xz's BCJ and Delta filters, and the line's closing documentation pass** (ADR 0012
amended). The xz decoder decodes Delta and the eight BCJ filters in place over each block's output, as
liblzma does, so a kernel image or a packaged executable compressed with `xz --x86` (or `--arm64`, or
`--delta`) reads; the second recorded difference from `xz -d` retires. The encoders refuse NULL
buffers with a length. **The lesson worth carrying: a test made from real data reaches what real data
holds.** The first vectors were `xz`'s own output over real binaries, and four mutants survived them:
x86's carried mask in its rarer states, IA-64's rarer templates and RISC-V's paired forms seldom occur
in a compiler's output. Streams built to hold those forms (`scripts/xz-filter-vectors.py`) caught them,
and the fuzz strategy draws from the same opcodes. The documentation pass found the same in prose: about
seventy facts had drifted, one of them a line this release wrote around (the roadmap still said the
chains were refused), and none was wrong when written. With 2.9.22 the 2.9.x line is closed.

**2.10.0 shipped: the 2.10.x line's P(-1).** Five reviews read what 2.9.17–2.9.22 changed after the cap's
audit, each finding reproduced (dossier [`2026-12-09-2.10.0-p1.md`](../audit/2026-12-09-2.10.0-p1.md)):
a GNU sparse PAX member read as a plain file (the HIGH, older than the line), two regressions the line
made (2.9.18's case fold refusing Linux packages, 2.9.21's IMTF runs costing up to 44x their steps), two
verdicts outside ADR 0013 and one outside 2.9.19's gzip rule, a NULL-buffer class across 69 entries, and
the static-data warning 2.9.20 introduced. All fixed but four ZIP / zstd findings older than the line,
which are 2.10.1. **The lesson worth carrying: a repair is a change, and changes need the review the
cap gave the code it repaired.** Every finding the cap made had its release, each with mutation-checked
tests, and the review of those releases still found two of them had made something worse: a case fold
that refused real packages (the tests chose the archives that motivated it), and a rotation whose cost
the tests measured at the shape that motivated it but not at its cheapest neighbour. And the NULL repair
was made where its finding pointed (the dispatch) rather than where the class lived (every entry); a
census of the class, not the instance, is what closed it.

**2.10.1 shipped: a tarball past 16 MiB.** takumi could not unpack 27 of AGNOS's own sources or most of its base
system, because `tar_open_auto` stops at the 16 MiB meant for callers with no bound of their own.
`tar_open_auto_capped` takes the caller's, and the two batch decoders without a capped call have one. Checked on
real sources: eight of 0.3 to 1.8 GB, 367,155 files, each the same as Python's `tarfile` reads it.

**2.10.2 shipped: a fold patch for cyrius 6.7.21.** cyrius 6.7.21 grows its macOS and Windows heaps in chunks past
the reserve, so `src/runtime.cyr`'s stranded-canary comments now name a spill chunk (a mapping of its own through
6.7.20) as what lies past the region `alloc_reset()` rewinds. The guard's logic was checked, not only its words:
cyrius's `tests/tcyr/crossos/sankoch_reset_guard_past_the_reserve.tcyr` passes on every host and fails on each of
its mutants. No code change; it took the number the roadmap gave the next repairs, which move up one.

**2.10.3 shipped: cyrius 6.8.0, the allocation scope, and the ZIP and tar readers' parity.** Two reviews read the
library on 6.8.0. cyrius 6.7.19's `alloc_push` had made every lazy table in sankoch a use-after-free for a caller that
steps an arena, which the arena guard, built for `alloc_reset()`, cannot see. The ZIP reader trusted a 16-bit count,
and both archive readers answered for bytes the reference tools read otherwise. **The lesson worth carrying: a fix
stated by its rule finds what one stated by its instances misses.** The review's patch moved the memoized tables off
the scope and passed its own test. Asking who owns each block (the library's, the caller's, or handed from one to the
other) found the third kind, the streaming contexts' block pools, which still crashed. The check of the release found
the fourth: what a caller's own context takes after its open, which lives as long as the context, not the step.

**2.10.4 shipped: the lock takes its mutex on AGNOS.** 2.4.4 left the mutex out there because an AGNOS process had one
thread. AGNOS 1.58.0 gave it threads, cyrius 6.8.1 runs them at the same time, and nothing in this repo noticed: the
link gate only builds for AGNOS, and no suite here ran there. cyrius's agnos lane found it. **The lesson worth carrying:
an exemption that rests on a fact about a platform needs a check that fails when the fact changes.** The gate now fails
a bundle whose lock reaches no mutex on AGNOS, and `concurrent_codecs` is a suite an AGNOS host can run.
A second one: a crash was the loud symptom, on four CPUs. On one CPU the same defect wrote streams that do not decode
and called them a success, which only sorting the failures by kind showed. And a format that crashes when it runs alone
(xz, bzip2) looks as if it only crashes: the check that ran every format at once showed those two damaged most.

**2.10.5 shipped: an architecture the code does not name.** cyrius 6.8.1 builds for riscv64, and sankoch compiled there
without a word: an `#ifdef` for x86_64 beside one for aarch64 gives a third architecture nothing. One of the thirteen was a
barrier. **The lesson worth carrying: write the condition for what is true of the code, not for the machine at hand.** "Not
x86_64" was the barrier's condition, and it had been written "aarch64". The tests had the mirror image: "not x86_64" where
"aarch64" was meant. Now every ladder ends in an arm that says what the rest get, and cyrius's inventory of them finds none open.

**2.10.6 shipped: the arena guard in cyrius's poison mode.** cyrius 6.8.5 makes that mode catch a pointer kept across an
`alloc_reset()`, by closing the pages the reset leaves behind. The guard was built on such a pointer: it learns of a
reset by reading its canary after it. In that mode the resets are counted, so the guard asks the count first.
**The lesson worth carrying: two words that are read without a lock have an order.** The trial of the repair was right in
every test with one thread, and crashed with three: an unlocked `crc32()` read the canary before the count.

**2.10.7 shipped: cyrius 6.8.6.** The pin moved and no source line did. What the move found was in CI: the step that fails
on a compiler warning was green with one in the build, for the compiler had begun to leave dead code out by itself and to
print the first warning in another place. **The lesson worth carrying: a check that a pin move leaves green has to be seen
red on the new compiler too.** A planted table showed it, where the step's own green could not.

**2.10.8 shipped: cyrius 6.8.8 and its optimized build.** The compiler learned to write a function a second time with its
values in registers, and sankoch gets that from the program it is compiled into. The work was the proof: one line for each
encoder and kind of input, the same from both builds and from aarch64 and riscv64. It found no compiler bug and three
faults of this repo: a gate that searched an empty image, a harness that read before its buffer, and a test that wrote
past one. **The lesson worth carrying: a harness can be checked for running the same way twice.** Every result and byte of
two runs went into a sum. Of the programs without threads, only the harness that read foreign memory gave two sums.

**▶ Next: 2.10.9**, a zstd drain decoder and `tar_open_zstd`
([`roadmap.md` § Next](roadmap.md#-next--2109-a-zstd-drain-decoder-and-tar_open_zstd)).

**No backlog** but one: since 2.8.6 every item of work has a release on the roadmap; since 2.10.0 the
roadmap's **3.0.0 backlog** holds the changes that break a public name, signature, default or verdict.

## Recent releases

Most recent first. Full per-release notes in [`../../CHANGELOG.md`](../../CHANGELOG.md).

| Tag    | Date       | Headline                                              |
|--------|------------|-------------------------------------------------------|
| 2.10.8 | 2027-01-01 | **cyrius 6.8.8 and its optimized build** — the pin 6.8.6 → 6.8.8, the floor still 6.7.19. A program built with `cyrius build --release` has sankoch optimized, every byte the same; CI holds that, and the same bytes on aarch64 and riscv64. zstd's raw and RLE runs decode through memcpy and memset (1 MB: 15.0 → 1.63 M instructions). `simd-asm.sh --no-simd` can fail again. No API, output or verdict change |
| 2.10.7 | 2026-12-29 | **cyrius 6.8.6** — the pin 6.8.4 → 6.8.6, the floor still 6.7.19. No source, API or output change; each bundle differs in its version line only. CI and the release judge compiler warnings on a build with `CYRIUS_DCE=0` and find a lone one behind `compile … ->`: with 6.8.6 the step passed with a warning in the build |
| 2.10.6 | 2026-12-26 | **The arena guard in cyrius's poison mode** — a fold patch for cyrius 6.8.5: under `CYRIUS_POISON` the guard learns of an `alloc_reset()` from `lib/poison.cyr`'s count and reads the canary only while the count stands (with 2.10.5 and a reset that closes its pages the next `crc32()` was a SIGSEGV). The pin 6.8.1 → 6.8.4, the floor still 6.7.19. No API or output change; a build without the flag byte-identical on every target |
| 2.10.5 | 2026-12-23 | **An architecture the code does not name, and cyrius 6.8.1** — a fold patch for cyrius 6.8.2: thirteen ladders gave riscv64 no code. The checksum read entries' acquire barrier on every architecture but x86_64; the forced Adler-32 switch right with no kernel; the other eleven say what answers. The pin 6.8.0 → 6.8.1, the floor still 6.7.19. No API or output change; the code for every other target byte-identical |
| 2.10.4 | 2026-12-23 | **The lock takes its mutex on AGNOS** — a fold patch for cyrius 6.8.1: two threads in the codecs on AGNOS 1.58.0 or later wrote over each other's tables (HIGH; since 2.4.4 the lock had no mutex there). No API or output change; the code for every other target byte-identical; the pin stays 6.8.0. The link gate fails a bundle whose AGNOS lock reaches no mutex. Suites 40 → 41 |
| 2.10.3 | 2026-12-22 | **cyrius 6.8.0, the allocation scope, and the ZIP and tar readers' parity** — the pin 6.7.18 → 6.8.0, the floor 6.7.19; memoized tables, the canary and the DEFLATE block pools never from an `alloc_push` scope (HIGH), and what a ZIP writer, a tar cursor or a streaming decoder keeps never from the step that feeds it (HIGH); `zip_open` lists every header the directory holds (HIGH), the archive's directory after a prefix (T-3), the last end record (T-4), the Unicode Path name (T-5), bit 11 written; tar ends at its first zero block, a malformed PAX record refuses its entry, 1 to 511 bytes are truncated, a first name "BZh…" opens; zstd's in-block maximum (Z-6); the static-data gate on the plain build. Suites 39 → 40 |
| 2.10.2 | 2026-12-15 | **The arena guard's comments name the heap cyrius 6.7.21 grows** — a fold patch for cyrius 6.7.21: past the reserve on macOS / Windows a spill chunk since cyrius 6.7.21, a mapping of its own before; the guard's logic checked on every host by a cyrius row and its mutants. No code, API or output change |
| 2.10.1 | 2026-12-10 | **A tarball past 16 MiB** — `tar_open_auto_capped` (and `_via`), `xz_decompress_capped`, `bzip2_decompress_capped`; an `.xz` archive opened in one buffer of the size its indexes declare; a buffer too short given back to the caller's allocator. The defaults and every existing verdict unchanged |
| 2.10.0 | 2026-12-09 | **The 2.10.x line's P(-1)** (dossier `2026-12-09-2.10.0-p1.md`; ADRs 0015, 0016; 0013 amended) — five reviews of 2.9.17–2.9.22: GNU sparse PAX members refused (the HIGH: read as plain files); the symlink ledgers exact by default, `tar_set_casefold` / `zip_set_casefold` (2.9.18's fold refused Linux packages); Brotli IMTF runs two-sided (2.9.21's cost up to 44x the steps); gzip after the last member as `gzip -d` (ADR 0015); zstd offset codes 29–31 and empty Huffman streams; 69 entries' NULL buffers refused; bzip2's growth bounded; tar's volume label; the static-data warning gone (the xz memo in arena scratch) and CI failing on a warning; the roadmap forward-only with a 3.0.0 backlog; 63 SIZE rows identical; 39 suites, 4,505,798 assertions |
| 2.9.22 | 2026-12-08 | **xz's BCJ and Delta filters, and the closing documentation pass** (ADR 0012 amended) — Delta and the x86, PowerPC, IA-64, ARM, ARM-Thumb, SPARC, ARM64 and RISC-V BCJ filters decoded in place after LZMA2, up to three a block, as liblzma does (an unaligned start offset corrupt); ADR 0012's second difference retired; 39 `xz`-made filter streams in `tests/data/xz/filters`, `xz-smoke.sh`'s 475 filter cases, 0 mismatches; `fuzz_xz` +20,000 filter runs; the xz / bzip2 / zstd encoders refuse NULL buffers with a length and `stream_write` a negative length; the docs read against the code (CLAUDE.md, README, SECURITY, state, roadmap, CHANGELOG, doc-health, the usage guide, the ADR and architecture indexes); 63 SIZE rows identical; 39 suites, 4,505,470 assertions |
| 2.9.21 | 2026-12-08 | **Brotli and the runtime** (architecture 009 amended) — Brotli decode: a one-symbol context map filled at once, an IMTF run one rotation (A8-1: the chained meta-blocks 59-79 % fewer instructions, 2,779 → 612 ns an input byte), the tree caps from the layout (A8-2), the dictionary's length before its hash (A8-3); encode, same bytes: the split workspace for the dictionary, the dead depth rebuild, the ladder buffer, the pool's OOM, the declined candidate's model (A9-2..A9-7); runtime: NULL buffers refused by the dispatch (A10-4), `simd-asm.sh --check`'s aarch64 math (A10-5), comments and constants (A10-6..A10-8), the stash bound (A10-10); three crafted Brotli streams, `brotli-smoke.sh` 1,014 / 1,014; 63 SIZE rows identical; 39 suites, 4,505,427 assertions |
| 2.9.20 | 2026-12-08 | **xz, bzip2 and the stream dispatch** (ADR 0012 amended) — xz decode: padding only after a stream, minimal integers, a SHA-256 Index digest, reserved check IDs refused at the header (A4-1..A4-3, A4-8), filter chains read whole, BCJ / Delta `UNSUPPORTED_FORMAT` (A4-7), the reset by lc / lp (A4-5: 19.2 → 2.4 µs a one-byte chunk); xz encode: the early stop's bound (A4-4), the relaxation run and 4 price rows (A4-6, A4-10: -7 to -53 % instructions, same bytes); bzip2: more than 18,002 selectors, randomised blocks, a run of four with no count, a header cut short (A6-1..A6-4), a byte MTF list (A6-5: hostile -80 %, random -72 %), sized working sets (A6-11); stream: the buffered mode's format check and close (A6-10); new local `bzip2-smoke.sh` (3,214 cases) and `xz-smoke.sh`'s struct group (142), 0 mismatches; 63 SIZE rows identical; 39 suites, 4,505,334 assertions |
| 2.9.19 | 2026-12-08 | **the DEFLATE family and LZ4** (architecture 010) — encode: stored blocks when smaller and `deflate_compress_bound` / zlib / gzip bounds (A2-2; random input within 5 bytes a 16 KB block), the lazy parse's self-chain (A2-1, levels 2-3 -4.5 %), levels mapped (A2-6), arguments (A2-3, A2-4); decode: a gzip member's history (A1-4), `gzip -d`'s rule after the last member (A1-8), the whole-stream ceiling (A1-9), zlib's dictionary under FDICT and hashed at init (A1-6, A1-7), the stream end counted exactly and `deflate_decompress_consumed` (A1-10, A1-11), `deflate_decompress_dict`'s arguments (A1-5); the constructors' pooled blocks; LZ4: content size 0 (A3-1), raw blocks and the bounds (A3-2), OOM (A3-3), arguments (A3-5), `core-gate.sh` (A3-4), the encode direction (A3-6), word copies; coverage: drain placement and fuzzing, the OOM matrix, encoder bounds and capacity, `fuzz_lz4`'s frame shapes (A1-15, A2-10, A3-7, A3-8). |
| 2.9.18 | 2026-12-08 | **tar and ZIP** (ADR 0014) — tar: base-256 numbers, `D` dumpdirs, signed checksums and type `7` read; a PAX global path / linkpath / size refused as bsdtar does (A7-2's 10.9 ms a header gone); the symlink ledgers seeded and case-folded (A7-3, A7-11); drive names refused; a PAX copy's OOM reported; `tar_close` (A7-18). ZIP: members decoded into their declared size (17 MiB members extract; a forged zstd size bounded, A7-4 / A7-5); overlapping members refused (A7-6); prefixed and trailing archives read (A7-16); local vs central compared (A7-17); Zip64 at the sentinel, version needed, flags, the 4 GiB stream limit, `zip_bound_member_streamed` (A7-7, A7-13 to A7-15). `detect_format` / `tar_open_auto` sniff LZ4 frames and skippable-led streams (A10-3). |
| 2.9.17 | 2026-12-08 | **zstd conformance** (ADR 0013) — the decoder's verdicts held to `zstd -d` 1.6.0's: frames independent, a Dictionary_ID / the reserved bit / windowLog > 31 unsupported, bytes after the last frame corrupt, Block_Maximum_Size, offsets within the window, Number_of_Sequences by value with nothing after 0, reserved mode bits, exact sequence and Huffman stream ends, Huffman weight rules; `SANKOCH_ERR_*` codes (a full dst grows `tar_open_auto`'s buffer for a `.tar.zst` with no size), the 16 MB ceiling, `zstd_decompress_capped` / `_with_ratio_cap`; `scripts/zstd-smoke.sh` a verdict differential (0 mismatches, 12,860 cases); the Huffman OOM latch, the encoder's epoch after an OOM, the journal cut-off, `zstd_content_size`'s overflow fixed; levels 7–9 no longer larger than level 2 on integers |
| 2.9.16 | 2026-12-08 | **The 2.9.x cap** — a deep P(-1) of the whole library (ten reviews, second-reviewer verification, external research; 7 H · 22 M · 35 L · 57 I); fixed: zstd Repeat after Predefined / RLE (silently wrong), zstd content size and XXH64 checksum verified, old-GNU tar prefixes, the drain decoder's give-back at a full ring (a read before the input), the code-length order table across `alloc_reset()` (NULL), the checksum entries' lock and publication (SIGSEGV, wrong CRCs; lock-free when the guard has nothing to do), a Brotli context-map choice; `zstd_decompress.tcyr`; every encoder SIZE-gated in CI (60 rows); the rest pinned to 2.9.17–2.9.21 |
| 2.9.15 | 2026-12-08 | **Encoder speed and the Brotli encoder's literal modeling** — DEFLATE's dynamic blocks walk their used symbols (64-byte `zlib_compress` 9.35 → 6.49 µs; 6,200 streams identical); the Brotli encoder's fixed costs gone, same bytes (the clusterer's copy and pair scan; quality 10 / 11's hash copies replaced by a journal; the pruned dictionary search; the parse's losing offers); its ratio, no stream larger: codes from RLE-smoothed counts where cheaper (font -0.4 %), a 2,048-input per-type literal model from quality 9 (font -1.6 %), a flat-priced candidate at 10 and 11 (alice29 -1.2 % at 10, records -5.6 % at 11); q11 vs `brotli -q 11`: font +3.5 → +1.4 %, elf +2.8 → +2.0 %; q10 under the reference on text; 10 / 11 24-75 % more work; 38 suites, 4,503,985 assertions; 47 SIZE rows identical |
| 2.9.14 | 2026-12-08 | **Format completeness** (ADR 0012) — the LZ4 legacy frame (`lz4 -l`) in `lz4f_decompress` (kernel-safe) and `lz4f_dec_*`, read as `lz4 -d` 1.11.1 reads it (independent 8 MiB blocks; ended by the input, a zero size or the next magic; none after an LZ4F frame); xz `--check=sha256` verified by a private inline SHA-256 (48.5 MB/s; +40 % on such a decode); `.lzma` (`lzma_decompress`, `FORMAT_LZMA`, decode only) read as liblzma's decoder reads it, the `xz` CLI's dictionary heuristic the one recorded difference; new local `xz-smoke.sh` (1,682 cases) and a legacy group in `lz4f-smoke.sh` (5,031), no mismatch; 38 suites, 4,503,952 assertions; 47 SIZE rows identical |
| 2.9.13 | 2026-12-08 | **The tar cursor's allocator and a `.tar.gz` of any size** (ADR 0011) — `tar_open_via` / `tar_open_auto_via` (every allocation from a caller allocator); `tar_open_gzip` / `_via` walk a gzip archive through a drain decoder, data read with the new `tar_read` (every cursor): 33.5 MiB of tar in the 38,656 heap bytes one small entry takes, 8 MiB of records 44.5 → 27.1 ms against inflating it whole; strings per entry, records capped at 1 MiB an entry, `max_total`, sticky errors, the stream verified at the walk's end; new `tar.tcyr` (180) and `fuzz_tar` (both cursors in lockstep); 38 suites, 4,503,800 assertions; 47 SIZE rows identical |
| 2.9.12 | 2026-12-07 | **aarch64 checksums** (ADR 0010) — a NEON Adler-32 kernel on aarch64 Linux and macOS (Pi 4 A72: 1 MiB 5.7 → 0.41 ms, `zlib_decompress` of 1 MiB 13.2 → 8.4 ms; M5 Pro: 64 KiB 45.1 → 2.05 µs, `zlib_decompress` 1.81 → 1.12 ms) and three CRC32X chains over 512-byte runs merged by PMULL by constants where the CPU has PMULL (M5: 64 KiB 5.35 → 2.03 µs; the A72 keeps one chain); `SANKOCH_NO_SIMD` compiles both out, checked on both arches; measured natively on both machines; 37 suites, 4,503,620 assertions |
| 2.9.11 | 2026-12-07 | **Streaming encoder memory** — the LZ77 hash head and chain as 4-byte entries under a 2^31 epoch limit (a run of calls clears past it; a stream or a batch input over 2 GiB renormalizes: live entries moved by a multiple of 32,768, output-identical) and 4-byte pending-symbol records: a DEFLATE / zlib / gzip encoder context 723,664 → 395,984 B, the batch tables 544,320 → 282,176 B; every output unchanged (a fingerprint over every path, the 47 SIZE rows, T8), every encode 2–5 % faster. `deflate_paths` T14; 37 suites, 4,503,619 assertions |
| 2.9.10 | 2026-12-07 | **A block's rate estimate** (ADR 0009) — `sankoch_cost_init` / `_via` / `_block` / `_commit` / `_reset`: a candidate block's bits under zstd or DEFLATE models (zstd's own optimal parser's prices, its repeat offsets exact), an optimal parse of the history's last 16 bytes and the block, never negative (open prices), leaving no trace (journaled chain inserts); summed over 16-byte commits 0.94–1.07× of `zstd -9` on text, BC1 blocks and binaries (records 1.56×, recorded); 4.7 / 3.2 µs a 16-byte candidate (a cached tail parse, output-identical); 1.3 / 6.2 MB a context, no lock. For mabda's RDO texture encoders, on the maintainer's call. New `cost.tcyr`, `fuzz_cost`, architecture 009; 37 suites, 4,503,612 assertions |
| 2.9.9  | 2026-12-07 | **Encoder polish** — zstd: an epoch base for the head table and a journal of replaced values (no 512 KiB reset per call, no 1 MiB copy per block; 64 B at level 1 392 → 9 µs; output identical), a farther match kept only when it pays for its offset (up to 0.9 % at levels 1–6); xz: LZMA2 uncompressed chunks for what LZMA cannot shrink (random input +1.38 % → headers only), the state reset after them and planned reps rewritten, carry bytes counted against the soft cap; DEFLATE: its four tables their real size (6,592 B), the dynamic header priced from its plan; Brotli candidates measured (NPOSTFIX / NDIRECT 0.25 %, an exact merge pass 0.1–0.4 %: not taken). C-38, C-39 closed. 47 SIZE rows identical; 36 suites, 4,503,524 assertions |
| 2.9.8  | 2026-12-07 | **The Brotli encoder's static-dictionary references** — from quality 4: a word index by first four bytes, a matcher over the transforms' prefixes, cores (exact, cut, capitals) and suffixes checked against the decoder's own `_brd_dict_into`; greedy search at 4–9, every match in the optimal parse's ladders at 10–11 (its model kept dictionary-free, quality 9's parse a further candidate); never larger than 2.9.7 (alice29 -3.4 %, mb_exact -2.1 % at 11; q11 vs `brotli -q 11`: alice29 +1.5 %, source +2.8 %, mixed -0.4 %). Speed q10 1.37–1.59×, q11 1.11–1.20×. 47 SIZE rows identical; 36 suites, 4,503,502 assertions |
| 2.9.7  | 2026-12-07 | **The Brotli encoder's block splitting** — from quality 4: google/brotli's greedy splitter (and at 10–11 its block DP), a code per block type or a context model per type for literals and distances (clustered, at most 256 codes), the switch writer mirroring the decoder's type ring; each category split only when its exact bit count is lower (never larger than 2.9.6: json -10 to -22 %, records -17 to -25 %, numbers to -69 %, font -1.3 to -2.3 %; q9 at or under `brotli -q 9` but ELF +0.4 % / source +0.1 %; q11 vs `brotli -q 11`: json -22.1 %, records -13.6 %, font +3.9 %, source +4.1 %). 4.59 MiB workspace from 4; q10–11 1.1–2.5× slower. 47 SIZE rows identical; 36 suites, 4,503,486 assertions |
| 2.9.6  | 2026-12-07 | **The Brotli encoder's optimal parse** — qualities 10 and 11 (quality 9 through 2.9.5): google/brotli's Zopfli shortest path on sankoch's bucket hash, two paths per position, priced by the written block's code lengths, the smallest of it and quality 9's parse kept per meta-block (q11 vs `brotli -q 11`: ELF +3.0 %, source +4.2 %, font +6.0 %, JSON -4.7 %; alice29 51,283 → 48,987 B); copies over 150 B priced whole (bounded work, W3); 35.9 MiB workspace at 10–11. 2.9.15 rescoped as the 2.9.x cap (deep P(-1) sweep + repairs). 47 SIZE rows identical; 36 suites |
| 2.9.5  | 2026-12-07 | **Streaming contexts own their state** (ADR 0008) — per-context tables and a per-call lock: an RFC 7692 connection's encoder and decoder open together on one thread, any number interleaved (C-11); drain mode for DEFLATE / zlib / gzip over a 96 KiB ring (mela; 18 MiB tested, gzip's envelope checked); `_via` inits for every streaming family (arena cycles take nothing from the process heap) and a block pool for the plain inits (a `zlib_enc_init` cycle keeps 240 B, was 65,728; INFO-D closed); the streaming decoder on `_inflate_fast` (alice29 6.1–6.6× fewer instructions; Pi 4 73.0 → 8.8 ms), its limit compares made resumable at no cost to batch. 47 SIZE rows identical; new `deflate_stream.tcyr`, architecture 008; suites native on macOS arm64 and a Pi 4; 36 suites, 4,503,435 assertions |
| 2.9.4  | 2026-12-07 | **Checksum dispatch** — Adler-32 SSSE3 kernel on x86_64 (1 MiB 1,031 → 85 µs; `zlib_decompress` of a screenshot stream 2.2×; AVX2 measured and not taken, ADR 0007); CRC32X on aarch64 (Linux 4.11+ via uname + `ID_AA64ISAR0_EL1`, macOS; ADR 0006), run in CI under qemu; `-D SANKOCH_NO_SIMD` (C-40) with a CI image check; every asm block from its source and found in a built binary (`simd-asm.sh`, C-41); the exact stranded-canary test (C-42); INFO-C closed, kept; CI actions on current majors. 47 SIZE rows identical; 35 suites, 4,501,873 assertions; new `fuzz_adler32` |
| 2.9.3  | 2026-12-07 | **LZ4F frame streams + decoder placement** — `lz4f_decompress` (alloc-free, `[lib.core]` too) and `lz4f_dec_*` decode concatenated frames and skip skippable ones as `lz4 -d` does; trailing non-frame bytes fail (C-43); one output rule for raw and compressed blocks; ⚠ a block ending on a match is `SANKOCH_ERR_CORRUPT_DATA` (ADR 0005); new local `scripts/lz4f-smoke.sh` (3,960 cases vs `lz4 -dc`, 0 mismatches); new `decoder_placement.tcyr` (every decoder against PROT_NONE pages), placed xz / bzip2 / zstd fuzzers and placed sections in fuzz_deflate / fuzz_lz4. 35 suites, 4,501,867 assertions |
| 2.9.2  | 2026-12-07 | **Bounded work per input byte** — xz interior-cut check + rep lengths memoized (C-29: the near-uniform case 9x → 2.0–2.8x text); two-sided Brotli IMTF, <= 127 bytes a step (C-30: adversarial stream 4.6x); xz / zstd / bzip2 / Brotli stop on a full dst (C-37). Output identical (47 SIZE rows; xz gate over 15 inputs); new `bounded_work.tcyr`; 34 suites, 4,501,483 assertions |
| 2.9.1  | 2026-12-07 | **DEFLATE compression throughput** — 1.6–2.0× at every level, output-identical (70-output identity cell recorded from 2.9.0; a local 328-output gate): bit writer + accumulator emitter, `_dyn_collect_run`, a five-local chain walk (`_lz77_walk`), levels 1–3 through the symbol buffer, merge-sorted tree builder, copied dynamic header. **Fixed**: a stream one partial byte longer than `dst_cap` returned as a truncated success (`bw_finish`; batch DEFLATE / zlib / gzip, streaming levels 4–9). 33 suites, 4,501,460 assertions |
| 2.9.0  | 2026-12-07 | **Opens 2.9.x: cyrius 6.7.18 + the three filings + the public names** — `gzip_decompress_capped` / `gzip_dec_init_output_capped` (mela); LZ77 epoch tables, run inserts (64 B compress 104 → 13.5 µs, 1 MiB screenshot 16.2 → 6.0 ms; selah); a two-phase batch inflate loop with 8-byte match copies + SWAR Adler-32 (`zlib_decompress` 1080p screenshot 30.1 → 4.4 ms, photo 300.7 → 31.5 ms, 3.7× fdeflate; selah, chitra); ⚠ `SANKOCH_OK` / `SANKOCH_ERR_*` / `SANKOCH_ERR_TAR_*`, `TAR_*` / `ZIP_*` `const`, `: bool` predicates, Huffman / LZ77 primitives and `zstd_set_level` private; C-28 (CRC read entries rebuild their table). 47 SIZE rows identical, bench geomean 0.614; new `deflate_paths.tcyr` + `name-census.sh`; 33 suites, 4,501,447 assertions |
| 2.8.9  | 2026-10-22 | **Repairs** — batch inflate / deflate no longer keep 32 / 40 B per call (bit reader / writer on the stack; sit's filing); new `heap_growth.tcyr` (every batch entry, zero growth; failed exactly the 24 DEFLATE-family entries before); INFO-B documented + pinned; `core_smoke` NUL fixed, tripwire output `cmp`'d in CI; link gate exits 77 on hosts that cannot build `--agnos`; zstd comment, lint deferrals. No API / output change (47 SIZE rows identical); 32 suites, 4,501,380 assertions |
| 2.8.8  | 2026-10-22 | **cyrius pin 6.7.10 → 6.7.16** — `lib/` re-vendored (12 of 28 leaves), no source change; lint / fmt / vet, the 12-profile link gate, 31 suites (4,500,978 assertions), raw-include, aarch64 and 9 fuzz harnesses identical to the 6.7.10 baseline; bundles changed only in the version line; 47 SIZE rows identical; bench geomean 1.004. Roadmap review: **2.8.9 repairs** ahead of 2.9.0 (`br_init` / `bw_init` per-call growth, measured), INFO-B/C/D placed |
| 2.8.7  | 2026-10-14 | `_bre_err` → `_bre_ovf` in the Brotli encoder: a top-level `var` niyama also declares, so a program with both folds shared one cell; no API or behaviour change |
| 2.8.6  | 2026-10-13 | **The 2.8.x-closeout P(-1) pass** — 2 HIGH · 10 MEDIUM · 19 LOW · 12 INFO; fixed: the zip writer's allocator slot (HIGH), the lazily created API lock (HIGH, now a BSS cell with the guard under it), unlocked public builders, double-finish unlocks, DEFLATE's long-code slow path (3.42 → 0.155 s on a valid 937 KB stream), Kraft completeness, OOM latches; LZ4F and xz decode now agree with `lz4 -d` / `xz -d` (linked LZ4F blocks decode; truncated frames no longer succeed; a valid xz stream that was rejected decodes); zstd frames past the window declare it (140 MiB decodes with default `zstd -d`). New `oom_matrix` suite; every gate mutation-checked; 49 SIZE lines identical |
| 2.8.5  | 2026-10-13 | **CRC-32 PCLMULQDQ fold (x86_64)** — 15–21× faster CRC-32 (256 KiB 358 → 16.7 µs; gzip decode 4 KiB 1.12×), bit-identical: the fold's 128-bit remainder is finished on the slice-by-8 table (no Barrett step); CPUID + a known-answer check per process; 67 instructions assembled from `docs/sources/crc32-pclmul/crc32_fold.S` and checked by `scripts/crc32-clmul-asm.sh --check`. aarch64 keeps slice-by-8 (verified under qemu). New `fuzz_crc32` (found the constants-only-in-the-probe fragility) + 5 checksum cells; 7/7 mutants caught |
| 2.8.4  | 2026-10-13 | **Brotli encoder (RFC 7932) + cyrius pin 6.7.5 → 6.7.10** — `brotli_compress` / `_level` (quality 0..11, the `brotli -q` scale, default 6) / `_bound`, `compress(FORMAT_BROTLI)`; every quality decodes byte-exact via `brotli -d` 1.2.0 (19 fixtures × 12 qualities incl. 18 MiB past the window and a TTF font); bucketed-hash LZ77 + distance cache + lazy step, context modeling chosen by exact cost, stored fallback (`brotli_compress_bound` holds). Smaller than `brotli -q N` at q1–q6 on source / binary / font; q10–11 = q9 (no dictionary / block splitting / optimal parse yet). Full bundle only. New `brotli_compress.tcyr` (77, mutation-checked) + `fuzz_brotli_enc`; the pin move verified alone first (bundles byte-identical) |
| 2.8.3  | 2026-10-08 | **cyrius W2 stdlib wave: pin 6.6.18 → 6.7.5** — the Brotli dictionary becomes a `cyrius.cyml [embed]` (`_brotli_dict_bin`; `brotli_dict2cyr.py` + `nul-literal-gate.py` and their CI steps retired, no Python in CI), the zstd optimal-parse backtrack a `loop { … break; }`, 11 private knobs `const`. No API or behaviour change (47 SIZE lines identical; L1–9 zstd output hash identical). New backtrack regression rows; found that five fuzz harnesses exit 0 on a failed assertion (roadmapped) |
| 2.8.2  | 2026-10-08 | `var loop` → `var more` in `src/zstd.cyr` beside cyrius 6.7.5's `loop` statement; pin stays 6.6.18 |
| 2.8.1  | 2026-10-06 | Toolchain 6.6.4 → 6.6.18; compile-verified `.deps` sidecars + a requires block in every bundle; two raw-include suites |
| 2.8.0  | 2026-09-16 | **Brotli decoder + per-profile arena-reset fix** — every alloc-bearing profile bundle linked again (unlinkable since 2.7.10); the fix found reset gaps in the full bundle too (xz BT4 229,370 caller words, zstd, unlocked builders, stranded canary, AGNOS dead reset); new profile link gate. RFC 7932 decode (`brotli_decompress` / `_capped`, `FORMAT_BROTLI`) in `[lib]` + `[lib.brotli]` + `[lib.woff]` for rekha's WOFF2; 1008/1008 reference smoke. Toolchain 6.6.4 |
| 2.7.15 | 2026-09-12 | Toolchain `6.6.0` → `6.6.2`; no source change |
| 2.7.14 | 2026-09-07 | **Streaming decoder infinite-loop (DoS) fix** — `zlib_dec_write` / `gzip_dec_write` spun forever on ordinary valid input (~50 % of real source text at level 6), holding `_sankoch_mtx` and so blocking the whole process; present since the 2.3.0 arc, batch decode never affected. Three Huffman pre-fills used **9** (`HUFF_TABLE_BITS`, the fast-table *peek* width) against dynamic codes that reach 15, so `_ddec_fill` no-opped and `deflate_dec_write` consumed nothing while both envelope loops retried forever. Underneath, `_ddec_decode_huff` mislabelled a conclusive `ERR_INVALID_HUFFMAN` as NEED_MORE — so raising the fills alone still left **321/12,000** corrupt streams hanging. Fixed with all three fills → `HUFF_MAX_BITS + 1`, the conclusive-failure verdict, and a no-progress liveness assertion at the DEFLATE level. New `deep_huffman.tcyr` (598 assertions that **hang** against 2.7.13); `fuzz_tree_shape`/`fuzz_skewed_freq` now also decode streaming — either would have caught this in 2.3.0. CI dist gate widened from 8 to all 10 bundles (`-zip`/`-zipall` carry the decoder and were unchecked) |
| 2.7.13 | 2026-09-07 | **Caller-overridable output ceiling** — `zlib_decompress_capped` + `zlib_dec_init_output_capped` close the chitra/crab filing. `DECOMPRESS_MAX_OUTPUT`'s 16 MB is the right default for a caller that cannot bound its own output and was an absolute wall for one that can: chitra validates a PNG IHDR against its own caps and knows the exact byte count a correct stream must produce, yet could not decode an ordinary phone photograph (~5.6 MP RGB), and the streaming API enforced the same ceiling so it was no way around it. **The default is unchanged** — this adds a way to ask, not a new global. `max_output` is an absolute count clamped to `dst_cap`; `out_max` threads through the DEFLATE decoder on `ratio_max`'s 0-sentinel convention, so every existing caller passes 0 and the emit-path guard stays one compare. New `output_cap.tcyr` (27 assertions, 96 MB heap — it pins that the same 18 MB stream the default entries must still refuse decodes byte-exactly through the capped ones) + `fuzz_output_cap` (120). ⚠ Writing that harness surfaced a **pre-existing High-severity streaming hang** (dynamic Huffman codes > 9 bits), reproduced against pristine 2.7.12 and filed rather than bundled |
| 2.7.12 | 2026-09-07 | **Toolchain re-verification on cyrius 6.6.0 + ledger repair** — no source change; `src/` byte-identical to 2.7.11 and all ten bundles regenerate identical but for the version stamp. The pin already read 6.6.0 and upstream's latest release *is* 6.6.0, so nothing moved; what changed is the **6.6.0 binaries themselves**, rebuilt in place 2026-09-07 — the one case a version pin cannot detect — so every gate was re-run rather than carried forward (4,495,218 assertions / 0 failures, 6 fuzz harnesses, core_smoke, aarch64, lint/fmt/vet). Repaired a ledger two releases behind (state.md stuck at 2.7.10 and still claiming pin 6.5.35; roadmap and doc-health at 2.7.9), re-counted source 16,265 → **16,326** and the roadmap File Summary 15,745 → **16,326**, and corrected the assertion total, which was **25 high** from summing the runner's own file-count line. First full SIZE table since pre-2.4.0: 40 of 43 shared rows identical, 3 improved — exactly the rows 2.7.9's block chooser was expected to move |
| 2.7.11 | 2026-09-06 | **cyrius 6.6.0 (`Result` value form): pin bump + re-vendor** — 6.6.0 makes `Result`/`Option`/`Either` `: stack` types, so a payload variant is a register pair and `payload()`/`tagged_new()` are gone; a single-variable bind or `store64(&slot, f())` is now a compile error rather than a silent payload drop. sankoch needed **no source change**, and that was verified rather than assumed: the public surface returns plain `i64` codes from `enum Error`, and the repo vendors neither `result.cyr` nor `tagged.cyr`. The dangerous shape — a hand-rolled `load64(r)`/`load64(r + 8)` pair, which still compiles — was swept: eight `src/` variables read at both offsets, all eight inspected and cleared as sankoch's own documented heap structs. Pin 6.5.35 → 6.6.0; all ten bundles regenerated |
| 2.7.10 | 2026-08-24 | **Surviving a caller's `alloc_reset()`** — every lazy global here is a raw arena pointer memoized behind `if (ptr == 0)`, `_sankoch_mtx` included, and `alloc_reset()` rewinds the arena without telling anyone, leaving them all dangling-but-non-zero. Filed by chitra as a PNG decode error; the decode failure was the benign symptom and the defect was a **wild write** — one ordinary `crc32_init_table()` call after a reset overwrote **16,351 bytes** of the caller's own buffer. Detection is exact, not heuristic: `alloc_reset()` zeroes the span it rewinds, so an arena canary is guaranteed destroyed — one load and one compare, checked before `_sankoch_mtx` is touched and again inside `crc32_init_table()`, which consumers call without the lock. `crc32_init_table()` also became idempotent (it had rebuilt the 16 KB table on every call). New `arena_reset.tcyr`, 21 assertions, all failing against 2.7.9 |
| 2.7.9  | 2026-08-23 | **DEFLATE sync flush for RFC 7692 + pin → 6.5.35** — `deflate_enc_flush` (BFINAL=0 + `00 00 FF FF`, window retained), `deflate_enc_reset_context` (guarded against a mid-block call), `deflate_dec_produced` (the decode-side gap the bote filing flagged; `deflate_dec_finish` demanded a BFINAL=1 block *and* released the mutex). Measuring it exposed **+64 % vs reference zlib**, so the level ≥ 4 path now prices dynamic against fixed and emits the cheaper block — header cost measured exactly via a scratch bitwriter, not re-derived. RFC 7692 framing at 200-byte messages **4,764 → 2,908 B (−39.0 %), +64 % → +0.1 %** vs zlib; batch 3 of 43 SIZE rows improved, 40 unchanged, ~3 % throughput on 4 KB. Surfaced + fixed a latent **M-8-class OOM latch** in `_deflate_build_enc_fixed` (SIGSEGV in the retry sweep). New `deflate_sync_flush.tcyr` (24th file) + reference interop both ways vs Python `zlib` + 60 fuzz cases. ⚠ 6.5.35 made bare `cyrius fmt` rewrite in place → CI gate moved to `--check`, tree reformatted (24 files, indent only) |
| 2.7.8  | 2026-08-18 | **Toolchain catch-up to 6.5.26 + issue backlog cleared** — no source change; all ten `dist/` bundles regenerate byte-identical to 2.7.7 apart from the version stamp, which is the evidence the pin move is behaviour-neutral rather than merely untested. Both lingering issues were already fixed in place and simply never archived; open queue → 0 |
| 2.7.7  | 2026-08-09 | **ZIP: a sizing API, reclaimable readers, discriminated open failures** — `zip_bound` / `zip_bound_member` (the writer never grows `dst` and there was no way to ask how big it must be, so agnosai had reproduced the 30/46/22-byte header arithmetic in its own source), `zip_open_a` / `zip_writer_init_a`, `zip_last_error`. All three from the agnosai `.agpkg` consumer report |
| 2.7.6  | 2026-07-26 | **>1 MiB DEFLATE block-boundary corruption fix** — the batch chunker resumed each 1 MiB block at `block_end` while the encoders match against the full `src` and can overshoot by up to `LZ77_MAX_MATCH`, so the overshoot was emitted twice and the stream decoded **longer than the input**, with no error (no container checksum). Every consumer compressing >1 MiB was affected; no fixture in `tests/` or `fuzz/` had ever crossed 1 MiB on the one-shot path. Filed by stiva |
| 2.7.5  | 2026-07-21 | **zstd L9 optimal-parse hash-chain saturation cutoff** — the frame-global chain (2.7.4) made repetitive record data walk a 512-deep chain of strictly-worse same-length duplicates at every DP position (~2.6 s / 256 KiB L9). `_zo_getmatches` now bails after 128 consecutive non-improving candidates **once `best >= 32`** (the length gate separates saturated duplicates from useful depth — a gate-less/depth-warmup cutoff regresses text/object-code 4.5 %/10–30×). Record L9 **2.76 → 1.86 s (1.48×)**; worst real-corpus ratio Δ **+0.043 %** (object code), 0 % on text/prose/records/mixed; 43 gated SIZE lines untouched (L6 greedy). Cross-block L9 fuzz restored 3 → 10 calls; arch note 001 |
| 2.7.4  | 2026-07-21 | **zstd encoder cross-block match window** — both parses (greedy + DP-optimal) lifted to frame-global coordinates + a persistent 512 KiB window (`_ze_prev` 4 MiB), so a block's sequences reference matches in prior blocks. sankoch's zstd now **beats `zstd -19` on record data** (L9 227,721 → 125,886, −44.7 %) and on a 4.3 MB record fixture; source −10.5 %; single-block byte-identical; no frame/offset change (single-segment frames). +cross-block smoke (16 cases) + fuzz (40). **Completes the encoder ladder.** OOM-sweep crash caught + guarded |
| 2.7.3  | 2026-07-21 | **zstd encoder DP optimal parse (levels 7–9)** — shortest-path parse with per-node repcode state, gated behind `zstd_compress_level` 7–9; **per-block best-of** keeps it a strict improvement over the greedy default (real-source L9 −4.9 %, records best-of-neutral). Validated vs reference `zstd -d` (40 adversarial files + 800 round-trips); +500 fuzz round-trips + L9 smoke. Surfaced the zstd 128 KB window as the record-data limit (→ 2.7.4) |
| 2.7.2  | 2026-07-20 | **xz encoder dictionary/window growth** — xz-private match window 32 KB → 256 KB + matching 256 KB LZMA2 dict; real-source corpus **58704 → 54976 B (−6.4 %)**, gap to `xz -6` **+7.0 % → +0.2 %**; son[] → 8 MB (lazy, encode-only); DEFLATE window frozen; reference `xz -d` accepts every stream. **Completes the xz-encode arc** (2.7.0 repetitive speed, 2.7.1 real-source speed, 2.7.2 real-source ratio) |
| 2.7.1  | 2026-07-20 | **xz encoder BT4 match finder** — binary-tree finder (LzFind.c-style) on xz-private tables with a seed-only O(1) skip; real-source corpus **0.60 → 0.73 MB/s (+21 %) and smaller** (58872 → 58704 B), gap to `xz -6` 7.1× → 5.8×, repetitive neutral, reference `xz -d` preserved, DEFLATE lz77 byte-identical. HC4 tried + rejected first (the "78 % match finder" was operation-count, not time). Pin → 6.4.69. Residual +7 % ratio → 2.7.2 dict |
| 2.7.0  | 2026-07-20 | **xz encoder repetitive-data speedup** — rep-only `nice_len` greedy shortcut + interior DP cut; text/zeros encode **~290–473× faster and smaller** (0.15→44.6 / 0.07→31.7 MB/s), real-source corpus exactly neutral; reference `xz -d` round-trip preserved. Design research + adversarial review ran as a workflow first. Pin → 6.4.68. HC4 match finder (real-source 7.3× gap) → 2.7.1 |
| 2.6.4  | 2026-07-20 | **P(-1) hardening — first security audit of the ZIP surface** (0 HIGH · 3 MED · 1 LOW). i64 additive-overflow defeated four Zip64 bounds checks (SIGSEGV from `zip_open`/`zip_extract`) → subtraction-form; streaming-abandon `_sankoch_mtx` leak → `_zip_abandon`; mid-stream `zip_add` overlap + name > 65535 truncation → rejected. HIGH symlink claim rebased LOW (ZIP is memory-only). New `fuzz_zip.fcyr`; `zip.tcyr` → 206 assertions |
| 2.6.3  | 2026-07-19 | **ZIP streaming write + per-entry metadata** — `zip_enc_begin/write/end` (bit-3 + data descriptors) and mode/mtime/symlink read + write (`zip_add_meta`), giving tar-parity extraction; bsdtar restores real symlinks and modes from sankoch's output. **Completes the 2.6.x ZIP arc** |
| 2.6.2  | 2026-07-19 | **ZIP Zip64** — EOCD record + locator + extended-information extra field, read + write (>65,535 members, >4 GB directories/entries); entry cap 65,535 → 16,777,216. Fixed a latent 2.6.0 writer bug that aliased caller name buffers (every entry got the last name, invisible to every external check) |
| 2.6.1  | 2026-07-19 | **ZIP: every method sankoch owns** — 12 (bzip2) / 93 (zstd) / 95 (xz) read + write via `zip_methods.cyr`, kept out of the lean `[lib.zip]` so agnosai's profile stays 4,969 lines; new `[lib.zipall]` (10 bundles). Reference parity both ways via bsdtar + Python `zipfile` |
| 2.6.0  | 2026-07-19 | **ZIP archive container** — new `zip.cyr`: in-memory PKZIP reader + writer (store + DEFLATE), CRC-verified, zip-slip guards, per-member ratio cap; `[lib.zip]` profile (9 bundles); `zip.tcyr` (22nd suite) + `zip-smoke.sh` reference parity via `unzip` / Python `zipfile`. The agnosai `.agpkg` core |
| 2.5.10 | 2026-07-19 | **P(-1) audit remainder** — zstd decode/encode arena leaks 349 KB + 90 KB per call → **0** (pooled tables/readers); tar retry-ladder DoS 1030 MB → 38 MB; multi-frame `.zst` truncation + `zstd_content_size`; multi-member `.tar.gz` rejection; L-2/L-3/L-4/R-1; zstd/tar/stream on the fault seam + zstd OOM sweep + `fuzz_xz_truncate`. **Clears 2.6.0** |
| 2.5.9  | 2026-07-19 | **P(-1) security hardening** — first audit of the never-audited 2.4.x/2.5.x surface (1 HIGH + 13 MED + 5 LOW); landed the security-critical subset: H-1 tar symlink-chain traversal, M-3 tar NULL-write, M-5/M-6/M-7 xz OOB-read/DoS-hang/sha256-fail-closed, M-8+L-1 OOM-latch crash class (INFO-E), M-12 zstd concurrency lock, M-13 stream allocs; remainder → 2.5.10 |
| 2.5.8  | 2026-07-19 | **zstd encoder priced parse** — `_ze_mvalue` bit-cost match selection replaces raw length compares; repcode candidates at the lookahead position; corpus −9.9 %, no regression on any of 11 fixtures, beats `zstd -3` (zstd's default) on every fixture; fixes a 2.5.7 defect where the lazy lookahead inflated regular data 67 % |
| 2.5.7  | 2026-07-18 | **zstd encoder parse quality** — repcode-aware match finding + adaptive FSE sequence tables (per-block RLE/FSE_Compressed/Predefined); now *beats* `zstd -3` (the default level) by 4–11 % on real code/text/binary; structured/tabular +106 %→−6 % vs `zstd -1` |
| 2.5.6  | 2026-07-18 | **zstd encoder competitiveness + decoder hardening** — FSE literal weights + repeat offsets + lazy parse + 1..9 level knob (now *beats* `zstd -1` on source/binary/repetitive); decoder closed against 36 verified OOB/DoS paths + new `fuzz_zstd.fcyr` |
| 2.5.5  | 2026-07-18 | **Sovereign zstd encoder** `zstd_compress` (LZ77 + FSE sequences + Huffman literals) — completes the zstd codec; reference-`zstd -d`-validated, ~2-17 % behind `zstd -1` |
| 2.5.4  | 2026-07-18 | xz / bzip2 encoder throughput — output-byte-identical speedups (xz optimal-parse ~5× text / ~2.5× repetitive; bzip2 ~5% random) |
| 2.5.3  | 2026-07-18 | xz / bzip2 ratio cap (`*_decompress_with_ratio_cap`; `ERR_RATIO_LIMIT`) — DEFLATE-family zip-bomb defense extended to the last two batch decoders; closes INFO-F |
| 2.5.2  | 2026-07-18 | Toolchain pin refresh → Cyrius 6.4.66 (maintenance; no source/API/wire-format change) |
| 2.5.1  | 2026-07-10 | Per-codec distlib profiles (`[lib.zstd]` / `[lib.bzip2]` / `[lib.xz]` / `[lib.gzip]` / `[lib.tar]`) — pull one codec's closure, not the whole lib |
| 2.5.0  | 2026-07-10 | Sovereign zstd decode (`zstd.cyr`, 40/40 vs reference zstd v1.5.7) + shared `tar.cyr` cursor + pin → 6.4.43 |
| 2.4.9  | 2026-07-03 | `[lib.zlib]` distlib profile (`dist/sankoch-zlib.cyr`) + shared `runtime.cyr` seam extraction |
| 2.4.8  | 2026-07-01 | Undersized-array stack-smash sweep (cyrius 6.3.13+ stack-allocated locals) + pin → 6.3.18 |
| 2.4.7  | 2026-06-30 | bzip2 undersized-array stack-smash fix (cyrius 6.3.13+ stack-allocated locals) |
| 2.4.6  | 2026-06-25 | Streaming ratio cap (`*_dec_init_capped`) — incremental zip-bomb defense extending 2.4.5 to the streaming decode path |
| 2.4.5  | 2026-06-25 | Ratio-capped decompression (`*_with_ratio_cap`; `ERR_RATIO_LIMIT`; sit zip-bomb defense) + cyrius pin → 6.2.44 |
| 2.4.4  | 2026-06-18 | AGNOS-compatible lock primitives (`_sankoch_lock` / `_unlock` no-op under `CYRIUS_TARGET_AGNOS`; surfaced by kii) |
| 2.4.3  | 2026-06-17 | bzip2 encode (`bzip2_compress`; forward BWT block-sort; byte-identical to `bzip2 -9`) |
| 2.4.2  | 2026-06-17 | bzip2 decode (`bzip2_decompress` + `FORMAT_BZIP2` + CRC-32/BZIP2; BWT pipeline) |
| 2.4.1  | 2026-06-16 | xz / LZMA encode (`xz_compress`, optimal parse; `xz -d` round-trips) |
| 2.4.0  | 2026-06-16 | xz / LZMA decode (`FORMAT_XZ` + `xz_decompress` + CRC-64/XZ; decode-only) |
| 2.3.8  | 2026-06-16 | P(-1) closeout — 2.3.x line complete (zero audit findings) |

## Open INFOs carried forward

The **2.9.16 cap** ([`docs/audit/2026-12-08-2.9.x-closeout.md`](../audit/2026-12-08-2.9.x-closeout.md)) fixed its seven HIGHs, two MEDIUMs, a LOW and four INFOs (five more partly); every other finding (A1–A10 ids, and A7-25 found in the repairs) is pinned to one of 2.9.17–2.9.21 on the roadmap, none carried into 2.10.

The **2.8.6 closeout** ([`docs/audit/2026-10-13-2.8.x-closeout.md`](../audit/2026-10-13-2.8.x-closeout.md)) deferred C-11, C-28 to C-30 and C-36 to C-43, each pinned to a roadmap release. **C-28 and C-36 closed in 2.9.0** (with C-08's follow-through), **C-29, C-30 and C-37 in 2.9.2**, **C-43 in 2.9.3**, **C-40, C-41 and C-42 in 2.9.4**, **C-11 in 2.9.5**, **C-38 and C-39 in 2.9.9**. All twelve are closed; nothing is carried forward from it.

The **2.8.0 pre-release review** ([`docs/audit/2026-09-16-2.8.0-brotli-and-reset.md`](../audit/2026-09-16-2.8.0-brotli-and-reset.md)) is remediated: 0 HIGH · 4 MEDIUM · 15 LOW · 4 INFO, all fixed except R-22, which concerns an upstream cyrius doc. Both items it carried were closed at 2.8.6: the canary-arm residual (C-12, by the BSS lock and the locked builders) and the libbrotlidec mutation differential (531,490 decodes, 0 disagreements).

The **2.6.4 P(-1) ZIP-surface audit** ([`docs/audit/2026-07-20-zip-container.md`](../audit/2026-07-20-zip-container.md))
is fully remediated: 0 HIGH + 3 MEDIUM + 1 LOW confirmed, all fixed and regression-tested;
no INFOs carried forward from it (the one deferred-style note — hardening `zip-smoke.sh` to
per-run `mktemp` paths — is a test-harness nicety, not a library finding). The
**2.5.9/2.5.10 P(-1) audit** ([`docs/audit/2026-07-19-pre-2.6.0.md`](../audit/2026-07-19-pre-2.6.0.md))
is fully remediated: 1 HIGH + 13 MEDIUM + 5 LOW, all resolved. Closed items live in
`CHANGELOG.md`. What remains tracked:

- ~~**INFO-B**~~ — **CLOSED in 2.8.9.** The batch dictionary decoders stage the dictionary in `dst`, so `dst_cap` must hold `dict_len` plus the output (stricter than the `dst_cap >= dict_len` this entry used to say). `deflate_decompress_dict` / `zlib_decompress_dict` now say so, and `detect_error.tcyr` pins the boundary byte.
- ~~**INFO-C**~~ — **CLOSED in 2.9.4, kept.** The LZ77 chain walk's 8-byte compare loads unaligned (and since 2.9.0 so do the SWAR Adler-32, slice-by-8 and the inflate word copies). Under `qemu-aarch64` aligned and misaligned cost the same, which a translator always shows; ARMv8-A permits unaligned loads to normal memory at EL0 on Linux and macOS, a load inside one cache line costs what an aligned one does on current cores, and aligning would add byte loads to every compare. `[lib.core]` reads bytes only.
- **INFO-D** — **the never-freeing bump arena.** ⚠ **Corrected at 2.8.8.** From 2.5.10 to 2.8.7 this entry said no public API grows memory with repeated use. That was false when written. 2.5.10 removed the zstd and tar growth paths (zstd decode/encode 0 B/call; the tar ladder 1030 MB → 38 MB). But `br_init` and `bw_init` have taken their reader / writer from the arena on every call since 2.3.x. Measured at 2.8.8: 32 B per `zlib_decompress`, 40 B per `zlib_compress` (sit's filing, 2026-10-20, found the first). Every streaming context also keeps its allocation for the life of the process (65,728 B per `zlib_enc_init`). Also: a lazy init that fails part-way and is retried after an OOM orphans the allocations that succeeded. That was accepted as the cost of the M-8 completion-flag fix. **The batch half is CLOSED in 2.8.9**: the readers / writers are on the stack, and `heap_growth.tcyr` asserts zero growth over every public batch entry. **The per-context half is CLOSED in 2.9.5** (ADR 0008): every streaming family has a `_via` init (an arena, reused with `reset_via`: sixteen cycles of every family take nothing from the process heap), and a finished plain DEFLATE / zlib / gzip context gives its large blocks back to a pool the next plain init takes them from, so a `zlib_enc_init` → finish cycle keeps 240 B (65,728 at 2.8.8). Still per init on the bump arena: LZ4F's block buffer (64 KiB to 4 MiB), the buffered `stream_decompress_init`'s 64 KiB, and a dictionary init's copy (the tar cursor took `_via` and a caller allocator at 2.9.13, ADR 0011).
- ~~**INFO-E**~~ — **RESOLVED (negative) in 2.5.9**, encoder half completed in 2.5.10. First-call/partial OOM propagation *was* broken on the encode path; fixed with completion-flag guards + a partial-OOM-then-retry fault sweep across deflate/xz/bzip2/zstd.
- ~~**INFO-F**~~ — **CLOSED in 2.5.3.** Ratio cap extended to xz and bzip2 decode.
- ~~**INFO-I1**~~ — **CLOSED in 2.5.10.** `_sankoch_reset_tables()` now clears the xz/bzip2/crc64 *and* zstd lazy globals, and zstd/tar/stream allocations route through the `_sankoch_alloc` fault seam (74 sites), so their OOM paths are sweepable. zstd is in the OOM sweep; `fuzz_xz_truncate` added. The routing immediately caught a sticky-`_ze_oom` bug that would have poisoned every `zstd_compress` after one OOM.

---

*This file is the canonical source for live-state claims. CLAUDE.md must reference, never inline. Refresh in place at every release.*
