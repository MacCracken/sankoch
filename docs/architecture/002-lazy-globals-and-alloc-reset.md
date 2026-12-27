# 002 — Every lazy global is an arena pointer, and `alloc_reset()` invalidates all of them

Non-obvious constraint a reader cannot derive from either API: sankoch memoizes
its tables as raw pointers into the stdlib bump arena, and the stdlib's
`alloc_reset()` rewinds that arena without any notification. This note records
why that combination is a memory-safety problem rather than a caching one, and
what 2.7.10 does about it.

## The shape

Nearly every table in this library is built once and remembered:

```
var crc32_table = 0;
fn crc32_init_table(): i64 {
    if (crc32_table == 0) { crc32_table = _sankoch_alloc(16384); }
    ...
}
```

`_sankoch_reset_tables()` lists them: the CRC-32 slice table, the Huffman
literal/distance/code-length tables, the fixed-tree caches, the LZ77 and LZ4
hash tables, the zstd encoder's context pools — around twenty pointers. Until
2.8.6, `_sankoch_mtx`, the library-wide mutex, was allocated the same way by
`mutex_new()`; it is a BSS cell now (below).

All of them live in the bump arena. `alloc_reset()` rewinds that arena to its
first chunk. **It does not, and cannot, tell sankoch.** So after a reset every
one of those pointers is dangling *while still being non-zero* — which is
exactly the condition the `if (ptr == 0)` guards test. The guards conclude
"already built" and the library proceeds to read and write through memory a
different owner now holds.

## What it cost, measured

Against 2.7.9, at this library's own boundary:

- A caller that allocated 32 KB after `alloc_reset()` and then made **one
  ordinary `crc32_init_table()` call** had **16,351 of its own bytes
  overwritten** with CRC table data. `crc32_init_table` rebuilt the table on
  every call, so the stale pointer was not merely read — it was the destination
  of a 16 KB write.
- A `zlib_compress` / `zlib_decompress` round-trip after a reset returned
  `clen = -2`, `dlen = -1`, and kept failing on every subsequent call.

The mutex was the worst of the three: `mutex_lock()` on re-owned memory.

chitra found this downstream and filed it as "calling `alloc_reset()` between
decodes breaks the next PNG decode". The decode error was the benign symptom.

## Why detection is exact rather than heuristic

`alloc_reset()` **zeroes the span it rewinds** before handing those addresses
out again — an information-leak mitigation it performs for its own reasons
(memory-reuse disclosure). That is what makes a canary sound here:

- Allocate an 8-byte canary from the arena and stamp it with a magic.
- After a reset, the scrub is *guaranteed* to have zeroed it.
- So `load64(canary) != MAGIC` means the arena was reset, definitively — not
  probably.

Two alternatives were considered and rejected:

- **An `alloc_used()` watermark.** Unsound: a caller can reset and then
  allocate back past the recorded mark before calling sankoch again, and,
  through cyrius 6.7.20, the counter also under-counted on the macOS and Windows
  backends (every allocation past the reserve was a mapping of its own, not
  counted).
- **An explicit `sankoch_reset()` for callers to call after `alloc_reset()`.**
  This is what `_sankoch_reset_tables()` already was, minus the documentation —
  and it has the same failure mode it is meant to fix, because a caller who
  forgets gets the wild write. A library should not require a ritual to be
  memory-safe.

**Residual, stated rather than left implicit:** a caller could reset, take the
canary's address for its own use, and happen to write exactly
`SANKOCH_ARENA_MAGIC` at exactly that offset. That is a 1-in-2⁶⁴ coincidence,
and it is the same bargain every guard value in systems software makes.

## Where the check lives

2.7.10 put it in two places. 2.8.0 widened both and added a third kind of site:

