# 0011 — The tar cursor walks a .tar.gz through a drain decoder, pulling from compressed bytes in memory; every cursor takes a caller allocator

- **Status**: Accepted
- **Date**: 2026-12-08
- **Deciders**: sankoch maintainers

## Context

Through 2.9.12 the tar cursor (`src/tar.cyr`, the parser takumi and agnova extract with) had one shape:
`tar_open_auto` sniffed the envelope, decompressed the whole archive into one buffer grown by
doubling, and `tar_open` walked that buffer, handing out each file's data in place (`tar_data`). Its
memory was the archive's decompressed size plus a copy of every name, all from the process heap:

- It was the last allocating object without a caller allocator. 2.9.5 gave every streaming family a
  `_via(a, ...)` init (ADR 0008); a consumer that frees per request could not do the same with the
  cursor, its ledger or its names.
- mela (the archived 2026-10-28 filing) holds a tens-of-MB `.tar.gz` bundle in memory and wants to walk
  it without its decompressed form: it built its own walker over 2.9.5's drain decoder
  (`gzip_dec_init_drain`, a 96 KiB ring), duplicating the header checksum, PAX / GNU long names and
  the path guards the cursor already enforces.
- zstd, xz and bzip2 have no streaming decoder in sankoch. gzip has the drain mode.

## Decision

**Two additions, the existing cursor unchanged for its consumers: `_via(a, ...)` forms of the open
calls, and a second cursor kind, `tar_open_gzip(src, len, max_total)`, that inflates a gzip archive
held in memory a block at a time through a drain decoder and is walked by the same `tar_next` and
accessors.**

