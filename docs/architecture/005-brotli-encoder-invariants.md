# 005 — The Brotli encoder's invariants: the bound, the mirrored ring, and the decoder's tables

`src/brotli_enc.cyr` (2.8.4) keeps four properties that no compiler checks and that a ratio change
(a static dictionary and block splitting, on the roadmap; the optimal parse, 2.9.6) can break silently,
because the stream it then writes may still decode on most inputs. Read this before changing the
encoder's meta-block loop, its parse, or the decoder's tables.

## 1. A meta-block is written compressed only when that is no larger than storing it

`_bre_encode` snapshots the writer (`_bre_bp`, `_bre_acc`, `_bre_nb`, `_bre_ovf`) and the
distance ring before each meta-block, writes it compressed, and compares the end bit position with
what an uncompressed meta-block would reach from the same start: header bits, zero padding to a
byte, `8 × MLEN`, plus the 2-bit empty `ISLAST` trailer and final padding when it is the last one.
If the compressed form is larger, or `_bre_compressed` declined (`ShouldCompress`, returning -1),
everything is restored and the bytes are stored.

That comparison is what makes `brotli_compress_bound(n) = n + 6 + 4·(n >> 14)` (google/brotli's
`BrotliEncoderMaxCompressedSize`) a guarantee rather than a hope: the stream is never longer than
the all-stored layout, which for meta-blocks of up to `BRE_MB_MAX` (256 KiB) costs at most 4 bytes
for the first header (behind up to 4 WBITS bits), 3 for each later one, and 1 for the trailer. Any
new meta-block shape must keep the compare-and-rewind, or the bound must be re-derived.
`tests/tcyr/brotli_compress.tcyr` E4/E5 encode into `dst` at exactly the bound, flush against a
PROT_NONE page.

Uncompressed meta-blocks cannot be `ISLAST` (RFC 7932 §9.2): a stored final meta-block is followed
by the 2-bit `ISLAST = 1, ISLASTEMPTY = 1` meta-block. An empty input is that trailer alone behind
WBITS 16: the single byte `0x06`.

## 2. The encoder's distance ring is the decoder's ring

The decoder pushes the last-distances ring **only** for an explicit distance code ≥ 1. Code 0, the
implicit distance of insert-and-copy symbols 0..127, and static-dictionary references leave it
alone (`brotli.cyr` `_brd_mb_body`; google/brotli `decode.c`). `_bre_parse` pushes on exactly the
same rule (`dc != 0`), and short codes 4..15 are chosen against the ring as it stands before the
command (`_bre_dcode`, google/brotli `ComputeDistanceCode`).

Two consequences:

- A meta-block that is parsed and then **stored** must restore the ring: an uncompressed meta-block
  carries no commands, so the decoder's ring did not move. `_bre_encode` restores `_bre_r0..3` with
  the writer. The bug is masked unless a later command reaches the stale entry, so the guarding
  test builds that case on purpose: `test_e6_ring_across_stored` stores a block whose parse pushed
  distance 500, then opens the next block with a copy from 500 back (mutation-verified: without
  the restore it decodes from the wrong place).
- A future static-dictionary reference must not push, and must leave the cache candidates
  (`_bre_cache_dist`) consistent with that.

## 3. Matches reach back across meta-blocks, never forward past MLEN, never beyond the window

The hash is reset once per call, not per meta-block, so a copy may refer to bytes of any earlier
meta-block, stored ones included (they are in the decoder's output). Every lookup bounds the
distance by `min(pos, (1 << WBITS) - 16)`: a larger distance is not an error to the decoder but a
**static-dictionary reference** (RFC 7932 §8), so it would decode to different bytes, or fail.
E7 builds an 18 MiB input whose only repeat lies 17 MiB back. Copy lengths are bounded by the
meta-block's end (`e - pos`), because a meta-block's commands must cover exactly MLEN bytes.
Positions are stored as u32, so the encoder accepts `src_len < 2^32`.

## 4. Literal contexts and code bit order come from the decoder

The encoder computes literal contexts with the decoder's own `_brd_ctx` table and reverses prefix
codes with the decoder's `_brd_rev` (both built by `_brd_init_tables`, which `_bre_init_tables`
calls). Changing the layout of either table in `brotli.cyr` changes the encoder too: E1 pins the
encoder's length-code tables against the decoder's command LUT and its distance codes against the
decoder's distance LUT; E2 and E3 read every written prefix code and context map back with the
decoder's own readers.

