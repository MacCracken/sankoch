# 0013 — The zstd decoder's verdicts: `zstd -d` 1.6.0's, the format's where the two part

- **Status**: Accepted; amended 2.10.0 (below)
- **Date**: 2026-12-08
- **Deciders**: sankoch maintainers

## Context

The rule since 2.8.6 is that a decoder agrees with its reference (verdict and bytes), measured by a
standing differential, and that any difference is recorded with its reason (ADR 0005, ADR 0012). The
zstd decoder had no such measure: `scripts/zstd-smoke.sh` round-tripped 40 valid frames, and nothing
compared verdicts on frames the reference refuses. The 2.9.16 audit (dossier A5, research Z2–Z8) then
found the decoder accepting much that `zstd -d` 1.6.0 refuses, and refusing a little it accepts:

- frame rules: a match into the previous frame's output (A5-5), a Dictionary_ID it has no dictionary
  for, the reserved header bit, windows past 2^31, bytes after the last frame (A5-10), blocks, RLE
  blocks and literals larger than Block_Maximum_Size (A5-7);
- block rules: Number_of_Sequences 0 tested by its first byte rather than its value, with bytes after
  it accepted (RFC 8878 erratum 9267); reserved mode bits; bitstreams with bits left over or read past
  their start; Huffman weights that cannot form a tree (A5-8, A5-9);
- error codes outside `SANKOCH_ERR_*`, and a full buffer reported as a format error (A5-3).

Where the format and the reference part, one has to be chosen. Three places were found:

1. **Huffman streams that do not end exactly.** RFC 8878 requires each Huffman literal stream to be
   consumed exactly. 1.6.0 checks that on its single-stream path and its fallback four-stream path,
   but its fast four-stream path (taken for large literal sections, with the x86-64 assembly loop)
   checks only that each stream produced its symbol count. The reference's development branch closed
   that (commit f6ec325857, in `doc/decompressor_permissive.md`): its next release refuses them too.
   About 1 % of single-to-three-byte mutations of `zstd -19` frames reach that path.
2. **The window.** The `zstd` CLI decodes with the library's default `windowLogMax` of 27 and refuses a
   frame declaring a larger window without `--long` ("Frame requires too much memory"). The format
   allows a windowLog of 31 (2 GiB plus mantissa).
3. **An offset past Window_Size.** The format bounds every offset by the frame's Window_Size (format
   document 0.4.6). The CLI's streaming decoder keeps some bytes beyond the window in its buffer and
   decodes an offset that reaches them.

## Decision

**The zstd decoder follows `zstd -d` 1.6.0's verdicts, and the format where they part; every
difference is recognized by `scripts/zstd-smoke.sh` from the stream, never from the verdict.**

