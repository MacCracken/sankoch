# Inflate runs 12–49× slower than Rust's fdeflate, and is now most of a PNG decode — resolved in 2.9.0

**Status:** ✅ **RESOLVED in 2.9.0** (2026-12-07). All three proposals, plus Adler-32: `zlib_decompress` is
6.8× faster on the screenshot and 9.5× on the photo, which is now within the filing's 5× of fdeflate
(3.7×). The screenshot is 7.6× fdeflate, and Adler-32 is most of what is left of it (roadmap 2.9.4).
See *Resolution*.
**Original status:** 🟡 **OPEN** — sankoch 2.8.9 (`dist/sankoch-zlib.cyr`, as chitra 1.4.1 vendors it), cyrius 6.7.18, x86_64,
measured 2026-11-14.
**Filed:** 2026-11-14, by **selah** (the AGNOS screenshot library; it decodes PNG through chitra, which inflates
through `zlib_decompress`). chitra's own analysis reached the same place: its 1.4.1 cut chitra's share of a PNG
decode, and its roadmap names sankoch's inflate as what is left (`chitra/docs/development/roadmap.md`, "PNG decode
speed is now mostly sankoch's inflate").
**Affects:** `zlib_decompress`, `deflate_decompress*`, and every PNG decode through chitra.
**Severity:** Medium for selah: its MCP tools decode a screenshot on every annotate, redact and convert call, and a
1080p screenshot PNG spends 31 ms of its 48 ms decode inflating.

## Measurement

The same zlib streams, the concatenated IDAT data of three PNGs, inflated by `zlib_decompress` and by fdeflate 0.3.7,
the inflater Rust's `png` 0.18.1 uses. Each figure is the minimum of 8–30 runs, on one machine, back to back.

