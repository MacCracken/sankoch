# Architecture Decision Records — sankoch

> Capture *why not the other thing*. If a future reader will reasonably ask "why did we do it this way?", the answer belongs here, not a commit message.
>
> Conventions are mirrored from [first-party-documentation § Architecture Decision Records (ADRs)](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-documentation.md#architecture-decision-records-adrs). Gold-standard reference: [sit 0001 — No FFI, first-party only](https://github.com/MacCracken/sit/blob/main/docs/adr/0001-no-ffi-first-party-only.md).

## Conventions

- **Filename**: `NNNN-kebab-case-title.md`, zero-padded to four digits. **Never renumber.**
- **One decision per ADR.** Supersessions add a new ADR and mark the old one `Superseded by NNNN`.
- **Status lifecycle**: `Proposed` → `Accepted` → (optionally) `Superseded` or `Deprecated`.
- Use [`template.md`](template.md) as the starting point.
- Pre-decision designs go in `docs/development/proposals/`. Promote into an ADR (this directory, next number) when the design is accepted; delete the proposal at that point.

## When to write an ADR

- Choosing between competing approaches with real trade-offs.
- Adopting or rejecting a dependency (especially relevant: zero-dep is load-bearing).
- Changing a public API.
- Accepting a performance, portability, or correctness trade-off.

If the decision could credibly have gone the other way, write the ADR. A reader six months from now should be able to reconstruct the reasoning without grepping git history.

## Index

- [`0001-brotli-decoder-placement.md`](0001-brotli-decoder-placement.md) (Accepted, 2.8.0): Brotli decode in the full bundle plus `[lib.brotli]` / `[lib.woff]`; the dictionary as a generated literal (amended 2.8.3: a `cyrius.cyml [embed]`, written only into the bundles that list it); trailing bytes rejected; the measured DCE cost.
- [`0002-brotli-encoder-placement-and-quality.md`](0002-brotli-encoder-placement-and-quality.md) (Accepted, 2.8.4): the Brotli encoder as `src/brotli_enc.cyr` in `[lib]` only (the decode profiles stay decode-only); quality 0..11 on the `brotli -q` scale, default 6; literal context modeling chosen by exact cost.
- [`0003-crc32-pclmulqdq-fold.md`](0003-crc32-pclmulqdq-fold.md) (Accepted, 2.8.5): CRC-32 folds with PCLMULQDQ on x86_64 only (aarch64 keeps slice-by-8: no file-free feature check), finishes the remainder on the table instead of a Barrett reduction, is enabled by CPUID plus a known-answer check, and takes its machine code from GNU as. Its aarch64 clause superseded by 0006 and 0010.
- [`0004-gpu-texture-compression-in-mabda.md`](0004-gpu-texture-compression-in-mabda.md) (Accepted, 2.8.6): GPU texture compression (BC1–BC7 / ASTC) is mabda's work; sankoch stays lossless and supplies primitives (KTX2 Zstandard / ZLIB supercompression, and the RDO cost estimate it offered on request, shipped at 2.9.10 as ADR 0009).
- [`0005-lz4-block-end-conditions.md`](0005-lz4-block-end-conditions.md) (Accepted, 2.9.3): the LZ4 decoder rejects a block that ends on a match (`lz4 -d` does in every path) and a match at offset 0 (the format calls it corrupt), and accepts the format's other end-condition breaches, where `lz4 -d`'s verdict depends on which of its decode loops reaches the end of the block.
- [`0006-aarch64-crc32-instructions.md`](0006-aarch64-crc32-instructions.md) (Accepted, 2.9.4): CRC-32 on aarch64 uses CRC32X where ID_AA64ISAR0_EL1 says the CPU has it, read only where Linux 4.11+ emulates the read (checked with uname(2), no file) and assumed on macOS (every Apple arm64 CPU is ARMv8.4+); not AT_HWCAP from `/proc/self/auxv`, not a caller flag, not PMULL (0010 later merges chains with PMULL).
- [`0007-ssse3-adler32-kernel.md`](0007-ssse3-adler32-kernel.md) (Accepted, 2.9.4): Adler-32 on x86_64 runs an SSSE3 kernel (12× SWAR on 1 MiB); AVX2 measured and not taken (at most ~5 % of the filed shape left to win, for an XGETBV gate and ymm-state handling).
- [`0008-per-context-streaming-state.md`](0008-per-context-streaming-state.md) (Accepted, 2.9.5): streaming contexts own their tables and take the lock per call (duplex RFC 7692 on one thread, any number of contexts, AGNOS correct with a no-op lock, which it had through 2.10.3); every streaming family has a `_via` init that draws memory from a caller allocator; the DEFLATE / zlib / gzip decoders gain a drain mode over a 96 KiB ring; the streaming decoder runs 2.9.0's fast loop, whose limit compares became resumable stops.
- [`0009-block-rate-estimate.md`](0009-block-rate-estimate.md) (Accepted, 2.9.10): `sankoch_cost_*`, a context per stream that prices a candidate block in Q16 bits by an optimal parse of the history's last 16 bytes and the block together, under adaptive zstd or DEFLATE price models, leaving no trace; a commit appends the chosen block. For mabda's RDO texture encoders (ADR 0004), on the maintainer's call.
- [`0010-aarch64-neon-adler32-and-crc32-chains.md`](0010-aarch64-neon-adler32-and-crc32-chains.md) (Accepted, 2.9.12): aarch64 Linux and macOS sum Adler-32 with a NEON kernel; where the CPU has PMULL, CRC-32 runs three CRC32X chains over 512-byte runs merged by two carry-less multiplies by constants (not merge tables: shared data needs ordering on aarch64); the A72 keeps one chain.
- [`0011-tar-cursor-over-a-gzip-stream.md`](0011-tar-cursor-over-a-gzip-stream.md) (Accepted, 2.9.13): every tar open takes a caller allocator (`_via`); `tar_open_gzip` walks a gzip archive held in memory through a drain decoder, pulling input as the ring empties, with `tar_read` for data on every cursor; a gzip cursor's strings last until the next `tar_next`, one entry's records are capped at 1 MiB, and the stream is verified at the walk's end; xz / bzip2 / zstd and push-fed input stay out of scope. Amended 2.9.18: a global PAX record keeps no strings (ADR 0014); a small walk takes 38,640 heap bytes (38,664 since 2.10.0); `tar_close` ends a walk early.
- [`0012-format-completeness-legacy-lz4-sha256-lzma.md`](0012-format-completeness-legacy-lz4-sha256-lzma.md) (Accepted, 2.9.14): the LZ4 legacy frame read as `lz4 -d` 1.11.1 reads it (independent 8 MiB blocks; ended by the input, a zero size or the next magic; none after an LZ4F frame); SHA-256 as a private inline check for xz's ID 10; `.lzma` (`lzma_decompress`) read as liblzma's `lzma_alone_decoder` reads it, the xz CLI's dictionary-size heuristic recorded as the one difference. Amended 2.9.20: xz filter chains read whole, a BCJ / Delta chain refused as `UNSUPPORTED_FORMAT` (the second recorded difference), a malformed one as corrupt; the reserved check IDs refused at the stream header; the Index digest SHA-256. Amended 2.9.22: the BCJ and Delta chains decode, retiring that difference.
- [`0013-zstd-decoder-verdicts.md`](0013-zstd-decoder-verdicts.md) (Accepted, 2.9.17): the zstd decoder follows `zstd -d` 1.6.0's verdicts (the 2.9.16 audit's frame and block rules, `SANKOCH_ERR_*` codes, the 16 MB ceiling with `zstd_decompress_capped` and a ratio cap) and the format where they part; three recorded differences, each recognized by `scripts/zstd-smoke.sh` from the stream: Huffman streams that do not end exactly (refused, as RFC 8878 and the reference's next release refuse them), windows over 2^27 (decoded; the CLI's memory guard), offsets past Window_Size (refused). Amended 2.10.0: offset codes 29–31 in a stream's own table decode, an empty Huffman stream is refused, a single-segment frame's window is its content size, and a fourth difference (the CLI decodes another format after the last frame).
- [`0014-tar-pax-global-records.md`](0014-tar-pax-global-records.md) (Accepted, 2.9.18): a PAX global (`g`) `path`, `linkpath` or `size` refuses the next tar entry (`SANKOCH_ERR_TAR_UNSUPPORTED`), as bsdtar 3.8.10 refuses it and where GNU tar applies it; other global keys (git archive's `comment`) are read past; an empty value deletes the key, and in an `x` header is no override.
- [`0015-gzip-after-the-last-member.md`](0015-gzip-after-the-last-member.md) (Accepted, 2.10.0): after a gzip member sankoch reads what gzip 1.15's `get_method` reads — a zero byte or any pair but `1f 8b` ends the stream, ignored; a lone non-zero byte is a member cut short — and RFC 1952 members only, so `gzip -d`'s pre-RFC magics (`1f 9e`, pack, compress) are trailing bytes (the recorded difference); a streaming write that ends on a held byte counts it.
- [`0016-symlink-ledger-case-folding-opt-in.md`](0016-symlink-ledger-case-folding-opt-in.md) (Accepted, 2.10.0): the tar and ZIP symlink ledgers compare names exactly; `tar_set_casefold` / `zip_set_casefold` fold ASCII case for a consumer extracting onto a case-insensitive filesystem (2.9.18 always folded and refused Linux packages); `O_NOFOLLOW` per component remains the rule.

Older load-bearing decisions (zero deps, no FFI, no floating point, all mutable state behind one mutex) are codified in `CLAUDE.md` and the audit history. Some candidates that could earn an ADR retroactively if any of them surfaces a future reader asking *why* again:

- *Why is checksum code (Adler-32 / CRC-32 / xxHash32) inlined in sankoch instead of pulled from sigil?* — Reason: 30-line primitives that live inside the compression-format specs anyway; sigil dependency would invert the layering.
- *Why does the streaming decoder use a hold/bits bit accumulator with a bridge to `_huff_decode` instead of a per-symbol rewind?* — Reason: documented in CHANGELOG 2.3.0 bite-2; the bridge approach avoids per-call alloc and the speculative-rewind alternative would have required a carry-over tail buffer anyway. (Since 2.9.5 a block body runs the batch fast loop from that accumulator; the bridge decodes only what the fast loop leaves, ADR 0008.)

Either of these would be a fine first ADR if a future decision rebuilds the alternative path.

---

*See also: [docs/architecture/](../architecture/) for invariants that are how-the-world-is (not decisions); [`../development/roadmap.md`](../development/roadmap.md) for the forward ladder; [`../../CHANGELOG.md`](../../CHANGELOG.md) for what shipped.*
