# Sankoch Development Roadmap

> **Status**: Stable (**v2.10.1**, cyrius **6.7.18**); open filings **0**. Next: **2.10.2**, the P(-1)'s last repairs.
> | **Last Updated**: 2026-12-10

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

## ▶ Next — 2.10.2, the P(-1)'s last repairs: ZIP reader parity and zstd's block limit

2.10.0's P(-1) ([`docs/audit/2026-12-09-2.10.0-p1.md`](../audit/2026-12-09-2.10.0-p1.md)) fixed its
HIGH, both regressions and every verdict difference it found; these four it left, each the same at
2.9.16, so 2.10.0 changed nothing a caller saw here. Each is pinned by a test and checked against the
references (`scripts/zip-smoke.sh` gains the archives).

- **The central directory after a prefix (T-3, A7-16's other half).** When an archive has bytes before
  it, sankoch takes the directory at its recorded offset first and shifts by the prefix only if no
  directory is there; unzip, bsdtar and Python take the shifted one (unzip falls back to the recorded),
  so a prefix holding a directory of its own lists other members than they do. Take unzip's order.
- **The end record (T-4).** `_zip_find_eocd` prefers a record whose comment ends exactly at the end
  of the file over the last signature, so a decoy inside the real record's comment is skipped where
  the references take it; and a record whose comment runs past the end is refused (unzip reads it with
  a warning). Take the last signature, `cd_off + cd_size <= eocd` as libarchive checks, and let the
  comment be short.
- **The Info-ZIP Unicode Path field (T-5, 0x7075).** The references rename a member through it when
  its CRC matches the header name; sankoch reports the header name, so a name-based gate built on
  sankoch passes what they extract under another name. Adopt the field's name (and run the path and
  ledger checks on it), or refuse the member.
- **Block_Maximum_Size inside a zstd block (Z-6).** A block that overruns it is caught only after the
  block, so it reports the first limit it hits (BUFFER_TOO_SMALL, OUTPUT_LIMIT, RATIO_LIMIT) instead of
  CORRUPT_DATA, and `tar_open_auto` grows and retries to its 16 MiB stop. Check the block's output
  before each write.

---

## ▶ Scheduled

*(2.10.1 took a slot of its own for takumi: `tar_open_auto_capped` and the xz and bzip2 capped calls. Every slot
here moved up one. The drain decoders below are still wanted: a capped open holds the whole tar in RAM, so
takumi stops at 2000 MiB, 1.5 GB of memory for `linux`, with `llvm` and `rust` refused.)*

### 2.10.3 — a zstd drain decoder and `tar_open_zstd`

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

### 2.10.4 — an xz drain decoder and `tar_open_xz`

The same for `.tar.xz` (Linux source tarballs, kernel images): LZMA2 into a dictionary ring of the
size the block header declares, capped by the caller; the BCJ and Delta filters run streaming, which
needs what liblzma's simple coder carries between calls (x86's mask and position, the unconverted tail
held back until the next write or the end); every check verified at its block's end. `tar_open_xz` as
above. Verified against `xz -dc` at every write size, the 2.9.22 filter vectors through it, placement,
fuzz.

### 2.10.5 — a bzip2 drain decoder, and `tar_open_auto` in bounded memory

bzip2's blocks are independent (at most 900 KB), so its drain decoder holds one block. Then
`tar_open_auto` routes every envelope it sniffs (gzip, xz, bzip2, zstd, LZ4 frames) to a drain cursor,
and its 16 MiB stop goes; `tar_open_auto`'s callers see the same entries, `tar.tcyr`'s lockstep cells
over every envelope.

### 2.10.6 — the drain mode's missing forms