- **In scope**:
  - `tar_open_via(a, buf, len)` and `tar_open_auto_via(a, archive, len)`: the cursor, the symlink
    ledger, every copied name and (auto) the decompressed archive from allocator `a`, so `reset_via(a)`
    takes it all back. `tar_open` / `tar_open_auto` are the `a = 0` forms (the bump arena), as before.
  - `tar_open_gzip(src, src_len, max_total)` / `tar_open_gzip_via(a, ...)`. The cursor **pulls**: it
    keeps (src, src_len) and a position, and feeds the decoder more input only when the ring is empty.
    `max_total` (<= 0: `TAR_MAX_OUT`) bounds the decompressed bytes, so a decompression bomb's work.
  - `tar_read(cur, out, cap)`: the current file's data from where the last read stopped, on **every**
    cursor (on an in-memory cursor a copy out of `tar_data`), so one loop serves both. A gzip cursor's
    `tar_data` is 0. Data not read is skipped by the next `tar_next`.
  - Lifetimes on a gzip cursor: an entry's strings (path, link, PAX values, GNU long names) live until
    the next `tar_next`, in a per-entry area that is reused; a global PAX ('g') value reuses its buffer.
    The in-memory cursor keeps every entry's strings, as it always has.
  - Bounds on a gzip cursor: one entry's PAX / GNU records total at most 1 MiB (`TOO_LARGE` past it);
    the record scratch grows by doubling. Memory is the ring, the cursor's buffers, those records and
    the symlink ledger (16 to 32 bytes a symlink), whatever the archive's size: 38,656 heap bytes walk
    one small entry or 33.5 MiB of tar (`tar.tcyr` T7), with the decoder's ring and tables reused from
    the pools; from an arena, 159,880 bytes.
  - Verification: gzip's CRC-32 and ISIZE are checked when each member's trailer arrives; `tar_next`
    returning 0 has read the stream to its end and finished the decoder, so the whole stream is
    verified. Bytes read before that are not, and a consumer that must not act on unverified bytes
    walks twice (check, then write), as mela's validate-then-write already does.
  - Errors on a gzip cursor are sticky (its stream position is no longer known); the first finishes the
    decoder and empties its ring so a heap decoder goes back to the pools.
  - The two cursors agree entry for entry and byte for byte (`tar.tcyr`, `fuzz_tar`, and
    `scripts/tar-smoke.sh` on GNU tar's ustar, pax and gnu archives). They differ only where the
    stream cannot look ahead or holds less: a file whose data runs past the archive is `TRUNCATED`
    at its header in memory and at the read on the stream, and a record over 1 MiB is `TRUNCATED` in
    memory (it is not all there) and `TOO_LARGE` on the stream.
- **Out of scope**:
  - xz, bzip2 and zstd archives: they still go through `tar_open_auto`, whole. A streaming decoder for
    any of them would take a roadmap slot when a consumer asks; the cursor's pull seam (`_star_pull`)
    is the one place a second decoder would plug in.
  - Push-fed input (a socket, a file read in pieces): the compressed archive is in memory. mela holds
    it so; a push API would take a slot when a consumer asks.
  - Hard links, devices and FIFOs: still `UNSUPPORTED`, on both cursors.

## Consequences

- **Positive**: a `.tar.gz` of any size walks in a fixed few hundred KiB, and on the bench faster than
  inflating it whole (8 MiB of records: 27.1 against 44.5 ms; random: 69.4 against 83.8 ms). Measured,
  not profiled: the likely reason is that the whole-archive path writes 8 MiB and reads it back, where
  the drain's working set is a 96 KiB ring and the caller's buffer. Consumers that free per request
  get the cursor from their allocator. mela can drop its walker for the library's, guards included.
  The cursor got its first suite of its own (`tar.tcyr`, 180 assertions) and a fuzzer (`fuzz_tar`).
- **Negative**: the cursor is 256 B (128 through 2.9.12). Two walk paths share `_star_entry` but not
  the block loop, so a new header rule lands twice (the lockstep fuzzer and T1-T6 are what keep them
  equal). On a gzip cursor a path is gone at the next `tar_next`, which a consumer that collects paths
  must copy.
- **Neutral**: `tar_open_auto`'s behaviour, its allocation pattern and its `tar_data` contract are
  unchanged; takumi and agnova need nothing.

## Alternatives considered

- **Push-fed (`tar_feed(cur, bytes, n)` returning entries as they complete)**: lets a consumer stream a
  file off disk, but turns the cursor into a resumable state machine across every header, record and
  data boundary, for no consumer that has asked; mela holds the archive in memory. Pulling keeps the
  walk a loop.
- **A callback per entry**: inverts control for every consumer, and takumi / agnova's loops are pulls.
- **Keeping every string on the gzip cursor too**: memory would grow with the number of entries (and
  without bound on a stream of PAX 'g' records), which is the thing the cursor exists to avoid.
- **Checking the CRC before handing out data**: needs the decompressed archive, which is what this
  avoids; the two-walk pattern gives the same guarantee to the consumers that need it.

## Amendment (2.9.18)

- A global PAX record keeps no strings: a global `path`, `linkpath` or `size` refuses the next entry
  ([ADR 0014](0014-tar-pax-global-records.md)), so "a global PAX value reuses its buffer" above no
  longer applies; any other global key is read past.
- The walk of one small entry takes 38,640 heap bytes (38,664 since 2.10.0, whose sparse flag and case rule add 24 to the cursor's records) (the symlink ledger's seed, 2.9.18's audit
  A7-3; `tar.tcyr` T7 prints it). A walk that stops before its end calls `tar_close`, which gives the
  decoder's ring and tables back to the pools as the end or an error does (audit A7-18); an open that
  fails after making its decoder gives it back too.
- The two cursors' one difference covers a GNU dumpdir (`D`) whose data runs past the archive, as it
  covers a file's: `TRUNCATED` at its header in memory, at the skip on the stream.

## References

- `src/tar.cyr` (the header's *Memory* and *A gzip archive of any size* sections; `_star_pull`,
  `_star_next_gzip`), `tests/tcyr/tar.tcyr`, `fuzz/fuzz_tar.fcyr`, `scripts/tar-smoke.sh`.
- ADR 0008 (drain mode, `_via`); `docs/development/issues/archived/2026-10-28-gzip-has-no-output-override-and-no-bounded-memory-inflate.md`.
- POSIX.1-2001 pax / ustar; GNU tar's 'L' / 'K' long names.
