# 008 — A streaming call runs on its context's state through the module globals

Since 2.9.5 ([ADR 0008](../adr/0008-per-context-streaming-state.md)) a streaming DEFLATE context owns
the state that outlives a call, but the code that uses it (the Huffman builders, the LZ77 walk, the
block emitters, `_inflate_fast`) reads module globals, as the batch paths do. Each streaming call bridges
the two under the lock: it points the globals at the context's storage on entry and puts the previous
values back on its one exit path. Read this before adding a global the streaming paths touch, or a
return to a function between an enter and its leave.

## The two swaps

- **Decoder** (`_ddec_enter` / `_ddec_leave`, `src/deflate.cyr`): the litlen, distance and code-length
  tables (`_huff_litlen_fast` / `_lens` / `_codes` / `_count`, the same for `_huff_dist_*` and
  `_huff_cl_*`), `_huff_tables_allocd`, `_huff_fixed_built`, and the dynamic header's workspaces
  `_ddec_cl_lens` / `_ddec_all_lens`. The pointers go to the context's table block (`ctx + 192`,
  `DDEC_TBL_SIZE`); the counts and the fixed flag live in ctx slots (+200..+224) and are stored back on
  leave. Entered around the state machine in `deflate_dec_write` and around the fixed-table build in
  `_ddec_new`.
- **Encoder** (`_denc_enter` / `_denc_leave`): the LZ77 head and chain (`_lz77_head`, `_lz77_prev`), the
  window base and high-water mark, the chain depth, the pending symbols and their count, and the literal
  and distance frequencies. `_denc_call` enters around every write, flush, reset and finish.

The save area is one fixed array per family (`_ddec_sv`, `_denc_sv`): one call at a time runs under the
lock, so one suffices. That holds on AGNOS too since 2.10.4: through 2.10.3 the lock took no mutex
there, and two threads in the codecs shared one save area (AGNOS 1.58.0 with cyrius 6.8.1).

## The rules

1. **A global that holds streaming state between calls joins the swap**, with its slot in the context
   and in the save area, or the state is shared by every open context again (2.9.4's bug, which the lock
   used to hide). A global a call builds and finishes using before it returns (the encoder's tree and
   cost scratch, the fixed and length / distance lookup tables, the CRC / Adler tables) stays shared.
2. **No return between an enter and its leave.** The public functions call an `_inner` body and leave
   after it, whatever it returned; an early return would leave the globals pointing at a context, and
   the next batch call would build its tables into it.
3. **Batch paths never enter.** They keep their own lazily built tables, reset by the
   `_<module>_reset_tables` hooks (architecture 003); a context's tables are its allocator's.
4. **The decoder's fast phase reads ahead.** `_inflate_fast` leaves up to 7 whole bytes in the
   accumulator (`ctx + 32` / `+ 40`), not the per-symbol path's at most 2. The stored-block copy takes
   them first, and the write that reaches the stream's end gives back `bits >> 3` bytes, so its count
   ends at the stream's last byte (`_ddec_done`, 2.9.19, audit A1-10; through 2.9.18 the zlib / gzip
   wrappers rewound by them, and a raw caller could not find the end). The bytes given back must have
   come from the current write, and two stops keep that true. A state that stops for input stops
   only when it needs more bits than it holds, so the next write's first step consumes more than were
   carried in. A drain-mode stop on a full ring (`DECODE_SYM`'s room check,
   `STORED_DATA` out of room) gives back every byte of its own input still held, the partly read one
   included, and records in `ctx + 288` how many bits of that byte were decoded; the next write drops
   them from its first byte (`_ddec_give_back`, 2.9.16). Through 2.9.15 that stop kept what it held,
   the next write could finish from it alone, and the rewind went before that write's input (audit
   A1-1); a give-back larger than the write is refused (`CORRUPT_DATA`) instead of reading before it.
5. **Bump-arena contexts pool their large blocks at close** (`_ddec_recycle`, `_denc_recycle`): the
   decoder's table block at finish and its drain ring once the last byte is drained; the encoder's
   window, head, chain, symbol buffer, frequencies and bit writer whenever a call leaves it closed. A
   pooled encoder set keeps its high-water mark (in the window's first slots, with the links), so
   the next context continues the epoch instead of clearing 512 KiB; stale entries are only ever
   below the new base or ahead of the cursor, and the finder rejects both, so reuse cannot change
   output. The pools (`_ddec_tbl_pool`, `_ddec_ring_pool`, `_denc_pool`) are lazy globals over arena
   memory: `_deflate_reset_tables` empties them and advances `_deflate_pool_gen`, and a context whose
   recorded generation is older drops its blocks instead of pooling them. Never pool the context
   itself, and never pool a caller allocator's blocks.
6. **A gzip member's history starts at the member.** `deflate_dec_reset` keeps the output position
   (members append) and records the member's start as a stream total (`ctx + 296`); both distance
   checks (the fast phase's, through the `dst` it is given, and `DIST_EXTRA`'s) are against the
   member's output only (`_ddec_floor`, 2.9.19, audit A1-4), which a slid drain ring may hold none
   of before its base.
