# Sankoch Development Roadmap

> **Status**: Stable (**v2.10.8**, cyrius **6.8.8**); open filings **0**. Next: **2.10.9**, a zstd drain decoder.
> | **Last Updated**: 2027-01-01

This file is the **forward** ladder only: **▶ Next**, then **▶ Scheduled**, each release pinned, then the
**3.0.0 backlog**, then what sankoch does not do and the limits it has today. Nothing here is history:
what shipped is in [`CHANGELOG.md`](../../CHANGELOG.md), and the live snapshot (version, line counts per
file, tests, fuzz, bundles, consumers) is in [`state.md`](state.md).

**How the ladder is kept.** Each release below is committed in **order**; the numbers are not. A
toolchain or ecosystem release that has to land first takes the next patch number and shifts the
rest. New work takes a slot here, at the end (before the line's cap) or, when it outranks something,
ahead of it with the reason written down. Large items ship as small bites (CLAUDE.md, *Task Sizing*).
The one exception to "a slot, not a backlog" is the [3.0.0 backlog](#backlog--300): changes that break
a public name, signature, default or verdict, which wait for a major so 2.x callers keep working. A slot
is removed from this file when it ships.

---

## ▶ Next — 2.10.9, a zstd drain decoder and `tar_open_zstd`

`tar_open_auto` inflates a `.tar.zst` whole and stops at 16 MiB of tar, so `[lib.tar]`'s stated use
("extract any tarball": source tarballs, a rootfs) fails on most real archives; only gzip walks in
bounded memory (`tar_open_gzip`, ADR 0011). zstd first: it is the envelope those consumers ship.

- **The decoder**: a context that decodes block by block into a window ring (Window_Size plus one
  Block_Maximum_Size), its output drained by the caller as DEFLATE's drain mode is (ADR 0008):
  `zstd_dec_init_drain` and `_via`, a write that takes input, a read that gives output, a finish. The
  batch block decoder runs unchanged over the ring (history contiguous before the write position, slid
  when full); the context owns the Repeat tables and repeat offsets and swaps them in per call
  (architecture 008). Frames in a stream, skippable frames, the content checksum and Frame_Content_Size
  checked at each frame's end; the window held to ADR 0013's rule, with a caller cap on the window it
  will allocate.
- **The cursor**: `tar_open_zstd` (and `_via`) walks a `.tar.zst` held in memory through it, as
  `tar_open_gzip` does a `.tar.gz`, with `tar_read`, `tar_close` and the gzip cursor's guarantees; memory
  flat in the archive's size apart from the window.
- **Bites**: the ring under the block decoder (batch output identical, every zstd suite and the smoke
  unchanged); the context and its swap; frame streams; the cursor; the differential (`zstd-smoke.sh`
  through the drain decoder at every write size), guard-paged placement, fuzz, `oom_matrix`,
  `heap_growth` and `arena_reset` cells, each mutation-checked.

---

## ▶ Scheduled

*(2.10.1 took a slot of its own for takumi: `tar_open_auto_capped` and the xz and bzip2 capped calls. 2.10.2 was a
fold patch for cyrius 6.7.21, 2.10.3 the cyrius 6.8.0 maintenance release, which carried the P(-1)'s last four
repairs, 2.10.4 the lock on AGNOS, whose threads cyrius 6.8.1 runs at the same time, 2.10.5 the architectures the
code does not name (riscv64 first) with the pin's move to 6.8.1, 2.10.6 the arena guard in cyrius 6.8.5's poison mode, 2.10.7 the pin's move to
6.8.6, and 2.10.8 the move to 6.8.8 with its optimized build. Every slot here has moved up one for each. The drain decoders are still wanted: a capped open holds the whole
tar in RAM, so takumi stops at 2000 MiB, 1.5 GB of memory for `linux`, with `llvm` and `rust` refused.)*

**Large packages (asked by takumi and ark, 2026-12-10).** Eight sources in zugot are over takumi's 2000 MiB. Five are
`.tar.xz` (`chromium`, 24,104 MiB unpacked, `qt6-webengine`, `firefox`, `rust`, `llvm`), two are `.tar.gz`, which 2.10.1 can
already walk, and one is not an archive. **None is zstd.** So for them 2.10.10 matters most, and 2.10.9 does not.
takumi and ark also need an encoder that hands out its output, which is in 2.10.12. The steps in the other repos are in
zugot's roadmap, under "Packages over 2 GB".

### 2.10.10 — an xz drain decoder and `tar_open_xz`

The same for `.tar.xz` (Linux source tarballs, kernel images; five of the eight sources that takumi refuses today):
LZMA2 into a dictionary ring of the
size the block header declares, capped by the caller; the BCJ and Delta filters run streaming, which
needs what liblzma's simple coder carries between calls (x86's mask and position, the unconverted tail
held back until the next write or the end); every check verified at its block's end. `tar_open_xz` as
above. Verified against `xz -dc` at every write size, the 2.9.22 filter vectors through it, placement,
fuzz.

### 2.10.11 — a bzip2 drain decoder, and `tar_open_auto` in bounded memory

bzip2's blocks are independent (at most 900 KB), so its drain decoder holds one block. Then
`tar_open_auto` routes every envelope it sniffs (gzip, xz, bzip2, zstd, LZ4 frames) to a drain cursor,
and its 16 MiB stop goes; `tar_open_auto`'s callers see the same entries, `tar.tcyr`'s lockstep cells
over every envelope.

### 2.10.12 — the drain mode's missing forms

Drain decoders with a ceiling on their total output (`*_init_drain_capped`, and the ratio cap) and with
a preset dictionary (zlib's FDICT, raw DEFLATE), which today exist only for the buffered inits; a drain
mode in the `stream_*` dispatch. Each with the buffered form's tests run through it.

- **A DEFLATE encoder that drains.** `deflate_enc_*` takes its input in pieces, but writes to one `dst` the size of the whole
  output, so takumi cannot write a package larger than its memory. Wanted: `deflate_enc_init_drain` and
  `deflate_enc_drain`, as the decoder has (zlib and gzip over them). At a given level the bytes should be those of
  `deflate_compress_level`, whatever the size of the pieces: takumi's packages are meant to be reproducible. If they
  cannot be, say so, because it changes every package's hash.
- **A tar cursor that reads its archive in pieces.** Every cursor takes an archive that is in memory. takumi can map the
  file on Linux, where `chromium` is 5,429 MiB compressed. agnova and mela on agnos cannot, so a form that takes a read
  function is wanted there.

### 2.10.13 — encoder options and small API completions

- **zstd content checksum**: an entry that writes the frame's XXH64 (`zstd -d` verifies it; the
  decoder here already does). The existing entries keep their bytes.
- **xz levels**: `compress_level(FORMAT_XZ, …)` ignores its level today. Presets that map a level to a
  window (past today's 256 KB, which leaves a ratio residue on larger inputs) and `nice_len`, level 6
  keeping today's output byte for byte; memory per level measured and documented.
- **zstd levels 5 and 6 on ascending integers** write 3.8 % more than level 2 (a deeper chain breaks the
  repeat-offset run); levels 7–9 already try level 2's parse. Close it without the 43 % that trying it
  cost at 5 and 6.
- **`crc32_bzip2`** gets the incremental state the other four checksums have.
- **`zip_bound_member_streamed`** returns the bound the streaming DEFLATE encoder now keeps
  (`deflate_compress_bound` and the member's headers) instead of 9 bits a byte.
- Each output change rewrites `tests/bcyr/size-baseline.txt` with its reason.

### 2.10.14 — compression speed: LZ4 and zstd's fast levels

The references compress 1.8× faster (LZ4) and 12× (zstd -3) on 1.3 MB of source, 1.3× and 10× against an optimized
build (2.10.8). cyrius's codegen
bounds what reshaping a loop wins (architecture 007), so the lever is fewer iterations: an
acceleration step for LZ4 (skip strength on incompressible runs, as liblz4's), a single-hash fast
strategy for zstd levels 1–3. Numbers before claims: instruction counts and CPU time A/B, the SIZE rows
either identical or rewritten with the ratio cost stated.

### 2.10.15 — the 2.10.x cap

A deep P(-1) of the line, as 2.9.16 was for 2.9.x: every area, adversarial reviews with a second
reviewer verifying each finding, external research, the reference differentials, a dossier under
`docs/audit/`; its repairs take the slots after it. The next minor (or 3.0.0) opens after the last.

Primitive sources for future codec items (Rice/Golomb, range encoder, LPC) are tabulated under
[§ Primitive sources](#primitive-sources-for-future-codecs) below.

---

## Backlog — 3.0.0

Changes that break a public name, signature, default or verdict. They wait for a major; each says what
it breaks. An item moves to a slot only when 3.0.0 is opened, and gets an ADR where it is a design
decision. Add to this list with the same three parts.

- **Defaults that disagree.** `deflate_compress` writes level 1 while `zlib_compress`, `gzip_compress`,
  `compress()` and the ZIP streaming writer write 6, and the batch ZIP writer's DEFLATE members are level
  1; `compress(FORMAT_BZIP2, …)` passes level 6 (600 KB blocks) where `bzip2_compress` writes 9. One
  default per format, the same through every entry. *Breaks*: the bytes (not the decoded data) of those
  callers' output.
- **`deflate_bytes_consumed()`** is a process-wide count, wrong under threads;
  `deflate_decompress_consumed` replaces it. Remove it. *Breaks*: callers of the name.
- **One decode-ceiling rule.** The 16 MB `DECOMPRESS_MAX_OUTPUT` bounds most batch decoders, but not LZ4
  frames or drain mode; `tar_open_gzip` has its own `max_total`; the `*_capped` entries raise it per
  call. One rule for every decoder (a ceiling parameter, or `dst_cap` alone, stated once). *Breaks*:
  verdicts on outputs past 16 MB, and the capped entries' names.
- **One streaming API.** Each codec has its own `*_enc_*` / `*_dec_*` family (init, `_via`,
  `_drain`, `_dict`, capped forms), beside the `stream_*` dispatch and its buffered mode. One context
  API with options (format, level, allocator, dictionary, ceiling, drain) over the same codec bodies.
  *Breaks*: every streaming name.
- **Batch calls without the global lock.** Every batch entry serializes on `_sankoch_mtx` and builds its
  tables into module globals, so two threads using different codecs wait for each other, and
  `alloc_reset()` needs the arena guard and the per-profile reset dispatchers (architecture 002, 003).
  Batch entries that own their tables (a context or allocator argument, as streaming contexts have since
  ADR 0008) would retire the lock's hold on batch work, the lazy globals and the guard. The largest
  item; an ADR first. *Breaks*: signatures, and the memory model consumers rely on.
- **`compress_level`'s level** means five different things (DEFLATE's 1–9 in five steps, bzip2's block
  size, zstd's 1–9, Brotli's quality 0–11, and nothing for xz and LZ4). Either one scale mapped per
  codec, or the level leaves `compress_level` for per-codec entries. *Breaks*: the meaning of a level
  passed through the dispatch.

---

## ZIP container — deliberately not there

**Non-goals** (like the codec non-goals): **encryption** — ZipCrypto is cryptographically broken, and
AES-in-ZIP needs a real AES primitive sankoch deliberately doesn't carry (zero-crypto-dep; the SHA-256
that checks xz streams is private to xz); **multi-disk / spanned** archives (obsolete); **Deflate64**
(method 9 — a separate codec, not RFC 1951); **LZMA** (method 14 — ZIP's LZMA member has its own header
before the properties, not the `.lzma` file's that `lzma_decompress` reads, and no writer sankoch's
consumers use emits it).

---

## Known limitations / non-goals

What sankoch does not do today, and where it differs from the reference tools. A limitation a slot
above lifts names the slot.

- **Brotli decode** reads what `brotli -d` 1.2.1 reads (`scripts/brotli-smoke.sh`), except Large Window
  Brotli (refused, as RFC 7932 has it). A single IMTF step at a lone index costs ~3-4x the reference's
  (31-35 against ~9 ns): cyrius's byte moves against a compiled memmove (see *Toolchain notes*).
- **Brotli encode** writes static-dictionary references from quality 4 without the eight omit-first
  transforms, and NPOSTFIX = NDIRECT = 0 (measured: 0.25 % at best on a font). At quality 11 it is
  within 1.3-2.6 % of `brotli -q 11` on text, binaries and fonts (20-88 % smaller on json, records and
  numbers); the reference's lead on a font is its literal modeling (62 types and 117 codes to 44 and
  101). There is no streaming encoder (no consumer has asked; one would take a slot), and the encoder is
  in the full bundle only.
- **Rate estimate** (`sankoch_cost_*`): zstd and DEFLATE models only (KTX2 supercompresses with
  neither of the others, and no one has asked). Summed over 16-byte commits it is 0.94-1.07x of
  `zstd -9` on text, BC1 blocks and binaries, 1.56x on decimal-counter records; under DEFLATE a long run
  pays each new 258-byte match's first length. About 4.7 µs a 16-byte candidate under zstd, 3.2 µs
  under DEFLATE. The shape is sankoch's reading of mabda's encoders; mabda may ask for changes.
- **Checksums on aarch64**: under 1,536 bytes CRC-32 keeps one CRC32X chain, under 64 bytes Adler-32
  keeps SWAR; the A72 (no PMULL) runs one chain; AGNOS, Windows and cx run SWAR Adler-32. No AVX2
  Adler-32 on x86_64: measured not worth its gate (ADR 0007).
- **riscv64**: no hardware path (its carry-less multiply, Zbc, is outside the baseline cyrius builds for): CRC-32 is
  slice-by-8 and Adler-32 SWAR.
- **Streaming**: an open encoder context holds 395,984 B, against about 256 KB for zlib's default (its
  64 KiB window, 4-byte hash head and chain, 64 KiB of pending symbols; zlib's 2-byte window-relative
  entries would cost a rewrite of both tables at every 32 KiB slide). Drain mode has no capped or
  dictionary form and the `stream_*` dispatch no drain mode (**2.10.12**). xz, bzip2 and zstd have no
  streaming decoder (**2.10.9–2.10.11**). A context must not be driven by two threads at once.
- **tar**: only gzip archives walk in bounded memory; `tar_open_auto` inflates xz, bzip2, zstd and LZ4
  archives whole and stops at 16 MiB of tar, or `tar_open_auto_capped`'s ceiling (**2.10.9–2.10.11**). The gzip cursor pulls from an archive
  held in memory (no push-fed input); an entry's strings last until the next `tar_next`; one entry's PAX
  / GNU records are capped at 1 MiB; gzip's CRC-32 is verified only when the walk reaches the end, so a
  consumer that must not act on unverified bytes walks twice. Hard links, devices and FIFOs are
  `UNSUPPORTED`, and so are GNU sparse members (type `S`, and `GNU.sparse.*` in a PAX archive). A PAX
  global `path`, `linkpath` or `size` refuses the next entry, as bsdtar does, where GNU tar applies it
  (ADR 0014). The symlink ledger grows 16 to 32 bytes a symlink and compares names exactly; a consumer
  extracting onto a case-insensitive filesystem calls `tar_set_casefold` (ZIP: `zip_set_casefold`,
  ADR 0016), which folds ASCII only, not Unicode case or normalization (macOS's NFD), so it still opens
  each component with `O_NOFOLLOW`. A Windows drive name (`C:`) is refused.
- **ZIP**: a member whose Unicode Path fields the references read differently (one in the local header
  that names another, two that differ, a name that is not UTF-8) lists and does not extract. A
  streamed member stops before 4 GiB - 1 (its data descriptor's 32-bit sizes; `zip_add`
  writes larger members with Zip64). `zip_bound_member_streamed` is loose (9 bits a byte; **2.10.13**).
  The batch writer's DEFLATE members are level 1, the streaming writer's level 6 (3.0.0 backlog).
- **LZ4F decode** differs from `lz4 -d` in three recorded ways (ADR 0005): an empty input is refused, a
  match at offset 0 is refused, and a block that breaks the format's end conditions decodes where
  `lz4 -d` refuses some, depending on which of its loops reaches the block's end. sankoch writes no
  legacy frames. The encoders' frames are checked by `lz4 -dc` locally (`scripts/lz4f-smoke.sh`), not in
  CI (no `lz4` there).
- **DEFLATE, zlib, gzip**: output stays within `deflate_compress_bound` (n + n/2048 + 16; zlib +6, gzip
  +18); levels are five settings (1; 2-3; 4-6; 7-8; 9). gzip decode follows `gzip -d` after the last
  member (a lone non-zero byte is a member cut short; other bytes are ignored), where Python's
  `gzip.decompress` refuses any trailing bytes; gzip's pre-RFC member magics (`1f 9e`, pack, compress)
  are trailing bytes here, where `gzip -d` decodes them (ADR 0015). A streaming gzip write that ends on
  the first byte after a member counts it, so when the stream then ends there the counts run one past. A dictionary-warmed gzip stream
  (`gzip_enc_init_dict`) has no standard reader: the caller decodes its body with
  `deflate_decompress_dict` and checks the trailer. `deflate_bytes_consumed()` is process-wide (3.0.0
  backlog; `deflate_decompress_consumed` is the threaded form).
- **xz**: a stream under a reserved check ID is refused at its header, where `xz -d` decodes it
  unverified with a warning; the `xz` CLI refuses a `.lzma` header whose dictionary is off the 2^n /
  2^n + 2^(n-1) grid, which sankoch decodes as liblzma does (ADR 0012). sankoch writes no `.lzma` and
  no filters (LZMA2 alone). xz encode ignores its level and its window is 256 KB, so larger inputs keep
  a small ratio residue (**2.10.13**); its ratio is within ~0.2 % of `xz -6` on inputs that fit. A speed
  gap to xz's C remains (2.8× compress, 3.4× decompress on 1.3 MB of source, 2.10.8), and a state reset
  costs 7-11x `xz -d`'s (one-byte chunks: 2.4 µs a reset at lc = 0, 12.5 at 4).
- **bzip2**: encode matches `bzip2 -9` byte for byte on a single block; multi-block inputs and some
  periodic blocks differ, always decoding to the same bytes. A small call takes 375 KB of arena for
  encode and 723 KB for decode, a 900 KB block 45.3 MB and 3.9 MB, kept until `alloc_reset()`.
- **zstd**: four recorded differences from `zstd -d` 1.6.0 (ADR 0013): a Huffman stream that does not
  end exactly is refused, a window over 2^27 is decoded (the CLI refuses it without `--long`; a
  single-segment frame's window is its content size), an offset past Window_Size is refused, and a
  gzip, xz, `.lzma` or LZ4 stream after the last frame is refused (the CLI decodes it too). A frame that needs a dictionary is refused; output stops at the 16 MB
  ceiling unless `zstd_decompress_capped` names another. The encoder writes no checksum (**2.10.13**);
  levels 5 and 6 write 3.8 % more than level 2 on ascending integers (**2.10.13**).
- **Speed against the references** (2.10.8 in a plain build, 1.3 MB of source, CPU time;
  [the table](../benchmarks/2027-01-01-2.10.8.md)): compress, the reference is faster by 1.8× (LZ4), 2.8× (xz -6), 6.0×
  (bzip2 -9), 12× and 84× (zstd -3 / -9, whose output is 9–12 % larger) and 1.4–2.6× (Brotli -q 9 / 6), and GNU gzip is
  slower at every level; decompress by 2.6× (LZ4), 3.4× (xz), 6.7–6.9× (zstd) and 1.3–1.4× (Brotli), with bzip2 level and
  GNU gzip slower. In an optimized build 1.3× (LZ4), 1.9× (xz), 3.8× (bzip2), 10× and 72× (zstd) and 1.2–2.3× (Brotli) are left
  for compress, 2.0×, 3.0× and 4.6–4.7× for LZ4, xz and zstd decompress. cyrius's codegen still bounds
  what reshaping a loop wins (architecture 007), so fewer iterations is the lever (**2.10.14** for LZ4 and zstd compress).

---

## New-codec context (for future codec items)

Because the per-codec distlib profiles let a consumer pull only the closure it needs (see *Modular by
profile* in [`CLAUDE.md`](../../CLAUDE.md)), sankoch is the home for **every** lossless-compression
codec — new formats never bloat consumers that don't use them, so nothing is "a separate crate."
**Lossy** GPU texture compression (BC1–BC7 / ASTC) is not a sankoch codec: it lives in mabda
([ADR 0004](../adr/0004-gpu-texture-compression-in-mabda.md)), leaning on sankoch's lossless primitives
(KTX2 supercompression and the rate estimate, ADR 0009).

### Primitive sources for future codecs

| Primitive | Home | File | Lines |
|-----------|------|------|-------|
| Rice/Golomb coding | shravan/FLAC | flac.cyr | 367-437 |
| Range encoder | shravan/Opus | opus.cyr | 175-284 |
| LPC prediction | shravan/FLAC | flac.cyr | 517-580 |

---

## Dependencies

**Zero external.** Checksums (Adler-32, CRC-32, CRC-64, CRC-32/BZIP2, xxHash32, and xz's SHA-256) are
inline. No sigil dependency. Stdlib-only: `syscalls`, `string`, `alloc`, `fmt`, `vec`, `fnptr`,
`thread`, `assert`; the toolchain pin is in `cyrius.cyml`.

## Key References

- RFC 1951 — DEFLATE Compressed Data Format Specification
- RFC 1950 — ZLIB Compressed Data Format Specification
- RFC 1952 — GZIP File Format Specification
- RFC 7932 — Brotli Compressed Data Format (errata 6977); google/brotli v1.2.0 `c/dec/decode.c` as cross-check
- RFC 8878 — Zstandard Compression and the application/zstd Media Type (and its errata)
- LZ4 Block Format — github.com/lz4/lz4/blob/dev/doc/lz4_Block_format.md
- LZ4 Frame Format — github.com/lz4/lz4/blob/dev/doc/lz4_Frame_format.md
- The .xz File Format v1.1.0 — tukaani.org/xz/xz-file-format.txt
- LZMA SDK `LzmaDec.c` / xz-embedded `xz_dec_lzma2.c` — LZMA decoder reference shape
- Feldspar, "An Explanation of the Deflate Algorithm" — clearest DEFLATE walkthrough
- Intel, "Fast CRC Computation for Generic Polynomials Using PCLMULQDQ Instruction" (whitepaper, Dec 2009)
- Duda, "Asymmetric Numeral Systems" (arXiv:1311.2540)

---

## Toolchain notes for the next pin move

**The floor is cyrius 6.7.19**: `src/runtime.cyr` takes `_alloc_unscoped` and `_alloc_routes` of `lib/alloc.cyr` and
the scope stack of `lib/alloc_scope.cyr` (`_alloc_scope`, `_alloc_scope_n`, `_alloc_scope_saved`), private names
(2.10.3; `[embed]`, `const` and `loop { }` need 6.7.6). The pin is 6.8.8. The Cyrius
stdlib folds **2.10.7** (cyrius 6.8.7 and 6.8.8; 2.10.6 in 6.8.5 and 6.8.6); a refold is cyrius's call.

**Every compile in this project carries the dictionary.** cyrius prepends the `[embed]` module to each
build here, `--no-deps` included. A build that also includes a bundle carrying the embed (the link-gate
probes for `full` / `brotli` / `woff`, `sankoch_raw_include.tcyr`) defines the accessor twice: cycc warns
`duplicate fn '_brotli_dict_bin'` and links the bundle's (the later) definition. That warning is
expected. A profile whose modules call the accessor lists it under `embed`. `cyrius distlib` (CI's dist gate runs it
for every profile) refuses one that does not: it checks such a bundle behind the base bundle, where the two
declare the same constants (cyrius 6.8.0). `scripts/profile-link-gate.sh` alone does not catch it.

**Run the name census at every pin move**: `bash scripts/name-census.sh` checks every top-level name a
bundle declares against every other leaf of the pinned stdlib, which is one global namespace; a `const`
beside a same-name `var` is a hard error. The current count is in `state.md`.

**What a pin move watches.** cyrius's register picker (architecture 007): a change to it can move the hot
loops' numbers either way. 6.8.0 keeps float locals in registers of their own; integer locals, all sankoch has,
still share five, on 6.8.8 too. An optimized build (`cyrius build --release`, from 6.8.8) has no such limit, and is
another compiler to test: `bash scripts/optimized-gate.sh`, with `programs/output_digest.cyr` for the bytes. The
library must build with no compiler warning, judged on a build with `CYRIUS_DCE=0` (CI fails
on one since 2.10.0; without dead code cyrius 6.7.21 and later drop unreached globals, and the static-data advisory, past
128 KiB of globals, cannot fire. Leaving it out is the default from 6.8.6 on).

**The copy loops stay** (`_deflate_copy_fwd`, `_inflate_copy`, `_brd_copy`, the LZ4 pair). They move 8 bytes a step
already and skip the alignment steps of the word-wide `memcpy` that cyrius has since 6.7.19; the LZ copies need a
match's bytes repeated through the overlap, which neither it nor `memmove` promises; and `lz4_decode.cyr` is
`[lib.core]`, which calls no stdlib. zstd's raw and RLE runs go through `memcpy` and `memset` since 2.10.8. The loops
that copy its sequences' literals and matches still go a byte at a time: 8 bytes a step there saved 4 to 6 % of the
decode's instructions and no time (2 to 4 % faster in a plain build, 3 to 5 % slower in an optimized one).

**How the pin moves**:
- Read cyrius's CHANGELOG and `docs/development/ecosystem-migration.md` for each version passed.
- Run the local CI replica on the **old** pin first, as the baseline.
- Then bump `cyrius.cyml` and run `cyrius deps`.
- Then run the whole CI sequence again, **before** any source change, so a toolchain regression cannot
  hide inside a feature diff: lint, fmt, vet, the build's warnings, every bundle regenerated and
  diffed, the link gate, every suite, the raw-include `--no-deps` builds, the aarch64 cross-build, every
  fuzz harness, the optimized gate, the name census, and the bench's SIZE rows and timings against the baseline.
- cyrius re-execs into the pinned toolchain, so both runs use the right compiler.
- ⚠ Switching the pin back and building re-locks `lib/` to the old stdlib. Run `cyrius deps` again
  after any such comparison.

---

*Last Updated: 2027-01-01 (2.10.8 took a slot for cyrius 6.8.8 and its optimized build; ▶ Next = 2.10.9, the zstd drain
decoder; the planned 2.10.8–2.10.14 are 2.10.9–2.10.15. 2.10.7 took one for cyrius 6.8.6, 2.10.6 one for the arena
guard in cyrius's poison mode, 2.10.5 one for the architectures the code does not name and cyrius 6.8.1, 2.10.4 one for the lock
on AGNOS. 2.10.3 read the toolchain notes against cyrius 6.8.0. 2.10.0 rewrote this file forward-only: shipped
history is in the CHANGELOG and `state.md`.)*