- **In scope** (2.9.17):
  - Every rule of the audit's list, as 1.6.0 applies it: a match may not reach before its frame's
    first byte; a nonzero Dictionary_ID, the reserved header bit and a windowLog over 31 are
    `SANKOCH_ERR_UNSUPPORTED_FORMAT`; a block, an RLE block's output, a literals section or a block's
    output over min(Window_Size, 128 KiB) is corrupt; Number_of_Sequences is tested by value and
    nothing may follow a 0; the reserved mode bits must be 0; the sequence bitstream must be consumed
    exactly (none left, none read past its start); Huffman weights must leave a power of two for the
    implied last weight and give an even count, at least two, of weight-1 symbols, and at most 255
    may be sent; bytes after the last frame are corrupt (a lone skippable frame decodes to nothing).
  - The Frame_Content_Size and the content checksum (2.9.16): an 8-byte size of all ones is unknown.
  - Errors are `SANKOCH_ERR_*` codes: a full dst is `SANKOCH_ERR_BUFFER_TOO_SMALL` (so `tar_open_auto`
    grows its buffer), the output ceiling `SANKOCH_ERR_OUTPUT_LIMIT` (16 MB by default, a caller's own
    through `zstd_decompress_capped`), `zstd_decompress_with_ratio_cap` `SANKOCH_ERR_RATIO_LIMIT`, an
    allocation failure `SANKOCH_ERR_OOM`, a reserved block type `SANKOCH_ERR_INVALID_BLOCK_TYPE`, input
    that is not zstd `SANKOCH_ERR_INVALID_INPUT`, and the rest `SANKOCH_ERR_CORRUPT_DATA`.
  - **Recorded differences**, each recognized in the differential from the stream:
    - **huffman end**: a Huffman stream that does not end exactly is refused, as RFC 8878 and the
      reference's next release refuse it; 1.6.0's fast path decodes it. Recognized by a second decode
      with only that check off (a test seam, `_z_huff_endchk`, that only the smoke driver sets): it
      must succeed with the reference's length. Its bytes match where the stream left bits over; one
      read past its start yields bits the format leaves undefined, which sankoch reads as zeros and
      that fast path takes from the bytes before the stream.
    - **cli window**: a frame declaring a Window_Size over 2^27 is decoded, up to the format's 2^31
      plus mantissa. sankoch decodes in one shot into the caller's buffer, where the window costs
      nothing, so the CLI's memory guard has no counterpart. Recognized from the frame header.
    - **window**: an offset past Window_Size is refused. The format forbids it, and CLAUDE.md's rule is
      that a decoder enforces what an encoder's stream declares, or a self round trip cannot catch an
      encoder that over-reaches (sankoch's encoder keeps every offset below its window). Only a
      crafted stream reaches it; the differential carries one, recognized by name.
  - **Recorded, not reachable from the differential**: Huffman codes of 12 bits. RFC 8878 caps a
    Huffman literal code at 11 bits; 1.6.0 accepts 12 (its HUF_TABLELOG_MAX), its next release does
    not, and no encoder writes them. sankoch refuses them (it always has).
  - **Followed as 1.6.0 has it**: a single-symbol FSE table description is accepted (the reference's
    next release refuses it; no encoder writes one, since RLE mode says the same in one byte).
- **Out of scope**: dictionaries (a frame that needs one is refused); a streaming decoder; following
  the reference's development branch ahead of a release, except where the format already says so.

## Consequences

- **Positive**:
  - Over the differential's first four seeds (12,860 cases), sankoch and 1.6.0 agree on every case
    outside the three recorded differences (`scripts/zstd-smoke.sh`).
  - A corrupt frame without a checksum is far more often refused: the sequence and Huffman end rules
    catch what the checksum would.
  - `tar_open_auto` opens a `.tar.zst` written through a pipe (no content size) at any size its ladder
    allows.
- **Negative**:
  - A frame with an over-read Huffman stream in a large literals section, which 1.6.0 decodes, is
    refused. Only corruption produces one.
  - zstd output past 16 MB now needs `zstd_decompress_capped` (or `decompress` callers move to it), as
    every other decoder here already does. Through 2.9.16 zstd alone was bounded only by dst_cap.
- **Neutral**: the differential runs locally, as `lz4f-smoke` and `xz-smoke` do; `zstd` 1.6.0 is its
  floor, since 1.5.6 began refusing reserved mode bits and 1.6.0 carries the RFC 8878 errata followed
  here.

## Amendment, 2.10.0: two verdicts, a fourth difference, and the window of a single-segment frame

2.10.0's P(-1) ([`docs/audit/2026-12-09-2.10.0-p1.md`](../audit/2026-12-09-2.10.0-p1.md), Z-1 to Z-4)
found two verdicts that disagreed with `zstd -d` 1.6.0 outside the differences above, in code 2.9.17 had
not changed, and two the smoke did not recognize:

- **Offset codes 29-31** (Z-1): an RLE or FSE_Compressed offset table may name codes up to 31 (MaxOff);
  the Predefined distribution lists 29. A table reaching 29-31 was refused; now it decodes, and an offset
  that uses such a code is past any window this decoder accepts and refused there.
- **An empty Huffman stream** (Z-2): every stream ends in a byte holding its end-marker bit, so none is
  empty; a four-stream section whose fourth stream was empty decoded when Regenerated_Size left it no
  symbols (6 or 9). Refused, as the reference's `BIT_initDStream` refuses it.
- **The window of a single-segment frame** is its Frame_Content_Size, so one declaring more than 2^27
  (an unknown size, all ones, included) is the `cli window` difference; the smoke reads it so (Z-3).
- **A fourth difference: another format after the last frame** (Z-4). The `zstd` CLI decodes a gzip,
  xz, `.lzma` or LZ4 stream that follows a zstd frame and appends its output; sankoch is a zstd decoder
  and refuses the bytes after the last frame, as above. `scripts/zstd-smoke.py` recognizes it by walking
  the frames' headers and block sizes to where they end and finding one of those magics there.

## Alternatives considered

- **Match 1.6.0's fast path exactly** (skip the end check on large four-stream sections). Rejected: it
  is a behaviour of one code path of one release, which its own authors have since removed, and it
  would make sankoch accept corruption the format forbids.
- **Run the reference with `--long=31`** so the window difference disappears. Rejected: a mutated
  frame can then declare a 2 GiB window and the reference allocates for it; recognizing the header is
  cheaper and exact.
- **Leave the offset unbounded by the window**, as the CLI's buffer happens to allow. Rejected for the
  encoder-overreach reason above.

## References

- RFC 8878 and errata 9223, 9227 (rejected), 9228, 9267; `doc/zstd_compression_format.md` 0.4.6;
  `doc/decompressor_permissive.md` (zstd `dev`, December 2026).
- `docs/audit/2026-12-08-2.9.x-closeout.md` (A5, research Z2–Z8); `scripts/zstd-smoke.py`;
  `tests/tcyr/zstd_decompress.tcyr` D1–D5.
- ADR 0005 (recorded differences, LZ4F), ADR 0012 (the `.lzma` difference).
- `docs/audit/2026-12-09-2.10.0-p1.md` (Z-1 to Z-6); `tests/tcyr/zstd_decompress.tcyr` D6, and D7 for Z-6
  (2.10.3: a block past Block_Maximum_Size is corrupt under any output limit it passes on its way).
