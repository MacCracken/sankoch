# 005 — The Brotli encoder's invariants: the bound, the mirrored ring, and the decoder's tables

`src/brotli_enc.cyr` (2.8.4) keeps properties that no compiler checks and that a ratio change
(the optimal parse, 2.9.6; block splitting, 2.9.7; static-dictionary references, 2.9.8; smoothed codes,
the larger literal pool and the flat-priced candidate, 2.9.15) can break silently,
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
- A static-dictionary reference (2.9.8) never pushes, in the greedy parse and in the optimal parse's
  forward pass alike, and is always coded with an explicit distance (`d + 15`), never a short code:
  so the cache candidates (`_bre_cache_dist`) only ever hold the copies' distances, as the decoder's
  ring does (`brotli_compress.tcyr`: a push on either path fails E4).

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
code length there, a literal in its own context under that block's context map; 2.9.15: the second
pass prices literals without their contexts, rule 8). Three rules keep the
encoder's invariants through it:

- **Distance codes are computed forward.** The shortest path assumes rings along each path (through
  the per-node shortcuts), but when its commands are stored `_bre_zpass` recomputes every distance code
  with `_bre_dcode` against the real ring and pushes on `dc != 0`, exactly as the greedy parse does
  (rule 2). The ring after the block is the kept candidate's (`_bre_zbest_r`), restored with it.