| PNG | IDAT → output | sankoch 2.8.9 | fdeflate 0.3.7 | Ratio | Whole decode: chitra 1.4.1 through selah / Rust `image` 0.25.10 |
|---|---|---|---|---|---|
| 512 × 512 RGBA, selah's bench image (`(x ^ y, 3x + y, 5y ^ x, 255) mod 256`, written by sankoch level 6) | 11,808 B → 1,049,088 B | 5.74 ms | 0.468 ms | **12×** | 15.4 ms / 1.37 ms |
| 1920 × 1080 RGB, a synthetic screenshot (flat panels, text-like strokes; ImageMagick's writer) | 13,944 B → 6,221,880 B | 31.4 ms | 0.640 ms | **49×** | 47.5 ms / 1.30 ms |
| 1920 × 1080 RGB, a smooth "photo" with ±4 noise (ImageMagick's writer) | 2,969,262 B → 6,221,880 B | 325 ms | 9.29 ms | **35×** | 364 ms / 12.9 ms |

The whole-decode column comes from the same two probes: selah's `_sl_decode_image`, and `image::load_from_memory`.
selah's own Rust bench, through Rust selah's decode path, puts the first file at 0.92 ms.

Inflate is 37 %, 66 % and 89 % of chitra's decode on these three files. The screenshot is the case selah sees most: a
highly compressible stream of long matches, where sankoch writes about 5 ns per output byte and fdeflate about 0.1.

## Reproduction

- **sankoch side:** a Cyrius program that collects a PNG's IDAT payloads and times `zlib_decompress(z, zn, dst, cap)`
  into a buffer of `h × (1 + w × bpp)` bytes.
- **Rust side:** `fdeflate::decompress_to_vec(&z)` on the same bytes.
- **The files:**
  - the bench image is what `cyrius bench` in selah writes to `build/bench/image512.png`;
  - the screenshot is 320 × 200 panels alternating (240, 240, 245) and (30, 60, 120), grey rules, and three-row
    strokes every 14 rows;
  - the photo is three sinusoids (periods of 37–97 px) plus uniform noise of ±4;
  - both were written unfiltered by Python's zlib, then re-encoded by `magick in.png -define png:color-type=2
    out.png`.

## Where to look (read, not profiled)

- **Match copies, a byte per iteration.** `_deflate_decode_block` copies each length/distance match with
  `store8(dst + dp, load8(dst + src_pos))` in a loop. A screenshot is mostly long matches, often at distance 1 to 4
  (a run of one colour) or one row up. zlib and fdeflate copy 8 or 16 bytes per step when `distance >= 8`, and
  replicate a short pattern for a small distance.
- **Two calls per symbol.** Every literal/length symbol goes through `huff_decode_litlen` → `_huff_decode`, and every
  distance through `huff_decode_dist` → `_huff_decode`, with `br_read` a call too. In Cyrius a call costs about as
  much as the work inside it: chitra found its JPEG IDCT at about 60 % of a decode while it made two calls per output
  sample, and 1.4.0 removed them. fdeflate takes up to two literals from one 12-bit table entry, and up to three
  entries per pass of its main loop.
- **Bounds checks per literal.** Three comparisons per literal byte (`dst_cap`, `out_max`, `ratio_max`) could be one
  per block segment, against the smallest of the three, as zlib's `inflate_fast` checks once per symbol batch.

## Proposed fix

- Copy matches a word at a time when `distance >= 8`; for `distance < 8`, replicate the pattern into a word first.
- Inline the litlen decode into `_deflate_decode_block` (a table lookup and a bit-buffer shift), keeping
  `_huff_decode` for the slow path of long codes.
- Fold the three output limits into one bound per block.
- Measure against fdeflate on the three files above. Within 5× of fdeflate, the 1080p screenshot's decode would go
  from 48 ms to about 19 ms.

## Resolution (2.9.0)

**The batch inflate loop** (`src/deflate.cyr`, `_deflate_decode_block`, shared by the dictionary path):
- **Bits in a local buffer.** A 64-bit bit buffer refilled 7 bytes at a time with `load64`
  (libdeflate's branchless refill) replaces `br_read` / `_huff_decode`'s bit-at-a-time peeks: a symbol
  is a table load and a shift, with no call.
- **One compare per literal.** The fast table's entry is `(symbol << 8) | length` (was `length << 16 |
  symbol`), so a short literal is exactly an entry below 65,536.
- **Two phases.** A fast phase (`_inflate_fast`) runs while a refill can load 8 bytes: its only refill
  is at the top, so it never checks a consume, and it decodes up to two literals per check. A careful
  phase finishes the last bytes of a block, checking each consume and sending a symbol that lacks bits
  to the old bit-reader decode, so truncated and invalid streams fail with the same codes as before.
- **Codes over 9 bits** resume the canonical walk at level 10 (`_inflate_long`) instead of restarting
  it bit by bit.
- **The three limits** (`dst_cap`, the absolute ceiling, the ratio cap) fold into one compare, and
  `_inflate_limit_err` names the one that tripped in the original order.
- **Match copies** go 8 bytes a step: directly when distance ≥ 8, a byte fill at distance 1, and for
  2..7 from the nearest multiple of the distance that is ≥ 8. Nothing is written past the match.
- **Register placement** (architecture 007): cyrius keeps five locals of a function in registers and no
  parameters, so the fast phase is a function whose five locals are the bit buffer, its count, the
  entry, the output pointer and the literal table.
- Stored blocks and the dictionary staging copy 8 bytes a step.

**Adler-32** (`src/checksum.cyr`) runs SWAR: 128-byte chunks summed as 16-bit lanes from `load64`, with
the s2 weights folded per chunk; 10.0 → 2.7 ms over 6.2 MB.

**Measured** (x86_64, minimum of 8–30 runs; fdeflate 0.3.7 built from the same crate, same machine):

| IDAT → output | 2.8.9 | 2.9.0 | of which inflate / Adler-32 | fdeflate 0.3.7 | vs fdeflate |
|---|---:|---:|---|---:|---:|
| screenshot, 16,779 B → 6,221,880 B | 30.1 ms | 4.41 ms | 1.69 / 2.70 ms | 0.58 ms | 7.6× (was 52×) |
| photo, 3,252,123 B → 6,221,880 B | 300.7 ms | 31.5 ms | 28.8 / 2.60 ms | 8.45 ms | 3.7× (was 36×) |
| 512 × 512 RGBA, unfiltered, sankoch level 6 | 27.2 ms | 4.73 ms | 4.31 / 0.45 ms | 1.46 ms | 3.2× (was 19×) |

The screenshot and photo were regenerated from the filing's recipe (ImageMagick's writer); the 512 × 512
image was compressed without PNG filters, so its stream is larger than selah's. The screenshot's
`zlib_decompress` is now 61 % Adler-32: a SIMD kernel (SSSE3 / AVX2 through 2.8.5's asm process) is
roadmap 2.9.4. The streaming decoder (`deflate_dec_write`) is unchanged; its rewrite onto this loop is
part of 2.9.5.

**Tests**: `tests/tcyr/deflate_paths.tcyr` (new, 26 assertions): guarded exact-cap round trips at
levels 1 / 6 / 9 (stream and output each flush against a `PROT_NONE` page), every prefix of four
streams failing, a distance 1..40 × length grid, batch against the streaming decoder, and 300
hand-built streams whose literal, length and distance codes run to 15 bits. The last caught a fast-phase
refill during review that could read 7 bytes past the input on such a stream; it was fixed before
release, and the cell fails on that version. `checksum.tcyr` adds a byte-at-a-time differential for
Adler-32 (every length 0..700 at every alignment, NMAX boundaries, all-0xFF input, chunked updates).
Every existing suite passes unchanged.
