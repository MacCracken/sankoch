# Sankoch — Lossless Compression for AGNOS

> Sanskrit: संकोच — contraction, compression

Sovereign lossless compression library written in Cyrius. Zero external
dependencies. Zero C FFI. Ships as `lib/sankoch.cyr` in the Cyrius
standard library (toolchain pin in [`cyrius.cyml`](cyrius.cyml); current
release in [`VERSION`](VERSION)).

## Formats

| Format          | Constant         | Batch | Streaming | Reference-CLI verified |
|-----------------|------------------|:-----:|:---------:|:----------------------:|
| LZ4 block       | `FORMAT_LZ4`     | ✓     | —         | (block format — no CLI) |
| LZ4 frame       | `FORMAT_LZ4F`    | ✓     | ✓         | `lz4 -dc` (legacy frames too, v2.9.14) |
| DEFLATE (raw)   | `FORMAT_DEFLATE` | ✓     | ✓         | (wrapped via zlib/gzip) |
| zlib            | `FORMAT_ZLIB`    | ✓     | ✓         | Python `zlib.decompress` |
| gzip            | `FORMAT_GZIP`    | ✓     | ✓         | `gunzip`               |
| xz / LZMA2      | `FORMAT_XZ`      | ✓     | —         | `xz -dc` / `xz -d`     |
| bzip2           | `FORMAT_BZIP2`   | ✓     | —         | `bzip2 -dc` / `bzip2 -d` |
| zstd            | `FORMAT_ZSTD`    | ✓     | —         | `zstd` / `zstd -d`     |
| Brotli          | `FORMAT_BROTLI`  | ✓     | —         | `brotli -d`            |
| .lzma (decode)  | `FORMAT_LZMA`    | ✓     | —         | liblzma's decoder (`xz --format=lzma -d`, v2.9.14) |

