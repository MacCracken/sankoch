# 010 — DEFLATE stored blocks and the compress bound

Since 2.9.19 (audit A2-2) every DEFLATE encoder writes a block stored (RFC 1951 BTYPE 00) when that is
smaller than its fixed or dynamic codes, and `deflate_compress_bound(n)` (`n + n/2048 + 16`; zlib's and
gzip's add their wrappers) is the most any of them writes. The bound holds because of four facts that
live in different functions. Read this before changing `DYN_SYM_MAX`, the streaming window
(`DENC_WINDOW_CAP`, `DENC_SLIDE_RETAIN`, `DENC_LOOKAHEAD`), the batch chunk (`DEFLATE_BLOCK_SIZE`), the
fixed path's blocking, or how a block is priced.

## 1. Every block is priced against stored blocks of its bytes

A block is a buffer of at most `DYN_SYM_MAX` (16,384) symbol slots: a literal is one slot, a
length-distance pair two. `_dyn_flush_subblock` (levels 4-9) and `_fix_flush_subblock` (levels 1-3)
compare the block's exact bits (3 header bits, its codes, its extra bits) with `_deflate_stored_bits`
(3 header bits, the pad to a byte, LEN / NLEN, 8 bits a byte; one stored block per 65,535 bytes) and
write the smaller, when the bytes are at hand (`raw` non-zero). So a block whose bytes are at hand is
at most its bytes plus 42 bits.

The levels 1-3 test skips its walk of the symbols when `2 * slots <= bytes + 5`: a fixed code is at most
16 bits a slot (9 a literal; a length code with its extra bits 13 and a distance 18, so 31 a pair) and
the header and EOB 10 bits, so fixed is then smaller than any stored form. Text never walks.

## 2. A block of 31,740 bytes or more always codes smaller than stored

With fixed codes a full buffer costs at most 15.5 bits a slot, 253,916 bits for 16,381 slots (the
dynamic choice is only ever smaller). A block covering B bytes is stored in 8B + 35 bits or more, so
from B = 31,740 the coded form is smaller whatever the symbols. Raising `DYN_SYM_MAX` moves this line.

## 3. The streaming window keeps a block's bytes while it spans 32,510 or fewer

A streaming encoder reads a stored block's bytes back from its window. `ctx + 80` is the window offset
of the pending block's first byte; a slide (`DENC_WINDOW_CAP` reached: the last `DENC_SLIDE_RETAIN`
bytes kept) moves it with the window, and when the slide drops it, sets -1 (`raw` 0: not at hand). A
slide happens with the parse at least `wptr - DENC_LOOKAHEAD`, so a block spanning 32,768 - 258 =
32,510 bytes or fewer is always still in the window. With fact 2, a block that loses its bytes never
needed them. The margin is 770 bytes: a retention under 31,740 + 258 = 31,998 bytes breaks this.

## 4. How many blocks there are

A block other than a chunk's last is written only with `DYN_SYM_MAX - 3` slots or more, and every slot
covers a byte or more (a pair covers 3 or more), so it covers 16,381 bytes or more. Batch input is cut
into 1 MiB chunks (`DEFLATE_BLOCK_SIZE`), each ending a block, and an empty final block may close the
stream; a stream (no `deflate_enc_flush`) ends one block at finish. So for n bytes there are at most
n/16,381 + n/1,048,576 + 2 blocks, each at most 42 bits over its bytes, and with the final byte's pad
the output is under n + n/3,073 + 14 bytes, which `n + (n >> 11) + 16` covers for every n. Each
`deflate_enc_flush` adds a block and the 00 00 FF FF marker: up to 11 bytes more, outside the bound.

The levels 1-3 paths write a block per buffer (2.9.19; through 2.9.18 one fixed block carried a whole
chunk, or a whole stream, which a stored block could not interrupt). Their lazy parse (levels 2-3, batch
only) may end a buffer with a match pending at `sp - 1`: that buffer's bytes end at `sp - 1`, and the
next starts there.

Held by `tests/tcyr/deflate_paths.tcyr` T17 (every level, batch and streamed, random, 9-bit-literal,
text, zeros and alternating input up to a chunk and 300 bytes: each output within the bound, the same
bytes written into exactly the bound flush against a guard page) and T18 (exact capacity, every
encoder), and `fuzz/fuzz_deflate.fcyr`'s dictionary streams.
