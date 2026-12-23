# 0008 — Streaming contexts own their state, take the lock per call, can draw memory from a caller allocator, and the DEFLATE decoders can drain into a ring

- **Status**: Accepted (amended 2.10.4: the lock takes its mutex on AGNOS too, so what is said below of a
  no-op lock there is true through 2.10.3 only)
- **Date**: 2026-12-07
- **Deciders**: sankoch maintainers

## Context

Until 2.9.5 every streaming context (DEFLATE, zlib, gzip, LZ4F; encode and decode) took the library
lock at init and released it at finish. The codecs' working state lived in module globals: the
DEFLATE decoder built each dynamic block's Huffman tables into `_huff_*`, and the encoder kept its
LZ77 hash chains (`_lz77_head` / `_lz77_prev`, the window base) and its pending symbols and
frequencies (`_dyn_sym_buf`, `_dyn_lit_freq`, ...) there between calls. Holding the lock was what kept
two contexts from sharing those tables. The cost (the 2.8.6 closeout's C-11):

- RFC 7692 (`permessage-deflate`, 2.7.9) needs a connection's encoder and decoder open together; on
  one thread the second init deadlocked, and a process served one compressed connection at a time.
  On AGNOS, where the lock is a no-op, two open contexts silently shared the tables.
- The decoder wrote into the caller's `dst` and its output only grew, so a long-lived connection's
  decoder needed a buffer for everything it would ever decode; mela (2026-10-28) wants to inflate a
  tens-of-MB gzip bundle a chunk at a time into a fixed buffer, with gzip's envelope checked.
- Every init took its context from the bump arena, which never frees (INFO-D's remaining half,
  measured at 2.8.8: 65,728 B kept per `zlib_enc_init`).
- The streaming decoder decoded every symbol through a 4-byte bridge buffer and `_huff_decode`, none
  of 2.9.0's inflate loop.

## Decision

**A streaming context owns all the state that outlives a call; every streaming call that reaches
shared code (init, write, flush, reset) takes the lock for that call only, and the calls that touch
only the context (drain, finish) take none; every streaming family has an init that takes a caller
allocator; the DEFLATE / zlib / gzip decoders gain a drain mode over a fixed ring; and the streaming
decoder runs 2.9.0's fast loop.**

- **What a context owns** (allocated at init, from its allocator):
  - DEFLATE decoder: its Huffman tables (litlen, distance, code-length: fast tables, lengths, canonical
    codes; 18,112 B) and the dynamic-header workspaces (4,824 B); the counts and the "fixed tables
    built" flag as ctx slots.
  - DEFLATE encoder: its LZ77 hash head and chain (256 KiB each), window base and high-water mark,
    chain depth, its symbol buffer (128 KiB) and literal / distance frequencies, beside the 64 KiB
    window and bit writer it always owned: about 0.7 MB per encoder context. (zlib's default is about
    256 KB; halving the chains to 32-bit entries is roadmapped, not part of this decision.)
  - zlib / gzip wrappers own their checksum state as before.
- **What stays global**: everything a call builds and finishes using before it returns (the encoder's
  optimal-tree and cost scratch, the dynamic-header builder workspace, the fixed and length / distance
  lookup tables, the CRC / Adler tables, `_huff_rev`). They are shared, read-only between calls or
  rebuilt within one.
- **How the shared code reaches a context's state**: each call, under the lock, points the module
  globals at the context's storage on entry and puts the previous values back on exit (`_ddec_enter` /
  `_ddec_leave`, `_denc_enter` / `_denc_leave`), through one exit path per public function. The batch
  paths and every helper keep reading the globals, so no hot loop gains a parameter and batch output
  is unchanged. One call at a time runs under the lock, so one save area per family suffices.
- **The lock**: held for the length of a call. A connection's encoder and decoder can be open on one
  thread; any number of contexts interleave; an abandoned context holds nothing. Two threads must not
  drive the same context at once (as with zlib).