zstd is a **full codec** — decode (`zstd_decompress` / `FORMAT_ZSTD`,
v2.5.0+) and encode (`zstd_compress` / `compress(FORMAT_ZSTD, …)`, v2.5.5+):
a sovereign RFC-8878 implementation (its own bit reader / FSE / Huffman and the shared runtime's
lock and allocation seam; no checksum or DEFLATE code in its profile). The encoder does LZ77
(hash-chain matcher + lazy parse + repcode-aware matching) + FSE-coded
sequences (repeat-offset codes + per-block adaptive FSE tables) +
length-limited Huffman literals (FSE-compressed weights for wide alphabets);
its output decodes byte-identical via reference `zstd -d` v1.5.7. With a 1..9
level knob (`zstd_compress_level`, default 6), it **beats `zstd -3`** —
zstd's default level — by 4–11 % on real code / text / binary (v2.5.7).
Levels **7–9 add a DP optimal parser** (v2.7.3), gated so the default level 6
stays fast; a per-block best-of keeps the higher levels a strict ratio
improvement (real-source −4.9 % vs level 6). A **cross-block match window**
(v2.7.4) lets a block's sequences reference matches in prior blocks — so on
record data (CSV / logs) sankoch's zstd now **beats `zstd -19`** (L9 −44.7 %),
with single-block output byte-identical and every stream decodable by
reference `zstd -d` (single-segment frames up to the 512 KiB match window; a
larger frame declares the window, so `zstd -d` needs no `--long` at any size,
v2.8.6). A call carries no fixed setup cost: 64 bytes encode in ~9 µs at
level 1 (v2.9.9; was ~390 µs). The decoder is hardened against hostile input
(v2.5.6, fuzzed) and verifies a frame's content size and XXH64 checksum (v2.9.16). Since v2.9.17 it
accepts and refuses what `zstd -d` 1.6.0 does, measured by a local differential
(`scripts/zstd-smoke.sh`, about 3,200 crafted, reference and mutated frames), with four recorded
differences ([ADR 0013](docs/adr/0013-zstd-decoder-verdicts.md)): a Huffman stream that does not end
exactly is refused (as RFC 8878 and the reference's next release refuse it), a window over 2^27 is
decoded (the CLI refuses it without `--long`), an offset past the frame's window is refused, and a
gzip, xz, `.lzma` or LZ4 stream after the last frame is refused (the CLI decodes it too, v2.10.0). A
frame that needs a dictionary is refused, and so are other bytes after the last frame. Its errors are
`SANKOCH_ERR_*` codes (a full `dst` is `SANKOCH_ERR_BUFFER_TOO_SMALL`), and its output stops at the 16 MB
`DECOMPRESS_MAX_OUTPUT` ceiling, as the DEFLATE family's, xz's, bzip2's, Brotli's and a raw LZ4 block's
do (LZ4 frames are bounded by `dst_cap` and each block's declared maximum): `zstd_decompress_capped`
names another, `zstd_decompress_with_ratio_cap` adds a ratio cap.

bzip2 is a **full codec** — decode (`bzip2_decompress` / `FORMAT_BZIP2`,
v2.4.2+) and encode (`bzip2_compress` / `compress(FORMAT_BZIP2, …)`,
v2.4.3+): BWT + MTF/RLE + multi-table Huffman, per-block CRC-32/BZIP2,
concatenated streams. `bzip2_compress` writes level 9 (900 KB blocks), byte-identical to
`bzip2 -9` on most single-block inputs; `compress(FORMAT_BZIP2, …)` uses level 6 and `compress_level`'s
1..9 picks the block size (multi-block inputs and some periodic blocks differ in their
bytes, never in what they decode to). The decoder reads what bzip2 1.0.8 reads and refuses what it
refuses (v2.9.20): blocks of more than 18,002 selectors and randomised blocks (written by no encoder
since bzip2 0.9.5) decode, a block ending inside a run of four and a header cut short after a stream
are refused; a local differential, `scripts/bzip2-smoke.sh`, holds both directions to `bzip2`. Its
working set is sized to the call (a 10-byte encode takes 375 KB of arena, not 45 MB).

xz is a **full codec** — decode (`xz_decompress` / `FORMAT_XZ`, v2.4.0+)
and encode (`xz_compress` / `compress(FORMAT_XZ, …)`, v2.4.1+). `.xz`
container + LZMA2 + LZMA range coder both ways, with CRC-32 / CRC-64
checks (and SHA-256 on decode, v2.9.14). The encoder uses an optimal (price-table) parse with a **BT4
binary-tree match finder** (v2.7.1) over a **256 KB window** (v2.7.2);
`xz -d` decodes its output (not bit-identical to `xz`). Its ratio is
within **~0.2 % of `xz -6`** on inputs that fit the window (was +7 %); a
speed gap to xz's optimized C persists. What LZMA cannot shrink is stored
as LZMA2 uncompressed chunks, as liblzma does, so random input grows by
chunk headers only (v2.9.9). `--check=sha256` streams are verified since
v2.9.14 by a private inline SHA-256 (refused 2.5.9–2.9.13, which had none); the reserved check IDs
are refused at the stream header rather than trusted. Since v2.8.6 the decoder checks the
container and the LZMA2 framing as liblzma does (the Index against the blocks by count, sums and a
SHA-256 of the records, size fields, integers in their shortest form, padding only after a stream,
the declared dictionary, how each LZMA chunk ends), so it accepts and rejects what `xz -d` does
(v2.9.20 closed the exceptions the v2.9.16 audit found). Since v2.9.22 it decodes the filter chains
`xz` writes before LZMA2: Delta and the BCJ filters (x86, PowerPC, IA-64, ARM, ARM-Thumb, SPARC, ARM64,
RISC-V), start offsets included, byte for byte as `xz -d` does (the encoder writes LZMA2 alone).

`.lzma` (LZMA_Alone, what `xz --format=lzma` and the LZMA SDK write) decodes since v2.9.14
(`lzma_decompress` / `decompress(FORMAT_LZMA, …)`; no encoder, and no magic, so name the format):
the size unknown (to the end marker) or known (with or without the marker), any dictionary size,
enforced as liblzma enforces it, and no bytes after the stream. It reads as liblzma's decoder does;
the `xz` CLI also refuses headers whose dictionary is not 2^n or 2^n + 2^(n-1), a format-detection
heuristic sankoch does not apply ([ADR 0012](docs/adr/0012-format-completeness-legacy-lz4-sha256-lzma.md)).
A local differential, `scripts/xz-smoke.sh`, holds both decoders to their references.

Brotli is a **full codec** — decode (`brotli_decompress` / `FORMAT_BROTLI`, v2.8.0+) and encode
(`brotli_compress` / `compress(FORMAT_BROTLI, …)`, v2.8.4+). The decoder implements all of RFC 7932:
context modeling, block switching, window sizes 10–24 bits, and the 122,784-byte static dictionary
with its 121 transforms. It decodes one complete stream into a caller buffer, with a fail-closed
output ceiling and trailing bytes rejected, as `brotli -d` does. It is validated byte-for-byte
against `brotli -d` 1.2.0 (google testdata, quality 0–11 × window 10–24 sweeps, a WOFF2-shaped font
stream) and fuzzed with guard-paged buffers. Its header work stays linear in the input: a context map
under a one-symbol code is filled at once and a run of one IMTF index is one rotation (v2.9.21), so the
worst chained meta-blocks found decode at about libbrotlidec's cost an input byte. The encoder takes a quality 0..11 on the `brotli -q`
scale (default 6): a bucketed-hash LZ77 parse with the distance cache and a lazy step, literal
context modeling chosen by exact cost, and length-limited prefix codes, with incompressible
meta-blocks stored. Qualities 10 and 11 (v2.9.6) add an optimal parse (google/brotli's Zopfli
shortest path, priced by the code lengths of the block written before it, two paths kept per
position), and each meta-block keeps the smaller of it and quality 9's parse. From quality 4
(v2.9.7) literals, commands and distances are block-split (google/brotli's greedy splitter, and at
10 and 11 its block DP), each with a code per block type or a context model per type, and each
category is written split only when that costs fewer bits, counted exactly. From quality 4 (v2.9.8)
a copy may name a static-dictionary word under one of its transforms (prefixes, suffixes, cuts,
capitals; not the omit-first ones), each match checked against the decoder's own expansion. From
quality 4 (v2.9.15) a prefix code is built from RLE-smoothed counts when that codes it in fewer bits;
from quality 9 a block split's per-type literal model clusters up to 2,048 inputs; and qualities 10
and 11 add a candidate parse that prices literals without their contexts. Every quality's output
decodes byte-exact through `brotli -d`. It is smaller than `brotli -q N` at q1–q6 on source, binary
and font fixtures, at or under it at q9 on all but ELF (+0.1 %), under it at q10 on text, and at q11
within 1.3–2.6 % on text, binaries and fonts and 20–88 % smaller on JSON, records and numbers.
Qualities 10 and 11 run at about 0.2 and 0.1 MB/s. The encoder is in the full bundle only: the
`brotli` and `woff` profiles stay decode-only.

## Containers

Beyond the raw codecs, sankoch owns two archive containers so downstream
consumers need no external tar/zip tooling:

- **tar** (`tar.cyr`, v2.5.0+) — a shared POSIX ustar / pre-POSIX v7 pull-cursor;
  `tar_open_auto` sniffs the envelope and dispatches to gzip / xz / bzip2 / zstd / LZ4
  (zstd and LZ4 led by skippable frames, as pzstd writes them, since v2.9.18), with
  PAX/GNU long-name support and two-layer path-traversal guards. Since v2.9.13 a
  `.tar.gz` of any size walks in a few hundred KiB (`tar_open_gzip`, through a drain
  decoder), and every cursor takes a caller allocator (`_via`). Since v2.9.18 it reads
  what GNU tar writes (base-256 sizes, incremental `D` entries, signed checksums, type
  `7`), refuses a PAX global path / linkpath / size as bsdtar does
  ([ADR 0014](docs/adr/0014-tar-pax-global-records.md)), and `tar_close` ends a walk early.
- **PKZIP `.zip`** (`zip.cyr` + `zip_methods.cyr`, v2.6.0+) — an in-memory reader +
  writer for every method sankoch owns (store / DEFLATE / bzip2 / zstd / xz),
  Zip64, streaming write, and Unix metadata (mode / mtime / symlinks). Output is
  reference-verified via `unzip` / `bsdtar` / Python `zipfile`. The lean
  `[lib.zip]` profile carries only store + DEFLATE; `[lib.zipall]` carries all
  methods. First P(-1) security-audited in v2.6.4. Since v2.9.18 each member decodes
  into its declared size (so members past 16 MiB extract, and none writes past what it
  declares), overlapping members (the non-recursive zip bomb) are refused at `zip_open`,
  an archive with bytes before or after it reads, and the local and central headers must
  agree.

## API

### Batch

```cyr
compress(format, src, src_len, dst, dst_cap)           -> bytes or -err
compress_level(format, src, src_len, dst, dst_cap, lv) -> bytes or -err
decompress(format, src, src_len, dst, dst_cap)         -> bytes or -err
detect_format(src, src_len)                             -> Format or -err
```

`detect_format` knows gzip, zlib, xz, bzip2, zstd and LZ4 frames (legacy ones too, and either
behind skippable frames, since v2.9.18); the LZ4 block, raw DEFLATE, `.lzma` and Brotli carry no
magic.

Each codec also has entries of its own with the same contract: `lz4_compress` / `lz4_decompress`,
`lz4f_compress` / `lz4f_decompress`, `deflate_` / `zlib_` / `gzip_compress[_level]` and `_decompress`,
`xz_compress` / `xz_decompress`, `lzma_decompress`, `bzip2_compress` / `bzip2_decompress`, `zstd_compress[_level]`
/ `zstd_decompress`, `brotli_compress[_level]` / `brotli_decompress`. `zstd_content_size(src, n)` sums the
content sizes every frame declares (-1 when one does not), `zstd_frame_content_size` gives the first
frame's; `adler32`, `crc32`, `crc64`, `crc32_bzip2` and `xxhash32` are the checksums, all but
`crc32_bzip2` with an incremental state (`*_init()` / `*_update(st, data, len)` / `*_final(st)`).

### Sizing `dst` for an encode (v2.9.19)

```cyr
deflate_compress_bound(n)                        # n + n/2048 + 16, every level, batch or streamed
zlib_compress_bound(n)                           # + 6 (+ 4 more with a preset dictionary)
gzip_compress_bound(n)                           # + 18
lz4_compress_bound(n)                            # n + n/255 + 16 (liblz4's LZ4_COMPRESSBOUND)
lz4f_compress_bound(n, block_max_id, checksums)  # lz4f_compress is (n, 4, 0)
brotli_compress_bound(n)
```

`dst_cap` equal to the bound always fits. Since v2.9.19 every DEFLATE encoder (raw, zlib, gzip, every
level, batch and streaming) writes a block stored when that is smaller, as zlib does, so
incompressible input grows by about 5 bytes a 16 KB block (it grew 5–12 % before), and every LZ4F
block that does not compress is written raw (through v2.9.18 a frame at exact capacity, or at liblz4's
`LZ4F_compressFrameBound`, could fail on such a block). A streaming DEFLATE encoder's
`deflate_enc_flush` adds up to 11 bytes a flush. Every public entry that takes a buffer refuses a
NULL one that comes with a length, before the lock: `SANKOCH_ERR_INVALID_INPUT`, or 0 from a
constructor (`zip_open` sets `zip_last_error`). Since v2.10.0 that is every decoder, encoder,
checksum, container and streaming init; through v2.9.22 only the dispatch (v2.9.21), the encoders'
inputs and a few others refused it, and the rest read or wrote address 0. A negative length is
refused everywhere too.

DEFLATE levels are five settings: 1 (fixed codes, greedy), 2–3 (fixed, lazy), 4–6 (fixed or dynamic
per block), 7–8, 9 (deeper chains); `-1` is 6 (zlib's `Z_DEFAULT_COMPRESSION`), and other levels
outside 1–9 clamp. `deflate_compress` is level 1, the fastest; `zlib_compress`, `gzip_compress` and
`compress()` use 6. `deflate_decompress_consumed(src, n, dst, cap, &used)` returns the bytes the stream
took through `used`, from inside its own call (`deflate_bytes_consumed()` reads a process-wide count
another thread's inflate can replace).

### Error codes (renamed in v2.9.0)

Every entry returns a non-negative result or `0 - code`, except the constructors (`*_init*`, `tar_open*`,
`zip_open*`, `zip_writer_init*`, `sankoch_cost_init*`), which return a pointer or 0 on failure
(`zip_last_error()` says why for `zip_open`). The codes live in the `SANKOCH_`
namespace: the Cyrius stdlib is one global namespace, and through v2.8.9 sankoch's bare `OK` /
`ERR_*` names collided with any other library's (Cyrius's lint reserves bare `ERR_*` for sakshi).

| v2.9.0                              | through v2.8.9          |
|-------------------------------------|-------------------------|
| `SANKOCH_OK` (0)                    | `OK`                    |
| `SANKOCH_ERR_<NAME>` (1..12)        | `ERR_<NAME>`            |
| `SANKOCH_ERR_TAR_<NAME>` (tar's 1..7) | `TAR_ERR_<NAME>`      |

The values are unchanged. To migrate a consumer:
`sed -i -E 's/\bTAR_ERR_/SANKOCH_ERR_TAR_/g; s/\bERR_(INVALID_INPUT|BUFFER_TOO_SMALL|CORRUPT_DATA|UNSUPPORTED_FORMAT|CHECKSUM_MISMATCH|OUTPUT_LIMIT|INVALID_BLOCK_TYPE|INVALID_HUFFMAN|MATCH_OUT_OF_RANGE|OOM|RATIO_LIMIT|UNSAFE_PATH)\b/SANKOCH_ERR_\1/g'`.
The `TAR_*` / `ZIP_*` constants and `SANKOCH_ARENA_MAGIC` are `const` since v2.9.0 (same names and
values; assigning one, or taking its address, no longer compiles).

### Ratio-capped decompress (v2.4.5+ batch, v2.4.6+ streaming) — zip-bomb defense

For untrusted input, these reject a stream whose output exceeds
`max_ratio × src_len` (an integer expansion multiplier) with
`SANKOCH_ERR_RATIO_LIMIT`, checked **incrementally during inflate** — before the
bomb is materialised. The absolute 16 MB `DECOMPRESS_MAX_OUTPUT` ceiling
and the caller's `dst_cap` remain the hard backstops; this adds a tunable
*relative* bound.

```cyr
# Batch (one-shot):
zlib_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio)    -> bytes or -err
deflate_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio) -> bytes or -err
gzip_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio)    -> bytes or -err  # cap cumulative across members
xz_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio)      -> bytes or -err  # v2.5.3, also bzip2_
zstd_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio)    -> bytes or -err  # v2.9.17, all frames together

# Streaming (v2.4.6+): pass the expected total compressed size at init; the
# cap is poisoned (SANKOCH_ERR_RATIO_LIMIT, surfaced by write/finish) mid-stream.
var ctx = zlib_dec_init_capped(dst, dst_cap, expected_src_len, max_ratio)   # also deflate_/gzip_
```

### Brotli (decode v2.8.0+, encode v2.8.4+)

```cyr
brotli_decompress(src, src_len, dst, dst_cap)                     -> bytes or -err
brotli_decompress_capped(src, src_len, dst, dst_cap, max_output)  -> bytes or -err  # max_output clamped to dst_cap, may exceed 16 MiB
decompress(FORMAT_BROTLI, src, src_len, dst, dst_cap)             -> bytes or -err

brotli_compress(src, src_len, dst, dst_cap)                       -> bytes or -err  # quality 6
brotli_compress_level(src, src_len, dst, dst_cap, quality)        -> bytes or -err  # 0..11, the brotli -q scale
brotli_compress_bound(src_len)                                    -> worst-case stream size
compress_level(FORMAT_BROTLI, src, src_len, dst, dst_cap, quality) -> bytes or -err
```

Size `dst` with `brotli_compress_bound`: a meta-block is written compressed only when that is no
larger than storing it, so the bound always holds; a smaller `dst_cap` that the stream does not fit
is `SANKOCH_ERR_BUFFER_TOO_SMALL`. Encoder memory grows with quality: about 2.5 MiB at 0, 11.2 MiB at 6,
15.2 MiB at 9 and 55 MiB at 10–11 (arena, allocated on first use).

`src` must be exactly one stream: bytes after it are `SANKOCH_ERR_CORRUPT_DATA`. An output past `dst_cap`
is `SANKOCH_ERR_BUFFER_TOO_SMALL`, and one past the ceiling is `SANKOCH_ERR_OUTPUT_LIMIT`; whichever bound is
tighter reports first, as with zlib. Large Window Brotli is `SANKOCH_ERR_UNSUPPORTED_FORMAT`.

### Caller-overridable output ceiling (zlib v2.7.13+, gzip v2.9.0+, zstd v2.9.17+, xz and bzip2 v2.10.1+)

`DECOMPRESS_MAX_OUTPUT` is an absolute 16 MB backstop, and it is the right
default for a caller inflating untrusted input with no independent bound on the
result. A caller that **has** such a bound — it has parsed a header, validated
dimensions against its own caps, and knows the exact byte count a correct stream
must produce — can name its own ceiling instead. The default is unchanged:
`zlib_decompress` still stops at 16 MB.

`max_output` is an absolute byte count (contrast the *relative* ratio cap above),
clamped to `dst_cap` — no decode may write past the buffer you allocated, so a
larger ceiling cannot mean anything. Values **below** 16 MB are equally valid and
tighten the bound. Exceeding it returns `SANKOCH_ERR_OUTPUT_LIMIT`, exactly as the default
does.

```cyr
# Batch:
zlib_decompress_capped(src, src_len, dst, dst_cap, max_output)   -> bytes or -err
gzip_decompress_capped(src, src_len, dst, dst_cap, max_output)   -> bytes or -err  # v2.9.0
zstd_decompress_capped(src, src_len, dst, dst_cap, max_output)   -> bytes or -err  # v2.9.17; through v2.9.16 zstd had no ceiling
xz_decompress_capped(src, src_len, dst, dst_cap, max_output)     -> bytes or -err  # v2.10.1; every .xz stream together
bzip2_decompress_capped(src, src_len, dst, dst_cap, max_output)  -> bytes or -err  # v2.10.1; every .bz2 stream together

# Streaming — the streaming API is NOT a way around the default ceiling
# (deflate_dec_write enforces it on every emit path), so it needs its own peer.
# Like the ratio cap, this bound is cumulative across a multi-member stream.
var ctx = zlib_dec_init_output_capped(dst, dst_cap, max_output)
var ctx = gzip_dec_init_output_capped(dst, dst_cap, max_output)   # v2.9.0
```

For gzip the capped ceiling bounds the **whole** stream, every concatenated member together,
as the ratio cap does, and so does the default 16 MiB since 2.9.19 (through 2.9.18 `gzip_decompress`
allowed each member its own 16 MiB, while the streaming decoder bounded the whole stream).

### Streaming encode (v1.7.0+, preset-dict v2.2.0+)

```cyr
var ctx = <fmt>_enc_init(level, dst, dst_cap)  # deflate / zlib / gzip, or via stream.cyr
                                               # (LZ4F: lz4f_enc_init(dst, dst_cap), or
                                               #  lz4f_enc_init_ex(dst, dst_cap, block_max_id, block_checksum))
<fmt>_enc_write(ctx, chunk, len)               # feed input incrementally
var total = <fmt>_enc_finish(ctx)              # flush + close

# Preset dictionary (deflate / zlib / gzip) — preloads the LZ77 window
# so back-references can reach into dict territory. Decoder must apply
# the same dict via `deflate_decompress_dict` / `zlib_decompress_dict` (gzip: below). zlib emits an FDICT-bearing
# header + DICTID; gzip's wire format has no FDICT, so dict-warmed
# gzip is a private contract between matching encoder/decoder pairs.
var ctx = <fmt>_enc_init_dict(level, dst, dst_cap, dict, dict_len)
```

No gzip decoder reads a dictionary-warmed gzip stream (not `gunzip`, not zlib's gzip mode, not
sankoch's gzip decoders): skip its 10-byte header, decode the body with `deflate_decompress_dict` (or
`deflate_dec_init_dict`) and the same dictionary, and check the CRC-32 and ISIZE yourself. zlib's
decoders use a dictionary only for a stream that sets FDICT (v2.9.19: a stream without it decodes as
without the dictionary, as zlib and CPython decode it), and `zlib_dec_init_dict` copies and hashes the
dictionary at init, so its buffer is free once that returns.

### Streaming decode (v2.3.0+)

```cyr
var ctx = <fmt>_dec_init(dst, dst_cap)         # per format
<fmt>_dec_write(ctx, chunk, len)               # feed compressed input incrementally
var total = <fmt>_dec_finish(ctx)              # validate trailer, return total bytes
```

Output bytes flow into `dst` as compressed input arrives. Available for
DEFLATE, zlib (incl. FDICT preset-dict, v2.3.6+), gzip (incl.
concatenated members, v2.3.5+), and LZ4F. xz, bzip2, zstd, Brotli and `.lzma` are batch-only
(no incremental decoder); `stream_decompress_init(format)` buffers their input and decodes it at finish
(every format `decompress` routes; since v2.9.20 an unknown one is refused at init and finish closes
the context, `stream_reset` reopening it). Since v2.9.5 the DEFLATE family's streaming decoder runs
the batch inflate loop (6× fewer instructions per byte than v2.9.4 on
alice29; within ~7 % of batch).

The write that ends a raw DEFLATE stream returns exactly the bytes up to its last one, so what
follows it in the chunk starts at `chunk + consumed` (v2.9.19; the count used to include up to 7
bytes read ahead). After a member gzip follows `gzip -d` ([ADR 0015](docs/adr/0015-gzip-after-the-last-member.md)):
a member starts only at `1f 8b`; a zero byte, or any other pair, ends the stream and the rest is
ignored; a lone non-zero byte as the last is a member cut short (`SANKOCH_ERR_CORRUPT_DATA`; through
v2.9.22 only a lone `1f` was). gzip's pre-RFC magics (`1f 9e`, pack, compress) are trailing bytes here,
where `gzip -d` decodes them. A streaming write that ends on the first byte after a member takes it (it
may start one), so when the stream ends there the counts run one byte past it. A member's
back-references reach only its own output (v2.9.19: the
streaming decoder took a member reaching into the one before it, which batch, `gzip -d` and zlib
refuse). The default 16 MiB ceiling covers a whole multi-member stream, batch and streaming alike
(v2.9.19; batch gave each member its own).

### Drain mode (v2.9.5+) — a fixed buffer for a stream of any length

```cyr
var ctx = gzip_dec_init_drain(a)               # deflate_ / zlib_ / gzip_; a = allocator (0: bump)
loop {
    var used = gzip_dec_write(ctx, chunk, len) # may take less than len: the ring is full
    var n = gzip_dec_drain(ctx, out, out_cap)  # take what is new (repeat until 0)
    ...
}
var total = gzip_dec_finish(ctx)               # the whole stream's length; drain what is left after
```

The decoder writes into its own 96 KiB ring (32 KiB of history + 64 KiB not
yet drained). A write that consumes fewer bytes than given, with the stream
not done, has a full ring: drain, then write the rest. gzip members, CRC-32
and ISIZE, and zlib's Adler-32, are checked exactly as in the linear mode,
over the whole stream; bytes drained before a trailer are not yet verified.
Drain mode has no output ceiling (its memory is the ring); a caller that
wants one counts what it drains.

### Contexts, the lock, and memory (v2.9.5+, [ADR 0008](docs/adr/0008-per-context-streaming-state.md))

A streaming context owns its state (the encoder's hash chains and window,
the decoder's Huffman tables) and every call takes the library lock for
that call only, so any number of contexts can be open and interleaved on
one thread: an RFC 7692 connection's encoder and decoder together, and
many connections. Two threads must not drive the same context at once.
Through v2.9.4 a context held the lock from `*_init` to `*_finish`. A
context finishes once: since v2.8.6 a second `*_finish`, or a write after
it, is refused with `-SANKOCH_ERR_INVALID_INPUT`.

Every streaming family has an init that draws the context and every buffer
it holds from a caller allocator (`lib/alloc`: an arena from
`arena_allocator`, which `reset_via` really reuses):
`deflate_enc_init_via(a, level, dst, cap)`, `zlib_enc_init_via`,
`gzip_enc_init_via`, `deflate_dec_init_via(a, dst, cap)`,
`zlib_dec_init_via`, `gzip_dec_init_via`, `lz4f_enc_init_via(a, dst, cap,
block_max_id, block_checksum)`, `lz4f_dec_init_via`,
`stream_compress_init_via`, `stream_decompress_init_via`,
`stream_decompress_init_inc_via`, and the drain inits. There is no public
free. The plain inits use the bump arena, which never frees, but a finished
DEFLATE / zlib / gzip context gives its large blocks back to sankoch for the
next plain init (inside a cyrius `alloc_push` scope it draws from the scope and leaves that pool alone,
v2.10.3), so a plain init → finish cycle keeps only its small context
(240 B for zlib encode, 65,728 B in v2.9.4). While open, a DEFLATE / zlib /
gzip encoder holds about 387 KiB (v2.9.11: 4-byte hash chains and symbol records; 707 KiB
before), a decoder about 23 KiB (119 KiB in drain mode), LZ4F a context plus its block buffer.
A context, tar cursor or ZIP writer opened before an `alloc_push` scope may be fed inside it, a step at a
time (v2.10.3): what it keeps stays where it was opened. The strings a `tar_open` cursor returns for an
entry are the step's.

LZ4F decode (batch and streaming) checks a frame as `lz4 -d` does since
v2.8.6 (header checksum, reserved bits, block maximum, content size, a
required end mark and declared content checksum) and decodes linked-block
frames (the LZ4F library default). Since v2.9.3 it reads a stream of frames
as `lz4 -d` does: concatenated frames, each decoded on its own (a linked
block reaches back only into its own frame, and the content size and
checksum count that frame alone), and skippable frames passed over. The
stream must end where a frame ends: trailing bytes that are not a whole
frame are `-SANKOCH_ERR_CORRUPT_DATA`, and the streaming decoder's `finish`
succeeds only at a frame boundary. A local differential
(`scripts/lz4f-smoke.sh`) holds batch and streaming decoding to `lz4 -d`;
the deliberate differences are an empty input (refused), a match at offset
0 (refused; the block format calls it corrupt) and blocks that break the
format's end conditions, which sankoch decodes and `lz4 -d` sometimes
refuses ([ADR 0005](docs/adr/0005-lz4-block-end-conditions.md)). A declared content size of 0 is
unknown, as liblz4 reads it (v2.9.19; through v2.9.18 such a frame with data was refused). The
encoders' frames are held to `lz4 -dc` too, and their blocks to the format's end conditions (the same
script's encode direction, v2.9.19). LZ4 decode copies 8 bytes a step (v2.9.19: 24 % fewer
instructions a byte on source text, 56 % on records). Since v2.9.14 both decoders also
read the legacy frame (`lz4 -l`, the Linux kernel's initramfs format; the kernel-safe profile too) as
`lz4 -d` 1.11.1 does: independent blocks of up to 8 MiB, the frame ended by the input, a zero size or
the next frame's magic, and no legacy frame after an LZ4F frame
([ADR 0012](docs/adr/0012-format-completeness-legacy-lz4-sha256-lzma.md)).

### DEFLATE sync flush — RFC 7692 `permessage-deflate` (v2.7.9+)

```cyr
var total = deflate_enc_flush(ctx)        # end the block sequence, BFINAL=0
deflate_enc_reset_context(ctx)            # drop the window, keep the stream
var so_far = deflate_dec_produced(ctx)    # output cursor, stream still open
```

`deflate_enc_flush` closes the current block sequence at a byte boundary
**without ending the stream**, emitting the RFC 1951 sync-flush marker —
`00 00 FF FF` on the wire — and retaining the LZ77 window, so the next
message keeps compressing against the previous one. That is RFC 7692
§7.2.1: compress, sync flush, strip the trailing four bytes; the receiver
appends them back. It returns the *cumulative* `dst` length, which a
byte-aligned flush makes exact, so you slice `dst[prev..cur)` as the frame
you just framed.

`deflate_enc_reset_context` honours the negotiated
`client_no_context_takeover` / `server_no_context_takeover` parameters
without rebuilding the encoder. Call it with the block sequence closed —
i.e. right after a flush; a mid-block call returns `-SANKOCH_ERR_INVALID_INPUT`
rather than producing a stream that references discarded history.

On the receive side the stream deliberately never ends, so
`deflate_dec_finish`, which requires a BFINAL=1 block, cannot be the length
oracle. `deflate_dec_produced` is (the whole stream's output, in drain mode
too). Since v2.9.5 a context holds no lock between calls, so finishing one
is optional; call it when done (and ignore its `-SANKOCH_ERR_CORRUPT_DATA`)
to close the context against later writes.

**Both directions, many connections** (v2.9.5+). A connection's encoder and
decoder can be open together on one thread, and any number of connections
interleave; through v2.9.4 each open context held the library lock, so a
process served one compressed connection at a time. A long-lived decoder
can run in drain mode (`deflate_dec_init_drain`, above), so its memory is
the 96 KiB ring, not the connection's whole inbound history; give each
connection an arena (`*_init_via`) and `reset_via` it on close.

⚠ A sync flush forces a block boundary matches cannot cross, so it costs
ratio on small messages. That is inherent to RFC 7692. Use level 6: since
v2.7.9 the level ≥ 4 path prices a dynamic Huffman block against a fixed
one per block and emits the cheaper — without that, a per-message flush
made every small frame carry a full Huffman header, and level 1 would beat
level 6. Reference-verified against Python `zlib` in both directions
(`scripts/deflate-flush-smoke.sh`).

### Format-agnostic dispatch (in `stream.cyr`)

```cyr
stream_compress_init(format, level, dst, dst_cap)        -> ctx
stream_decompress_init_inc(format, dst, dst_cap)         -> ctx  # v2.3.0+
stream_write(ctx, chunk, len)
stream_compress_finish(ctx)                              -> bytes or -err
stream_decompress_finish_inc(ctx)                        -> bytes or -err
```

The legacy buffered `stream_decompress_init(format)` + `stream_decompress_finish(ctx, dst, dst_cap)` path is also still supported.

Incremental Adler-32, CRC-32, and xxHash32 checksum APIs
(`<name>_init` / `_update` / `_final`) are exposed for callers who
want to feed their own data streams. Since v2.9.0 `crc32`, `crc32_update`, `crc64`,
`crc64_update` and `crc32_bzip2` build their own table on first use and again after an
`alloc_reset()`, so the `*_init_table()` calls are optional. They are thread-safe (v2.9.16): an
entry takes the library lock only to build its table or handle a reset, and otherwise reads it
lock-free.

CRC-32 (gzip, ZIP) folds 64 bytes at a time with `PCLMULQDQ` on x86_64 CPUs that have it (v2.8.5),
15–21× faster than the slice-by-8 table. Since v2.9.4 aarch64 uses the `CRC32X` instruction where
the CPU has it (Linux 4.11 and later, which lets userland read `ID_AA64ISAR0_EL1`; macOS always), and
since v2.9.12, where the CPU also has `PMULL` (every Apple CPU; not a Raspberry Pi 4), three
interleaved chains merged by carry-less multiplies (2.6× one chain on an M5 Pro). Adler-32 (zlib, PNG)
sums 32-byte blocks with an SSSE3 kernel on x86_64 (12× the SWAR core on 1 MiB; `zlib_decompress` of
a screenshot-like stream 2.2×) and, since v2.9.12, a NEON kernel on aarch64 Linux and macOS (14× on
a Pi 4, 22× on an M5 Pro; `zlib_decompress` of 1 MiB of text 36 % faster on the Pi). Every other
target and CPU, riscv64 among them, keeps the portable slice-by-8 table and SWAR core. Results are bit-identical: each fast path is enabled per
process only after the CPU reports the instruction and a known-answer check agrees with the
portable path.

Code that may not use SIMD state (the AGNOS kernel, say) builds with `-D SANKOCH_NO_SIMD` (or
`#define SANKOCH_NO_SIMD` before including a bundle, v2.9.4): the PCLMULQDQ fold and the SSSE3 kernel
are then not compiled at all (on aarch64 too: the NEON kernel and the PMULL merge), so their
instructions are not in the image, and the portable paths (on aarch64, one CRC32X chain) do
everything. CI checks both images.

### Rate estimate (v2.9.10+, [ADR 0009](docs/adr/0009-block-rate-estimate.md))

For a rate-distortion-optimized encoder (a BCn texture encoder choosing, among near-equal encodings of
a block, the one that supercompresses best): what a block would cost after LZ + entropy coding, given
the bytes before it, under a zstd or a DEFLATE (zlib / gzip) model.

```cyr
var ctx = sankoch_cost_init(FORMAT_ZSTD, 0);           # or FORMAT_ZLIB; 0 = the default window
# per block: cost each candidate, keep the best, commit it
var bits = sankoch_cost_block(ctx, cand, 16);          # Q16 bits (65,536 = one bit); ctx unchanged
sankoch_cost_commit(ctx, chosen, 16);                  # appends it; returns what the block call did
sankoch_cost_reset(ctx);                               # the next mip level, same memory
```

`sankoch_cost_init_via(a, ...)` takes the context (one allocation: 1.3 MB for DEFLATE, 6.2 MB for
zstd's 512 KiB window) from a caller allocator; a context needs no lock and one thread uses it at a
time. A block is costed as a coder parsing the whole stream would code it: its last 16 bytes of
history and the block are parsed together, so a block that continues its neighbour's match, or reuses
its offset (zstd's repeat codes), is priced as the coder would price it. Summed over 16-byte commits
the costs come within 0.94–1.07× of what `zstd -9` writes on text, BC1 blocks and binaries (one known
miss: decimal counters, 1.56×). About 5 µs a 16-byte candidate under zstd, 3 µs under DEFLATE.

### tar (v2.5.0+; `_via` and a `.tar.gz` of any size v2.9.13+, [ADR 0011](docs/adr/0011-tar-cursor-over-a-gzip-stream.md))

```cyr
var cur = tar_open_auto(archive, len);                 # sniffs gzip / xz / bzip2 / zstd / LZ4, inflates whole
# or: cur = tar_open_gzip(targz, len, 0);              # a .tar.gz, inflated a block at a time
# or: cur = tar_open_auto_capped(archive, len, max);   # as tar_open_auto, to `max` bytes of tar; cur < 0: 0 - SANKOCH_ERR_*
var r = tar_next(cur);                                 # 1 = an entry, 0 = the end, < 0 = 0 - SANKOCH_ERR_TAR_*
while (r == 1) {
    var path = tar_path(cur);                          # validated, relative, NUL-terminated
    if (tar_kind(cur) == TAR_FILE) {                   # also TAR_DIR, TAR_SYMLINK (tar_link); tar_size, tar_mtime
        var n = tar_read(cur, buf, cap);
        while (n > 0) {                                # write n bytes; mode tar_mode(cur)
            n = tar_read(cur, buf, cap);
        }
    }
    r = tar_next(cur);
}
```

`tar_read` works on every cursor; an in-memory one (`tar_open`, `tar_open_auto`) also hands out each
file's data in place (`tar_data`). A gzip cursor's memory does not grow with the archive: a 96 KiB
ring, a few buffers, an entry's PAX / GNU records (at most 1 MiB for one entry) and the symlink
ledger; 33.5 MiB of tar walks in 38,664 heap bytes (38,640 through v2.9.22). Its strings live until the next `tar_next`. gzip's
CRC-32 and ISIZE are checked as the stream ends, so `tar_next` returning 0 has verified everything
read; a consumer that must not act on unverified bytes walks twice. `max_total` (<= 0: `TAR_MAX_OUT`,
512 MiB) bounds the decompressed bytes; `tar_open_auto`, which inflates whole, stops at 16 MiB of tar
(`DECOMPRESS_MAX_OUTPUT`), and `tar_open_auto_capped` (v2.10.1) at the ceiling its caller gives (<= 0: `TAR_MAX_OUT`). It
returns a negative `SANKOCH_ERR_*` rather than 0 when it cannot open: `OUTPUT_LIMIT` means the tar is larger
than the ceiling. An `.xz` is opened in one buffer of the size its indexes give. A walk that stops early calls `tar_close(cur)` (v2.9.18), which gives a
gzip cursor's ring and tables back. `tar_open_via(a, ...)`, `tar_open_auto_via(a, ...)` and `tar_open_gzip_via(a,
...)` take every allocation from allocator `a`; `reset_via(a)` frees the lot.

Every cursor refuses a member written through or onto a symlink an earlier entry declared. Names
compare exactly; a consumer extracting onto a case-insensitive filesystem calls `tar_set_casefold(cur,
1)` before the walk meets a symlink, and ZIP's reader `zip_set_casefold(z, 1)`, so `ESC/x` finds a
planted `esc` (v2.10.0, [ADR 0016](docs/adr/0016-symlink-ledger-case-folding-opt-in.md); v2.9.18 always
folded and refused Linux packages that ship a symlink and a file differing in case). The fold is ASCII
only, so such a consumer still opens each component with `O_NOFOLLOW`. GNU sparse members (type `S`, and
`GNU.sparse.*` in a PAX archive) are `SANKOCH_ERR_TAR_UNSUPPORTED` (v2.10.0: a PAX one read as its packed
data); a GNU volume label is read past.

An archive holds what GNU tar, bsdtar and Python's `tarfile` list (v2.10.3): it ends at its first zero block,
an entry whose PAX header is malformed is `SANKOCH_ERR_TAR_BAD_HEADER`, not returned under its truncated
name, and an input of 1 to 511 bytes is `SANKOCH_ERR_TAR_TRUNCATED`, not an empty archive.

### ZIP (v2.6.0+)

```cyr
var z = zip_open(buf, len);                 # or zip_open_a(a, ...); 0 on failure: zip_last_error()
var n = zip_count(z);                       # members; zip_find(z, name) -> index or -1
zip_entry_name(z, i)  zip_entry_size(z, i)  zip_entry_csize(z, i)  zip_entry_crc(z, i)
zip_entry_method(z, i)  zip_entry_mode(z, i)  zip_entry_mtime(z, i)  zip_entry_is_dir(z, i)  zip_entry_is_symlink(z, i)
zip_extract(z, i, dst, cap)                 # store / DEFLATE ([lib.zip]); zip_extract_capped(..., max_ratio)
zip_extract_any(z, i, dst, cap)             # every method ([lib.zipall]); zip_extract_any_capped
zip_set_casefold(z, 1)                      # fold ASCII case against the symlinks (v2.10.0; exact by default)
var w = zip_writer_init(dst, cap);          # or zip_writer_init_a(a, ...)
zip_add(w, name, data, len, method)         # zip_add_meta(..., mode, mtime); zip_add_any[_meta] for 12 / 93 / 95
zip_enc_begin(w, name, method, mode, mtime) # a streamed member: zip_enc_write(w, data, len), zip_enc_end(w)
var total = zip_writer_finish(w);           # the archive's length, or -err
```

`zip_method_supported(method)` says whether this bundle reads a method.

The reader lists what bsdtar and Python's `zipfile` list (v2.10.3): every header the directory holds,
whatever count the end record gives; the archive's own directory after a prefix; the last end record; and
a member under its Info-ZIP Unicode Path field's name, which is the name `zip_find` and the path guard
judge. A member whose local header's field gives another name, whose fields differ, or whose field is no
UTF-8 name lists and does not extract (`SANKOCH_ERR_CORRUPT_DATA`). The writer marks a UTF-8 name with
flag bit 11.

### ZIP sizing (v2.7.7+; streamed members v2.9.18)

```cyr
var cap = zip_bound(count, total_name_bytes, total_payload_bytes);   # zip_add / zip_add_any members
cap = ZIP_BOUND_TRAILER + zip_bound_member(nlen, ulen)               # ... or one member at a time,
    + zip_bound_member_streamed(nlen2, ulen2);                       # a streamed one (zip_enc_*) its own way
```

A `dst` of that size never runs out. A batch member falls back to STORE when it does not shrink; a
streamed member cannot (its bytes are gone when its size is known), so its bound allows 9/8 of the
payload plus a little, more than the streaming DEFLATE encoder writes since v2.9.19 (it stores a
block when that is smaller). A streamed member stops before 4 GiB - 1
(`SANKOCH_ERR_OUTPUT_LIMIT`: its data descriptor's sizes are 32-bit); `zip_add` writes larger ones.

## Build

```sh
cyrius deps                              # resolve stdlib into lib/
cyrius build src/lib.cyr build/sankoch   # compile-check
cyrius test                              # all tcyr suites (auto-discovered)
cyrius test tests/tcyr/xz_compress.tcyr  # one split suite (codec × direction)
cyrius fuzz                              # all fuzz harness functions
cyrius bench tests/bcyr/sankoch.bcyr     # throughput + sizes
cyrius distlib                           # → dist/sankoch.cyr (full)
cyrius distlib core                      # → dist/sankoch-core.cyr (kernel-safe)
cyrius distlib brotli                    # → dist/sankoch-brotli.cyr (one profile; list below)
bash scripts/profile-link-gate.sh        # every bundle links, runs, survives alloc_reset
```

sankoch is compiled into the program that includes it, so an optimized build of the library is that program's own
switch: `cyrius build --release` (or `CYRIUS_RELEASE=1`, or `release = true` under `[build]` in its manifest; cyrius
6.8.8, on x86_64 Linux, Intel macOS and AGNOS) gives the same bytes in 26 to 54 % fewer instructions than a plain build
([every format measured](docs/benchmarks/2027-01-01-2.10.8.md)).

**Profiles** (`cyrius.cyml`, one bundle each under `dist/`): full, `core` (kernel-safe LZ4
decode), `zlib`, `gzip`, `xz`, `bzip2`, `zstd`, `tar` (every envelope), `zip` (store + DEFLATE),
`zipall` (every ZIP method), `brotli` (Brotli decode), and `woff` (the zlib closure + Brotli decode,
for WOFF 1.0 + WOFF2). Brotli *encode* is in the full bundle only. **Use one sankoch bundle per program.** Profiles are closures, not layers, and two
in one program collide. Pick the smallest single profile that carries every codec you need.

Full command reference: [`docs/guides/cyrius-usage.md`](docs/guides/cyrius-usage.md).
Current test / assertion / line totals live in [`docs/development/state.md`](docs/development/state.md).

## Architecture

The Profile column says `core` for the `[lib.core]` modules and `full` for the rest; which per-codec
bundles carry a module is `cyrius.cyml`'s `[lib.<profile>]` lists.

| File           | Role                                                                                  | Profile |
|----------------|---------------------------------------------------------------------------------------|---------|
| types.cyr      | Enums: formats, errors, limits, magic bytes                                            | core    |
| xxhash32.cyr   | xxHash32 batch (helpers + enum)                                                        | core    |
| lz4_decode.cyr | LZ4 block + frame decompress (legacy frames, v2.9.14; 8-byte copies, v2.9.19) + LZ4F enum; the skippable-frame step the sniffers share (v2.9.18) | core    |
| checksum.cyr   | Adler-32 (SWAR; an SSSE3 kernel on x86_64, v2.9.4; a NEON kernel on aarch64, v2.9.12), CRC-32 (slice-by-8; a PCLMULQDQ fold on x86_64, v2.8.5; CRC32X on aarch64, v2.9.4, three chains merged by PMULL, v2.9.12), CRC-64/XZ, CRC-32/BZIP2, xxHash32 incremental (the batch form is xxhash32.cyr), SHA-256 (private, for xz's check, v2.9.14) | full    |
| bitreader.cyr  | LSB-first bit-stream reader                                                            | full    |
| bitwriter.cyr  | LSB-first bit-stream writer                                                            | full    |
| huffman.cyr    | Huffman build/decode, fixed + optimal trees (from a block's used-symbol list, v2.9.15), encoder pre-reversed codes (private since v2.9.0) | full    |
| lz77.cyr       | Sliding window match-finder, 8-byte word-compare match extend, epoch tables (v2.9.0), rebase (private since v2.9.0) | full    |
| lz4.cyr        | LZ4 block + frame compress (one block writer for batch and streaming, raw blocks when smaller, the bounds, v2.9.19) + `lz4f_enc_*` + `lz4f_dec_*` streaming | full    |
| deflate.cyr    | DEFLATE de/compress, adaptive blocks (each block's passes over the symbols it uses, v2.9.15), stored blocks when smaller and `deflate_compress_bound` (v2.9.19), `deflate_enc_*` + `deflate_dec_*`, dict, ratio-capped decompress (batch + streaming), RFC 7692 sync flush + fixed-vs-dynamic block pricing (v2.7.9) | full    |
| zlib.cyr       | RFC 1950 wrapper + FDICT batch + `zlib_enc_*` + `zlib_dec_*` streaming + ratio-capped decompress | full    |
| gzip.cyr       | RFC 1952 wrapper + concatenated batch + `gzip_enc_*` + `gzip_dec_*` streaming + ratio-capped decompress | full    |
| xz.cyr         | `.xz` de/compress — container + LZMA2 + LZMA range coder, optimal-parse encoder + BT4 match finder + 256 KB window; `.lzma` decode (v2.9.14); Delta and the BCJ filters on decode (v2.9.22) | full    |
| bzip2.cyr      | `.bz2` de/compress — bit reader/writer + Huffman + MTF/RLE2 + inverse/forward BWT + RLE1 | full  |
| zstd.cyr       | `.zst` de/compress (RFC 8878) — own FSE/Huffman, LZ77 + repcode parse, DP optimal parse at levels 7–9; content size and XXH64 checksum verified (v2.9.16) | full    |
| brotli.cyr     | Brotli decode (RFC 7932) — prefix codes, context maps + IMTF, block switching, command loop, dictionary transforms | full, brotli, woff |
| brotli_enc.cyr | Brotli encode (RFC 7932) — bucketed-hash LZ77 + distance cache + lazy step, an optimal parse at 10–11 (a flat-priced candidate, v2.9.15), context modeling and block splitting by exact cost, static-dictionary references, prefix-code writer (RLE-smoothed counts where cheaper, v2.9.15), stored fallback | full |
| brotli_dict.cyr | RFC 7932 dictionary geometry + FNV-1a self-check; the 122,784 bytes are `cyrius.cyml [embed] _brotli_dict_bin` (`docs/sources/brotli/dictionary.bin`) | full, brotli, woff |
| tar.cyr        | Shared POSIX ustar/v7 tar pull-cursor (GNU base-256, dumpdirs, signed checksums, v2.9.18); `tar_open_auto` sniffs gzip/xz/bzip2/zstd/LZ4; a `.tar.gz` through a drain decoder (`tar_open_gzip`, `tar_close`); `_via`; path-traversal guards | full    |
| zip.cyr        | PKZIP `.zip` container — in-memory reader + writer, methods 0/8, Zip64, streaming, Unix metadata; members decoded into their declared size, overlaps refused (v2.9.18) | full    |
| zip_methods.cyr | ZIP methods 12/93/95 (bzip2/zstd/xz), kept out of the lean `[lib.zip]` profile        | full    |
| stream.cyr     | Streaming dispatch (compress + buffered/incremental decompress)                        | full    |
| cost.cyr       | Rate estimate (v2.9.10): `sankoch_cost_*`, a block's bits under zstd / DEFLATE price models, an optimal parse over a provisional tail, context-owned (no lock) | full    |
| runtime.cyr    | Shared runtime seam — `_sankoch_mtx` lock (a BSS cell since v2.8.6; taken on AGNOS too since v2.10.4) + `_sankoch_alloc` arena + `alloc_reset()` detection (by the count of resets in cyrius's poison mode since v2.10.6) | full    |
| lib.cyr        | Include chain + public API + format dispatch + the full bundle's reset dispatcher       | full    |
| reset_&lt;profile&gt;.cyr | One per alloc-bearing profile: that bundle's `_sankoch_reset_tables` over exactly its modules | one each |

`core` modules form the `[lib.core]` profile → `dist/sankoch-core.cyr` (kernel-safe LZ4 batch decompress; no `alloc`, no syscalls, no mutex). Verified by `programs/core_smoke.cyr` (a CI tripwire that links only the core subset and asserts decompress still works).

Per-file line counts, test totals, and distlib sizes for the current release live in [`docs/development/state.md`](docs/development/state.md). Most of sankoch's headline assertion count is per-byte round-trip verification on multi-KB streaming inputs — see [`docs/guides/cyrius-usage.md`](docs/guides/cyrius-usage.md#what-assertions-means-here-and-why-the-number-is-so-large) for what the number actually measures.

## Toolchain

Cyrius — pinned in [`cyrius.cyml [package].cyrius`](cyrius.cyml). CI and release both read the pin from the manifest.

## Why

AGNOS needs compression without linking zlib (C dependency) or
shelling to gzip. Sankoch provides the canonical compression interface
for the ecosystem — every crate that needs compression uses sankoch
instead of rolling its own.

The critical path: LZ4 for immediate AGNOS use (initrd, snapshots,
pack cache), DEFLATE/zlib for a sovereign git implementation
(`git clone` / `fetch` / `push`), gzip for archive interchange,
streaming for anything that doesn't fit in memory.

## License

GPL-3.0-only
