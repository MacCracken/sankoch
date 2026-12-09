# 0012 — The LZ4 legacy frame as `lz4 -d` 1.11.1 reads it, SHA-256 as a private check, and .lzma as liblzma's decoder reads it

- **Status**: Accepted
- **Date**: 2026-12-08
- **Deciders**: sankoch maintainers

## Context

Through 2.9.13 sankoch refused three formats its decoders could read:

- the **LZ4 legacy frame** (`lz4 -l`, magic 0x184C2102), the format the Linux kernel's initramfs and
  boot images use: blocks of up to 8 MiB, each a 4-byte size and an LZ4 block, with no checksum and no
  end mark;
- **xz `--check=sha256`**: 2.5.7 accepted such streams unverified, and 2.5.9 refused them, because there
  was no SHA-256 here to verify with;
- the **`.lzma` (LZMA_Alone) container**: a 13-byte header (properties, dictionary size, uncompressed
  size or all ones) over the LZMA stream the xz decoder already decodes.

The rule since 2.8.6 is that a decoder agrees with its reference (verdict and bytes), measured, and that
any difference is recorded with its reason (ADR 0005). Two of the three formats have no complete
written definition of their edges, so the reference's behaviour had to be measured: `lz4` 1.11.1 and
`xz` 5.8.5, probed case by case, then held to by `scripts/lz4f-smoke.sh` and the new
`scripts/xz-smoke.sh`.

## Decision

**Decode all three: the legacy frame exactly as `lz4 -d` 1.11.1 reads it, SHA-256 checked by a private
inline SHA-256, and `.lzma` exactly as liblzma's `lzma_alone_decoder` reads it. No encoders.**