- **Memory**: the rule for every streaming family is "the context and every buffer it holds come
  from one allocator, chosen at init". `*_init_via(a, ...)` takes it (`lib/alloc` `alloc_via`: an
  arena from `arena_new`, which `arena_reset` really reuses; 0 is the bump arena); the plain inits are
  `_via(0, ...)`. Base inits get `_via` forms (`deflate_enc_init_via`, `deflate_dec_init_via`, the zlib
  and gzip pairs, `lz4f_enc_init_via` / `lz4f_dec_init_via`, and the `stream_*` dispatch's three); the
  drain inits take `a` directly. The tar cursor is not a streaming context and keeps the process heap
  (its helpers allocate names and a ledger; roadmap 2.9.13). The
  dictionary, ratio-capped and output-capped variants stay on the bump arena (one-shot uses; a `_via`
  for each would double the surface for no consumer). There is no public free: on a bump allocator a
  free could only be a no-op that reads like a reclaim (the 2.7.7 zip precedent).
- **The plain inits recycle inside sankoch.** A context from the bump arena gives its large blocks
  back at finish (the encoder's window, hash head and chain, symbol buffer and frequencies; the
  decoder's table block; a drain ring once its last byte is drained) to a pool the next plain init
  takes them from, warm and (for the encoder) uncleared, its epoch carried on. The small context
  itself is never reused, so a second finish, a write after finish, `produced` and a last drain read a
  closed context, not another one's. Without this every plain init would keep its own tables for good
  (0.7 MB an encoder, 23 KB a decoder, where 2.9.4's shared tables kept 64 KiB and 192 B): measured,
  a `zlib_enc_init` → finish cycle keeps 240 B (2.9.4: 65,728), a zlib decoder 408 B (312). The pools
  are lazy globals over arena memory: the deflate reset hook empties them and advances a generation,
  and a context from an older generation drops its blocks. A caller allocator's contexts never pool.
- **Drain mode** (`deflate_dec_init_drain(a)`, `zlib_dec_init_drain(a)`, `gzip_dec_init_drain(a)`):
  the decoder writes into its own 96 KiB ring (32 KiB of history + 64 KiB for output not yet drained),
  sliding the history to the front when it fills. `*_dec_write` consumes input until the ring holds 64
  KiB of undrained output, then returns what it consumed (possibly less than given); `*_dec_drain(ctx,
  out, cap)` copies out what is new and frees the room. Output totals, `ISIZE`, the checksums and the
  ratio / output caps count the whole stream (a `total` beside the ring position), not the ring. gzip
  members, CRC-32 and ISIZE, and zlib's Adler-32, are checked on the drained stream exactly as on the
  linear one. The linear mode (`*_dec_init(dst, dst_cap)`) is unchanged.
- **The streaming decoder's speed**: a Huffman block body runs `_inflate_fast` (2.9.0) whenever 16
  input bytes remain, from the context's bit accumulator, and hands back at a symbol boundary; the
  per-symbol states finish what it leaves. `_inflate_fast`'s output-limit compares move ahead of the
  consume they guarded (a short literal stops at the limit, anything else when 258 bytes would pass
  it), so reaching the limit stops it between symbols instead of failing: a ring that fills is
  drained and the decode goes on, and a real limit is named by the per-symbol states (streaming) or
  the careful loop (batch). The bytes the fast loop has read ahead into the accumulator (up to 7)
  are a stored block's first bytes, or the zlib / gzip trailer, so the stored copy and the
  wrappers' rewind take them from there.

## Consequences

- **Positive** — C-11 closed: duplex RFC 7692 on one thread, any number of connections, and AGNOS
  correct with a no-op lock. Per-connection memory is the caller's to reuse (an arena per connection,
  reset on close). mela can inflate a bundle of any size through 96 KiB. Streaming inflate runs the
  batch loop.
- **Negative** — each open encoder context costs about 0.7 MB instead of sharing one set of tables,
  and each decoder about 23 KB (plus 96 KiB in drain mode); finished plain contexts recycle theirs. Every streaming call pays the swap (about 30
  stores) and a lock round trip, which a context that held the lock did not. (A soft limit checked at
  each refill was the first design; it cost batch inflate 1.7 % of its instructions, because a refill
  runs nearly every step. Moving the existing compares costs nothing: batch's count is unchanged.)
- **Neutral** — the "a streaming context holds the lock from init to finish" invariant in CLAUDE.md
  is replaced; finish still closes a context once, and a write after finish is still refused.

## Alternatives considered

- **Thread the context through every helper** (tables as parameters). The honest version of the
  swap, and the one that would be chosen with no history. Lost: it rewrites the Huffman builders, the
  LZ77 walk (shaped around cyrius's five registers, architecture 007) and the encoder's emitters, and
  adds parameters to hot loops; the swap reaches the same state with no hot-loop change.
- **Keep one shared table set and save / restore it when another context calls.** Lost: copying the
  encoder's 512 KiB of chains per switch makes interleaved connections slower than serial ones.
- **Rebuild the encoder's hash chains from the window at each call.** Lost: 32 Ki inserts per call
  dominates small messages, RFC 7692's common case.
- **A `*_close` / `*_free`.** Lost: on the bump arena it cannot free; the allocator choice can, and
  for the plain inits finish already returns the blocks to sankoch's own pool.
- **Recycle the whole context at finish.** Lost: a second finish or a write after finish would then
  read whichever context had been handed the memory since, breaking 2.8.6's finish-once guarantee;
  pooling only the large blocks keeps the closed context readable.
- **A sink callback instead of drain.** Lost for now: a pull API composes with the existing write
  loop and the wrappers' envelope states without a callback type in the public API.

## References

- `src/deflate.cyr` (`_ddec_enter` / `_ddec_leave`, `_denc_enter` / `_denc_leave`, the drain mode,
  the fast-path hand-off), `src/zlib.cyr`, `src/gzip.cyr`, `src/lz4.cyr`, `src/runtime.cyr`
  (`_sankoch_alloc_via`).
- The 2.8.6 closeout's C-11; INFO-D; mela's filing (`docs/development/issues/archived/2026-10-28-...`).
- RFC 7692 § 7.2 (context takeover); the 2.7.7 zip reader / writer `_via` precedent.