- **The writer, the ring and the hash are restored between candidates.** Each candidate starts from
  the snapshot of the writer and the ring taken at the block's start, and the hash (2^15 counters and
  2^15 x 2^6 bucket entries) is back as it was before the ladder sweep: the lazy candidate has inserted
  the block's positions, and a sweep that met them would lose real candidates to positions ahead of it
  (0.3-0.8 % on multi-block text; `brotli_compress.tcyr` E10's hash cell). Through 2.9.14 the hash was
  copied out and back; since 2.9.15 the trial parses' inserts are journaled and undone (rule 8). The
  compare with storing the block (rule 1) applies to the kept candidate unchanged.
- **Copies stay inside the block and the window** (rule 3): ladders are found with `maxlen = e - pos`
  and `maxd = min(pos, window)`, and distance-cache candidates are checked against the same bounds.

Each position keeps two paths: the cheapest, and the cheapest whose last distance differs from it
(`_bre_zoffer`). One cost per position loses a path whose ring is worth more later; record data
(a line that repeats seven lines back) is the case, `brotli_compress.tcyr` E11. A copy longer than
150 bytes is priced at its full length only and the positions it covers are skipped
(`bounded_work.tcyr` W3: at google/brotli's 325 for quality 11, zeros with a byte every 320 cost
~170 offers per position).

## 6. Block splitting (2.9.7) changes only how a category is coded, and only when it saves bits

From quality 4 each category of a compressed meta-block (literals, insert-and-copy commands, distances)
may switch among block types (RFC 7932 §6). The commands, their distance codes and the ring are the
parse's (rules 2, 5); splitting chooses only the prefix codes and context maps they are written with.

- **A category is written split only when that costs fewer bits, counted exactly.** Each candidate
  (unsplit as before; a code per block type; the context model per type; for distances also the four
  copy-length contexts) is priced by writing its prefix codes and context maps to a scratch stream and
  adding the block-type and block-count codes and every symbol's code length (`_bre_split_cost`,
  `_bre_lsplit_bits`, `_bre_dsplit_bits`, `_bre_tree_bits`). Because qualities 4..9 parse without
  looking at the split, a stream there is never longer than the same stream unsplit
  (`brotli_compress.tcyr` E12, against the `_bre_split_test` seam's mode 1). The count must be the
  writer's own: E12 checks that each kept category's counted bits are exactly what the writer writes
  for it (a split cost that left out the type codes survived every round trip and the never-longer
  check, and was caught only there). Rule 1's compare with
  storing then applies to the whole block, as before.
- **The writer mirrors the decoder's switch state.** Types are numbered from 0 by first appearance
  (the first block is type 0); each compressed meta-block starts the type ring at the decoder's
  (current 0, previous 1); a type code is 1 for the type after the current one (mod NBLTYPES), 0 for
  the previous one, else the type + 2; counts use the decoder's own 26-code table (`_brd_blut`). A
  switch is written before the symbol whose count it starts: a command's before the command, a
  literal's before the literal, a distance's only before an explicit distance symbol (not an implicit
  one, nor the last insert-only command's, which the decoder never reads). The distance context is the
  copy length's (2, 3, 4, longer). A block with no distance symbol has no distance types: NBLTYPESD 1.
- **At qualities 10 and 11 every candidate is written split** (rule 5's write-and-measure covers the
  switches), and the block DP's split (`_bre_hq_split`) competes with the greedy one by the same exact
  count. The candidate rewritten last re-runs the same deterministic choices on the same commands.

The seam's mode 2 keeps every split whatever it costs, so the switch writer runs on any input (E12,
`fuzz_brotli_enc` on one input in five); production never sets it.

## 7. A dictionary reference writes exactly the bytes it replaces, as the decoder expands them

A reference names word `(d - max_distance - 1) & (2^NDBITS[len] - 1)` of length `len` under transform
`(d - max_distance - 1) >> NDBITS[len]`, where max_distance is the decoder's: `min(position,
(1 << WBITS) - 16)` at the copy's start. Its output (prefix + the cut or upper-cased word + suffix)
may be longer or shorter than `len`.

- **The decoder's expansion decides.** The matcher compares an exact core byte by byte and any
  upper-cased one by expanding it with `_brd_dict_into`, the decoder's own code, so a transform's
  semantics (the UTF-8 ferment, the cut) cannot drift between the two. E13 expands every match the
  scan records at every position of English and compares it with the input.
- **A command carries two lengths.** `BRE_WS_CLEN` holds the word's length: it is the copy length the
  insert-and-copy symbol and its extra bits code, and the distance context (2, 3, 4, longer) comes from
  it; `BRE_WS_CCPY` holds the output's length, which is what the position advances by. A path that
  computes a copy code or a distance context from `CCPY` for a reference writes a stream the decoder
  rejects (E4 / E6 / E12 catch it).
- **The dictionary is checked before it is indexed**, by the FNV-1a check the decoder runs before its
  first reference; a dictionary that fails is never referenced (E13), where the decoder would refuse
  the stream.
- **At qualities 10 and 11 the parse's model stays dictionary-free.** The lazy parse whose code
  lengths price the optimal parse does not search the dictionary (the optimal parse adds dictionary
  matches to its ladders); quality 9's own parse, dictionary included, is written and measured as a
  further candidate, so rule 5's "never larger than 9" still holds by construction.

## 8. 2.9.15: one tree builder for counting and writing, and state the trial parses must give back

- **A code's lengths come from one place.** From quality 4 a complex prefix code may be built from its
  counts smoothed into runs (`_bre_rle_opt`, google/brotli `OptimizeHuffmanCountsForRle`), kept only
  when its description plus its symbols cost fewer bits than the unsmoothed code's (`_bre_rle_choose`,
  priced by `_bre_complex_plan`, the writer's own plan). The choice is made inside `_bre_store_code`,
  which every exact count (`_bre_tree_bits`, `_bre_lit_exact`, the split costs) and every write go
  through, so rule 6's "counted bits are the written bits" holds unchanged (E12), and no code costs more
  than without the smoothing (E14). A smoothed count may give a code to a symbol the block never uses;
  a used symbol always keeps one (E14).
- **The optimal parse prices with unsmoothed lengths.** After a quality 10 / 11 candidate is written,
  `_bre_model_depths` rebuilds the lengths the model reads (the unsplit codes, the split literal trees)
  from the raw counts. Pricing with the smoothed ones made alice29 0.15 % larger at 11.
- **A trial parse's hash inserts are journaled and undone** (`_bre_jn`, `_bre_zundo`), newest first,
  which leaves the counters and buckets exactly as they were (E14); a parse of a block offers each
  position once, so the journal holds at most `BRE_MB_MAX` entries. Journaling is on only inside
  `_bre_zcompressed` (an encode starts with it off), and an incompressible block keeps its parse's
  inserts, as the copy-back version did.
- **The greedy literal split is restored, not rebuilt,** when the block DP's split loses at 10 and 11
  (`_bre_lsnap`): its types and blocks, modes, context map, and its trees' histograms, which the
  restored tree list names in the snapshot. The restore must write what the rebuild wrote (E14, with the
  seam forcing every greedy win through it).
- **A second pricing of literals is a candidate, never the model's replacement.** Qualities 10 and 11
  add a pass whose literals are priced without their contexts (`_bre_zmodel_flat`); like every
  candidate it is kept only when it writes smaller, so quality 10 is never larger than with its one
  context-priced pass (E14). At 11 the pass sits between the two context-priced ones, so the third is
  priced from the flat pass's block: 11's candidates are not a superset of 2.9.14's (never larger on
  the frozen fixtures, and never larger than 9 by rule 5).

## Memory

All encoder memory is arena-allocated on first use and memoized: a 2.16 MiB workspace slab (command
arrays for one 256 KiB meta-block (2.9.8: with each reference's word length), histograms, Huffman scratch,
a 16 KiB scratch stream for exact costs; 2.9.15: the clusterer counts into its slots in place, so the
128 KiB per-context table is gone, and a 7 KiB smoothing scratch is in), 128 KiB of bucket counters, and
a bucket table of 128 KiB × 2^bb, where bb is 0..6 by quality. The table grows (a new allocation; the old
one is abandoned to the bump arena) when a call needs more than any earlier one, and never shrinks. Peak
live per process: about 10.3 MiB (quality ≥ 9) before block splitting's workspace (below); a caller that
raises the quality one step at a time also strands each smaller table (0 → 7 strands about 7.9 MiB)
until the next `alloc_reset()`. Every non-empty call zeroes the 128 KiB of counters, which is most of a
small input's encode time.
From quality 4, block splitting adds its workspace (`_bre_sws`, 4.85 MiB, 2.9.7, allocated once): the
per-type histograms and block lists of the three categories, the split models' context maps and codes,
the per-type context pool (512 literal histograms), the clusterer's 512 × 512 delta matrix, and (2.9.8)
the dictionary's word index. Peak live at quality 6: about 11.1 MiB.
From quality 9 (2.9.15) the per-type literal model takes up to 2,048 inputs, in their own 4 MiB pool
(`_bre_lpbig`, allocated once at the first such call): peak live at quality 9 about 19.1 MiB (15.2 through
2.9.14).
Qualities 10 and 11 add the optimal parse's workspace (`_bre_zws`, 34.3 MiB, allocated once at the first
such call): two paths' node arrays for a 256 KiB meta-block, per-position literal costs, the match
ladders (up to 2^20 entries), the best candidate's commands, the trial parses' hash journal (2 MiB,
2.9.15; an 8.1 MiB copy of the hash through 2.9.14), the block DP's per-symbol types, costs and switch
masks (2.9.7), the nodes' and the kept candidate's dictionary word lengths (2.9.8), and the greedy
literal split's snapshot (0.6 MiB, 2.9.15). Peak live at quality 11: about 53.4 MiB (55 through 2.9.14).
All eight (`_bre_ws`, `_bre_hnum`, `_bre_hbuck`, `_bre_zws`, `_bre_sws`, `_bre_lpbig`, the size
`_bre_hbb`, and the index flag `_bre_dict_ready`) are cleared by `_brotli_enc_reset_tables`, registered in
`lib.cyr` only, since only `[lib]` carries the encoder ([003](003-per-profile-reset-dispatch.md)); the
journal fill `_bre_jn` is cleared with them, and at every encode's start.
