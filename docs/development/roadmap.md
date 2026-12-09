# Sankoch Development Roadmap

> **Status**: Stable (**v2.9.22**, cyrius **6.7.18**); open filings **0**. 2.9.0 opened the 2.9.x line (the
> public names as 6.7.x types, C-28, and the three filings); 2.9.1 made DEFLATE compression 1.6–2.0×
> faster, output-identical; 2.9.2 bounded the closeout's CPU findings (C-29, C-30, C-37); 2.9.3 decodes
> LZ4F frame streams as `lz4 -d` does (C-43) and places every decoder against guard pages in CI; 2.9.4
> dispatches the checksums (an SSSE3 Adler-32, CRC32X on aarch64, `SANKOCH_NO_SIMD`, provenance to the
> binary; C-40 to C-42, INFO-C); 2.9.5 gives streaming contexts their own state (RFC 7692 both
> directions, C-11; mela's drain; `_via` for every streaming family; the batch inflate loop in the
> streaming decoder); 2.9.6 gives Brotli qualities 10 and 11 an optimal parse; 2.9.7 splits the
> Brotli encoder's blocks; 2.9.8 gives it static-dictionary references; 2.9.9 polishes the encoders
> (zstd's fixed cost, xz's raw chunks, C-38 and C-39); 2.9.10 gives mabda's texture encoders a block's
> rate estimate (`sankoch_cost_*`, ADR 0009); 2.9.11 halves a streaming encoder's tables (4-byte
> chains and symbols: 723,664 → 395,984 B, output-identical); 2.9.12 gives aarch64 a NEON Adler-32
> and three CRC32X chains merged by PMULL (ADR 0010); 2.9.13 gives the tar cursor `_via` and walks a
> `.tar.gz` of any size through a drain decoder (ADR 0011); 2.9.14 decodes the LZ4 legacy frame, xz's
> SHA-256 check and `.lzma` (ADR 0012); 2.9.15 makes DEFLATE's small blocks cost what their symbols
> cost and gives the Brotli encoder smoothed codes, a larger literal model from quality 9 and a
> flat-priced candidate at 10 and 11 (the font at 11 +3.5 → +1.4 % of `brotli -q 11`); 2.9.16, the
> line's cap, audited the whole library with six lenses (7 HIGH, 22 MEDIUM, 35 LOW, 57 INFO; dossier
> [`2026-12-08-2.9.x-closeout.md`](../audit/2026-12-08-2.9.x-closeout.md)) and fixed every HIGH: zstd's
> Repeat tables and its unchecked checksum and content size, the drain decoder's give-back, a NULL
> order table after `alloc_reset()`, old-GNU tar paths, the checksum entries' locking; and SIZE-gated
> every encoder; 2.9.17 holds the zstd decoder to `zstd -d` 1.6.0's verdicts (ADR 0013, a standing
> differential), with `SANKOCH_ERR_*` codes and the 16 MB ceiling; 2.9.18 repairs the tar cursor and the
> ZIP container (what GNU tar writes read, a PAX global path / linkpath / size refused as bsdtar does,
> ADR 0014; the symlink ledgers seeded and case-folded; ZIP members decoded into their declared size,
> the overlap bomb refused) and sniffs LZ4 and skippable-frame-led streams; 2.9.19 repairs the DEFLATE
> family and LZ4 (stored blocks when smaller and a bound for every encoder, gzip members held to their
> own history and `gzip -d`'s trailing-byte rule, zlib's dictionary only under FDICT, LZ4F raw blocks
> and content size 0, a kernel-safe source gate, LZ4 decode's word copies); 2.9.20 repairs xz and bzip2
> and the stream dispatch (`xz -d`'s and `bzip2 -d`'s verdicts behind valid CRCs, BCJ / Delta chains
> refused as unsupported, ADR 0012 amended; the xz reset and the bzip2 MTF priced as the references price
> them; a standing bzip2 differential); 2.9.21 repairs Brotli and the runtime (context maps under a
> one-symbol code filled at once and IMTF runs rotated, the chained meta-blocks 59-79 % cheaper; the
> dispatch's NULL buffers; the aarch64 math in `simd-asm.sh --check`); 2.9.22 decodes xz's Delta and
> eight BCJ filters as `xz -d` does (ADR 0012's second difference retired) and closes the line with a
> documentation pass against the code. Next: **2.10.0**, opened by its P(-1).
> **Every item of work has a release below.** Before the next pin move, read [*Toolchain notes*](#toolchain-notes-for-the-next-pin-move).
> | **Last Updated**: 2026-12-08

This file is the **forward** ladder: **▶ Next**, then **▶ Scheduled**, each release pinned. **Shipped
history lives in [`CHANGELOG.md`](../../CHANGELOG.md); the live per-release snapshot lives in
[`state.md`](state.md).** This file does not re-list what shipped.

**Where the library stands.** Every lossless codec it carries de+compresses:
LZ4 / LZ4F / DEFLATE / zlib / gzip / xz / bzip2 / zstd / Brotli (decode 2.8.0, RFC 7932 including the
static dictionary; encode 2.8.4, static-dictionary references since 2.9.8). On top of that:
- ratio-capped decompression across the DEFLATE family + xz + bzip2 + zstd (2.9.17);
- a shared tar cursor;
- a full PKZIP `.zip` container (reader + writer, every method sankoch owns, Zip64, streaming,
  tar-parity metadata).

The zstd encoder beats `zstd -3` on every benchmark fixture and `zstd -19` on record data; xz encode is
within ~0.2 % of `xz -6` on inputs that fit its window. Since 2.8.6 the xz decoder checks a stream as
`xz -d` does, measured by a local differential (since 2.9.20 behind recomputed CRCs too; BCJ / Delta
filter chains decoded since 2.9.22, ADR 0012); since 2.9.20 the bzip2 decoder reads what bzip2 1.0.8
does, measured the same way; since 2.9.3 the LZ4F decoders read frame streams as `lz4 -d` does, their
deliberate differences recorded (ADR 0005), and since 2.9.19 the encoders' frames too; since 2.9.17 the zstd
decoder accepts and refuses what `zstd -d` 1.6.0 does, its three differences recorded (ADR 0013).
Security reviews so far:
- the pre-2.6.0 P(-1) pass over the 2.4.x/2.5.x codec surface;
- the 2.6.4 P(-1) pass over the ZIP surface
  ([`docs/audit/2026-07-20-zip-container.md`](../audit/2026-07-20-zip-container.md));
- the 2.8.0 pre-release review of the Brotli decoder and the reset seam
  ([`docs/audit/2026-09-16-2.8.0-brotli-and-reset.md`](../audit/2026-09-16-2.8.0-brotli-and-reset.md));
- the 2.8.6 closeout over the 2.7.x encoders, the 2.8.x additions, the runtime seam and the DEFLATE
  2.7.9 surface ([`docs/audit/2026-10-13-2.8.x-closeout.md`](../audit/2026-10-13-2.8.x-closeout.md));
- the 2.9.16 cap over the whole library, six lenses, ten areas
  ([`docs/audit/2026-12-08-2.9.x-closeout.md`](../audit/2026-12-08-2.9.x-closeout.md)): its findings
  were repaired in 2.9.16–2.9.21 (the CHANGELOG's entries name each).

**How the ladder is kept.** Each release below is committed in **order**; the numbers are not. A
toolchain or ecosystem release that has to land first takes the next patch number and shifts the
rest (as 2.8.1–2.8.3 did). New work does not go into a backlog: it takes a slot here, either at the
end (before the closeout) or, when it outranks something, ahead of it with the reason written down.
Large items ship as small bites (CLAUDE.md, *Task Sizing*). The `C-NN` ids are the 2.8.6 audit's; the
`A<area>-<n>` ids are the 2.9.16 dossier's (A1 DEFLATE decode, A2 DEFLATE encode, A3 LZ4, A4 xz, A5
zstd, A6 bzip2 / stream, A7 tar / ZIP, A8 / A9 Brotli decode / encode, A10 runtime).

---

## ▶ Next — 2.10.0, the next minor

2.9.16 capped the 2.9.x line with its deep P(-1) (dossier
[`2026-12-08-2.9.x-closeout.md`](../audit/2026-12-08-2.9.x-closeout.md)); 2.9.17–2.9.21 repaired its
findings one area a release (zstd, ADR 0013; tar and ZIP, ADR 0014; the DEFLATE family and LZ4,
architecture 010; xz, bzip2 and stream; Brotli and the runtime); 2.9.22 decoded xz's BCJ and Delta
filter chains, retiring ADR 0012's second recorded difference, and closed the line with a documentation
pass over CLAUDE.md, README, SECURITY, state, this file, the CHANGELOG, doc-health, the usage guide and
the ADR and architecture indexes, each read against the code. Nothing is carried into 2.10.0.

2.10.0 opens with CLAUDE.md's P(-1) scaffold hardening; its slots are set then, from *Known
limitations* below and from what consumers file, each written here before its work starts.

---

## ▶ Scheduled

Nothing yet: 2.10.0's P(-1) sets the first slots.

Primitive sources for future codec items (Rice/Golomb, range encoder, LPC) are tabulated under
[§ Primitive sources](#primitive-sources-for-future-codecs) below.

---

## ZIP container — deliberately not there

**Non-goals** (like the codec non-goals): **encryption** — ZipCrypto is
cryptographically broken, and AES-in-ZIP needs a real AES primitive sankoch
deliberately doesn't carry (zero-crypto-dep; the SHA-256 that checks xz blocks since 2.9.14, and since
2.9.20 the Index, is private to xz);
**multi-disk / spanned** archives (obsolete); **Deflate64** (method 9 — a
separate codec, not RFC 1951); **LZMA** (method 14 — ZIP's LZMA member has its own header before the
properties, not the `.lzma` file's that `lzma_decompress` reads, and no writer sankoch's consumers use
emits it).

---

## Known limitations / non-goals

- **Brotli decode** (2.8.0) reads what `brotli -d` reads (`scripts/brotli-smoke.sh`, 1,014 cases, 2.9.21
  against 1.2.1), Large Window Brotli excepted (refused, as RFC 7932 has it). Its header work is linear
  in the input: since 2.9.21 a context map under a one-symbol code costs a fill and its IMTF steps at one
  index a rotation, so the worst chained meta-blocks found cost about what libbrotlidec spends on them
  (0.6-1.2 µs an input byte); a single IMTF step at a lone index is still ~3-4x the reference's (31-35
  against ~9 ns), cyrius's byte moves against a compiled memmove.

- **Brotli encode** (2.8.4) writes static-dictionary references from quality 4 (2.9.8; not the eight
  omit-first transforms) and NPOSTFIX = NDIRECT = 0 (2.9.9 measured them: 0.25 % at best on a font);
  qualities 10 and 11 run an optimal parse (2.9.6), each meta-block keeping the smallest of quality 9's
  lazy parse and its optimal parses (2.9.15: one of them priced with literals' Shannon costs), and from
  quality 4 each category is block-split when that costs fewer bits (2.9.7), its codes built from
  RLE-smoothed counts where that is cheaper (2.9.15). At 9 it is at or under `brotli -q 9` on every
  benchmark fixture but ELF (+0.1 %); at 10 under `brotli -q 10` on text; at 11 within 1.3-2.6 % of
  `brotli -q 11` on text, binaries and fonts, and 20-88 % smaller on json, records and numbers. The
  reference's remaining lead on a font at 11 is its literals (62 types and 117 codes to sankoch's 44 and
  101; the block DP's seeds stop at 64, its switch masks' width). There is no
  streaming encoder (no consumer has asked; one would take a slot when one does), and the encoder is in
  the full bundle only. Its output is SIZE-gated since 2.9.16 (`scripts/size-gate.sh`: alice29 at
  qualities 1, 4, 6 and 9, its first 32 KiB at 10 and 11, records at 6 and 11).

- **Rate estimate** (2.9.10, `sankoch_cost_*`): a zstd and a DEFLATE model only (no xz, bzip2, Brotli
  or LZ4: KTX2 supercompresses with neither, and no one has asked). Summed over 16-byte commits it is
  0.94-1.07x of `zstd -9` on text, BC1 blocks and binaries; on decimal-counter records 1.56x (the model
  settles a literal-heavy coding the coders do not), and a long run under DEFLATE pays each new
  258-byte match's first length (zeros 3.3x, a few hundred bytes a 64 KiB). About 4.7 µs a 16-byte
  candidate under zstd, 3.2 µs under DEFLATE. The shape is sankoch's reading of mabda's encoders, not
  a filing; mabda may ask for changes, which would take a slot.

- **Checksums on aarch64** (2.9.4; 2.9.12, ADR 0010): Adler-32 runs a NEON kernel on Linux and macOS
  (SWAR on AGNOS, Windows and cx); CRC-32 runs three CRC32X chains merged by PMULL where the CPU has
  PMULL, else one chain (the Pi 4's A72), and the table without CRC32X. Under 1,536 bytes CRC-32 keeps
  one chain, under 64 bytes Adler-32 keeps SWAR. Measured on a Pi 4 and an M5 Pro; correctness is gated
  under `qemu-aarch64` in CI. No AVX2 Adler-32 on x86_64: measured not worth its gate (ADR 0007).

- **Streaming** (2.9.5): an open encoder context holds 395,984 B (2.9.11; 723,664 before), against
  about 256 KB for zlib's default: its 64 KiB window, 4-byte hash head and chain (128 KiB each) and
  64 KiB of pending symbols; zlib's 2-byte window-relative entries would cost a rewrite of both tables
  at every 32 KiB slide. Finished plain contexts recycle theirs. Drain mode has no
  ratio- or output-capped variant and no preset dictionary (the capped and dictionary inits are
  linear); the `stream_*` dispatch has no drain mode. A context must not be driven by two threads at
  once.

- **tar** (2.9.13, ADR 0011): only gzip archives walk through a drain decoder (`tar_open_gzip`); xz,
  bzip2, zstd and LZ4 archives inflate whole through `tar_open_auto`, which stops at 16 MiB of tar
  (sankoch has no streaming decoder for them, and none has been asked for), and the gzip cursor pulls
  from an archive held in memory (no push-fed input). On a gzip cursor an entry's strings last until
  the next `tar_next`, one entry's PAX / GNU records are capped at 1 MiB, and gzip's CRC-32 is verified
  only when the walk reaches the end, so a consumer that must not act on unverified bytes walks twice.
  Hard links, devices and FIFOs are `UNSUPPORTED` on every cursor. Since 2.9.18 it reads GNU's base-256
  numbers, its incremental `D` (dumpdir) entries (as directories), signed checksums and type `7`; a PAX
  global `path`, `linkpath` or `size` refuses the next entry, as bsdtar 3.8.10 does and where GNU tar
  applies it (ADR 0014). The symlink ledger grows 16 to 32 bytes a symlink, the one part of a gzip
  cursor's memory that follows the archive; it folds ASCII case (on a case-sensitive filesystem a case
  variant of a symlink is refused too) but not Unicode normalization (macOS's NFD), so a consumer
  extracting onto a normalizing filesystem still opens each component with `O_NOFOLLOW`. A Windows
  drive name (`C:`) is refused; a `:` later in a name is a name.

- **ZIP** (2.9.18): a member decodes into its declared size, so one whose size was forged smaller is
  `CORRUPT_DATA` with nothing written past it, and members of any size extract; overlapping members and
  members running into the directory are refused at `zip_open` (Info-ZIP's rule); an archive with bytes
  before or after it reads, as unzip, bsdtar and Python read it; the local header must agree with the
  directory on the name, the method and encryption. A streamed member stops before 4 GiB - 1 (its data
  descriptor's 32-bit sizes; `zip_add` writes larger members with Zip64), and its bound is
  `zip_bound_member_streamed`, which covers 9 bits a byte: since 2.9.19 the streaming DEFLATE encoder
  writes stored blocks, so a member stays within `deflate_compress_bound`, and the bound is loose. The
  batch writer's DEFLATE members are level 1 (`deflate_compress`), the streaming writer's level 6.

- **LZ4F decode** reads frame streams as `lz4 -d` does since 2.9.3, with three recorded differences
  (ADR 0005): an empty input is refused, a match at offset 0 is refused (the block format calls it
  corrupt), and a block that breaks the format's end conditions (fewer than 5 last literals, a last
  match under 12 bytes from the end) decodes, where `lz4 -d` refuses some such blocks depending on
  which of its decode loops reaches the end. The legacy frame (`lz4 -l`, magic 0x184C2102) is read as
  `lz4 -d` 1.11.1 reads it since 2.9.14 (ADR 0012), with no difference: a legacy frame after an LZ4F
  frame is not a frame, as that `lz4` has it. sankoch writes no legacy frames. A declared content size
  of 0 is unknown, as liblz4 reads it (2.9.19, A3-1). The encoders' frames are decoded by `lz4 -dc` and
  their blocks kept to the end conditions in the same script (2.9.19), not in CI (no `lz4` there).

- **DEFLATE, zlib, gzip** (2.9.19): every encoder writes a block stored when that is smaller, so output
  stays within `deflate_compress_bound` (n + n/2048 + 16; zlib +6, gzip +18), close to zlib's
  compressBound; levels are five settings (1; 2-3; 4-6; 7-8; 9), and `deflate_compress` is level 1.
  gzip decode follows `gzip -d` after the last member (bytes that are not `1f 8b` are ignored, a lone
  `1f` is a member cut short), where Python's `gzip.decompress` refuses any trailing bytes. A
  dictionary-warmed gzip stream (`gzip_enc_init_dict`) has no standard reader: the caller decodes its
  body with `deflate_decompress_dict` and checks the trailer. `deflate_bytes_consumed()` is a
  process-wide count (single-threaded use; `deflate_decompress_consumed` is the threaded form).

- **xz**: every check is verified (CRC-32, CRC-64, and SHA-256 since 2.9.14); a stream under a reserved
  check ID is refused at its header (`SANKOCH_ERR_UNSUPPORTED_FORMAT`), where `xz -d` decodes it
  unverified with a warning. Since 2.9.20 the decoder refuses what `xz -d` refuses behind valid CRCs
  (padding before a stream, non-minimal integers, an Index listing other records: its digest is
  SHA-256), held there by `scripts/xz-smoke.sh`'s edits under recomputed CRCs.
  `.lzma` decodes (`lzma_decompress`, 2.9.14) as liblzma's decoder reads it; the `xz` CLI refuses a
  header whose dictionary is off the 2^n / 2^n + 2^(n-1) grid, the one recorded difference (ADR 0012).
  Neither has a streaming decoder, and sankoch writes no `.lzma`. xz encode is an optimal parse, not
  bit-identical to `xz`. Since 2.7.0 the *repetitive*
  regime is within ~1.5× of `xz -6` (the `nice_len` greedy shortcut); since 2.7.1
  the *real-source* regime is ~5.8× slower (0.73 vs 4.2 MB/s, BT4 match finder); since
  2.7.2 its **ratio is within ~0.2 % of `xz -6`** on inputs that fit the 256 KB window
  (was +7 %). A speed gap to xz's optimized C persists (2.9.16, on 980 KB of mixed source: 8.3×
  compress, 5.4× decompress; 2.9.20 cut 7-53 % of the encoder's instructions, the same bytes), and
  inputs larger than 256 KB keep a small ratio residue (a one-line window bump closes it, at more
  memory). Filter chains decode since 2.9.22: Delta and every BCJ filter `xz` writes (x86, PowerPC,
  IA-64, ARM, ARM-Thumb, SPARC, ARM64, RISC-V), up to three before LZMA2, as `xz -d` decodes them (a
  BCJ filter costs 32 (ARM64) to 41 (x86) instructions a byte, measured in the 2.9.22 benchmark doc; a malformed chain or an unaligned start offset is
  corrupt, a filter xz does not define unsupported); the encoder writes LZMA2 alone. A state reset costs
  what the chunk's lc / lp can read, as liblzma's, but cyrius's store loop keeps it 7-11x `xz -d`'s
  (one-byte chunks: 2.4 µs a reset at lc = 0, 12.5 at 4). Both the xz and bzip2 encoders' output is
  SIZE-gated since 2.9.16.

- **bzip2**: encode matches `bzip2 -9` byte for byte on a single block; multi-block inputs and some
  periodic blocks differ (A6-6: the roadmap claimed identity until 2.9.16), always decoding to the
  same bytes. Since 2.9.20 decode reads what bzip2 1.0.8 reads (more than 18,002 selectors, randomised
  blocks) and refuses what it refuses (a run of four with no count byte, a header cut short after a
  stream), held there by `scripts/bzip2-smoke.sh` (local), which also decodes the encoder's output with
  `bzip2 -d`; the working set is sized to the call (a small call takes 375 KB of arena for encode, 723
  KB for decode; a 900 KB block 45.3 MB and 3.9 MB, 7.5 MB through 2.9.19), kept until `alloc_reset()`.

- **zstd**: decode verifies Frame_Content_Size and the content checksum (2.9.16) and accepts and
  refuses what `zstd -d` 1.6.0 does (2.9.17, ADR 0013, measured by `scripts/zstd-smoke.sh`), with three
  recorded differences: a Huffman stream that does not end exactly is refused (RFC 8878 and the
  reference's next release; 1.6.0's fast four-stream path decodes it), a window over 2^27 is decoded
  (the CLI refuses it without `--long`), an offset past Window_Size is refused. A frame that needs a
  dictionary is refused; there is no streaming decoder; output stops at the 16 MB ceiling unless
  `zstd_decompress_capped` names another. The encoder writes no checksum. On ascending integers
  levels 5 and 6 write 3.8 % more than level 2 (a deeper chain breaks the repeat-offset run); levels
  7–9 match level 2 since 2.9.17 by trying its parse too, which at 5 and 6 cost 43 % for nothing
  elsewhere.

- **Speed against the references** (2.9.16, one 980 KB file, CPU time, MB/s; the dossier's table):
  compress, the reference is faster by 3.7× (LZ4), 1.2–2.3× (gzip -6 / -1; sankoch is 1.9× faster at
  -9), 8.3× (xz -6), 14.8× (bzip2 -9), 22.5× and 204× (zstd -3 / -9, whose output is 8–11 % smaller),
  3.8–5.3× (Brotli -q 9 / 6); decompress by 3.2× (LZ4), 1.3–1.5× (gzip), 5.4× (xz), 1.8× (bzip2),
  6.0–6.2× (zstd), 1.9–2.0× (Brotli). cyrius's stack-machine codegen bounds what reshaping a loop
  wins (architecture 007), so fewer iterations is the lever. 2.9.19's word copies took LZ4 decode from
  204 to 242 MB/s on that file (24 % fewer instructions a byte; 56 % on records, ~90 % on long runs), so
  LZ4 decode now trails `lz4 -d` by 2-3× (its speed on the loaded box measured 466-651 MB/s); the rest is
  the per-sequence path's instructions.

---

## New-codec context (for future codec items)

Because the per-codec distlib profiles let a consumer pull only the closure it
needs (see *Modular by profile* in [`CLAUDE.md`](../../CLAUDE.md)), sankoch is the
home for **every** lossless-compression codec — new formats never bloat consumers
that don't use them, so nothing is "a separate crate." Brotli decode shipped in 2.8.0
and encode in 2.8.4. **Lossy** GPU texture compression (BC1–BC7 / ASTC) is not a sankoch codec: it
lives in mabda ([ADR 0004](../adr/0004-gpu-texture-compression-in-mabda.md)), leaning on sankoch's
lossless primitives (KTX2 supercompression, and since 2.9.10 a block's rate estimate, ADR 0009);
Zstandard is done (decode 2.5.0, sovereign encoder 2.5.5, beats `zstd -3`, optimal
parse 2.7.3 — its remaining record-data ratio residue is the 2.7.4 window item, not
a new codec).

### Primitive sources for future codecs

| Primitive | Home | File | Lines |
|-----------|------|------|-------|
| Rice/Golomb coding | shravan/FLAC | flac.cyr | 367-437 |
| Range encoder | shravan/Opus | opus.cyr | 175-284 |
| LPC prediction | shravan/FLAC | flac.cyr | 517-580 |

---

## File Summary (at 2.3.0)

> Heading anchor kept stable (`#file-summary-at-230`) for the CLAUDE.md and state.md cross-links.
> The figures are refreshed every release. Current as of **2.9.22**, re-counted with `wc -l`.
> 2.9.22 grew `xz.cyr` 2,601 → 2,947 (Delta and the eight BCJ filters, the chain's run after LZMA2, the
> encoder's NULL check), `stream.cyr` 298 → 301 (`stream_write`'s length check), `zstd.cyr` 3,485 →
> 3,487 and `bzip2.cyr` 1,499 → 1,500 (the encoders' argument checks) and `zip.cyr` 1,572 → 1,573 (a
> comment).
> 2.9.21 grew `brotli.cyr` 1,514 → 1,605 (the one-symbol fill, `_brd_imtf_run`, the `BRD_CAP_*` caps and
> their asserts, `_brd_dict_check` / `_brd_dict_judge`), `lib.cyr` 282 → 294 (`_sankoch_null_buf`, the
> header), `brotli_enc.cyr` 5,136 → 5,145 (`_bre_zladder_keep` in, `_bre_unsplit_depths` out), `cost.cyr`
> 1,327 → 1,334, `types.cyr` 47 → 51, `checksum.cyr` 1,646 → 1,649, `brotli_dict.cyr` 83 → 85 and
> `runtime.cyr` 312 → 313 (comments).
> 2.9.20 grew `xz.cyr` 2,507 → 2,601 (the filter chain's reader, the SHA-256 Index digest, the partial
> reset, the relaxation run, `_xze_dst_full`'s bound, the memo's generation array), `bzip2.cyr` 1,355 →
> 1,499 (BZ2_rNums and the derandomising walk, the byte MTF list, the selector clamp, the trailing
> header rule, the sized working sets), `lib.cyr` 275 → 282 (`_decompress_routes`) and `stream.cyr`
> 294 → 298 (the format check, the closed state).
> 2.9.19 grew `deflate.cyr` 3,970 → 4,144 (stored blocks and their pricing, the fixed paths' blocks
> per buffer, the streaming sub-block start, the bound, the member floor, the stream end's give-back,
> the level map, `deflate_decompress_consumed`, `_denc_abandon`), `gzip.cyr` 756 → 804 (the trailing
> rule's states, the whole-stream ceiling, the bound), `zlib.cyr` 586 → 602 (the dictionary under FDICT
> and hashed at init, the bound), `lz4_decode.cyr` 317 → 363 (the word copies), `bitwriter.cyr` 146 →
> 151 and `huffman.cyr` 984 → 988 (comments, the clamp), and shrank `lz4.cyr` 1,174 → 1,066 (one block
> writer for batch and streaming, the accumulator helper, `store32`) and `lz77.cyr` 302 → 301.
> 2.9.18 grew `tar.cyr` 1,045 → 1,166 (base-256, dumpdirs and type `7`, the global refusal, the seeded
> slot, `tar_close`, the LZ4 / skippable sniff), `zip.cyr` 1,370 → 1,572 (the overlap check and its
> sort, the prefix delta, the local comparison, the bounded decode, `_zip_vneed`, the shared add body,
> `zip_bound_member_streamed`), `lz4_decode.cyr` 301 → 317 (`_lz4f_first_magic`), `lib.cyr` 263 → 275
> (LZ4 and skippable detection), and by a few lines `xz.cyr`, `bzip2.cyr` (`out_max`), `deflate.cyr`,
> `gzip.cyr` and `zlib.cyr` (the constructors' give-back), and shrank `zip_methods.cyr` 153 → 109.
> 2.9.17 grew `zstd.cyr` 3,296 → 3,485 (the decoder's limits and frame, block and stream rules, the
> capped and ratio-capped entries, the journal knob, the best-of's shallow candidate).
> 2.9.16 (the cap's repairs) grew `checksum.cyr` 1,561 → 1,646 (locked entries over `_inner` bodies, the
> builders published last, the unlocked fast path), `zstd.cyr` 3,175 → 3,296 (XXH64, the content size
> and checksum checks, the Predefined tables kept, the Repeat slots), `runtime.cyr` 290 → 312
> (`_sankoch_arena_quiet`), `tar.cyr` 1,034 → 1,045 (`_star_posix_magic`), `zlib.cyr` 576 → 581 and
> `gzip.cyr` 746 → 751 (the rewind check), `brotli_enc.cyr` 5,135 → 5,136, and shrank `deflate.cyr`
> 3,993 → 3,964 (the give-back in; the lazy header slabs and two dead writers out) and `cost.cyr`
> 1,335 → 1,327 (two dead helpers).
> 2.9.15 grew `deflate.cyr` 3,961 → 3,993 (the used-symbol lists, the header plan's run helpers) and
> `huffman.cyr` 875 → 984 (the list forms, the shared length core, the grouped nonzero scan), and
> `brotli_enc.cyr` 4,673 → 5,135 (the smoothed codes and their plan, the raw-length model, the flat
> candidate, the hash journal, the literal snapshot, the clusterer's row minima, the larger pool, the
> pruned dictionary scan, the seams).
> 2.9.12 grew `checksum.cyr` 1,191 → 1,347 (the NEON Adler-32 kernel and its merge, the three-chain
> CRC32X routine, the PMULL probe and dispatch).
> 2.9.11 grew `lz77.cyr` 254 → 302 (4-byte entries, the epoch limit, `_lz77_renorm`, `_lz77_room`, the
> test seam) and shrank `deflate.cyr` 3,965 → 3,961 (4-byte symbol records; three unused unpackers gone).
> 2.9.10 added `cost.cyr` (1,335: the rate estimate) and grew `lib.cyr` 258 → 260 (its include).
> 2.9.9 grew `xz.cyr` 2,305 → 2,402 (raw chunks, the rep rewrite), `zstd.cyr` 3,133 → 3,175 (the epoch
> base, the journal, value-based candidates) and `huffman.cyr` 853 → 875 (insertion sort), and shrank
> `deflate.cyr` 3,998 → 3,965 (the header plan / emit split; the pricing scratch gone).
> 2.9.8 grew `brotli_enc.cyr` 4,091 → 4,673 (static-dictionary references: the word index, the
> matcher, the greedy search, the ladders' dictionary entries, the third candidate) and `brotli.cyr`
> 1,509 → 1,514 (`_brd_dict_into`).
> 2.9.7 grew `brotli_enc.cyr` 2,508 → 4,091 (block splitting: the greedy splitter, the block DP, the
> clusterer, per-type literal and distance models, the switch writer, the exact costs).
> 2.9.6 grew `brotli_enc.cyr` 1,869 → 2,508 (the optimal parse).
> 2.9.5 grew `deflate.cyr` 3,460 → 3,998 (the context swap, the drain ring, the streaming fast phase, the
> block pool, the `_via` inits), `lz4.cyr` 1,052 → 1,098 and `stream.cyr` 262 → 294 (`_via`, the per-call
> lock), `gzip.cyr` 710 → 746 and `zlib.cyr` 545 → 576 (drain, `_via`, ISIZE from totals) and
> `checksum.cyr` 1,180 → 1,191 (the state allocators' `_via`).
> 2.9.4 grew `checksum.cyr` 897 → 1,180 (the SSSE3 Adler-32 kernel, its keys, wrapper and probe; CRC32X
> and the ID-register read on aarch64, the uname(2) gate, `_crc32_fold_cpu`; `_checksum_cpuid`; every
> asm block regenerated whole from its source; the `SANKOCH_NO_SIMD` guards) and `runtime.cyr` 271 →
> 290 (`_sankoch_reserve_stranded`, C-42).
> 2.9.3 grew `lz4_decode.cyr` 212 → 256 (frame streams: `_lz4f_frame`, skippable frames, the
> end-on-a-match rule), `lz4.cyr` 1,002 → 1,052 (the streaming decoder's frame boundary, skippable
> states, per-frame history and block maximum) and `checksum.cyr` 890 → 897 (`_xxh32_reset`).
> 2.9.2 grew `xz.cyr` 2,199 → 2,305 (the interior-cut and rep-length memos, `_xze_dst_full`),
> `brotli.cyr` 1,460 → 1,509 (the two-sided IMTF), and `zstd.cyr` 3,125 → 3,133, `bzip2.cyr`
> 1,347 → 1,351, `brotli_enc.cyr` 1,865 → 1,869 (the full-dst exits).
> 2.9.1 grew `deflate.cyr` 3,376 → 3,460 (the symbol collector, the accumulator emitter, the fixed path
> through the buffer, the copied dynamic header) and `huffman.cyr` 801 → 853 (the merge sort), and
> shrank `lz77.cyr` 275 → 254 (`_lz77_find_match`, `_lz77_insert` folded or removed; `_lz77_walk` added)
> and `bitwriter.cyr` 152 → 146.
> 2.9.0 grew `deflate.cyr` 3,004 → 3,376 (the inflate fast / careful phases, `_inflate_long`,
> `_inflate_copy`, `_deflate_read_cl`, word copies), `checksum.cyr` 748 → 890 (the SWAR Adler-32, the
> self-initialising CRC entries and their bitwise fallbacks), `lz77.cyr` 208 → 275 (epoch tables,
> `_lz77_insert_run`, `_lz77_find_insert`), `gzip.cyr` 656 → 710 (the capped pair), `types.cyr` 44 → 46,
> `zip.cyr` 1,367 → 1,370, `zip_methods.cyr` 150 → 153, `zstd.cyr` 3,123 → 3,125, `lz4_decode.cyr`
> 211 → 212 (renames and wrapped lines), and shrank `huffman.cyr` 808 → 801 (the public wrappers gone,
> the shared reversal table in).
> 2.8.9 grew `bitreader.cyr` 100 → 108, `bitwriter.cyr` 145 → 152 (the in-place initialisers),
> `deflate.cyr` 3,000 → 3,004 and `zlib.cyr` 542 → 545 (the INFO-B comments). No line changed at
> 2.8.7 (a rename) or 2.8.8 (a toolchain release).
> 2.8.6 (the closeout's fixes) grew `lz4_decode.cyr` 181 → 211, `lz4.cyr` 949 → 1,002, `xz.cyr`
> 2,136 → 2,199, `huffman.cyr` 709 → 808, `deflate.cyr` 2,976 → 3,000, `checksum.cyr` 732 → 748;
> `runtime.cyr` 275 → 271, `zip.cyr` 1,386 → 1,367 (dead code removed).
> 2.8.5 grew `checksum.cyr` 567 → 732 (the PCLMULQDQ fold).
> 2.8.4 added `brotli_enc.cyr` (1,865) and grew `lib.cyr` 252 → 258.
> 2.8.3 moved the dictionary literal out of `brotli_dict.cyr` into `cyrius.cyml [embed]` and made
> `zstd.cyr`'s backtrack a `loop` (82 → 83 and 3,114 → 3,113 lines; the total is unchanged).
> 2.8.0 added `brotli.cyr` + the generated `brotli_dict.cyr` (one 122,784-byte literal, so few lines)
> and ten `reset_<profile>.cyr` dispatchers. It also moved each module's reset into the module,
> which is why `lib.cyr` shrank.
> The tree is **25 domain modules + 10 reset dispatchers**. *Profile* lists every bundle that carries the
> module (`cyrius.cyml`'s `[lib]` is *full*).

| File | Lines | Role | Profile |
|------|-------|------|---------|
| types.cyr        |   51 | Enums: formats (incl. FORMAT_XZ, FORMAT_BZIP2, FORMAT_ZSTD, FORMAT_BROTLI, FORMAT_LZMA), errors (`SANKOCH_OK` / `SANKOCH_ERR_*`, 2.9.0), limits | every profile |
| xxhash32.cyr     |   94 | xxHash32 batch + helpers + XXH32 enum (kernel-safe) | all but zstd, brotli |
| checksum.cyr     | 1649 | Adler-32 (SWAR, 2.9.0; + an x86_64 SSSE3 kernel, 2.9.4; + an aarch64 NEON kernel, 2.9.12) / CRC-32 (slice-by-8, + the x86_64 PCLMULQDQ fold 2.8.5, + aarch64 CRC32X 2.9.4, three chains merged by PMULL 2.9.12) / CRC-64-XZ / CRC-32-BZIP2 + incremental state APIs; the read entries build their own table (2.9.0) and take the lock unless the guard has nothing to do (2.9.16), builders publish last; `SANKOCH_NO_SIMD` (2.9.4); a private SHA-256 for xz's check (2.9.14) | all but core, zstd, brotli |
| bitreader.cyr    |  108 | LSB-first bit-stream reader; batch inflate keeps its reader on the stack (`_br_init_at`, 2.8.9) | full, zlib, gzip, zip, zipall, tar, woff |
| bitwriter.cyr    |  151 | LSB-first bit-stream writer; batch deflate keeps its writer on the stack (`_bw_init_at`, 2.8.9) | full, zlib, gzip, zip, zipall, tar, woff |
| huffman.cyr      |  988 | Huffman build/decode (Kraft-validated, canonical count/offset slow path, 2.8.6), fixed + optimal trees, encoder pre-reversed codes, the shared bit-reversal table; all private since 2.9.0 | full, zlib, gzip, zip, zipall, tar, woff |
| lz77.cyr         |  301 | Match finder: a register-shaped chain walk (`_lz77_walk`, 2.9.1), epoch tables (no per-call clear, 2.9.0; 4-byte entries under a 2^31 epoch, renormalized past it, 2.9.11), run insert, `_lz77_rebase` | full, zlib, gzip, xz, zip, zipall, tar, woff |
| lz4_decode.cyr   |  363 | LZ4 block + frame-stream decompress (checked as `lz4 -d`, linked blocks, 2.8.6; frame streams and skippable frames, 2.9.3; legacy frames, 2.9.14; content size 0 unknown and word copies, 2.9.19) + LZ4F enum (kernel-safe, `scripts/core-gate.sh`); the skippable-frame step the sniffers share (2.9.18) | full, core, tar |
| lz4.cyr          | 1066 | LZ4 block + frame compress (one block writer, raw blocks when smaller, the bounds, 2.9.19) + `lz4f_enc_*` + `lz4f_dec_*` streaming (frame streams, 2.9.3; `_via`, per-call lock, 2.9.5; legacy frames, 2.9.14) | full |
| deflate.cyr      | 4144 | DEFLATE de/compress (2.9.0 batch inflate: fast + careful phases, word copies; 2.9.1 encoder: run collector, accumulator emitter; 2.9.11: 4-byte symbol records), adaptive blocks, stored blocks when smaller and `deflate_compress_bound` (2.9.19, architecture 010), `deflate_enc_*` + `deflate_dec_*` streaming (2.9.5: contexts own their tables, drain ring, fast phase, block pool, `_via`; 2.9.19: member floor, exact stream end), dict, ratio cap, RFC 7692 sync flush + fixed-vs-dynamic block chooser | full, zlib, gzip, zip, zipall, tar, woff |
| zlib.cyr         |  602 | RFC 1950 wrapper + FDICT + streaming (drain, `_via`, 2.9.5) + ratio cap + caller output ceiling (`zlib_decompress_capped`) | full, zlib, woff |
| gzip.cyr         |  804 | RFC 1952 wrapper + concatenated batch/streaming (drain, `_via`, 2.9.5) + FHCRC + ratio cap + caller output ceiling (`gzip_decompress_capped`, 2.9.0) | full, gzip, tar |
| xz.cyr           | 2947 | `.xz` de/compress (SHA-256 checks, 2.9.14) and `.lzma` decode (2.9.14): LZMA2 + range coder (decode checked as liblzma, 2.8.6; behind valid CRCs and filter chains read whole, 2.9.20; Delta and the eight BCJ filters decoded in place, 2.9.22, ADR 0012), optimal parse (interior cut + rep lengths memoized, 2.9.2), BT4 finder, 256 KB window, uncompressed chunks for what LZMA cannot shrink (2.9.9), ratio cap, stops on a full dst | full, xz, zipall, tar |
| bzip2.cyr        | 1500 | `.bz2` de/compress: BWT + MTF/RLE2 + Huffman + RLE1, ratio cap; read as bzip2 1.0.8 reads it (randomised blocks, the selector clamp, 2.9.20), a byte MTF list, sized working sets | full, bzip2, zipall, tar |
| zstd.cyr         | 3487 | `.zst` de+compress (RFC 8878): hardened decoder (content size and XXH64 checksum verified, 2.9.16; `zstd -d` 1.6.0's verdicts, the 16 MB ceiling, `zstd_decompress_capped` / `_with_ratio_cap`, 2.9.17, ADR 0013) + encoder (FSE/Huffman, DP optimal parse L7–9, cross-block window, chain cutoff) | full, zstd, zipall, tar |
| brotli.cyr       | 1605 | **Brotli decode (RFC 7932, 2.8.0)**: bit reader, prefix codes, context maps + a two-sided IMTF (2.9.2; a one-symbol map filled at once and an IMTF run one rotation, 2.9.21), block switching, command loop, dictionary transforms (the length checked before the hash, 2.9.21), tree caps from `BRD_CAP_*` (2.9.21); `brotli_decompress` / `_capped` | full, brotli, woff |
| brotli_enc.cyr   | 5145 | **Brotli encode (RFC 7932, 2.8.4)**: bucketed-hash LZ77 + distance cache + lazy step, an optimal parse at qualities 10–11 (2.9.6; 2.9.15: a flat-priced candidate, a hash journal), literal context modeling and block splitting (2.9.7) chosen by exact cost, static-dictionary references (2.9.8), length-limited prefix codes (2.9.15: from RLE-smoothed counts where cheaper) + context maps, stored fallback; `brotli_compress` / `_level` / `_bound` | full |
| brotli_dict.cyr  |   85 | RFC 7932 dictionary geometry (NDBITS / DOFFSET) + FNV-1a verify; the 122,784 bytes are `cyrius.cyml [embed] _brotli_dict_bin` (2.8.3; a generated literal before) | full, brotli, woff |
| zip.cyr          | 1573 | PKZIP `.zip` container: reader + writer, methods 0/8, Zip64, streaming write, Unix metadata, sizing + reclaimable readers; members decoded into their declared size, overlaps refused, prefixed / trailing archives, local vs central, the writer's version needed and stream limit (2.9.18) | full, zip, zipall |
| zip_methods.cyr  |  109 | ZIP methods 12 / 93 / 95 (bzip2 / zstd / xz), kept out of `[lib.zip]` | full, zipall |
| tar.cyr          | 1166 | POSIX ustar + v7 tar pull-cursor (the prefix only under POSIX's magic, 2.9.16) (`tar_open_auto` sniffs gzip/xz/bzip2/zstd), traversal guards; `_via`, a `.tar.gz` through a drain decoder and `tar_read` (2.9.13); base-256, dumpdirs, signed checksums, a PAX global path / linkpath / size refused (ADR 0014), a seeded case-folded ledger, `tar_close`, LZ4 and skippable sniffing (2.9.18) | full, tar |
| stream.cyr       |  301 | Streaming dispatch (`stream_compress_*`, buffered + incremental decompress; `_via`, 2.9.5; the buffered mode's format check and close, 2.9.20) | full |
| cost.cyr         | 1334 | **Rate estimate (2.9.10)**: `sankoch_cost_*`, a block's bits under zstd / DEFLATE price models by an optimal parse of the provisional tail and the block; a context-owned hash chain with a journal, the cached tail parse (architecture 009) | full |
| runtime.cyr      |  313 | Lock (a BSS cell, guard under it, 2.8.6) + alloc seam + arena guard (and its read-only `_sankoch_arena_quiet`, 2.9.16): canary, stranded-canary predicate (exact on one-reserve targets, 2.9.4), failed-arm handling (2.8.0); the reset registration rule | all but core |
| lib.cyr          |  294 | Include chain + public API + format dispatch (`_decompress_routes`, 2.9.20) + the full bundle's `_sankoch_reset_tables` | full |
| reset_<profile>.cyr ×10 | 179 | Per-profile `_sankoch_reset_tables` dispatchers (brotli 15, bzip2 16, gzip 18, tar 21, woff 20, xz 17, zip 18, zipall 21, zlib 18, zstd 15) | one each |
| **Total**        | **30359** | | |

`core` modules (types + xxhash32 + lz4_decode = 508 source lines)
form `[lib.core]` → `dist/sankoch-core.cyr`. They contain no
`alloc()`, no syscalls, no mutex usage — verified by the CI "Kernel-safe source gate"
(`scripts/core-gate.sh`, 2.9.19: their calls are each other and builtins only); the "Kernel-safe
tripwire" (`programs/core_smoke.cyr`) shows they link alone and decode right.

Tests: 39 runnable suites in `tests/tcyr/` producing **4,505,470 assertions** (0 failed), including
`zstd_decompress.tcyr` (67, 2.9.16: frames the encoder never writes, against `zstd -d`; 2.9.17: every
frame, block and stream rule of ADR 0013, the error codes and the limits),
`tar.tcyr` (317, 2.9.13: the cursor's first suite of its own; both cursors entry for entry and byte for
byte, the guards, a gzip cursor's failures and caps, memory flat from one entry to 33.5 MiB, `_via`;
2.9.18: PAX globals, the header variants, drive names, a PAX copy under OOM, the ledger under chosen
collisions, `tar_close`, LZ4 and skippable sniffing),
`cost.tcyr` (90, 2.9.10: no trace, commit == block, the codes against the codecs' tables, every step of
every parse real, accuracy against zstd -9 and zlib -9),
`deflate_stream.tcyr` (1,467, 2.9.5: per-context state, drain mode, duplex RFC 7692, interleaving, the
block pool; 2.9.16: the ring's limits),
`checksum.tcyr` (243 on x86_64, 246 on aarch64 with PMULL: 2.9.4's SSSE3 kernel and CRC32X, 2.9.12's NEON
kernel and three CRC32X chains, each against the portable paths; 2.9.14's SHA-256 against FIPS 180-4 and
`hashlib`; also run in the `-D SANKOCH_NO_SIMD`
build and under `qemu-aarch64` in CI, and natively on a Pi 4 and an M5 Pro),
`decoder_placement.tcyr` (308, 2.9.3: every batch and streaming decoder with its input and output flush
against PROT_NONE pages: exact capacity, prefixes, placed chunked writes, corruption; 2.9.19: drain mode,
each write placed on both sides; 2.9.20: a multi-block and a two-stream bzip2),
`lz4f_decompress.tcyr` (328,021: frame streams and skippable frames since 2.9.3, legacy frames since 2.9.14;
content size 0 and the buffer's growth under OOM since 2.9.19), `lz4f_compress.tcyr` (3,011,492: 2.9.19's
exact capacity and bounds, arguments and end conditions), `lz4_decompress.tcyr` (17: 2.9.19's ceiling
and word copies),
`brotli_decompress.tcyr` (4,628: 2.9.21's one-symbol maps, IMTF runs, caps and dictionary length), `brotli_compress.tcyr` (165: 2.9.21's E15; 2.9.7's block splitting never longer
than unsplit, forced splits, every type code, and each category's counted bits equal to the writer's;
2.9.8's dictionary matches against the decoder's expansion, the self-check, a reference past the window;
2.9.15's E14: smoothed codes never dearer, the hash journal exact, the pruned scan, the clusterer against
2.9.14's, the offer pre-check, the literal snapshot, the flat pass, the larger pool; 2.9.16's context
maps never dearer with smoothing),
`bounded_work.tcyr` (57: work budgets on the closeout's adversarial inputs and full-dst encodes, 2.9.2,
on the Brotli optimal parse, 2.9.6, and on its block splitting, 2.9.7; 2.9.20: xz near-uniform input at
six spacings, the xz state reset, the bzip2 MTF; 2.9.21: Brotli's chained one-symbol context maps), `heap_growth.tcyr` (406: zero heap growth over every batch entry, 2.8.9, every streaming family
through an arena, 2.9.5, and zstd's Predefined tables, 2.9.17), `deflate_paths.tcyr` (88: 2.9.0's guard-paged inflate, every prefix, long-code streams, LZ77
epochs; 2.9.1's encoder identity table, tree-builder reference, exact capacity; 2.9.11's renormalization
under a lowered epoch limit, byte-identical, and the context's size; 2.9.15's list forms against the
full-alphabet forms, and small blocks against 2.9.14's bytes; 2.9.16's public bit-stream helpers; 2.9.19's
bounds and stored blocks, guarded exact capacity, a `_via` encoder across a reset, Kraft sums, a lazy
parse's waiting match at a stored block), `xz_decompress.tcyr` (7,204: SHA-256 checks and `.lzma` since 2.9.14; 2.9.20's 41 vectors judged by `xz -dc`; 2.9.22's chain vectors and the 39 `xz`-made filter streams under `tests/data/xz/filters`, each at exact capacity against a guard page), `deflate_decompress.tcyr` (2,946), `detect_error.tcyr` (676: 2.9.22's encoder and `stream_write` arguments),
`zip.tcyr` (506), `zstd_compress.tcyr` (199: 2.9.9's epoch base and journal; 2.9.17's epoch after an OOM, the journal against a full copy), `stream.tcyr` (290: 2.9.20's buffered mode grown past 64 KiB for every format, its OOM and close), `bzip2_decompress.tcyr` (6,571: 2.9.20's 30 vectors judged by `bzip2 -dc`), `arena_reset.tcyr` (160: 2.9.16's
unlocked checksum during a reset, concurrent first uses, a suspended dynamic header) and the
2.8.6 `oom_matrix.tcyr` (7 verdicts over every allocation of 28 operations; drain mode and the dictionary inits since 2.9.19, `.lzma` and the grown buffered stream since 2.9.20). Most of the total comes from per-byte
round-trip loops on the streaming suites. A single 200 KB round-trip contributes 200,000 assertions
through one `while (i < N) assert(byte_eq)` loop, so the headline number measures coverage *density*,
not coverage *breadth*. See
[`../guides/cyrius-usage.md`](../guides/cyrius-usage.md#what-assertions-means-here-and-why-the-number-is-so-large)
for the full explanation.

Fuzz: 12 files (`fuzz_lz4`, `fuzz_deflate`, `fuzz_xz`, `fuzz_bzip2`, `fuzz_zstd`, `fuzz_zip`,
`fuzz_brotli`, `fuzz_brotli_enc`, `fuzz_crc32`, `fuzz_adler32`, `fuzz_cost`, `fuzz_tar`). 2.9.22 extended
`fuzz_xz` (20,000 filter runs: random or instruction-dense bytes through Delta and every BCJ filter at an
aligned start offset, against a guard page, each run twice for the same bytes). 2.9.21 gave
`fuzz_brotli` two seeds of one-symbol context maps. 2.9.20 extended
`fuzz_xz` (2,000 block headers rewritten under a recomputed CRC, each also behind leading zeros) and
`fuzz_bzip2` (the randomised bit in half its corruptions). 2.9.19 extended
`fuzz_deflate` (150 drain-mode decodes placed on both sides of each write; 120 dictionary streams with
batch work between their writes) and `fuzz_lz4` (frames re-wrapped with content sizes, dictionary ids
and linked blocks). 2.9.13 added
`fuzz_tar` (6,000 walks: mutated archives through both cursors in lockstep, mutated streams against the
batch decoder; 2.9.18 added 1,500 placed walks). 2.9.14 extended `fuzz_xz` (1,500 changed-or-cut `.lzma` and SHA-256 streams, placed) and
`fuzz_lz4`'s frame streams (legacy frames among them). 2.9.10 added `fuzz_cost`
(24,000 rate-estimate operations: no trace against a shadow, every parse step real). 2.9.4 added `fuzz_adler32` (5,000 SSSE3
kernel vs SWAR cases); `fuzz_crc32` and (2.9.12) `fuzz_adler32` also run under `qemu-aarch64` in CI (CRC32X,
the three chains and the NEON kernel against the portable paths). 2.8.0 added `fuzz_brotli`: 13 seeds + 5,000 mutated / random /
truncated / spliced inputs, with src and dst placed against PROT_NONE guard pages. 2.8.4 added
`fuzz_brotli_enc`: 2,000 encodes at random qualities, guard-paged, each decoded exactly. 2.8.5 added
`fuzz_crc32`: 6,000 PCLMULQDQ-fold-vs-table cases (buffers, offsets, registers, chunkings, bit flips). 2.9.3 placed
every other decoder against guard pages too: `fuzz_xz`, `fuzz_bzip2` and `fuzz_zstd` place every decode,
`fuzz_lz4` gained 600 placed LZ4F frame streams (batch and streaming must agree) and `fuzz_deflate` 300
placed streaming decodes. Per-file breakdown in
[`state.md` § Fuzz totals](state.md#fuzz-totals).

Distlib: **12 bundles**, one per profile in `cyrius.cyml`:

| Bundle | Lines |
|---|---:|
| `sankoch.cyr` (full) | 30,252 |
| `sankoch-core.cyr` (kernel-safe) | 522 |
| `sankoch-zlib.cyr` | 8,464 |
| `sankoch-gzip.cyr` | 8,666 |
| `sankoch-xz.cyr` | 5,405 |
| `sankoch-bzip2.cyr` | 3,653 |
| `sankoch-zstd.cyr` | 3,888 |
| `sankoch-tar.cyr` | 18,147 |
| `sankoch-zip.cyr` (methods 0/8) | 9,435 |
| `sankoch-zipall.cyr` (every method) | 17,493 |
| `sankoch-brotli.cyr` (Brotli decode) | 2,102 |
| `sankoch-woff.cyr` (zlib closure + Brotli) | 10,170 |

Per-bundle roles are in [`state.md` § Dist bundles](state.md#dist-bundles).

## Dependencies

**Zero external.** Checksums (Adler-32, CRC-32, xxHash32 — batch and
incremental) are inline. No sigil dependency. Stdlib-only: `syscalls`,
`string`, `alloc`, `fmt`, `vec`, `fnptr`, `thread`, `assert` (all
ship with Cyrius ≥ 6.0.1; the pin is in `cyrius.cyml`, 6.7.18 at 2.9.0).

## Key References

- RFC 1951 — DEFLATE Compressed Data Format Specification
- RFC 1950 — ZLIB Compressed Data Format Specification
- RFC 1952 — GZIP File Format Specification
- RFC 7932 — Brotli Compressed Data Format (errata 6977); google/brotli v1.2.0 `c/dec/decode.c` as cross-check
- LZ4 Block Format — github.com/lz4/lz4/blob/dev/doc/lz4_Block_format.md
- LZ4 Frame Format — github.com/lz4/lz4/blob/dev/doc/lz4_Frame_format.md
- The .xz File Format v1.1.0 — tukaani.org/xz/xz-file-format.txt
- LZMA SDK `LzmaDec.c` / xz-embedded `xz_dec_lzma2.c` — LZMA decoder reference shape
- Feldspar, "An Explanation of the Deflate Algorithm" — clearest DEFLATE walkthrough
- Intel, "Fast CRC Computation for Generic Polynomials Using PCLMULQDQ Instruction" (whitepaper, Dec 2009)
- Duda, "Asymmetric Numeral Systems" (arXiv:1311.2540) — for future Zstandard work

---

*Last Updated: 2026-12-08 (the 2.9.22 cut and the line's closing documentation pass: status v2.9.22; the 2.9.22 slot and the *Scheduled* 2.9.x repairs heading removed; ▶ Next = 2.10.0, opened by its P(-1), nothing scheduled past it yet; the ladder's preface names 2.9.22; *Where the library stands*: Brotli encode's dictionary references, zstd's ratio cap, the filter chains; *Known limitations*: xz's encode ratio stated once (~0.2 %), the filters' measured cost; the ZIP non-goals' SHA-256 note; File Summary: a Profile column filled from `cyrius.cyml`, the xz / zstd / Brotli rows; the core total 504 → 508; `cost.tcyr` 88 → 90 and `deflate_decompress.tcyr` 2,545 → 2,946 corrected; tests / fuzz / distlib / census re-counted). Previous: 2026-12-08 (the 2.9.21 cut: status v2.9.21; the 2.9.21 slot removed; ▶ Next = 2.9.22; the ladder's preface names 2.9.21; *Known limitations*: a Brotli decode bullet (what it reads, its header work since 2.9.21, the IMTF step's constant); File Summary / tests / fuzz / distlib re-counted). Previous: 2026-12-08 (the 2.9.20 cut: status v2.9.20; the 2.9.20 slot removed; ▶ Next = 2.9.21, the last of the cap's repairs (Brotli and the runtime); **a new 2.9.22 on the maintainer's call: xz's BCJ and Delta filters decoded (ADR 0012's second difference retired), with the closing documentation pass moved there from 2.9.21 so it reads the finished code; 2.10.0 after 2.9.22**; the ladder's preface names 2.9.20; *Known limitations*: xz (what it refuses behind valid CRCs, the filter-chain difference and why, the reset's constant, the encoder's speed) and bzip2 (what it reads and refuses, the differential, the working set); File Summary / tests / fuzz re-counted). Previous: 2026-12-08 (the 2.9.19 cut: status v2.9.19; the 2.9.19 slot removed; ▶ Next = 2.9.20; the ladder's preface names 2.9.19; *Known limitations*: a DEFLATE / zlib / gzip bullet (the bound, levels, gzip's trailing rule against Python's, the dictionary gzip reader, `deflate_bytes_consumed`), LZ4F (content size 0, the encode direction), ZIP (the streamed bound now loose, the writers' levels), LZ4 decode's speed against `lz4 -d`; File Summary / tests / census re-counted). Previous: 2026-12-08 (the 2.9.18 cut: status v2.9.18; the 2.9.18 slot removed; ▶ Next = 2.9.19, which gains the encoder constructors' pooled block on an OOM (found writing 2.9.18's decoder fix); the ladder's preface names 2.9.18; *Known limitations*: tar (what it reads since 2.9.18, ADR 0014's refusal, case folding and its NFD residue, drive names, `tar_open_auto`'s 16 MiB) and a new ZIP bullet; the ZIP non-goals name method 14; File Summary / tests / distlib / census re-counted). Previous: 2026-12-08 (the 2.9.17 cut: status v2.9.17; the 2.9.17 slot removed; ▶ Next = 2.9.18; the ladder's preface names zstd's verdicts; *Known limitations*: zstd (its verdicts, its three differences, the ceiling, the level ladder on integers); File Summary / tests / distlib re-counted). Previous: 2026-12-08 (the 2.9.16 cut: status v2.9.16; the shipped 2.9.16 cap removed; ▶ Next = 2.9.17; **new slots 2.9.17–2.9.21 carry every finding the cap did not fix, one area a release (zstd; tar and ZIP; the DEFLATE family and LZ4; xz, bzip2 and stream; Brotli, runtime and docs), 2.10.0 after the last**; the reviews list names the cap's dossier; *Known limitations*: Brotli and xz / bzip2 encode SIZE-gated, bzip2 (A6-6's identity claim corrected, randomised blocks), zstd (checks verified, what 2.9.17 closes), tar (old-GNU, dumpdir), xz filters, and the speed against the references; the ZIP non-goals' stale SHA-256 note; File Summary re-counted). Previous: 2026-12-08 (the 2.9.15 cut: status v2.9.15; the shipped 2.9.15 section removed; ▶ Next = 2.9.16, the cap; the cap's scope names 2.9.15's encoder work and the Brotli encoder's speed as it stands; *Known limitations*: Brotli encode; File Summary / tests / distlib re-counted). Previous: 2026-12-08 (the 2.9.14 cut: status v2.9.14; the shipped 2.9.14 section removed; ▶ Next = 2.9.15; the cap's scope names the format readers and SHA-256's speed; *Known limitations*: LZ4F decode (the legacy frame) and xz (SHA-256, `.lzma`); File Summary / tests / fuzz / distlib re-counted). Previous: 2026-12-08 (the 2.9.13 cut: status v2.9.13; the shipped 2.9.13 section removed; ▶ Next = 2.9.14; the cap's scope names the gzip tar cursor; *Known limitations*: tar (new), the streaming bullet's tar sentence gone; File Summary / tests / fuzz / distlib re-counted). Previous: 2026-12-07 (the 2.9.12 cut: status v2.9.12; the shipped 2.9.12 section removed; ▶ Next = 2.9.13; the cap's scope names the aarch64 kernels; *Known limitations*: aarch64 checksums as they now stand; File Summary / tests / distlib re-counted). Previous: 2026-12-07 (the 2.9.11 cut: status v2.9.11; the shipped 2.9.11 section removed; ▶ Next = 2.9.12; the cap's scope names the 4-byte tables; *Known limitations*: streaming memory measured (395,984 B) and why not zlib's 2-byte entries; File Summary / tests / distlib re-counted). Previous: 2026-12-07 (the 2.9.10 cut: status v2.9.10; the 2.9.10 slot removed (shipped first, on the maintainer's call: the rate estimate, ADR 0009); ▶ Next = 2.9.11; the cap's scope names the estimate; *Known limitations*: the rate estimate; File Summary / tests / fuzz / distlib re-counted). Previous: 2026-12-07 (the 2.9.9 cut: status v2.9.9; the shipped 2.9.9 section removed; ▶ Next = 2.9.10 on mabda's request, else 2.9.11; **a new 2.9.15 takes what 2.9.9 measured and left (the Brotli encoder's literal modeling on binaries, its short dictionary references and speed, DEFLATE's tiny-input passes), ahead of the cap with the reason written down; the cap moves to 2.9.16, repairs 2.9.17+**; *Known limitations*: Brotli encode; File Summary re-counted). Previous: 2026-12-07 (the 2.9.8 cut: status v2.9.8; the shipped 2.9.8 section removed; ▶ Next = 2.9.9 (the Brotli ratio steps done); 2.9.9 gains what the dictionary left (short references, the omit-first transforms) and its speed; *Known limitations*: Brotli encode; File Summary re-counted). Previous: 2026-12-07 (the 2.9.7 cut: status v2.9.7; the shipped 2.9.7 section removed; ▶ Next = 2.9.8, with the gaps 2.9.7 measured (the reference's dictionary references on text); 2.9.9 gains what block splitting left on binaries (literal codes and types, NPOSTFIX / NDIRECT, the clustering's tree estimate) and its speed; *Known limitations*: Brotli encode; File Summary re-counted). Previous: 2026-12-07 (the 2.9.6 cut: status v2.9.6; the shipped 2.9.6 section removed; ▶ Next = 2.9.7, with the residual gaps 2.9.6 measured; 2.9.9 notes the optimal parse's speed; **2.9.15 rescoped as the 2.9.x cap: a deep P(-1) audit / refactor / hardening / optimization / security / gap sweep with its repairs, in 2.9.16+ if they need them, nothing carried into the next minor**; *Known limitations*: Brotli encode; File Summary / distlib re-counted). Previous: 2026-12-07 (the 2.9.5 cut: status v2.9.5; the shipped 2.9.5 section removed; ▶ Next = 2.9.6, the scheduled slots keeping their numbers; new slots before the closeout for limitations that can be lifted: 2.9.11 streaming encoder memory, 2.9.12 aarch64 checksums (with the Pi / M5 numbers and the A72 placement note), 2.9.13 tar `_via` and a drain-fed cursor, 2.9.14 the LZ4 legacy frame, xz's SHA-256 check and `.lzma`; the closeout moves to 2.9.15 and names 2.9.5's swap, ring, read-ahead and `_via`; *Known limitations*: streaming, and aarch64 checksums measured on hardware; File Summary / distlib re-counted). Previous: 2026-12-07 (the 2.9.4 cut: status v2.9.4; the shipped 2.9.4 section removed; ▶ Next = 2.9.5; the closeout scope names the checksum dispatch and `simd-asm.sh`; *Known limitations*: aarch64 checksums (one CRC32X chain, no NEON Adler-32, unmeasured on hardware) and no AVX2 Adler-32; File Summary / tests / fuzz / distlib re-counted). Previous: 2026-12-07 (the 2.9.3 cut: status v2.9.3; the shipped 2.9.3 section removed; ▶ Next = 2.9.4; *Known limitations* says what LZ4F decode does and the three recorded differences from `lz4 -d` (ADR 0005), and that the legacy frame is not decoded; File Summary / tests / fuzz / distlib re-counted). Previous: 2026-12-07 (the 2.9.2 cut: status v2.9.2; the shipped 2.9.2 section removed; ▶ Next = 2.9.3; 2.9.9 gains the four oversized DEFLATE tables; the closeout scope names 2.9.2's memos; File Summary / tests / distlib re-counted). Previous: 2026-12-07 (the 2.9.1 cut: the shipped 2.9.1 section removed; ▶ Next = 2.9.2; 2.9.9 gains what 2.9.1 left; File Summary re-counted). Previous: 2026-12-07 (the 2.9.0 cut: status v2.9.0 on cyrius 6.7.18; the shipped 2.9.0 section removed; ▶ Next = 2.9.1 with what 2.9.0 already took from the match finder; 2.9.4 gains the SIMD Adler-32 (the screenshot inflate gap 2.9.0 left); 2.9.5 counts mela as a consumer and takes the streaming decoder's speed; *Toolchain notes*: the 6.7.18 move and the name census). Previous: 2026-10-22 (the 2.8.9 cut: status v2.8.9; the shipped 2.8.9 repairs section removed; ▶ Next = 2.9.0; 2.9.5 notes INFO-D's batch half closed; File Summary / tests / distlib re-counted; *Toolchain notes*: the `--agnos` refusals handled by the link gate). Previous: 2026-10-22 (the 2.8.8 review: status v2.8.8 on cyrius 6.7.16; ▶ Next = **2.8.9, repairs**, ahead of 2.9.0 with the reason written down: sit's `br_init` filing (was 2.9.11) widened to `bw_init`, measured, plus INFO-B, the `core_smoke` NUL, a stale zstd comment and the lint deferral list; INFO-C pinned to 2.9.4, per-context memory (INFO-D's other half) to 2.9.5; the closeout back to 2.9.11; the 2.9.0 `const` collision census run against 6.7.16; the bzip2 bundle's line count corrected, 2,535 → 2,548). Previous: 2026-10-20 (sit filed `br_init`'s per-inflate 32 B as 2.9.11; the closeout moved to 2.9.12). Previous: 2026-10-13 (the 2.8.6 cut: status v2.8.6; ▶ Next = 2.9.0 (with the closeout's API items); the Backlog retired: every item and every deferred finding pinned to 2.9.1–2.9.11; File Summary / tests / distlib re-counted. Previous: 2026-10-13, GPU texture compression moved to mabda.)*

---

## Toolchain notes for the next pin move

**The 2.8.3 blocker is resolved.** cyrius refuses an `[embed] NAME` that a leaf of the pinned stdlib
declares, and sankoch's own fold (`lib/sankoch.cyr`) is such a leaf; from 2.8.3 on it declares
`_brotli_dict_bin`. cyrius **6.7.6** stopped counting the project's own fold as an owner (its
changelog: "an `[embed]` NAME is no longer refused by the project's OWN fold"), and 2.8.4 moved the
pin to **6.7.10**, whose stdlib carries the 2.8.3 fold. So **6.7.6 is this repo's toolchain floor**;
a pin below it cannot build against a stdlib that folds 2.8.3 or later.

**Every compile in this project carries the dictionary.** cyrius prepends the `[embed]` module to each
build here, `--no-deps` included. A build that also includes a bundle carrying the embed (the
link-gate probes for `full` / `brotli` / `woff`, `sankoch_raw_include.tcyr`) defines the accessor
twice: cycc warns `duplicate fn '_brotli_dict_bin'` (or `_brotli_dict_bin_len`) and links the bundle's
(the later) definition. That warning is expected. A bundle that calls the accessor without listing it
under `embed` is refused by `cyrius distlib`, which CI's dist gate runs for every profile.

**cyrius's lint noted `types.cyr`'s bare `ERR_*` enum members** from 6.7.10 through 6.7.18 (a
*note*; CI gates only `warn` lines). 2.9.0's `SANKOCH_ERR_*` rename retired it.

**Run the name census at every pin move** (2.9.0): `bash scripts/name-census.sh` checks every top-level
name a bundle declares (fn, var, const, struct, enum and member) against every other leaf of the pinned
stdlib, which is one global namespace; a `const` beside a same-name `var` is a hard error. At 6.7.18:
1,280 names in `dist/sankoch.cyr` at 2.9.0, 1,841 at 2.9.16, 1,857 at 2.9.17, 1,876 at 2.9.18, 1,897 at 2.9.19,
1,915 at 2.9.20, 1,927 at 2.9.21, 1,946 at 2.9.22; 0 shared.

**The 6.7.18 move (2.9.0) needed no source change** (6.7.17 and 6.7.18 together):
- `cyrius deps` re-vendored 10 of the 28 `lib/` leaves (alloc_windows, fmt, fnptr, the aarch64 /
  Windows / x86_64 syscall peers, thread_agnos, thread_local, thread_macos, vec): comments, a growable
  TLS slot registry, and `vec`'s `_vec_die_hook` / `_vec_abort`, which collide with nothing here.
- 6.7.17 refuses a value builtin used as a statement (`load8(p);`, cyrius's D32 — the issue the 2.8.8
  notes said to watch), text after an `include` file name, anything but `;` after an `#assert`
  message, and undefined names in bodies pass 2 never parses. None occur in this tree.
- 6.7.18 changed no language rule; its asm-frame fix concerns asm fns returning `*T`, tuples or `Box`
  (sankoch's two return `i64`), and its DCE worklist binaries only past 512-deep call chains.
- Both releases fold **2.8.9** (`lib/sankoch.cyr` byte-identical between them).
- Run as recorded below: the baseline on 6.7.16, then the pin, `cyrius deps` and the whole replica
  before any source change; every suite's count and every gate identical, no bundle drift.

**The 6.7.16 move (2.8.8) needed no source change.**
- `cyrius deps` re-vendored 12 of the 28 `lib/` leaves (alloc, alloc_cx, mmap, the seven syscall
  peers, thread, thread_local). The changes are comments, the cx heap, and epoll / poll / errno work in
  the peers. `alloc.cyr`'s `_heap_*` globals, which `src/runtime.cyr` reads, did not change. No added
  name collides with one of sankoch's.
- The 6.7.11–6.7.16 behaviour changes that could have reached this tree do not. sankoch already does
  what each one requires, or uses nothing it touches:
  - cyrlint's constant-offset and write-length checks (TL-3, TL-21): 0 warnings;
  - the duplicate-global warning (FX-6, the one that caught `_bre_err`): none here;
  - the one-owner distlib rule (TL-4): sidecars unchanged;
  - enum members need `;` or `,` (FE-16): every member already ends in `;`;
  - `param_load` needs the whole register name (TL-8): `rdi` / `rsi` / `rdx` / `rcx` / `r8` already;
  - `cyrius tests` was removed (TL-7): CI runs `cyrius test <file>`.
- No reserved word was added. The `--agnos` refusals are handled since 2.8.9: on a host whose CLI
  cannot build AGNOS images, `scripts/profile-link-gate.sh` reports that step NOT RUN and exits 77.
- The baseline-first run is recorded in
  [`docs/benchmarks/2026-10-22-2.8.8-toolchain-6.7.16.md`](../benchmarks/2026-10-22-2.8.8-toolchain-6.7.16.md):
  every gate identical, the 47 SIZE rows identical, speed neutral, the DCE binary 4,096 B smaller.
- 6.7.16's stdlib vendors **2.8.7** (`lib/sankoch.cyr` is byte-identical to the tag's `dist/sankoch.cyr`;
  refolded at 6.7.11, cyrius `docs/ecosystem.md`).

**Worth watching at the next move:** cyrius's open issue
`2026-11-02-memcpy-memset-byte-loops-dominate-frame-copies.md` and the proposed `memmove`
(`proposals/2026-10-14-memmove.md`, which lists sankoch's bzip2 / Brotli copy sites). sankoch copies
with its own word loops (`_deflate_copy_fwd`, `_inflate_copy`, `_brd_copy`); a word-wide stdlib
`memcpy` / `memmove` would let them go, after an A/B. And cyrius's register picker (architecture 007):
a change to it can move the hot loops' numbers either way.

**How the pin moves** (2.8.4's recipe, used again at 2.8.8):
- Run the local CI replica on the **old** pin first, as the baseline.
- Then bump `cyrius.cyml` and run `cyrius deps`.
- Then run the whole CI sequence again, **before** any source change, so a toolchain regression cannot
  hide inside a feature diff. That is lint, fmt, vet, every bundle regenerated and diffed, the link
  gate, every suite, the raw-include `--no-deps` builds, the aarch64 cross-build, every fuzz harness,
  and the bench's SIZE rows and timings against the baseline.
- cyrius re-execs into the pinned toolchain, so both runs use the right compiler.
- ⚠ Switching the pin back and building re-locks `lib/` to the old stdlib. Run `cyrius deps` again
  after any such comparison.
- Read cyrius's `docs/development/ecosystem-migration.md` for each version passed.
