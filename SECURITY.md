# Security Policy

## Reporting Vulnerabilities

**Email**: security@agnos.io

Compression libraries are security-critical — malformed input must
never cause crashes, buffer overflows, or unbounded memory allocation.

## Security Considerations

- **Decompression bombs**: Inputs that decompress to enormous output.
  Sankoch enforces a 16 MB output ceiling (`DECOMPRESS_MAX_OUTPUT`)
  on top of the caller-provided `dst_cap`, raised only by the `*_capped` entries, with ratio caps
  for the DEFLATE family, xz, bzip2 and (2.9.17) zstd. zstd decoded up to `dst_cap` with no ceiling of
  its own until 2.9.17. Exceptions: a drain-mode decoder has no ceiling by design (its caller drains
  a 96 KiB ring, at most 64 KiB of it pending); an LZ4 frame (batch or streaming) is bounded by
  `dst_cap` and each block's declared maximum, not the ceiling (a raw LZ4 block keeps it); the gzip
  tar cursor (`tar_open_gzip`) bounds itself by `max_total` (512 MiB by default), while `tar_open_auto`,
  which inflates whole, stops at the ceiling (`tar_open_auto_capped` at the one its caller names, holding
  one buffer at a time if the caller's allocator takes memory back, and under three times the ceiling if not); a ZIP member decodes into no more than
  its declared size, which `zip_extract_capped` holds to the ratio, and members may not overlap
  (2.9.18). The gzip default covers a whole multi-member stream, batch as streaming (2.9.19; batch
  gave each member its own 16 MB).
- **Buffer overflows**: All buffer accesses are bounds-checked. No
  raw pointer arithmetic without validation. The CI security scan
  rejects a bare `var name[N]` buffer of 64 KB or more in `src/` (the typed `var a: u8[N]` form is not
  scanned; CLAUDE.md asks for it at top level, where it is static data, not stack).
- **Infinite loops**: Malformed DEFLATE streams could cause infinite
  decode loops. All loops have iteration limits; the bit-reader
  returns negative error on EOF.
- **Memory exhaustion**: Sliding windows and hash tables have fixed,
  bounded sizes. The streaming encoder's window is 64 KB, the last 32 KB of it kept at each slide,
  not unbounded.
- **Concurrency**: Every public call that touches shared mutable state takes `_sankoch_mtx` for
  that call, and a detected `alloc_reset()` is handled only under it. A streaming context takes the
  lock per call (since 2.9.5; before, from init to finish) and must not be driven by two threads at
  once. The checksum read entries (`crc32`, `crc64`, `crc32_bzip2`, `crc32_update`, `crc64_update`) skip the
  lock only when `_sankoch_arena_quiet()` finds nothing for the arena guard to do and their table
  is published (2.9.16).
- **Reference-CLI compatibility**: LZ4F output is validated against
  `lz4 -dc`; zlib/gzip output against Python's `zlib.decompress`
  and `gunzip`; Brotli decode against `brotli -d`; and local differentials hold the LZ4F, xz / .lzma,
  bzip2, zstd, Brotli, tar and ZIP readers (and the bzip2, zstd, Brotli and ZIP writers) to the
  reference tools, verdict and bytes (`scripts/*-smoke.sh`). Spec-divergent wire format is a
  correctness bug, not just an interop inconvenience (caught v1.6.1 xxHash32 fix).

## Audit History

- `docs/audit/2026-04-15.md` — initial audit. CRIT-01 / CRIT-02 /
  CRIT-03 fixed.
- `docs/audit/2026-04-19.md` — P(-1) before v1.7.0. HIGH-01
  xxHash32 spec fix shipped in v1.6.1.
- `docs/audit/2026-04-19-pre-2.0.0.md` — P(-1) before v2.0.0 cut.
  No CRITICAL/HIGH findings; two LOWs fixed in-pass.
- `docs/audit/2026-05-01-pre-2.2.0.md` — P(-1) for the 2.1.x line.
  1 HIGH (DEFLATE stored-block source-bounds bypass), 1 MEDIUM
  (HLIT spec compliance), 2 LOWs (zlib CINFO, gzip reserved FLG)
  — all fixed in 2.1.3.
- `docs/audit/2026-05-01-pre-2.3.0.md` — P(-1) closeout for the
  2.2.x line. Zero HIGH/MEDIUM/LOW findings; three INFOs
  documented + carried forward.
- `docs/audit/2026-05-23-pre-2.3.0-redux.md` — P(-1) closeout at
  2.2.7 against Cyrius 6.0.1, immediately before opening the
  2.3.0 streaming-decomp arc.
- `docs/audit/2026-06-16-pre-2.4.0.md` — 2.3.8 P(-1) closeout for the
  2.3.x line against Cyrius 6.2.15. Zero HIGH/MEDIUM/LOW findings;
  re-checked the 2.3.3–2.3.7 paths (LZ4F block-max + per-block
  checksum, gzip FHCRC + concatenated streaming, FDICT dict-scratch
  match-copy, alloc-fail propagation).
- `docs/audit/2026-07-18-zstd-decoder-hardening.md` — 2.5.6 zstd decoder
  hardening. An adversarial multi-agent audit of the decode path against
  hostile `.zst` input surfaced **36 reachable issues** (24 crash, 10
  memory-corruption, 2 DoS) plus a sibling OOB in `zstd_frame_content_size`
  — all fixed; new `fuzz/fuzz_zstd.fcyr` decode-survival harness added.

- `docs/audit/2026-07-19-pre-2.6.0.md` and `docs/audit/2026-07-20-zip-container.md` — the
  2.5.9/2.5.10 and 2.6.4 P(-1) passes (codec surface, then the ZIP container).
- `docs/audit/2026-09-16-2.8.0-brotli-and-reset.md` — 2.8.0 pre-release review of the new
  Brotli decoder and the per-profile arena-reset seam: 0 HIGH · 4 MEDIUM · 15 LOW · 4 INFO, all
  fixed before the cut (the mediums were test/gate blind spots, not decoder defects).

- `docs/audit/2026-10-13-2.8.x-closeout.md` — the 2.8.x-closeout P(-1) pass, released as 2.8.6: the
  2.7.x xz and zstd encoders, the Brotli decoder, the runtime seam and its lock, the PCLMULQDQ CRC
  fold, the DEFLATE 2.7.9 additions. 2 HIGH · 10 MEDIUM · 19 LOW · 12 INFO; both HIGHs (a zip writer
  slot that turned a byte offset into an allocator call; a lazily created API lock two threads could
  each create) and every MEDIUM but the RFC 7692 duplex design fixed in 2.8.6, the rest pinned to
  2.9.x releases.

- `docs/audit/2026-12-08-2.9.x-closeout.md` — the 2.9.x-closeout P(-1) pass, released as 2.9.16: the
  whole library, ten areas, six lenses, every HIGH / MEDIUM / LOW verified by a second reviewer.
  7 HIGH · 22 MEDIUM · 35 LOW · 57 INFO; all seven HIGHs fixed in 2.9.16 (below), every other finding
  pinned to 2.9.17–2.9.21, one area a release; every finding has had its release.

- `docs/audit/2026-12-09-2.10.0-p1.md` — the 2.10.0 P(-1): what 2.9.17–2.9.22 changed after that
  audit, five adversarial reviews, every finding reproduced. 1 HIGH · 8 MEDIUM · 12 LOW · 1 INFO; the
  HIGH, both regressions, every verdict difference and the NULL-buffer class fixed in 2.10.0, four
  (the same at 2.9.16) left to the roadmap and fixed in 2.10.3.

Next periodic audit: the **2.10.x-closeout P(-1) pass** at the end of the 2.10.x line. Forward ladder in
[`docs/development/roadmap.md`](docs/development/roadmap.md).

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.10.x  | Yes       |
| 2.9.x   | Security fixes only |
| 2.8.x   | Security fixes only (cyrius 6.7.17 and 6.7.18 fold 2.8.9; 2.9.0 renamed the error codes, see the README's one-line migration) |
| < 2.8.0 | No — upgrade |

⚠ Upgrade to **2.10.4** if you call sankoch **from several threads on AGNOS** 1.58.0 or later, in a program built with
cyrius 6.8.1 or later: the API lock took no mutex there, so two calls at once wrote over each other's tables. Programs
crashed, compressors returned streams that do not decode as a success (seen in every format but plain LZ4: check what
such a program compressed), and valid streams were refused. No other target, older AGNOS or older cyrius is affected.

⚠ Upgrade to **2.10.3** if any of these is yours:
- you call sankoch **inside a cyrius allocation scope** (`alloc_push`, cyrius 6.7.19 and later): from the
  second step on, checksums came out wrong as a success, codecs wrote over the step's own blocks, and
  streaming contexts crashed. A tar cursor opened before the scope and walked inside it lost its symlinks past the
  32nd, and returned an entry behind one instead of refusing it;
- you **decide by a ZIP archive's listing** (a name or type gate before extraction by any tool): members past
  the end record's count, or behind an archive's prefix, were not listed or were another directory's, and a
  member's Unicode Path name, which other tools extract it under, was not reported;
- you **decide by a tar archive's listing**, or extract one another tool has checked: entries behind a lone
  zero block were returned, an entry whose PAX header is damaged came back under a truncated name, and an
  input of under 512 bytes read as an empty archive.

⚠ Upgrade to **2.10.0** if any of these is yours:
- you walk **tar archives made with `tar -S --format=pax`** (GNU sparse members): a sparse member came
  back as its packed data, and from sparse format 0.1 under a placeholder name, with success, so an
  extractor wrote a wrong file under a wrong name (`TAR_UNSUPPORTED` now, as the `S` type was);
- you **extract Linux packages** with the tar cursor or the ZIP reader (2.9.18–2.9.22): a symlink and a
  file whose names differ only in case were refused (linux-firmware, openssl); names compare exactly
  now, and a consumer on a case-insensitive filesystem asks for folding (`tar_set_casefold`,
  `zip_set_casefold`, ADR 0016);
- you decode **Brotli** from a source you do not control (2.9.21–2.9.22): runs of four context-map
  entries at a high index under a two-symbol code cost 12x 2.9.20's decode and held the lock for it
  (2 µs an input byte); a run now costs no more than its steps;
- you pass **any entry a buffer pointer you do not check**: 69 public calls read or wrote address 0 on
  a NULL buffer with a length (every batch decoder, the checksums, the ZIP reader and writer, the
  DEFLATE-family encoder inits, `detect_format`); every one refuses it now;
- you compress with **bzip2 at rising sizes** in a long-lived process, or decode bzip2 streams a peer
  chains: the working sets' doubling kept every replaced array, up to 98 MB (a full set is 45 MB) and
  9.9 MB of decode tables from 369 bytes; now 48.6 MB and 5.1 MB;
- you rely on gzip's verdict after the last member: a lone non-zero byte there is corrupt now, as
  `gzip -d` judges it (ADR 0015).

⚠ Upgrade to **2.9.22** if any of these is yours:
- you call **`xz_compress`**, **`bzip2_compress`** or **`zstd_compress`** / **`zstd_compress_level`**
  directly with a buffer pointer you do not check: a NULL `src` or `dst` with a length read or wrote
  address 0 (`INVALID_INPUT` now, as the DEFLATE family, LZ4 and the dispatch already did);
- you pass **`stream_write`** a length you do not check: a negative one returned 0 as if nothing had
  been asked, and a NULL `data` with a length reached the codec (`INVALID_INPUT` now).

⚠ Upgrade to **2.9.21** if any of these is yours:
- you decode **Brotli** from a source you do not control: a chain of meta-blocks whose context maps use
  a one-symbol code held the lock 3-4x as long as libbrotlidec takes on the same bytes (2.8 µs an
  input byte; 0.6 now);
- you call **`decompress`** or **`compress_level`** with a buffer pointer you do not check: a NULL `src`
  or `dst` with a length read or wrote address 0 under the lock for some formats (`INVALID_INPUT` now,
  for every format).

⚠ Upgrade to **2.9.20** if any of these is yours:
- you decode **xz** from a source you do not control and another tool (`xz -d`, liblzma) judges the
  same bytes: sankoch accepted streams it refuses behind valid CRCs (padding before the stream, an
  integer in a longer form, an Index listing other records than the blocks, a reserved check ID with
  no block), so the two could disagree on a file; and a stream of one-byte LZMA2 chunks, each a reset,
  held the lock about 19 µs a chunk (2.4 µs now at lc = 0);
- you decode **bzip2** from a source you do not control: a block of symbols of MTF index 255 under a
  1-bit code held the lock 19x as long as `bzip2 -d` (4.9x fewer instructions now), and a block ending
  in a run of four with no count, or a header cut short after a stream, decoded where libbzip2 refuses;
- you call **`stream_decompress_finish`** twice, or write after it: the buffer was decoded again or
  appended to (both `INVALID_INPUT` now; `stream_reset` reopens the context).

⚠ Upgrade to **2.9.19** if any of these is yours:
- you decode **gzip** with the streaming decoder: a second member whose matches reached into the first
  member's output decoded (batch, `gzip -d` and zlib refuse it), and its verdict on bytes after the
  last member differed from batch's; both follow `gzip -d` now, and the default 16 MiB ceiling covers
  the whole stream in batch too;
- you call **`deflate_decompress_dict`** with a length you do not control: a negative `dict_len` wrote
  before `dst` and a NULL dictionary was read (both `INVALID_INPUT` now);
- you use **`zlib_dec_init_dict`** and reuse or free the dictionary's buffer before the stream's
  header arrives: the buffer was read then (it is copied and hashed at init now), and a dictionary
  given for a stream without FDICT was applied to it;
- you find the end of a **raw DEFLATE** stream in a larger buffer with the streaming decoder's count:
  it included up to 7 bytes past the end (it is exact now); or with `deflate_bytes_consumed()` while
  other threads inflate (use `deflate_decompress_consumed`);
- you size an encoder's `dst` with zlib's or liblz4's bound: incompressible input could fail at it
  (the DEFLATE family wrote no stored blocks; LZ4F failed on a block it would store raw). Every
  encoder has a published bound now (`*_compress_bound`), and refuses a negative length.

⚠ Upgrade to **2.9.18** if you read **tar** or **ZIP** archives from a source you do not control:
- the **ZIP** reader accepted overlapping members (the non-recursive zip bomb: 1,000 directory records
  naming one member made 1 GB from 52 KB while each passed the ratio cap), and a **zstd** member decoded
  up to `dst_cap` past a forged declared size and the ratio cap; members now decode into their declared
  size and overlaps are refused at `zip_open`;
- the **symlink ledgers** (tar and ZIP) indexed by bits an archive's names could be chosen to share
  (32,768 such symlinks took a tar walk 1.5 s and `zip_open` 1.1 s, 4× per doubling); they are seeded
  now. They also compared names byte for byte, so on a **case-insensitive filesystem** a case variant
  wrote through a planted symlink; ASCII case is folded now (Unicode normalization is not: open each
  component with `O_NOFOLLOW` where the filesystem normalizes);
- a **PAX global path** cost every later tar entry a scan of it (a 1 MiB one, 10.9 ms a 512-byte header),
  and a global size split the archive differently from bsdtar; a global path, linkpath or size is
  refused now (ADR 0014);
- a tar entry whose **PAX path could not be copied** under memory pressure came back under its
  truncated ustar name with success; that is `SANKOCH_ERR_TAR_OOM` now;
- names with a **Windows drive** (`C:/x`, `c:x`) passed both path guards.

⚠ Upgrade to **2.9.17** if you decode **zstd** from a source you do not control. Through 2.9.16 the
decoder accepted frames the format forbids (a match into the previous frame's output, a 4-byte RLE
block expanding to 2 MiB, a frame that needs a dictionary decoded without it, bytes after the last
frame), had no output ceiling of its own, and after an allocation failure of its Huffman table could
store through NULL on the next decode. It now refuses what `zstd -d` 1.6.0 refuses (ADR 0013).
`zstd_decompress` now stops at the 16 MB ceiling every other decoder has: a caller expecting more
passes its own to `zstd_decompress_capped`.

⚠ Upgrade to **2.9.16** if any of these is yours:
- you decode **zstd** from a source you do not control: through 2.9.15 neither a frame's content
  checksum nor its Frame_Content_Size was checked, so a corrupted `.zst` decoded to wrong bytes with
  success (69 % of single-bit corruptions of a reference frame did), and a frame whose block Repeats a
  Predefined or RLE table decoded silently wrong (no reference encoder writes one; others may);
- you walk **GNU incremental tar** archives (`--listed-incremental`, or any old-GNU header with
  atime / ctime set): an entry's path came back with its atime as a directory in front of it;
- you use the **drain-mode** zlib / gzip streaming decoders and pass each chunk in its own buffer: a
  write could read up to 7 bytes before the buffer it was given (a fault against a guard page) and
  refuse a valid stream, and a raw DEFLATE drain decoder could fail to finish a valid stream;
- you call `alloc_reset()` while a **streaming DEFLATE decoder** with a caller allocator is open: its
  next write read a table through NULL;
- you call `crc32` / `crc64` / `crc32_bzip2` (or `crc32_update` / `crc64_update`) **from several threads**: after an
  `alloc_reset()` one could drop tables a locked call on another thread was using (SIGSEGV), and a
  first use of CRC-64 or CRC-32/BZIP2 racing another could return a wrong checksum.

⚠ If you compress inputs larger than 1 MiB through the one-shot
`deflate_compress` / `zlib_compress` / `gzip_compress` path, upgrade to
**2.7.6 or later** regardless of the table above: earlier releases
re-encoded up to 257 bytes at every 1 MiB block boundary and returned a
stream longer than the input, with no error raised.

⚠ Upgrade to **2.8.6** if you stream more than one ZIP member through `zip_enc_begin` (2.7.7–2.8.5
called through a byte offset after the first), call sankoch from more than one thread (the API lock
could be created twice, and the public Huffman / LZ77 builders took no lock), or decode untrusted
DEFLATE, LZ4F or xz input (long Huffman codes cost ~1,000× zlib's time under the lock; truncated
LZ4F frames decoded to a prefix as a success). Programs that take sankoch through the Cyrius stdlib
have it from cyrius 6.7.11, which folds 2.8.7.

⚠ Long-lived processes that inflate or deflate through the batch DEFLATE / zlib / gzip entries
should upgrade to **2.8.9**: through 2.8.8 each call kept 32 B (inflate) or 40 B (deflate) for the
life of the process, so memory grew with the number of calls, a rate a remote peer can drive by
sending objects. The other codecs keep nothing per call (`tests/tcyr/heap_growth.tcyr` pins every
batch entry). Streaming contexts kept their memory until the process exited until 2.9.5, which gives
a finished plain-init context's blocks back to a pool and lets a `_via` init draw from a caller
allocator (ADR 0008).

⚠ Upgrade to **2.9.1** if you compress DEFLATE, zlib or gzip into a fixed-size `dst`: through 2.9.0,
when the stream needed exactly one more (partial) byte than `dst_cap`, the batch compressors and the
level 4–9 streaming encoders returned success with that byte missing, a stream that does not decode.
A caller whose `dst` has room to spare never hit it.

⚠ If your program calls the stdlib `alloc_reset()` and then checksums through `crc32`, `crc32_update`,
`crc64`, `crc64_update` or `crc32_bzip2` without calling the matching `*_init_table()` again, upgrade to
**2.9.0**: through 2.8.9 those entries read a table that the reset had handed back to the arena, so the
value was computed from whatever the program had allocated there since (C-28).

⚠ If your program calls the stdlib `alloc_reset()` while using sankoch, upgrade to **2.8.0**:
2.7.10–2.7.15 could still write through caller-owned memory after a reset (xz, zstd, the unlocked
table builders, a canary stranded outside the first arena chunk, and every AGNOS build), and every
profile bundle except `core` failed to link.

**Last Updated**: 2026-12-23