Drain decoders with a ceiling on their total output (`*_init_drain_capped`, and the ratio cap) and with
a preset dictionary (zlib's FDICT, raw DEFLATE), which today exist only for the buffered inits; a drain
mode in the `stream_*` dispatch. Each with the buffered form's tests run through it.

### 2.10.7 — encoder options and small API completions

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

### 2.10.8 — compression speed: LZ4 and zstd's fast levels

The references compress 3.7× faster (LZ4) and 22.5× (zstd -3) on the cap's 980 KB file. cyrius's
codegen bounds what reshaping a loop wins (architecture 007), so the lever is fewer iterations: an
acceleration step for LZ4 (skip strength on incompressible runs, as liblz4's), a single-hash fast
strategy for zstd levels 1–3. Numbers before claims: instruction counts and CPU time A/B, the SIZE rows
either identical or rewritten with the ratio cost stated.

### 2.10.9 — the 2.10.x cap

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
- **Streaming**: an open encoder context holds 395,984 B, against about 256 KB for zlib's default (its
  64 KiB window, 4-byte hash head and chain, 64 KiB of pending symbols; zlib's 2-byte window-relative
  entries would cost a rewrite of both tables at every 32 KiB slide). Drain mode has no capped or
  dictionary form and the `stream_*` dispatch no drain mode (**2.10.6**). xz, bzip2 and zstd have no
  streaming decoder (**2.10.3–2.10.5**). A context must not be driven by two threads at once.
- **tar**: only gzip archives walk in bounded memory; `tar_open_auto` inflates xz, bzip2, zstd and LZ4
  archives whole and stops at 16 MiB of tar, or `tar_open_auto_capped`'s ceiling (**2.10.3–2.10.5**). The gzip cursor pulls from an archive
  held in memory (no push-fed input); an entry's strings last until the next `tar_next`; one entry's PAX
  / GNU records are capped at 1 MiB; gzip's CRC-32 is verified only when the walk reaches the end, so a
  consumer that must not act on unverified bytes walks twice. Hard links, devices and FIFOs are
  `UNSUPPORTED`, and so are GNU sparse members (type `S`, and `GNU.sparse.*` in a PAX archive). A PAX
  global `path`, `linkpath` or `size` refuses the next entry, as bsdtar does, where GNU tar applies it
  (ADR 0014). The symlink ledger grows 16 to 32 bytes a symlink and compares names exactly; a consumer
  extracting onto a case-insensitive filesystem calls `tar_set_casefold` (ZIP: `zip_set_casefold`,
  ADR 0016), which folds ASCII only, not Unicode case or normalization (macOS's NFD), so it still opens
  each component with `O_NOFOLLOW`. A Windows drive name (`C:`) is refused.
- **ZIP**: the reader differs from unzip, bsdtar and Python on a directory after a prefix that holds
  one of its own, a decoy end record, a comment cut short, and the Unicode Path field (**2.10.2**). A
  streamed member stops before 4 GiB - 1 (its data descriptor's 32-bit sizes; `zip_add`
  writes larger members with Zip64). `zip_bound_member_streamed` is loose (9 bits a byte; **2.10.7**).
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
  a small ratio residue (**2.10.7**); its ratio is within ~0.2 % of `xz -6` on inputs that fit. A speed
  gap to xz's C remains (8.3× compress, 5.4× decompress on the cap's 980 KB file), and a state reset
  costs 7-11x `xz -d`'s (one-byte chunks: 2.4 µs a reset at lc = 0, 12.5 at 4).
- **bzip2**: encode matches `bzip2 -9` byte for byte on a single block; multi-block inputs and some
  periodic blocks differ, always decoding to the same bytes. A small call takes 375 KB of arena for
  encode and 723 KB for decode, a 900 KB block 45.3 MB and 3.9 MB, kept until `alloc_reset()`.
- **zstd**: four recorded differences from `zstd -d` 1.6.0 (ADR 0013): a Huffman stream that does not
  end exactly is refused, a window over 2^27 is decoded (the CLI refuses it without `--long`; a
  single-segment frame's window is its content size), an offset past Window_Size is refused, and a
  gzip, xz, `.lzma` or LZ4 stream after the last frame is refused (the CLI decodes it too). A block
  past Block_Maximum_Size reports a full buffer, not corrupt data (**2.10.2**). A frame that needs a dictionary is refused; output stops at the 16 MB
  ceiling unless `zstd_decompress_capped` names another. The encoder writes no checksum (**2.10.7**);
  levels 5 and 6 write 3.8 % more than level 2 on ascending integers (**2.10.7**).
- **Speed against the references** (the cap's 980 KB file, CPU time): compress, the reference is
  faster by 3.7× (LZ4), 1.2–2.3× (gzip -6 / -1; sankoch is 1.9× faster at -9), 8.3× (xz -6), 14.8×
  (bzip2 -9), 22.5× and 204× (zstd -3 / -9, whose output is 8–11 % smaller), 3.8–5.3× (Brotli -q 9 /
  6); decompress by 2-3× (LZ4), 1.3–1.5× (gzip), 5.4× (xz), 1.8× (bzip2), 6.0–6.2× (zstd), 1.9–2.0×
  (Brotli). cyrius's stack-machine codegen bounds what reshaping a loop wins (architecture 007), so
  fewer iterations is the lever (**2.10.8** for LZ4 and zstd compress).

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

**The floor is cyrius 6.7.6** (`[embed]`, `const`, `loop { }`, and a stdlib that folds a sankoch with
the dictionary embed); the pin is 6.7.18, the newest release. The Cyrius stdlib folds **2.8.9**: 2.9.0
renamed the error codes (`SANKOCH_ERR_*`), so a refold is cyrius's call, made with its consumers.

**Every compile in this project carries the dictionary.** cyrius prepends the `[embed]` module to each
build here, `--no-deps` included. A build that also includes a bundle carrying the embed (the link-gate
probes for `full` / `brotli` / `woff`, `sankoch_raw_include.tcyr`) defines the accessor twice: cycc warns
`duplicate fn '_brotli_dict_bin'` and links the bundle's (the later) definition. That warning is
expected. A bundle that calls the accessor without listing it under `embed` is refused by
`cyrius distlib`, which CI's dist gate runs for every profile.

**Run the name census at every pin move**: `bash scripts/name-census.sh` checks every top-level name a
bundle declares against every other leaf of the pinned stdlib, which is one global namespace; a `const`
beside a same-name `var` is a hard error. The current count is in `state.md`.

**Worth watching at the next move:** cyrius's open issue
`2026-11-02-memcpy-memset-byte-loops-dominate-frame-copies.md` and the proposed `memmove`
(`proposals/2026-10-14-memmove.md`, which lists sankoch's bzip2 / Brotli copy sites). sankoch copies with
its own word loops (`_deflate_copy_fwd`, `_inflate_copy`, `_brd_copy`); a word-wide stdlib `memcpy` /
`memmove` would let them go, after an A/B. And cyrius's register picker (architecture 007): a change to
it can move the hot loops' numbers either way. The library must build with no compiler warning (CI
fails on one since 2.10.0); cyrius's static-data advisory fires past 128 KiB of globals.

**How the pin moves**:
- Read cyrius's CHANGELOG and `docs/development/ecosystem-migration.md` for each version passed.
- Run the local CI replica on the **old** pin first, as the baseline.
- Then bump `cyrius.cyml` and run `cyrius deps`.
- Then run the whole CI sequence again, **before** any source change, so a toolchain regression cannot
  hide inside a feature diff: lint, fmt, vet, the build's warnings, every bundle regenerated and
  diffed, the link gate, every suite, the raw-include `--no-deps` builds, the aarch64 cross-build, every
  fuzz harness, the name census, and the bench's SIZE rows and timings against the baseline.
- cyrius re-execs into the pinned toolchain, so both runs use the right compiler.
- ⚠ Switching the pin back and building re-locks `lib/` to the old stdlib. Run `cyrius deps` again
  after any such comparison.

---

*Last Updated: 2026-12-09 (2.10.0: rewritten forward-only — shipped history, per-release notes and the
File Summary moved out (the CHANGELOG and `state.md` hold them); ▶ Next = 2.10.2, the P(-1)'s four
remaining findings; the 2.10.x ladder (2.10.3–2.10.9) set from the limitations below; the 3.0.0
backlog started; *Known limitations* updated for 2.10.0's tar, ZIP, gzip and zstd changes.)*