- **`_sankoch_lock()`, on every target.** Every public API entry goes through the
  lock. Before 2.8.0 the guard sat after the AGNOS early return, which made the
  reset dead code on AGNOS. Until 2.8.6 it also had to run *before* taking the
  mutex, because the mutex was itself an arena pointer the guard might drop; that
  made the lock lazily created and droppable, so threads arriving together after a
  detected reset each created one and entered together (audit C-02). Since 2.8.6
  the mutex is an 8-byte BSS cell (zero is unlocked on every `lib/sync.cyr`
  backend) and the guard runs **under** it, so a detected reset drops tables no
  other call is using.
- **Every memoizing public entry reachable without the lock.** That is
  `crc32_init_table()` (chitra re-inits per PNG decode) and, since 2.8.0,
  `crc64_init_table` / `crc64_init`, `crc32_bzip2_init_table`, `lz77_init` and
  the `huff_build_*` family. Before 2.8.0 those overwrote up to 524,288 caller
  bytes after a reset. Since 2.8.6 `lz77_init`, the `huff_build_*` family and
  `huff_compute_lengths` take the lock (which runs the guard) around an `_inner`
  body the codecs call. The checksum entries kept a guard of their own, unlocked,
  until 2.9.16, which broke the claim above: a guard that detects a reset drops
  every table, and one run without the lock dropped tables a locked call on
  another thread was building (audit A10-1, a SIGSEGV in 3 of 3 runs). Since
  2.9.16 every public checksum entry takes the lock around an `_inner` body, and
  the codecs call the `_inner` forms and the `_build` builders; a read entry skips
  the lock only when `_sankoch_arena_quiet()` (read-only: the canary armed, intact,
  not stranded, then a barrier on every architecture but x86_64; through 2.10.4 on
  aarch64 alone) finds nothing for the guard to do and
  its table is already published, so the reset path runs only under the lock. The
  builders publish a finished table last (CRC-64 and CRC-32/BZIP2 did not until
  2.9.16, A10-2), and `_sankoch_arm_canary` stores the magic before it publishes
  the canary.
- **The stranded-canary predicate (2.8.0).** `alloc_reset()` zeroes only the
  first chunk. A canary placed in a later chunk (because the caller filled the
  first one before sankoch's first call) is treated as reset once the bump
  pointer is back in the first chunk. `arena_reset.tcyr` pins both directions.
  On macOS and Windows the region is the reserve (2.9.4, C-42): a canary past it
  (a spill chunk since cyrius 6.7.21, a mapping of its own before) is treated as
  reset once the reserve's bump pointer is below where it stood at the arm.
  Either way what lies past the region is never re-issued, so tables there stay
  sankoch's until the reset is seen.

When the guard fires it drops every memoized pointer and re-arms the canary, so
the ordinary lazy-init guards rebuild from scratch on the next use. The drop goes
through `_sankoch_reset_tables()`, which since 2.8.0 is the **bundle's**
dispatcher; see [003](003-per-profile-reset-dispatch.md). A canary whose 8-byte
alloc fails no longer disarms detection: the next guard treats the unarmed epoch
as a reset.

## In the poison mode the count decides, not the canary (2.10.6)

With `CYRIUS_POISON` (`cyrius fuzz --poison`, `CYRIUS_POISON=1 cyrius test`) `lib/poison.cyr` counts the resets:
`_poison_gen` moves at every `alloc_reset()`. From cyrius 6.8.5 on that mode closes the pages a reset leaves
behind, so that a stale pointer faults where it is used. The canary is such a pointer. Measured with 2.10.5 and a
reset that closes its pages: the next `crc32()` ends the program with SIGSEGV.

So under the flag the guard keeps the count beside the canary (`_sankoch_canary_gen`), and both readers,
`_sankoch_arena_guard` and `_sankoch_arena_quiet`, look at the canary only while the two counts agree. The guard puts
0 in the canary before the arm stores the new count, and the arm publishes the new canary after it; the unlocked
reader takes the count first, then the canary. In the other order a reader could take the old canary, find the new
count another thread's guard had just stored, and read the closed page: a first version did, in every run of a
program whose three threads met 1,000 resets with a `crc32()` each.

Every line of it is under `#ifdef CYRIUS_POISON`: a build without the flag is the same, byte for byte. A reset that
a stranded canary cannot show (the heap refilled past where it was armed) stays unseen in such a build, and is
safe; the count shows it. `poison_forget_all()` moves the count without a reset, and costs a rebuild of the tables.
`arena_reset.tcyr` holds the rows, and a CI step runs it with the flag.

## A caller's allocation scope is a reset nothing can see (2.10.3)

cyrius 6.7.19's `alloc_push(al)` routes every `alloc()` to a caller's Allocator until
`alloc_pop()`; the guide's loop is `reset_via(step); alloc_push(step); calls; alloc_pop()`.
A table first built inside a scope was the scope's, and the next step's `reset_via` gave its
memory to another owner. The guard cannot catch that: a scope's reset scrubs nothing and leaves
the heap pointer where it was. Measured on 2.10.2 (cyrius 6.8.0): `crc32()` of 4,096 bytes
answered 4294967295 for 1388659260 from the second step on, returned as success;
`xz_compress` wrote 639,818 bytes over the caller's live block in two steps; a gzip stream
through a context crashed.

So nothing the library keeps comes from a scope. The rule, by who owns the block:

- **Memoized** (a table, a workspace, the canary): `_sankoch_alloc(n)`, which takes
  `_alloc_unscoped`, the process heap whatever scope is open.
- **The caller's** (a context and its blocks, a cursor, a checksum state): `_sankoch_alloc_via(a, n)`,
  which for `a == 0` is a plain `alloc()` and so follows the scope. The caller's step contains it.
- **A context's, taken after its open and kept** (a buffer or a ledger that grows, a ZIP writer's
  member records, names and streamed encoder): `_sankoch_alloc_own(own, n)`. The context records at
  open where it lives (`_sankoch_owner`: the caller's allocator, the process heap, or the scope then
  open), and these blocks come from there whatever scope is open when they are taken.
