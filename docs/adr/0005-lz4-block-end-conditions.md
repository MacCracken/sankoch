# 0005 — The LZ4 decoder rejects a block that ends on a match and a match at offset 0, and accepts the format's other end-condition breaches

- **Status**: Accepted
- **Date**: 2026-12-07
- **Deciders**: sankoch maintainers

## Context

Since 2.8.6 the project has held its LZ4F decoder to the reference CLI: it should accept and reject
what `lz4 -d` does, with the same bytes (CLAUDE.md, *Reference-CLI compatibility*). 2.9.3 built the
first differential that measures that (`scripts/lz4f-smoke.sh`: about 4,000 seeded cases, decoded by
`lz4 -dc` 1.11.1 and by sankoch's batch and streaming decoders). Concatenated and skippable frames,
trailing bytes, truncations and cross-frame matches all agreed once 2.9.3's frame work was in. Two
block-level classes did not, and neither was new:

1. **The block format's end conditions** (`lz4_Block_format.md`, *End of block conditions*): the last
   sequence holds only literals; the last 5 bytes of the block are literals; the last match starts at
   least 12 bytes before the end. The format lets a decoder enforce them: "When a block does not
   respect these end conditions, a conformant decoder is allowed to reject the block as incorrect."
   Allowed, not required. sankoch's decoder enforced none of them; `lz4 -d` rejects some breaches and
   accepts others. Probed directly (FLG 0x60, one block):
   - 14 literals, a match (offset 1, length 8), then 0 to 4 last literals: **accepted** by `lz4 -d`.
   - 40 literals, a match (offset 8, length 10), then 0 to 4 last literals: **rejected**.
   - 4 literals, a match (offset 1, length 10), then 0 to 4 last literals: **rejected**.
   - 14 literals, a match of 30 (one length-extension byte), then 0 to 4 last literals: **rejected**.
   - 12 literals, a match of 4, then 5 literals (the last match 9 bytes from the end): **accepted**.
   The verdict follows which of liblz4's decode loops reaches the end of the block. Its fast loop
   (taken while the output is at least 64 bytes from the end of its window; a short literal run stays
   in it while at least 17 input bytes remain) does not apply the safe loop's test that a literal run
   ending within 8 bytes of the block's end must end the block, and the window LZ4F hands the decoder
   is the block maximum, not the block's output. The fast loop is a
   build option (`LZ4_FAST_DEC_LOOP`, on by default for x86-64 and aarch64), and 1.9.x read length
   extensions one byte more strictly than 1.10. So `lz4 -d`'s set of accepted breaches is an artifact
   of one build of one decoder, not a rule.
   One breach it rejects in every path: a block that **ends on a match** (no last sequence). Every
   loop leaves at least one input byte after a match, the next token, so a block whose last bytes
   are a match's offset or length extension always fails.
2. **Offset 0.** The format says an offset of 0 denotes an invalid (corrupted) block. sankoch has
   always rejected it; `lz4 -d` copies from the output position itself and writes zeros (its code
   writes a zero word first to silence a sanitizer for exactly this case).

## Decision

**sankoch's block decoder (`_lz4_dec_block`, used by `lz4_decompress` and both LZ4F decoders)
rejects a block that ends on a match and a match at offset 0, as `SANKOCH_ERR_CORRUPT_DATA`, and
accepts every other end-condition breach whose matches stay inside the history.**

- **In scope**: the decoder's verdict on blocks that break the end conditions; what the reference
  differential (`scripts/lz4f-smoke.sh`) holds it to. The script recognises the two documented
  differences by walking each case's structure (never by its verdict) and counts them apart: a case
  `lz4 -d` accepts that sankoch rejects must contain a match at offset 0; a case `lz4 -d` rejects that
  sankoch accepts must contain a block that breaks an end condition. Every other disagreement fails it.
- **Out of scope**: the encoder, which meets every end condition (matches end at least 5 bytes
  before the block's end and start at least 12 before it), and an empty input to the frame decoders
  (`lz4 -d` reads an empty file as no frames; `lz4f_decompress` refuses it as `SANKOCH_ERR_INVALID_INPUT`,
  the API's rule for no stream), which the script also counts apart.
- The rule "ends on a match" is new in 2.9.3 (2.9.2 returned the bytes decoded so far). It catches
  an encoder that stops a block on a match, which a self round trip would otherwise accept.

## Consequences

- **Positive** — no stream `lz4 -d` accepts is refused for its end conditions, so sankoch reads
  everything the reference writes or reads (offset 0 aside, which no encoder writes). The one breach
  every reference path rejects is rejected here too. The agreement claim is now precise and measured,
  instead of the blanket claim 2.8.6 made.
- **Negative** — sankoch accepts some blocks `lz4 -d` rejects: blocks no conformant encoder writes,
  whose decoded bytes are still well defined (every match is in range and every byte is written once).
  An encoder that wrote such blocks would pass sankoch's round trips and fail elsewhere for those
  blocks; the encoder's own end conditions are therefore asserted by construction, not by the decoder.
- **Neutral** — `lz4_decompress` (the bare block) follows the same rules, so a bare block ending on a
  match is now an error where 2.9.2 returned its bytes.

## Alternatives considered

- **Enforce all three end conditions.** Spec-sanctioned and simple, but it rejects streams `lz4 -d`
  accepts (the fast-loop cases above: a block ending in 0-4 literals, a last match fewer than 12 bytes
  from the end). Rejecting what the reference accepts is the costly direction (an interop failure on
  data in the wild), so this lost.
- **Reproduce liblz4's verdict exactly.** Model both decode loops, the 64-byte fast-loop window, the
  shortcut, and the length-extension limits. It would match one build of one version; the set moves
  with `LZ4_FAST_DEC_LOOP` and moved between 1.9 and 1.10. Encoding an implementation artifact as
  sankoch's rule lost.
- **Enforce nothing (2.9.2's decoder).** Kept the verdict gap on a breach every reference path
  rejects and that only an encoder bug produces; one comparison closes it.
- **Accept offset 0 as zeros, as `lz4 -d` does.** It would follow the reference CLI against the format,
  and make a corrupt block decode to invented bytes. Rejected: the format calls it corrupt.

## References

- `src/lz4_decode.cyr` (`_lz4_dec_block`, its header comment).
- `scripts/lz4f-smoke.sh`, `scripts/lz4f-smoke.py` (`walk`, the exception classes), `programs/lz4f_smoke.cyr`.
- `tests/tcyr/lz4_decompress.tcyr` (`test_lz4_block_end`), `tests/tcyr/lz4f_decompress.tcyr` (a frame
  whose block ends on a match).
- LZ4 block format, *End of block conditions* and *Offset*: github.com/lz4/lz4 `doc/lz4_Block_format.md`.
- liblz4 `LZ4_decompress_generic` (fast loop, safe loop, `read_variable_length`), lz4 1.10–1.11.