## 5. The optimal parse (qualities 10 and 11, 2.9.6) only chooses commands

`_bre_zcompressed` writes candidates one after another from the same writer position and keeps the
smallest: quality 9's lazy parse first, then optimal parses (`_bre_zpass`) priced by the prefix codes
of the block written just before (`_bre_zmodel_written`: each command, distance and literal costs its
code length there, a literal in its own context under that block's context map). Three rules keep the
encoder's invariants through it:

- **Distance codes are computed forward.** The shortest path assumes rings along each path (through
  the per-node shortcuts), but when its commands are stored `_bre_zpass` recomputes every distance code
  with `_bre_dcode` against the real ring and pushes on `dc != 0`, exactly as the greedy parse does
  (rule 2). The ring after the block is the kept candidate's (`_bre_zbest_r`), restored with it.
- **The writer, the ring and the hash are restored between candidates.** Each candidate starts from
  the snapshot of the writer and the ring taken at the block's start, and the hash (2^15 counters and
  2^15 x 2^6 bucket entries) is copied back before the ladder sweep: the lazy candidate has inserted
  the block's positions, and a sweep that met them would lose real candidates to positions ahead of it
  (0.3-0.8 % on multi-block text; `brotli_compress.tcyr` E10's hash cell). The compare with storing
  the block (rule 1) applies to the kept candidate unchanged.
- **Copies stay inside the block and the window** (rule 3): ladders are found with `maxlen = e - pos`
  and `maxd = min(pos, window)`, and distance-cache candidates are checked against the same bounds.

Each position keeps two paths: the cheapest, and the cheapest whose last distance differs from it
(`_bre_zoffer`). One cost per position loses a path whose ring is worth more later; record data
(a line that repeats seven lines back) is the case, `brotli_compress.tcyr` E11. A copy longer than
150 bytes is priced at its full length only and the positions it covers are skipped
(`bounded_work.tcyr` W3: at google/brotli's 325 for quality 11, zeros with a byte every 320 cost
~170 offers per position).

## Memory

All encoder memory is arena-allocated on first use and memoized: a 2.15 MiB workspace slab (command
arrays for one 256 KiB meta-block, histograms, Huffman scratch, a 16 KiB scratch stream for exact
costs), 128 KiB of bucket counters, and a bucket table of 128 KiB × 2^bb, where bb is 0..6 by
quality. The table grows (a new allocation; the old one is abandoned to the bump arena) when a call
needs more than any earlier one, and never shrinks. Peak live per process: about 10.3 MiB (quality
≥ 9); a caller that raises the quality one step at a time also strands each smaller table (0 → 7
strands about 7.9 MiB) until the next `alloc_reset()`. Every non-empty call zeroes the 128 KiB of
counters, which is most of a small input's encode time.
Qualities 10 and 11 add the optimal parse's workspace (`_bre_zws`, 35.9 MiB, allocated once at the
first such call): two paths' node arrays for a 256 KiB meta-block, per-position literal costs, the
match ladders (up to 2^20 entries), the best candidate's commands and the hash snapshot. Peak live at
quality 11: about 46 MiB.
All five pointers (`_bre_ws`, `_bre_hnum`, `_bre_hbuck`, `_bre_zws`, and the size `_bre_hbb`) are
cleared by `_brotli_enc_reset_tables`, registered in `lib.cyr` only, since only `[lib]` carries the
encoder ([003](003-per-profile-reset-dispatch.md)).
