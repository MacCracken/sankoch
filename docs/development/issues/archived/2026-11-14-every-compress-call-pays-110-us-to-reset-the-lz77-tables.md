# Every compression call pays about 110 µs to reset the LZ77 tables, and the per-byte rate is level-blind — resolved in 2.9.0

**Status:** ✅ **RESOLVED in 2.9.0** (2026-12-07). The tables are no longer cleared per call (the first of
the filing's proposals: entries invalidated by a per-call base, with no stores), and the per-byte rate
lost two of its three calls per input byte. Every output byte is unchanged. See *Resolution*.
**Original status:** 🟡 **OPEN** — sankoch 2.8.9 (`dist/sankoch-zlib.cyr`, as chitra 1.3.1 vendors it), cyrius 6.7.18, x86_64,
measured 2026-11-14.
**Filed:** 2026-11-14, by **selah** (Rust → Cyrius port, M4: its PNG writer compresses through `zlib_compress`;
`selah/docs/benchmarks-rust-v-cyrius.md`).
**Affects:** `zlib_compress`, `deflate_compress*` and the streaming encoders: every caller, worst for small inputs.
**Severity:** Medium for selah: a 64 × 64 annotated PNG takes about 1 ms where Rust takes 16 µs, and about half of
that is this reset.

## Measurement

`zlib_compress` (level 6) on inputs of `(i * 7) & 63`:

| Input | Time per call |
|---|---|
| 64 B | 110 µs |
| 1 KiB | 127 µs |
| 16 KiB | 368 µs |
| 256 KiB | 4.18 ms |

So each call has a fixed cost of about 110 µs, plus about 15 ns/byte. Through the streaming encoder
(`zlib_enc_init` / `_write` / `_finish`) on 1 MiB of PNG-filtered screenshot-like data, levels 1, 3 and 6 take
24.1, 24.6 and 26.0 ms: the level changes the output size (22,462 / 17,764 / 11,805 bytes) but hardly the time.

## Cause of the fixed cost (read)

`_lz77_init_inner` runs on every compression and fills both 262,144-byte tables (`_lz77_head`, `_lz77_prev`,
`LZ77_HASH_SIZE` = 32,768 entries each) with -1, one `store64` per entry: 65,536 stores in a loop.

## Proposed fix

- **Don't clear.** Tag each entry with a generation (or store `pos + 1` with 0 as empty, and offset positions by a
  per-call base), so a new call invalidates the old entries without touching them. zlib clears only `head`, with
  `memset`, and sizes it to the window (`CLEAR_HASH`).
- **Failing that, clear with `memset`** (all bytes 0xFF is -1 for an i64), and only the `head` table: `prev` entries
  are written before they are read.
- **The per-byte rate:** profile the match finder at level 1. A rate that barely moves between levels 1 and 6 suggests
  the cost is in the per-byte hashing and bookkeeping, not the chain walks the level limits.

## Reproduction

From the selah root: `cyrius bench` (`encode_png_512`, `render_to_image_64x64`). The table above came from a
throwaway bench calling `zlib_compress` on 64 B – 256 KiB buffers.

## Data point: soorat, 2026-12-03

soorat's Cyrius port encodes screenshots with selah's PNG writer, vendored (`soorat/src/selah_enc.cyr`, M8). Its twin of
Rust's `screenshot/encode_png_256` (a 256 × 256 RGBA8 frame, byte i = (i·31) mod 251) takes 9.20 ms a PNG, against
Rust's 461.65 µs (cyrius 6.7.18, x86_64, `taskset -c 10`).
- `zlib_compress` on that frame's 263,168 filtered bytes takes 4.32 ms, about 16 ns a byte. That is 9.4× Rust's whole
  encode.
- The row filtering takes the other 4.81 ms; that part is selah's.

Reproduction: soorat's `tests/screenshot.bcyr`, timed with `zlib_compress` split out.

## Resolution (2.9.0)

**The fixed cost — epoch tables** (`src/lz77.cyr`). The tables hold absolute positions, and a stale
entry was already rejected by the `chain < base` check a window slide relies on. So `_lz77_init_inner`
now takes the caller's extent (batch: the input length; streaming: its window) and starts the new
call's window at a high-water mark above every entry the tables hold; nothing is stored. The tables are
cleared only when they are allocated and when the next base would pass 2^62. The match finder sees what
a full clear gave it (an old entry ends the chain as -1 did), so the output is identical.

**The per-byte rate.** It was mostly calls: each position inside a match went through `_lz77_insert`,
which called `_lz77_hash3`, and each match start hashed twice (find, then insert). `_lz77_insert_run`
inserts a match's interior in one call with the hash inline (and five register-resident locals,
architecture 007), and `_lz77_find_insert` reuses the finder's hash. The streaming encoder's window
copies are 8 bytes a step.

**Measured** (x86_64, minimum of 5, the filing's inputs; every compressed output's CRC-32 identical to
2.8.9's):

| `zlib_compress` level 6 | 2.8.9 | 2.9.0 |
|---|---:|---:|
| 64 B of `(i * 7) & 63` | 103.7 µs | 13.5 µs |
| 1 KiB | 118.8 µs | 20.0 µs |
| 16 KiB | 342.8 µs | 111.7 µs |
| 256 KiB | 3.89 ms | 1.53 ms |
| soorat's frame, 263,168 B of `(i·31) mod 251` | 3.95 ms | 1.60 ms |

| 1 MiB screenshot-like data, levels 1 / 3 / 6 | 2.8.9 | 2.9.0 |
|---|---:|---:|
| `zlib_compress_level` | 16.2 / 17.1 / 15.8 ms | 6.0 / 6.8 / 6.6 ms |
| `zlib_enc_init` / `_write` (64 KiB) / `_finish` | 20.4 / 20.3 / 20.3 ms | 6.4 / 6.6 / 6.9 ms |

The rate is still nearly level-blind on long-match data, because most of the time is now inserting
match interiors, which every level does; the match finder itself is roadmap 2.9.1. What remains of a
tiny dynamic-level compress (~10 µs) is per-block Huffman work, also 2.9.1.

**Tests**: `tests/tcyr/deflate_paths.tcyr` T5 — a compress over an earlier call's entries (batch,
and after a sliding streaming encoder) is byte-identical to one from freshly cleared tables, at levels
1, 5 and 9, and the clear still happens past the epoch limit.