- **In scope**:
  - **The legacy frame**, in both LZ4F decoders: `lz4f_decompress` (alloc-free, in `[lib.core]`) and
    `lz4f_dec_*`.
    - Blocks are independent: no match reaches into the block before. Each decodes to at most 8 MiB.
    - The frame ends at the end of the input, at a zero size, or at a size word over
      `LZ4_COMPRESSBOUND(8 MiB)` = 8,421,520. That word is the next frame's magic, and must be one.
    - A bare magic is an empty frame. A size word cut short, or a block running past the input, is
      corrupt.
    - After an LZ4F frame, a legacy magic is not a frame. `lz4` 1.11.1 reads everything after an LZ4F
      frame as LZ4F and skippable frames, and the format description says nothing either way.
    - The streaming decoder's block buffer grows by doubling to the block sizes it meets (at most
      8,421,520 bytes), so a small legacy stream keeps its 64 KiB.
  - **SHA-256** (FIPS 180-4) in `checksum.cyr`, private (`_sha256`, `_sha256_init` / `_update` /
    `_final`).
    - It is an integrity check here, as CRC-64 is, not a crypto API.
    - A public `sha256` in the stdlib's one namespace would meet a consumer's own (sigil's, say).
    - The round constants are written to the stack once per call, not kept in a table built at first
      use: on aarch64, a table published by a flag needs ordering for other threads (the 2.9.12
      lesson).
    - xz's check ID 10 is verified. The reserved IDs (2, 3, 5-9, 11-15) are still refused: `xz -d`
      decodes them unverified with a warning and exit status 2.
  - **`.lzma`**: `lzma_decompress(src, len, dst, cap)` and `FORMAT_LZMA` (decode only; no magic, so
    `detect_format` never returns it). Read as liblzma's `lzma_alone_decoder` reads it:
    - properties over 224 are corrupt, and lc + lp over 4 is unsupported (liblzma's limit);
    - any dictionary size is accepted and enforced with liblzma's rounding (at least 4 KiB, rounded
      up to 16), the 2.8.6 rule;
    - an unknown size decodes to the end-of-payload marker. A known size decodes exactly that many
      bytes, after which the range decoder has finished or the marker follows (`LZMA_LZMA1EXT_ALLOW_EOPM`);
    - the range decoder ends at code 0, and no byte follows the stream.
- **Out of scope**: encoders for the legacy frame (deprecated by its own format) and for `.lzma`; a
  streaming `.lzma` decoder (xz has none either); the reserved xz check IDs.

### The difference this records (the one that remains after 2.9.22)

`xz --format=lzma -d` (the CLI, 5.8.5) refuses a `.lzma` header whose dictionary size is not 2^n,
2^n + 2^(n-1) or UINT32_MAX ("File format not recognized"). This is the heuristic its format detection
uses against false positives, applied under `--format=lzma` too. liblzma's decoder (`lzma_alone_decoder`,
as Python's `lzma` module calls it) decodes the stream with that dictionary.

sankoch follows the library. The caller names the format, so there is no detection to guard. Encoders
that write sizes off that grid exist: the LZMA SDK rounds sizes of 4 MiB and up to a multiple of 1 MiB.
`scripts/xz-smoke.sh` holds `.lzma` decoding to the library, and accepts a CLI/library disagreement only
when it is this one, recognized from the header.

### Amendment, 2.9.20: filter chains, the reserved IDs, the Index digest

The 2.9.16 cap (dossier A4-3, A4-7, A4-8) found three places where this decoder did not do what
`xz -d` does behind valid CRCs. 2.9.20 settles them:

- **Filter chains, the second recorded difference.** A block's chain is read whole, as liblzma reads it,
  then judged. LZMA2 alone decodes. A well-formed chain that runs BCJ (IDs 0x04-0x0B: x86, PowerPC,
  IA-64, ARM, ARM-Thumb, SPARC, ARM64, RISC-V) or Delta (0x03) before LZMA2, or names a filter xz does
  not define, is `SANKOCH_ERR_UNSUPPORTED_FORMAT`: `xz -d` decodes the BCJ and Delta chains, sankoch
  does not carry those filters. A malformed chain (LZMA2 not last or twice, a BCJ or Delta filter
  last, wrong property sizes, a reserved ID at or above 2^62, fields past the header) is
  `SANKOCH_ERR_CORRUPT_DATA`; liblzma reports most of them as "Unsupported options", and both refuse.
  `scripts/xz-smoke.sh` recognizes the difference from the block header (every filter but the last a
  BCJ or Delta ID, the last LZMA2) and accepts no other. Decoding those chains is scheduled for 2.9.22
  (the roadmap), when this difference retires (it did: the amendment below).
- **The reserved check IDs** (2, 3, 5-9, 11-15) are refused at the stream header, before any block, so
  a stream with no block under one is refused too (through 2.9.19 it decoded, empty, and a stream with
  blocks was decoded whole before its first check refused it). `xz -d` still decodes them unchecked with
  a warning, the difference this ADR already lists among the things out of scope.
- **The Index digest is SHA-256** over the (unpadded, uncompressed) pairs, as liblzma's index_hash, with
  the private SHA-256 above. The CRC-32 register it replaced is linear, so an Index listing other
  records could match it.

### Amendment, 2.9.22: the filter chains decode; the second difference retires

The BCJ filters (x86, PowerPC, IA-64, ARM, ARM-Thumb, SPARC, ARM64, RISC-V) and Delta decode, each as
liblzma's decoder computes it, run over a block's LZMA2 output last filter first before the block's
check. A start offset off its filter's alignment (x86 1, ARM-Thumb and RISC-V 2, PowerPC / ARM / SPARC /
ARM64 4, IA-64 16) is refused as `SANKOCH_ERR_CORRUPT_DATA`, as `xz -d` refuses it ("Unsupported
options"); a filter xz does not define stays `SANKOCH_ERR_UNSUPPORTED_FORMAT`. `scripts/xz-smoke.sh`'s
`filters` group (475 streams `xz` wrote) agrees byte for byte with no exception left for chains, and
`tests/data/xz/filters` (39 streams, `scripts/xz-filter-vectors.py`) holds the decoders to `xz -dc` in
CI. What remains recorded: the `xz` CLI's `.lzma` dictionary heuristic, and the reserved check IDs
(refused, where `xz -d` decodes them unchecked).

## Consequences

- **Positive**:
  - Kernel-style LZ4 images decode in the kernel-safe profile; `core_smoke` carries a legacy frame.
  - SHA-256-checked xz streams decode with their check verified, where 2.9.13 refused them.
  - `.lzma` files decode with liblzma's verdicts: 1,682 cases of `xz-smoke.sh`, and 5,031 of
    `lz4f-smoke.sh` (1,069 of them legacy), agree with no mismatch.
  - The legacy frame reads faster than an LZ4F frame of the same data with the CLI's default content
    checksum: 35.9 against 61.5 ms on 7.56 MB.
- **Negative**:
  - SHA-256 runs at 48.5 MB/s, so a SHA-256-checked xz decode is 40 % slower than a CRC-64 one
    (476.9 against 340.2 ms on 7.56 MB). It is named in the 2.9.x cap's optimization scope.
  - The LZ4F streaming context grew to 168 bytes (a flag: an LZ4F frame has begun).
- **Neutral**: a legacy frame after an LZ4F frame follows the reference. If a later `lz4` accepts it,
  `lz4f-smoke.sh` shows it and this decision is revisited.

## Alternatives considered

- **Follow the `xz` CLI's header heuristic for `.lzma`**: it would agree with the CLI on every case, but
  would refuse files liblzma decodes, for a guard against format misdetection that an explicit format
  does not need.
- **Accept a legacy frame after an LZ4F frame** (the format description does not forbid it): it would
  be a new recorded difference from `lz4 -d`, for a mix no encoder writes.
- **A public SHA-256** beside `crc32` / `crc64`: sankoch is not a crypto library, and the name would
  meet other libraries' in the one namespace.
- **SHA-256 tuned now** (fewer memory slots in the rounds): measured at 48.5 MB/s. Every working
  variable is about equally hot, and only five fit cyrius's registers (architecture 007), so the cap's
  optimization pass weighs it with the rest.

## References

- `src/lz4_decode.cyr` (`_lz4l_frame`), `src/lz4.cyr` (`LDEC_STATE_LEGACY_*`), `src/checksum.cyr`
  (`_sha256*`), `src/xz.cyr` (`_xz_verify_check`, `_lzma_decompress_inner`, `_xz_lzma_eopm`).
- `scripts/lz4f-smoke.sh` / `.py` (the legacy group), `scripts/xz-smoke.sh` / `.py`,
  `programs/xz_smoke.cyr`.
- ADR 0005 (the LZ4 differences recorded before); architecture 007 (registers).
- lz4 `doc/lz4_Frame_format.md` § Legacy frame; FIPS 180-4; xz `doc/lzma-file-format.txt`, liblzma
  `lzma_alone_decoder.c`.
