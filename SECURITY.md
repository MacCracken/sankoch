# Security Policy

## Reporting Vulnerabilities

**Email**: security@agnos.io

Compression libraries are security-critical — malformed input must
never cause crashes, buffer overflows, or unbounded memory allocation.

## Security Considerations

- **Decompression bombs**: Inputs that decompress to enormous output.
  Sankoch enforces a 16 MB output ceiling (`DECOMPRESS_MAX_OUTPUT`)
  on top of the caller-provided `dst_cap`.
- **Buffer overflows**: All buffer accesses are bounds-checked. No
  raw pointer arithmetic without validation. The CI security scan
  rejects stack buffers ≥ 64 KB in `src/`.
- **Infinite loops**: Malformed DEFLATE streams could cause infinite
  decode loops. All loops have iteration limits; the bit-reader
  returns negative error on EOF.
- **Memory exhaustion**: Sliding windows and hash tables have fixed,
  bounded sizes. The streaming encoder's window is 64 KB + 32 KB
  slide-retain, not unbounded.
- **Concurrency**: Every batch public function that touches shared
  mutable state takes `_sankoch_mtx`. Streaming encoders hold the
  mutex for their lifetime (`enc_init` → `enc_finish`). Concurrent
  encoders serialize naturally.
- **Reference-CLI compatibility**: LZ4F output is validated against
  `lz4 -dc`; zlib/gzip output against Python's `zlib.decompress`
  and `gunzip`; Brotli decode against `brotli -d`. Spec-divergent wire format is a correctness bug, not
  just an interop inconvenience (caught v1.6.1 xxHash32 fix).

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

Next periodic audit: the **2.9.x-closeout P(-1) pass** at the end of the 2.9.x line. Forward ladder in
[`docs/development/roadmap.md`](docs/development/roadmap.md).

## Supported Versions

| Version | Supported |
|---------|-----------|
| 2.9.x   | Yes       |
| 2.8.x   | Security fixes only (2.9.0 renamed the error codes; see the README's one-line migration) |
| < 2.8.0 | No — upgrade |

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
batch entry). Streaming contexts still keep their memory until the process exits (roadmap 2.9.5).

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

**Last Updated**: 2026-12-07