- **Pooled** (a plain streaming context's large blocks, handed on at finish): a context opened
  while a scope routes takes pool generation -1 (`_deflate_ctx_gen`), so it borrows no block
  from the pools and gives none back.

The fourth rule is for a context opened before the step loop and fed inside it. A stdlib `Vec` grown
that way moves into the scope and dangles, and its caller can see it grow; a caller cannot see a tar
cursor's symlink ledger grow. On 2.10.2 a ZIP writer fed a member a step finished with success and a
directory of wrong names, and a tar cursor walked an entry a step returned a path through a symlink
its ledger had lost (or never came back). A scope that has closed since the open gives way to the
process heap: its memory may still be the caller's, its Allocator need not be. An in-memory cursor's
per-entry strings are the step's: nothing reads them after it. `tests/tcyr/alloc_scope.tcyr` holds the
rules for every codec, the streaming contexts and the containers.

## Consequence for anyone adding a lazy global

Follow the registration rule in [003](003-per-profile-reset-dispatch.md): zero it
in its module's `_<module>_reset_tables`, make sure that reset is called from
`lib.cyr` and from every `src/reset_<profile>.cyr` whose profile lists the module,
and add it to the `arena_reset.tcyr` inventory cell. That reset is the recovery
path, not test scaffolding, and a pointer missing from it survives a reset it
should not have survived. 2.7.10's single list missed xz BT4 and zstd tables
(229,370 caller words overwritten, measured on 2.7.15 sources). The pattern to be
suspicious of is any `if (ptr == 0)` guard over an arena allocation: correct
before 2.7.10 only by accident, correct after it only because something zeroes
the pointer first.

## See also

- `tests/tcyr/arena_reset.tcyr` — the regression cells, all of which fail
  against 2.7.9.
- `tests/tcyr/alloc_scope.tcyr` — the allocation-scope cells (2.10.3).
- `src/runtime.cyr` — `_sankoch_arena_guard`, the canary, and the reasoning at
  the point of use.
- [003](003-per-profile-reset-dispatch.md) — the per-bundle dispatcher and the registration rule.
- CHANGELOG 2.7.10, 2.8.0, 2.10.3, 2.10.6.
