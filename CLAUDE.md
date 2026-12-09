# Sankoch — Claude Code Instructions

> **Core rule** (per [first-party-documentation § CLAUDE.md](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-documentation.md#claudemd)): this file is **preferences, process, and procedures** — durable rules that change rarely. Volatile state (current version, source line counts, test/assertion totals, in-flight slots, consumers, distribution targets) lives in [`docs/development/state.md`](docs/development/state.md), bumped every release. Do not inline state here — inlined state rots within a minor.

---

## Project Identity

**Sankoch** (Sanskrit: संकोच — contraction, compression) — Lossless compression library for AGNOS.

- **Type**: Shared library (include-based) + distlib bundle
- **License**: GPL-3.0-only
- **Language**: Cyrius (toolchain pinned in `cyrius.cyml [package].cyrius`)
- **Version**: `VERSION` at the project root is the source of truth — do not inline the number here
- **Genesis repo**: [agnosticos](https://github.com/MacCracken/agnosticos)
- **Standards**: [First-Party Standards](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-standards.md) · [First-Party Documentation](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-documentation.md)
- **Shared crates**: [shared-crates.md](https://github.com/MacCracken/agnosticos/blob/main/docs/development/planning/shared-crates.md)

## Goal

Own lossless compression. One library provides LZ4, LZ4F, DEFLATE, zlib, gzip, xz, bzip2, zstd, and Brotli de/compression, plus a shared tar cursor and a block's rate estimate for RDO encoders, for everything downstream: ark packages, AGNOS initrd, git object reads, shravan/tarang container formats. Zero external dependencies, zero C FFI, zero shell-outs to `gzip`.

## Current State

> Volatile state lives in [`docs/development/state.md`](docs/development/state.md) —
> current version, source lines, test/assertion counts, distlib lines, in-flight
> slots, recent shipped releases, consumers, distribution targets. Refreshed every
> release.
> Historical release narrative lives in [`CHANGELOG.md`](CHANGELOG.md) (per-tag chronology).
> Forward ladder lives in [`docs/development/roadmap.md`](docs/development/roadmap.md).

This file (`CLAUDE.md`) is durable rules.

## Scaffolding

Project predates `cyrius init` / `cyrius port` — it was originally hand-scaffolded but has since been retrofitted onto the first-party layout. Going forward, new structural elements use the tools; **do not manually create new project structure** beyond what's already in place.

## Quick Start

```bash
cyrius deps                              # resolve stdlib into lib/
cyrius build src/lib.cyr build/sankoch   # compile-check (library — emitted binary is trivial)
cyrius test                              # all tcyr suites (auto-discovered)
cyrius test tests/tcyr/xz_compress.tcyr  # one split suite (codec × direction)
cyrius fuzz                              # all fuzz harness functions
cyrius bench tests/bcyr/sankoch.bcyr     # throughput + SIZE lines
bash scripts/size-gate.sh                # every encoder's SIZE rows vs tests/bcyr/size-baseline.txt (--update to rewrite)
cyrius distlib                           # → dist/sankoch.cyr (full)
cyrius distlib core                      # → dist/sankoch-core.cyr (kernel-safe LZ4 decompress)
cyrius distlib zip                       # → dist/sankoch-zip.cyr (ZIP container profile)
cyrius distlib brotli                    # → dist/sankoch-brotli.cyr (Brotli decode only)
cyrius distlib woff                      # → dist/sankoch-woff.cyr (zlib closure + Brotli: WOFF 1.0 + WOFF2)
bash scripts/profile-link-gate.sh        # every bundle registers its resets, links, runs, survives alloc_reset
bash scripts/brotli-smoke.sh             # local: Brotli differential vs reference `brotli -d` (needs the CLI)
bash scripts/brotli-encode-smoke.sh      # local: every encoder quality decoded by reference `brotli -d` (--sizes: vs `brotli -q N`)
bash scripts/lz4f-smoke.sh               # local: LZ4F decode (batch + streaming) vs reference `lz4 -d` (needs the CLI)
bash scripts/zstd-smoke.sh               # local: zstd decode vs `zstd -d` 1.6.0+, verdict and bytes (needs zstd, python3)
bash scripts/xz-smoke.sh                 # local: .xz / .lzma decode vs `xz -dc` and liblzma's .lzma decoder (needs xz, python3)
bash scripts/bzip2-smoke.sh              # local: bzip2 decode vs `bzip2 -dc`, and the encoder's output through it (needs bzip2, python3)
bash scripts/simd-asm.sh --check         # local: every asm block == its source, found in a built binary, math right natively and (2.9.21) on aarch64 under qemu (binutils, gcc, qemu)
bash scripts/name-census.sh              # local: no top-level name shared with another leaf of the pinned stdlib
bash scripts/core-gate.sh --self-test    # [lib.core] calls only itself and builtins: no alloc / syscall / mutex (CI and release, 2.9.19)
```

Full command reference: [`docs/guides/cyrius-usage.md`](docs/guides/cyrius-usage.md).

## Architecture (at a glance)

```
src/
  lib.cyr          — Include chain (stdlib + domain modules) + public API + the full bundle's `_sankoch_reset_tables`
  types.cyr        — Enums: formats (incl. FORMAT_LZ4F), errors, limits        [core]
  xxhash32.cyr     — xxHash32 batch (helpers + enum) — kernel-safe              [core]
  checksum.cyr     — Adler-32 (SWAR + an x86_64 SSSE3 kernel + an aarch64 NEON kernel, 2.9.12) / CRC-32 / CRC-64-XZ / CRC-32-BZIP2 + incremental state APIs (alloc-using; the CRC read entries build their own table); CRC-32 = slice-by-8 + an x86_64 PCLMULQDQ fold + aarch64 CRC32X (three chains merged by PMULL where the CPU has it, 2.9.12; ADR 0010); every asm block from a source under docs/sources/ (architecture 006); SANKOCH_NO_SIMD compiles the vector routines out; a private SHA-256 for xz's check (2.9.14); the public CRC entries lock around `_inner` bodies the codecs call, unlocked only when `_sankoch_arena_quiet()` and their table allow (2.9.16)
  bitreader.cyr    — LSB-first bit-stream reader (DEFLATE)
  bitwriter.cyr    — LSB-first bit-stream writer (DEFLATE)
  huffman.cyr      — Huffman build/decode, fixed trees, optimal trees (all private since 2.9.0); the length / code builders from a used-symbol list (2.9.15)
  lz77.cyr         — Sliding window match-finder, epoch tables (never cleared per call; 4-byte entries under a 2^31 epoch, renormalized past it by a multiple of 32,768, output-identical, 2.9.11), _lz77_rebase (all private)
  lz4_decode.cyr   — LZ4 block + frame-stream decompress (frames, skippable frames, legacy frames 2.9.14, ADR 0012; exact 8-byte copies, 2.9.19) + LZ4F enum; the skippable-frame step detect_format and tar_open_auto share (2.9.18); a declared content size of 0 is unknown (2.9.19) — kernel-safe [core], held to it by scripts/core-gate.sh
  lz4.cyr          — LZ4 block + frame compress (one block writer for batch and streaming frames, raw when smaller; lz4_compress_bound / lz4f_compress_bound, 2.9.19) + lz4f_enc_* + lz4f_dec_*
  deflate.cyr      — DEFLATE de/compress (batch inflate: _inflate_fast + careful phase), adaptive blocks (a block's passes over the symbols it uses, 2.9.15), every block stored when smaller and deflate_compress_bound (2.9.19, architecture 010), dict, deflate_enc_* + deflate_dec_* (a drain-mode stop on a full ring gives back the bytes it holds, 2.9.16; a gzip member's history starts at the member, and the write that ends a stream counts exactly its bytes, 2.9.19)
  zlib.cyr         — zlib wrapper + FDICT batch + zlib_enc_* + zlib_dec_* (a dictionary only under FDICT, hashed at init, 2.9.19)
  gzip.cyr         — gzip wrapper + concatenated batch + gzip_enc_* + gzip_dec_* + the capped pair (2.9.0); `gzip -d`'s rule after the last member (2.9.19; any lone non-zero byte corrupt, the pre-RFC magics trailing, 2.10.0, ADR 0015) and a whole-stream default ceiling (2.9.19)
  xz.cyr           — .xz de/compress: container + LZMA2 + LZMA range coder, optimal-parse encoder; what LZMA cannot shrink goes out as uncompressed chunks, the next LZMA chunk resetting state and the plan's stale reps rewritten (xz_decompress / xz_compress); SHA-256 checks and .lzma decode as liblzma's decoder reads it (lzma_decompress, 2.9.14, ADR 0012); `xz -d`'s verdicts behind valid CRCs (padding only after a stream, minimal integers, a SHA-256 Index digest, reserved check IDs at the header), a filter chain read whole, a reset by lc / lp, the DP's relaxation run (2.9.20); Delta and the eight BCJ filters decoded in place over each block's output (2.9.22, ADR 0012); the encoder's memo tables in its arena DP scratch, not BSS (2.10.0)
  bzip2.cyr        — .bz2 de/compress: bit reader/writer + Huffman + MTF/RLE2 + inverse/forward BWT + RLE1 (bzip2_decompress / bzip2_compress); read as bzip2 1.0.8 reads it (more than 18,002 selectors, randomised blocks by BZ2_rNums, a run of four with no count and a header cut short refused), a byte MTF list, working sets sized to the call (2.9.20; doubling to 65,536 entries, then a whole block, 2.10.0)
  zstd.cyr         — RFC-8878 zstd de/compress: FSE/Huffman + repcode-aware + adaptive-FSE-table encoder; Frame_Content_Size and the XXH64 content checksum verified, Repeat reusing whatever table the previous block used (2.9.16); verdicts held to `zstd -d` 1.6.0's (frame independence, Block_Maximum_Size, the window, exact stream ends, `SANKOCH_ERR_*` codes, the 16 MB ceiling with `zstd_decompress_capped` / `_with_ratio_cap`; 2.9.17, ADR 0013); head table with an epoch base (never cleared per call) and a journal undoing a block's parse attempts (zstd_decompress / zstd_compress / zstd_compress_level); offset codes to 31 in a stream's own table and no empty Huffman stream (2.10.0, ADR 0013 amended)
  brotli.cyr       — RFC 7932 Brotli DECODE: prefix codes, context maps + IMTF, block switching, dictionary transforms (brotli_decompress / _capped); a one-symbol context map filled at once and an IMTF run done at once, two-sided so it never costs more than its steps (2.9.21; 2.10.0), the tree caps from the workspace enum, the dictionary's length checked before its hash (2.9.21)
  brotli_enc.cyr   — RFC 7932 Brotli ENCODE, [lib] only: bucketed-hash LZ77, an optimal parse at qualities 10–11 (2.9.15: a flat-priced candidate; trial parses' hash inserts journaled), context modeling and block splitting by exact cost (2.9.15: up to 2,048 per-type literal inputs from quality 9), static-dictionary references, codes from RLE-smoothed counts where cheaper (2.9.15), stored fallback (brotli_compress / _level / _bound)
  brotli_dict.cyr  — RFC 7932 dictionary geometry (NDBITS / DOFFSET) + FNV-1a self-check; the bytes are cyrius.cyml [embed] _brotli_dict_bin
  tar.cyr          — shared tar cursor; tar_open_auto dispatches to gzip/xz/bzip2/zstd/LZ4 (skippable frames stepped over, 2.9.18); tar_open_gzip walks a .tar.gz through a drain decoder, data by tar_read, tar_close ends a walk early (2.9.18); every open has a _via (2.9.13, ADR 0011); the ustar prefix only under POSIX's magic (2.9.16); GNU base-256 numbers, `D` dumpdirs, signed checksums and type `7` read, a PAX global path / linkpath / size refused (ADR 0014), the symlink ledger seeded (2.9.18), exact names unless tar_set_casefold (2.10.0, ADR 0016), GNU sparse PAX members refused and a volume label read past (2.10.0)
  zip.cyr          — PKZIP .zip container: reader + writer, Zip64, streaming, Unix metadata; each member decoded into its declared size, overlapping members refused, bytes before / after an archive read, local and central headers compared, the ledger seeded, zip_bound_member_streamed (2.9.18); exact names unless zip_set_casefold (2.10.0, ADR 0016)
  zip_methods.cyr  — ZIP methods 12/93/95 (bzip2/zstd/xz); kept out of [lib.zip]
  stream.cyr       — Streaming dispatch (compress + buffered/incremental decompress); the buffered mode takes only what `decompress` routes and closes at finish (2.9.20)
  cost.cyr         — rate estimate (2.9.10, ADR 0009; the stash's bound stated and checked, 2.9.21), [lib] only: sankoch_cost_* prices a candidate block in Q16 bits under zstd / DEFLATE models, an optimal parse of the last 16 bytes of history (provisional) and the block; context-owned (no lock, no lazy global), a block call journals and undoes its chain inserts, the base parse's cache is exact only while a provisional position parses alike with or without a block (architecture 009)
  runtime.cyr      — shared runtime seam: API lock (`_sankoch_mtx`, a BSS cell; _sankoch_lock/_unlock), `_sankoch_null_buf` (every public buffer entry refuses NULL with a length, 2.10.0) + alloc seam + alloc_reset() detection (arena guard; `_sankoch_arena_quiet`, its read-only check, 2.9.16)
  reset_<p>.cyr    — per-profile `_sankoch_reset_tables` dispatcher, listed last in [lib.<p>] (lib.cyr defines the full bundle's)
programs/
  core_smoke.cyr   — Kernel-safe tripwire: links ONLY [core] modules
  brotli_smoke.cyr — decode driver for scripts/brotli-smoke.sh
  brotli_encode_smoke.cyr — encode driver (qualities 0..11) for scripts/brotli-encode-smoke.sh
  lz4f_smoke.cyr   — LZ4F decode driver (batch + streaming) for scripts/lz4f-smoke.sh
  xz_smoke.cyr     — .xz / .lzma decode driver for scripts/xz-smoke.sh (2.9.14)
  bzip2_smoke.cyr  — bzip2 decode + encode driver for scripts/bzip2-smoke.sh (2.9.20)
  zstd_smoke.cyr   — zstd decode driver for scripts/zstd-smoke.sh (a corpus, two passes: 2.9.17)
  zstd_encode_smoke.cyr — zstd encode driver for scripts/zstd-encode-smoke.sh
  deflate_flush_smoke.cyr — RFC 7692 sync-flush driver for scripts/deflate-flush-smoke.sh (2.7.9)
  tar_smoke.cyr    — the tar cursors over every envelope, for scripts/tar-smoke.sh
  zip_smoke.cyr    — ZIP read + write driver for scripts/zip-smoke.sh
scripts/
  profile-link-gate.sh — per-profile registration + link + run + alloc_reset + AGNOS gate (CI/release); --list-profiles
  name-census.sh   — every top-level name of a bundle vs every other leaf of the pinned stdlib (local; run at pin moves)
  brotli-smoke.sh / brotli-craft.py / brotli-manifest.py / brotli_ref_decoder.py — Brotli reference tooling (tests/data/brotli/)
  brotli-encode-smoke.sh — Brotli encoder interop vs reference `brotli -d`, sizes vs `brotli -q N`
  lz4f-smoke.sh / lz4f-smoke.py — LZ4F decode differential vs reference `lz4 -d` (a seeded ~5,000-case corpus, legacy frames included); encode direction: both encoders' frames through `lz4 -dc`, blocks within the end conditions (2.9.19)
  xz-smoke.sh / xz-smoke.py — .xz and .lzma decode differential vs `xz -dc` and liblzma's .lzma decoder (2.9.14; driver programs/xz_smoke.cyr); edits behind recomputed CRCs (2.9.20); every BCJ / Delta filter (2.9.22)
  xz-filter-vectors.py — rebuilds tests/data/xz/filters (39 `xz`-made filter streams and their `xz -dc` lengths / CRC-32s) for xz_decompress.tcyr (2.9.22; --check)
  bzip2-smoke.sh / bzip2-smoke.py — bzip2 differential vs `bzip2 -dc` 1.0.8: reference output, crafted blocks and mutants, verdict and bytes; the encoder's output at every level decoded by it (2.9.20; driver programs/bzip2_smoke.cyr)
  zstd-smoke.sh / zstd-smoke.py — zstd decode differential vs `zstd -d`: crafted, reference and ~3,000 mutated frames, verdict and bytes, ADR 0013's four differences recognized from the stream (2.9.17; 2.10.0: single-segment windows, another format after the frames; driver programs/zstd_smoke.cyr)
  simd-asm.sh      — every asm block's bytes from its source under docs/sources/ (GNU as); --check: src/ matches, the block is in a built binary, native math, the aarch64 math under qemu (2.9.21); --no-simd (CI): no vector routine in a -D SANKOCH_NO_SIMD image, x86_64 or aarch64
  core-gate.sh     — the [lib.core] modules call only each other and builtins, and name no alloc / syscall / sys_* / mutex_* / lock (CI and release; --self-test plants nine forms; 2.9.19)
  crc32-arm3-k.py  — local: derives crc32_arm3.S's two PMULL merge constants and checks merged groups against zlib
  size-gate.sh     — the bench's SIZE rows (every encoder) against tests/bcyr/size-baseline.txt (CI; 2.9.16); --update rewrites it, the reason in the CHANGELOG
  zstd-encode-smoke.sh — the zstd encoder's frames decoded by the reference `zstd -d`
  deflate-flush-smoke.sh — RFC 7692 sync-flush frames both ways against Python's zlib (2.7.9)
  tar-smoke.sh     — the tar cursors against GNU tar's archives in every envelope (plain, gz, xz, bz2, zst, pzstd, lz4)
  zip-smoke.sh     — the ZIP reader and writer against unzip / bsdtar / Python zipfile, both ways
  compare-sizes.sh — informational: the bench's SIZE rows beside Python zlib's and lz4's sizes
  version-bump.sh  — writes VERSION (cyrius.cyml reads it through ${file:VERSION})
tests/tcyr/        — codec×direction suites, the containers (zip, tar: both cursors entry for entry, memory flat from one entry to 33.5 MiB, header variants, PAX globals, the ledger under chosen collisions, tar_close, LZ4 and skippable sniffing, 2.9.18), and cross-cutting suites: checksum, detect_error (every public buffer entry's NULL refusal, 2.10.0), ratio_cap, output_cap, stream (the buffered mode grown past 64 KiB for every format, its close, 2.9.20), git_object, arena_reset (every lazy global across alloc_reset()), oom_matrix (every allocation of 28 operations faulted, then retried), heap_growth (no arena growth across calls), deep_huffman, deflate_block_boundary, deflate_sync_flush, bounded_work (work budgets on adversarial inputs: W1-W7), decoder_placement (every decoder against PROT_NONE pages; drain mode on both sides of each write, 2.9.19), deflate_paths (the DEFLATE encoders' identity table, bounds and stored blocks, exact capacity, a _via encoder across a reset, the length builders' Kraft sums), deflate_stream (per-context state, drain mode, duplex RFC 7692), cost (the rate estimate's no-trace, path, accuracy and provisional-bound cells), the two `*_raw_include` suites (a bundle with nothing else, built `--no-deps` in CI); zstd_decompress holds frames the encoder never writes against `zstd -d`; tests/data/ holds the Brotli corpus (MANIFEST.tsv) and the xz filter vectors (2.9.22) + _harness.tcyr (shared, portable to macOS arm64); counts in state.md
tests/bcyr/        — benchmarks (sankoch.bcyr) + size-baseline.txt (the SIZE gate's rows)
fuzz/              — fuzz harnesses (lz4, deflate, xz, bzip2, zstd, zip, brotli, brotli_enc, crc32, adler32, cost, tar — auto-discovered via fuzz/*.fcyr, all wired into CI)
dist/
  sankoch.cyr      — full distlib bundle; ships as lib/sankoch.cyr in Cyrius stdlib
  sankoch-core.cyr — kernel-safe profile; consumed as a DIRECT dep (not folded into
                     the Cyrius stdlib — do not expect it in ~/.cyrius/lib/)
  sankoch-<p>.cyr  — lean per-codec/container profiles (zlib/gzip/xz/bzip2/zstd/zip/zipall/tar/brotli/woff)
cyrius.cyml        — package manifest (toolchain pin, [deps], [lib] + [lib.core] + per-codec profiles); the ONLY list of profiles
```

Modules tagged `[core]` are members of `[lib.core]` — the kernel-safe profile consumed by the AGNOS initrd loader. They contain no `alloc()`, no syscalls, and no mutex usage.

**Include order matters.** `src/lib.cyr` declares the full chain: stdlib first, then domain modules in dependency order. Stdlib includes live **only** in `lib.cyr` — never in individual domain modules. Domain modules are flat: zero transitive includes, which is what makes `cyrius distlib` (strip-include concatenation) produce a compile-clean bundle.

Per-file line counts and the current `[core]` total are in [`docs/development/state.md` § Source](docs/development/state.md#source).

## Key Principles

- **Correctness is the optimum sovereignty** — wrong compression silently corrupts data. Every DEFLATE round-trip must match a known-good zlib output byte-for-byte.
- **Own the stack** — zero external dependencies; every byte in this tree.
- **Modular by profile — every lossless codec lives here.** The per-codec distlib profiles (`cyrius distlib <codec>`) let a consumer pull only the closure it needs, so adding a compression format never bloats consumers that don't use it. sankoch is therefore the home for *all* lossless-compression codecs (Zstandard included — decode shipped 2.5.0, encode shipped 2.5.5, competitive 2.5.6–2.5.8, then the optimal-parse + cross-block-window ladder 2.7.3–2.7.5 that made it beat `zstd -19` on record data) — no "it deserves its own crate" carve-outs. **Lossy** codecs are not sankoch's: GPU texture compression (BC1–BC7 / ASTC) lives in mabda, which leans on sankoch's lossless primitives such as KTX2 Zstandard / ZLIB supercompression (`docs/adr/0004-gpu-texture-compression-in-mabda.md`).
- **Numbers don't lie** — never claim a performance improvement without before/after benchmark numbers.
- **Test after EVERY change**, not after the feature is done.
- **ONE change at a time** — never bundle unrelated changes.
- **Study the RFCs** — RFC 1951 is the DEFLATE bible; read before writing code.
- **Reference-CLI compatibility is load-bearing** — zlib output must decode via Python `zlib.decompress`; gzip via `gunzip`; LZ4F via `lz4 -dc`; ZIP via `unzip` / `bsdtar` / Python `zipfile`; Brotli decode must agree with `brotli -d` (verdict and bytes), and every Brotli encoder quality must decode via `brotli -d`; the LZ4F and xz decoders must agree with `lz4 -d` and `xz -d` (verdict and bytes, 2.8.6; LZ4F measured by `scripts/lz4f-smoke.sh`, whose only allowed differences are ADR 0005's; xz and .lzma by `scripts/xz-smoke.sh`, .lzma held to liblzma's decoder, the `xz` CLI's dictionary heuristic ADR 0012's recorded difference (BCJ / Delta chains were refused through 2.9.21, recorded as a second difference at 2.9.20, and decode since 2.9.22); bzip2 with `bzip2 -d`, both directions, by `scripts/bzip2-smoke.sh` (2.9.20); zstd by `scripts/zstd-smoke.sh`, its four recorded differences ADR 0013's, 2.9.17 / 2.10.0; gzip after the last member as `gzip -d` reads it, ADR 0015), and a decoder must enforce what its encoder's stream declares (the xz dictionary, the zstd window), or self round-trips cannot catch an encoder that over-reaches. The 1.6.1 xxHash32 bug is the cautionary tale (self-consistent round-trips hid a spec divergence for months).

## Rules (Hard Constraints)

- **Read the genesis repo's CLAUDE.md first** — [agnosticos/CLAUDE.md](https://github.com/MacCracken/agnosticos/blob/main/CLAUDE.md)
- **Do not commit or push** — the user handles all git operations
- **NEVER use `gh` CLI** — use `curl` to the GitHub API if needed
- Do not add external dependencies — zero-dep is load-bearing
- Do not depend on sigil for Adler-32 / CRC-32 / xxHash32 — they're inline (30-line primitives that live inside the compression format specs anyway)
- Do not skip spec verification — every DEFLATE test must round-trip against known-good zlib output
- Do not hand-edit `dist/*.cyr` — regenerate with `cyrius distlib [<profile>]`
- Do not hand-edit the machine code between any `BEGIN` / `END <name>.S` markers in `src/checksum.cyr` — edit the routine's source under `docs/sources/`, regenerate with `scripts/simd-asm.sh <name>`, and pass its `--check` (`docs/architecture/006-crc32-pclmul-asm.md`). A routine that touches vector registers sits under `#ifndef SANKOCH_NO_SIMD`
- Do not declare `_brotli_dict_bin` / `_brotli_dict_bin_len` in source — cyrius generates both from `cyrius.cyml [embed]` (`docs/sources/brotli/dictionary.bin`), and refuses an `[embed]` name another declaration owns. The dictionary changes only by replacing that file
- Do not add Cyrius stdlib includes in individual `src/*.cyr` — `src/lib.cyr` owns the whole include chain
- Do not hardcode toolchain versions in CI YAML — read `cyrius.cyml` (`cyrius = "X.Y.Z"` pin is the only source of truth)
- Do not add `v` prefix to version tags — bare semver only
- Do not re-vendor stdlib into `src/` — `cyrius deps` manages `lib/`
- **Build with `cyrius build`, never raw `cat file | cycc`** — the manifest auto-resolves deps and prepends includes

## Key Constraints (load-bearing invariants)

- **All mutable state behind one mutex.** The compression globals (bitreader, bitwriter, hash tables, Huffman tables, symbol buffers) serialize on `_sankoch_lock()` / `_sankoch_unlock()`. No per-call allocation on the hot path. The mutex is a BSS cell (2.8.6): never an arena pointer, never created lazily. A public entry that touches shared tables takes the lock around an `_inner` body, and the codecs (already holding it) call the `_inner` form. A streaming context owns the state that outlives a call and takes the lock per call (ADR 0008): the call points the module globals at the context's tables on entry and restores them on its one exit path, so a global that keeps streaming state between calls joins that swap (architecture 008). A finish closes the context, so a second finish or a write after it is refused.
- **Integer math only, i64 or fixed-size strings. No floating point — anywhere.**
- **Every public name carries its namespace.** The stdlib is one global namespace: error codes are
  `SANKOCH_OK` / `SANKOCH_ERR_*` / `SANKOCH_ERR_TAR_*` (never a bare `OK` / `ERR_*`, which cyrius's lint
  reserves for sakshi), constants are `const` with a format prefix (`TAR_*`, `ZIP_*`), and primitives that
  share the library's tables are `_`-private. Run `scripts/name-census.sh` before adding a top-level name
  and at every pin move; a `const` beside another leaf's same-name `var` is a hard error.
- **Per-byte loops are shaped around cyrius's five registers** (architecture 007): a function keeps at most
  five locals in registers and no parameters, so a hot loop has exactly its five hottest values as locals,
  takes the rest as parameters, and declares nothing after the loop. Re-measure (A/B, `taskset`) before
  restructuring one; the box is often loaded by other jobs.
- **Stack arrays: `var buf[N]` is N bytes, not N×8.** Use `&buf` for `load*`/`store*` addresses. At **top
  level** a bare `var a[N]` is N 8-byte slots (N×8 bytes, in the binary's data): write new tables in the
  explicit form, `var a: i64[N]` / `var a: u8[N]`, so the size says what it means. Every top-level table
  counts toward cyrius's static-data advisory (a warning past 128 KiB of globals, which CI fails on since
  2.10.0): a working table of kilobytes that only one codec's path uses belongs in that codec's lazily
  allocated arena block (registered with the reset dispatchers), not in BSS that every bundle carries.
- **Bundle gate.** CI regenerates every `dist/` bundle (profile list from `cyrius.cyml`) and fails on drift or an untracked bundle.
- **Reset registration.** A module that memoizes an arena pointer defines `_<module>_reset_tables` and registers it in `lib.cyr`'s `_sankoch_reset_tables` AND in every `src/reset_<profile>.cyr` whose profile lists the module; a new lazy global also goes into the `arena_reset.tcyr` inventory cell. A memoizing public entry reachable without the lock takes the lock (whose entry runs the guard) around an `_inner` body, and a codec already holding the lock calls the `_inner` form; nothing runs the guard without the lock. The checksum read entries may skip the lock only when `_sankoch_arena_quiet()` (read-only) finds nothing for the guard to do and their table is published; builders build into a local and publish last (2.9.16, audit A10-1 / A10-2; `docs/architecture/002-lazy-globals-and-alloc-reset.md`). See `docs/architecture/003-per-profile-reset-dispatch.md`.
- **One sankoch bundle per program.** Profiles are closures, not layers; two in one program duplicate `runtime.cyr`'s globals and run the wrong reset. A consumer needing two codecs gets a profile that carries both (e.g. `[lib.woff]`).
- **The Brotli encoder writes a meta-block compressed only when it is no larger than stored** (that is what makes `brotli_compress_bound` hold), and its distance ring mirrors the decoder's push rule, restored with every stored meta-block. Any ratio change (dictionary, block splitting) keeps both; the optimal parse (2.9.6) only chooses commands, whose distance codes are recomputed forward against the real ring, and restores the writer, ring and hash between the candidates it measures. Block splitting (2.9.7) only chooses how a category is coded, and writes it split only when its exact bit count (which must equal what the writer writes: `brotli_compress.tcyr` E12) is lower; the switch writer mirrors the decoder's type ring. A static-dictionary reference (2.9.8) never pushes the ring, is coded with an explicit distance past the decoder's max_distance, and writes only bytes the decoder's own `_brd_dict_into` expansion produces; its command carries the word's length (`BRE_WS_CLEN`) apart from the bytes it writes. A code built from smoothed counts (2.9.15) is chosen inside `_bre_store_code`, which every exact count and every write go through, and the optimal parse prices with the unsmoothed lengths; a trial parse's hash inserts are journaled and undone, and a new candidate (the flat-priced pass) is only ever kept by its written size. See `docs/architecture/005-brotli-encoder-invariants.md`.
- **The Brotli dictionary is an `[embed]`.** cyrius prepends the `_brotli_dict_bin` module (122,784 bytes) to **every** compile in this project — tests, fuzzers, programs, the link-gate probes — and writes it into a bundle only when that bundle's `[lib...] embed` lists it (`[lib]`, `[lib.brotli]`, `[lib.woff]`). A profile whose modules call it must list it, or `cyrius distlib` refuses the bundle. (The NUL-literal rule this line used to state was retired at 2.8.3 — the pin is past cyrius 6.6.15's interning fix; see `docs/architecture/004-string-literal-nul-rule.md`.)

## Process

### P(-1): Scaffold Hardening (before each minor cut)

Run before opening any minor; closes any debt the previous minor accreted. See the latest [`docs/audit/`](docs/audit/) entry for the most recent run's findings.

0. Read CHANGELOG + roadmap — know what was intended.
1. **Cleanliness gates**: `cyrius build` 0 warnings on library path; `cyrius lint` per source file 0 warnings; `cyrfmt --check` diff-clean across `src/` + `programs/` + `tests/` + `fuzz/`; `cyrius vet src/lib.cyr` clean.
2. **Test sweep**: every tcyr suite green; all fuzz harnesses green.
3. **Benchmark baseline**: `cyrius bench tests/bcyr/sankoch.bcyr`, save CSV to `docs/benchmarks/YYYY-MM-DD-*.md`.
4. **Internal deep review** — gaps, optimizations, correctness.
5. **External research** — RFC errata / zlib / lz4 reference changes since the last audit.
6. **Security audit** — `docs/audit/YYYY-MM-DD-*.md`.
7. **Additional tests / benchmarks** from findings.
8. **Post-review benchmarks** — prove the wins.
9. **Documentation audit** — CLAUDE.md, roadmap, state.md, CHANGELOG, README, doc-health.
10. **Repeat if heavy** — keep drilling until clean.

### Work Loop (continuous)

1. Work phase — implement algorithm, add tests/benchmarks.
2. Build: `cyrius build src/lib.cyr build/sankoch`.
3. Test: `cyrius test` (all suites) — 0 failures.
4. Benchmark: throughput (MB/s) and ratio for changes in the hot path.
5. Audit: verify against spec (RFC 1951, LZ4 block format, etc.).
6. Documentation — CHANGELOG, roadmap, state.md.
7. Version check — `VERSION`, `cyrius.cyml` pin, CHANGELOG header in sync.
8. Return to step 1.

### Closeout Pass (before every minor/major bump)

1. Full test suite — 0 failures on every tcyr suite.
2. Benchmark run — `cyrius bench`, save CSV; compare against prior closeout.
3. Dead code audit — review `dead:` list from `cyrius build`; unreferenced public functions should be removed or justified.
4. Stale comment sweep — old version refs, outdated TODOs.
5. Security re-scan — `grep sys_system` (must be zero in `src/`), unchecked writes, buffer size mismatches.
6. Downstream check — Cyrius stdlib `lib/sankoch.cyr` matches `dist/sankoch.cyr`.
7. CHANGELOG / roadmap / state.md / doc-health sync — docs reflect current state; `VERSION`, `cyrius.cyml` pin, CHANGELOG header, intended git tag all consistent.
8. Every bundle regenerates cleanly (`cyrius distlib [<profile>]` for each of `scripts/profile-link-gate.sh --list-profiles`; each carries the version header).
9. Clean rebuild — `rm -rf build lib && cyrius deps && cyrius build`.

### Task Sizing

- **Low/Medium effort**: batch freely — multiple items per cycle.
- **Large effort**: small bites only — break into sub-tasks, verify each before moving on. The 2.3.0 streaming-decompression arc shipped as 6 sequential bites; that pattern is the template.
- **If unsure**: treat it as large.

## CI / Release

- **Toolchain pin**: `cyrius = "X.Y.Z"` field in `cyrius.cyml [package]`. CI and release both read this; no hardcoded version strings in YAML.
- **Tag filter**: release workflow triggers on bare semver tags (`2.0.0`, not `v2.0.0`).
- **Version-verify gate**: release asserts `VERSION == git tag` before building.
- **Build, Vet, Test, Fuzz** (ci.yml and release.yml): `cyrius vet src/lib.cyr`; a `CYRIUS_DCE=1` build of `src/lib.cyr` that must print no `warning` (2.10.0) and whose output is verified as an ELF; the Test loop over every `tests/tcyr/*.tcyr` (`_`-prefixed files skipped); every `fuzz/*.fcyr` under `timeout 60`; the raw-include gate builds the `*_raw_include` suites `--no-deps` (at least two must exist), so a bundle compiles with no manifest prepend.
- **Security Scan and Documentation jobs** (ci.yml): no raw execve / fork syscall, no `sys_system`, `sys_open` or `sys_write` in `src/`'s code lines, and no bare `var name[N]` buffer of 64 KB or more (the typed `var a: u8[N]` form is not scanned); the required files exist (README, CHANGELOG, VERSION, CONTRIBUTING, SECURITY, LICENSE, `cyrius.cyml`) and the CHANGELOG names VERSION.
- **Lint gate**: CI runs `cyrius lint` per source; treat warnings as errors.
- **Format gate**: CI runs `cyrfmt --check`; drift fails the build.
- **Dist gate**: CI regenerates every bundle via `cyrius distlib [<profile>]`, looping over `scripts/profile-link-gate.sh --list-profiles` (never a hand-kept YAML list), and fails on drift or an untracked bundle.
- **SIZE gate** (2.9.16): CI runs the bench and `scripts/size-gate.sh`, which compares the SIZE rows (every encoder, at fixed levels and inputs) with `tests/bcyr/size-baseline.txt`; a change in any pinned output's size fails until the baseline is rewritten (`--update`) in the same change, with the reason in the CHANGELOG.
- **Profile link gate**: `bash scripts/profile-link-gate.sh` in CI and release — per profile: reset registration, reachable-call link probe, reference vectors before/after `alloc_reset()`, and a lock-only `--agnos` DCE probe. A new `[lib.<name>]` needs a `probe_body_<name>`.
- **No Python in CI** (2.8.3): the dictionary regen + `cmp` step and the NUL-literal gate retired with `[embed]`; the dist gate is the dictionary's freshness check (a changed `dictionary.bin` is a drifted bundle).
- **Kernel-safe tripwire**: CI builds + runs `programs/core_smoke.cyr` linked against the `[lib.core]` modules only. It cannot see an alloc / syscall / mutex call (the stdlib is prepended), so `scripts/core-gate.sh` (CI and release, with its `--self-test`, 2.9.19) checks the modules' source for them.
- **aarch64 cross-build**: hard gate in both ci.yml and release.yml; expects `cycc_aarch64` in the Cyrius bundle (renamed from `cc5_aarch64` at Cyrius 6.0).
- **aarch64 under qemu-user** (2.9.4, ci.yml): the checksum and gzip_decompress suites, `fuzz_crc32` and (2.9.12) `fuzz_adler32` and the `-D SANKOCH_NO_SIMD` checksum suite cross-built and run under `qemu-aarch64` (installed with apt in the step), so the CRC32X, PMULL and NEON machine code is executed, not only built. qemu times its translator: speed claims come from `ssh pi` / `ssh ecb`.
- **No-SIMD build** (2.9.4, C-40; ci.yml and release.yml): the checksum suite built with `-D SANKOCH_NO_SIMD` runs, and `scripts/simd-asm.sh --no-simd` requires every vector routine's bytes to be absent from that image, x86_64 and (2.9.12) aarch64 (the step installs binutils-aarch64-linux-gnu).
- **No lock gate**: sankoch is stdlib-only (zero git deps), so there is no `cyrius.lock` to verify against. The stdlib pin comes from the toolchain version itself.
- **Concurrency**: CI uses `cancel-in-progress: true` keyed on workflow + ref.

## Docs

- [`docs/adr/`](docs/adr/) — architecture decision records. *Why did we choose X over Y?*
- [`docs/architecture/`](docs/architecture/) — non-obvious constraints and quirks. *What can't I derive from the code alone?*
- [`docs/guides/`](docs/guides/) — task-oriented how-tos.
  - [`docs/guides/cyrius-usage.md`](docs/guides/cyrius-usage.md) — toolchain commands, distlib, lint/fmt gates.
- [`docs/development/roadmap.md`](docs/development/roadmap.md) — forward ladder (post-2.3.0); shipped history lives in CHANGELOG.
- [`docs/development/state.md`](docs/development/state.md) — **live state snapshot, refreshed every release**.
- [`docs/doc-health.md`](docs/doc-health.md) — fresh / stale / archive ledger across the whole doc tree.
- [`docs/sources/compression.md`](docs/sources/compression.md) — RFC citations, algorithm references.
- [`docs/audit/`](docs/audit/) — periodic security audits (timestamped, never refreshed in place).
- [`docs/benchmarks/`](docs/benchmarks/) — throughput + size history per release.
- [`CHANGELOG.md`](CHANGELOG.md) — source of truth for all release changes.

New quirks and constraints land in `docs/architecture/` as numbered items (`NNN-kebab-case.md`). New decisions land in `docs/adr/` using [`docs/adr/template.md`](docs/adr/template.md). **Never renumber either series.**

Full doc-tree convention: [first-party-documentation.md](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-documentation.md).
