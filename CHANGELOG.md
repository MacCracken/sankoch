# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [2.10.8] — 2027-01-01

**sankoch on cyrius 6.8.8, whose compiler can make an optimized build.** No API, output or verdict changes: every encoder
writes the bytes it wrote, and every decoder takes and refuses what it did. The same work takes 35 to 48 % fewer instructions
than with 2.10.7 on its pin, and 55 to 76 % fewer in an optimized build. The floor is still cyrius 6.7.19.

### Changed

- **A program can have sankoch optimized** (cyrius 6.8.8; x86_64 Linux, Intel macOS, AGNOS). sankoch is compiled into the
  program that includes it, so the switch is the program's own: `cyrius build --release`, `CYRIUS_RELEASE=1`, or
  `release = true` under `[build]` in its manifest. Nothing in sankoch has to be set. Every other target takes the switch
  and gives the plain build.
- **What it gives.** Instructions of one call, and its speed in MB/s, on 1.3 MB of source text. The levels left out here,
  the small inputs and the reference tools are in `docs/benchmarks/2027-01-01-2.10.8.md`.

  | compress | 2.10.7, cyrius 6.8.6 | 2.10.8 | 2.10.8, optimized |
  |---|---:|---:|---:|
  | LZ4 frame | 203 M · 137 | 112 M · 215 | 63.2 M · 296 |
  | gzip, level 6 | 425 M · 57.1 | 241 M · 70.8 | 141 M · 79.3 |
  | xz | 19,137 M · 1.47 | 12,381 M · 1.90 | 7,184 M · 2.72 |
  | bzip2 | 6,644 M · 2.33 | 3,441 M · 3.45 | 1,567 M · 5.40 |
  | zstd, level 3 | 1,625 M · 15.3 | 907 M · 21.1 | 576 M · 24.4 |
  | Brotli, quality 6 | 1,579 M · 14.7 | 966 M · 19.5 | 551 M · 22.5 |

  | decompress | 2.10.7, cyrius 6.8.6 | 2.10.8 | 2.10.8, optimized |
  |---|---:|---:|---:|
  | LZ4 frame | 98.2 M · 278 | 56.3 M · 406 | 35.0 M · 542 |
  | gzip, level 6 | 64.6 M · 416 | 39.6 M · 496 | 28.8 M · 512 |
  | xz | 466 M · 48.4 | 273 M · 58.7 | 166 M · 67.1 |
  | bzip2 | 537 M · 44.6 | 301 M · 53.8 | 200 M · 58.6 |
  | zstd, level 3 | 250 M · 130 | 156 M · 151 | 106 M · 220 |
  | Brotli, quality 6 | 80.7 M · 323 | 47.5 M · 394 | 34.2 M · 507 |

  The three builds ran in turns, each run pinned to one Zen 5 core, on a machine that did other work too.
  The speeds are the best of fifteen runs and can be off by that work. The instructions are the same each time.
  CRC-32 and Adler-32 of a long input gain little: that work is machine code already.
- **Smaller.** A program with `zlib_compress` and `zlib_decompress` in it has 61,976 bytes, and 45,592 optimized. It had
  74,264 with 2.10.7 on its pin.
- **zstd decodes what did not compress, and long runs of one byte, faster.** These went a byte at a time and go through
  `memcpy` and `memset` now. 1 MB of random data takes 1.6 million instructions, and 0.6 in an optimized build. It took 33
  with 2.10.7 on its pin, and 15 with that source on cyrius 6.8.8. 1 MB of zeros takes 1.4 and 0.5; it took 28 and 14.
  `dist/sankoch-zstd.cyr` includes one more file of the standard library for it, `lib/string.cyr`.
- **The cyrius pin is 6.8.8** (from 6.8.6). The move needed no source change.

### Fixed

- **CI can see a vector routine in an image built with `-D SANKOCH_NO_SIMD` again.** That flag is for code that may not
  touch SIMD registers, such as a kernel. From cyrius 6.8.6 on a build leaves dead code out by itself, and in a library
  with no program everything is dead. So in 2.10.7 the step searched an image without sankoch in it, and could not fail. It
  builds with `CYRIUS_DCE=0` now, and the routines that are allowed have to be there. 2.10.7's own source passes it.
- Two tests used memory that was not theirs: `fuzz_deflate` read before its input buffer, and `cost` wrote past a buffer of
  test data. No result was wrong. All 41 suites and all 12 fuzz harnesses pass in cyrius's poison mode now.

### Verification

- **The same bytes.** `programs/output_digest.cyr`, new, prints one line for each encoder and kind of input, 228 of them,
  from every byte the encoder and its decoder gave, damaged streams included. The lines are the same in a plain and in an
  optimized build, on aarch64 and riscv64 under qemu, and with 2.10.7's source on cyrius 6.8.6. CI compares them for all
  four builds of this release.
- **The same answers, call for call.** Every result and every byte of the 13 million calls that the suites and the fuzz
  harnesses make went into one sum for each program. The sums are the same with 2.10.7 on its pin, with this release plain
  and with it optimized. Left out are `arena_reset` and `concurrent_codecs`, whose threads make the order of the calls
  change, and the two `*_raw_include` suites; all four pass.
- **CI runs the 41 suites and the 12 fuzz harnesses in the optimized build too** (`scripts/optimized-gate.sh`). The step is
  red where the switch changes nothing, as with cyrius 6.8.6, and so cannot pass by testing the plain build twice. It was
  also seen red for a failing test and for one changed constant in the zstd encoder.
- 41 suites, 4,507,584 assertions, in both builds. The 41 pass on aarch64 and riscv64 under qemu too. Two assertions are
  new: zstd's raw and RLE runs of 1 to 40 bytes at every alignment, with a look at the bytes around the output. Five
  planted faults turn the second red.
- In both builds: the 63 SIZE rows are the same, the 12 profiles link and run, every asm block is in the binary as it was
  assembled, and `brotli`, `lz4`, `xz`, `zstd`, `bzip2`, GNU `tar` and Python's `zlib` agree with sankoch in the local
  differentials. The ZIP one ran with `bsdunzip` in `unzip`'s place, which fails one of its 23 archives: it takes the one
  with overlapping members, which `unzip` refuses.
- The optimized code for Intel macOS and AGNOS was compiled and not run. No run on other hardware was made for this release.

### Considered and not taken

- **zstd's copies inside a sequence, 8 bytes a step:** 4 to 6 % fewer instructions for a decode of source text, and no time
  gained: 2 to 4 % faster in a plain build, 3 to 5 % slower in an optimized one.

## [2.10.7] — 2026-12-29

**The cyrius pin moves to 6.8.6.** Nothing changes for a program that uses sankoch: no source line, API, output or verdict
did, and each of the 12 bundles differs from 2.10.6's in its version line only. The floor is still cyrius 6.7.19.

### Changed

- **The cyrius pin is 6.8.6** (from 6.8.4). The move needed no source change.

### Fixed

- **CI and the release fail on a compiler warning again.** They build the whole library and look for one, such as cyrius's
  advisory about more than 128 KiB of static data. cyrius 6.8.6 hid it from that step twice. A build leaves dead code out
  by default now, and in a library with no program everything is dead; the step says `CYRIUS_DCE=0` now. And the first
  warning stands behind the `compile … ->` line, where the pattern `^warning` misses it when it is the only one. The build of
  2.10.6's source, looked at the repaired way, has no warning.

### Verification

- **Red first:** with a table of 160 KB planted in `src/types.cyr` the step passed on 6.8.6 with either fault left in, and
  fails now. On 6.8.4 it failed, as it should.
- 41 suites, 4,507,582 assertions, and `arena_reset`'s 173 in the poison mode, all as in 2.10.6. The 63 SIZE rows are the
  same, and the 12 profiles link and run. Speed was not measured again.

## [2.10.6] — 2026-12-26

**sankoch works in cyrius 6.8.5's poison mode.** This is for programs that are built with `CYRIUS_POISON` (`cyrius fuzz
--poison`), call `alloc_reset()` and then call sankoch again. No other program is affected: without the flag the
compiled code is the same, byte for byte, on every target. No API, output or verdict changes.

The cyrius pin moves to 6.8.4. The floor is still 6.7.19.

### Fixed

- **In that mode sankoch no longer reads memory that an `alloc_reset()` has closed.** sankoch keeps its tables in the
  heap, and it learns of a reset from a marker beside them, which the reset clears. From cyrius 6.8.5 on the poison
  mode closes the pages a reset leaves behind, so that a stale pointer faults where it is used. The marker was one: with
  2.10.5 and such a reset, the next `crc32()` ended the program with SIGSEGV. In that mode `lib/poison.cyr` counts the
  resets (since cyrius 6.7.19). sankoch keeps the count beside the marker now, and reads the marker only while the two
  agree.

### Changed

- **In the poison mode a reset is always seen.** Without the flag one kind goes unseen, and is safe: the marker was made
  while the first part of the heap was full, and the program has filled that part again since the reset. A test that
  expects sankoch's tables to stay where they were after such a reset has to say the opposite under the flag.
- `poison_forget_all()` moves the same count. A call of it makes sankoch build its tables again, with the same answers.
- **The cyrius pin is 6.8.4** (from 6.8.1). The move needed no source change, and the bundles came out the same.
- CI builds `arena_reset` with the flag and runs it. All 12 bundles regenerated: their stdlib requirements are
  unchanged, and `core` differs only in its version line.

### Verification

- **Red first.** With 2.10.5's source `arena_reset` ends with SIGSEGV at the first of the new rows. It has 173 assertions
  with the flag, 10 of them new, and 163 without it, as before. Five planted faults each fail it: either reader without
  the count, the count never stored, the tables kept, and the first version below.
- **The order of the reads matters with threads.** A checksum that takes no lock reads the count before the marker. A
  first version read the marker first, and a program whose three threads each called `crc32()` right after a reset
  crashed in 10 of 10 runs of 1,000 resets. `arena_reset` ends with SIGSEGV on that version, in 20 of 20 runs.
- Against a cyrius library whose reset closes its pages (a trial of 6.8.5's), with the flag: every suite but `cost`
  passes, and all 12 fuzz harnesses. `cost` fails with the flag, as it does with 2.10.5's source and the released
  library, for a fault of its own: the test writes its data past the end of a buffer.
- 66 programs (every suite, fuzz harness and driver) built from 2.10.5's source and from this one, without the flag, for
  Linux on x86_64, aarch64 and riscv64, Windows, both macOS, AGNOS and cx: 527 pairs, all identical. One program does not
  build for AGNOS, before or after.
- `arena_reset` and `concurrent_codecs` pass with and without the flag on a Raspberry Pi 4, an Orange Pi RV2, macOS on
  arm64 and x86_64, and Windows.
- 41 suites, 4,507,582 assertions.

## [2.10.5] — 2026-12-23

**sankoch no longer goes silent on an architecture its code does not name, and the cyrius pin moves to 6.8.1.** This is
for programs built for 64-bit RISC-V Linux, which cyrius builds for since 6.8.1. No API, output or verdict changes. On
x86_64, aarch64, Windows, macOS and AGNOS the compiled code is the same, byte for byte.

An `#ifdef` for x86_64 beside one for aarch64 gives every other architecture nothing, and says nothing. sankoch had
thirteen such places. It compiled for riscv64 and its results were right, with two exceptions.

### Fixed

- ⚠ **On riscv64 a checksum call could use a table that another thread had just thrown away.** `crc32`, `crc64` and
  `crc32_bzip2`, and the first two's `_update` calls, skip the lock when their table is ready. That needs a barrier
  between the check and the table on every CPU that may reorder loads, and only aarch64 had one. A thread that called
  one while another handled an `alloc_reset()` could have got a wrong checksum as a success. This was read in the code and
  never seen to happen. The barrier now stands on every architecture but x86_64, which keeps loads in order.
- **The Adler-32 test switch gave wrong checksums where there is no vector kernel.** `_adler32_hw = 1` forces the
  kernel. On riscv64 and cx there is none, and `adler32` summed memory nothing had written. Only a program that sets this
  private switch was affected: the library's own check never turns it on there. It now sums the bytes one at a time.

### Changed

- **The cyrius pin is 6.8.1** (from 6.8.0). The move needed no source change. The floor is still cyrius 6.7.19.
- The other eleven places now say in an `#else` what a further architecture gets: CRC-32 from the slice-by-8 table and
  Adler-32 from the portable core. There is no RISC-V vector or carry-less-multiply path in this release.
- **The tests and fuzz harnesses run on riscv64.** Fourteen lines read "not x86_64" as "aarch64" and used aarch64's
  numbers for `mprotect` and `clock_gettime`. On riscv64 those are other calls: eight suites and eight fuzz harnesses
  crashed, one harness failed, and two suites judged a cost by a clock that was never read. They use x86_64's numbers now,
  which cyrius turns into the target's own.
- All 12 bundles regenerated. Their stdlib requirements are unchanged, and `core` differs only in its version line.

### Verification

- **The barrier** was counted, since no test can see it missing: a program that counts the calls of `atomic_fence` finds 0
  on riscv64 with 2.10.4 and 1 now; aarch64 has 1 and x86_64 0 with both.
- **The switch** is checked by `checksum`, now also where the build holds no kernel. With 2.10.4's source 346 of its 348
  comparisons fail on riscv64 and on cx. A mutant whose byte sum lacks its second sum fails it, and one with the barrier
  on aarch64 alone counts 0 in the program above.
- A program over each of the 12 bundles is identical to 2.10.4's on x86_64 and aarch64 Linux, Windows, both macOS and
  AGNOS (72 pairs), with cyrius 6.8.1 and with 6.7.19. For riscv64 and cx, 11 of the 12 differ, as they should.
- For riscv64, all 41 suites and all 12 fuzz harnesses pass under qemu, and `checksum`, `concurrent_codecs` and
  `arena_reset` on an Orange Pi RV2.
- ⚠ **`bounded_work` fails one row on hardware that is not x86_64**: Brotli at quality 9 on 64 kinds of literals costs 4.1
  times text on the Orange Pi, 3.8 on a Raspberry Pi 4 and 3.7 on an Apple M5 Pro, where 3.5 is allowed (x86_64: 3.0 to
  3.2; under qemu it passes, about 2.8 for riscv64). It is a speed figure, not a wrong answer. On the last two 2.10.4 is
  over too. The limit is unchanged.
- `checksum`, `arena_reset` and `concurrent_codecs` also pass on a Raspberry Pi 4, macOS on arm64 and x86_64, and
  Windows. The two suites and nine fuzz harnesses that map their own guard page pass on the first three and on the Orange
  Pi, and all 53 programs still build for Windows without a warning.
- 41 suites, 4,507,582 assertions. Every CI step passes, run isolated on the 6.8.1 pin. The no-SIMD step was run by
  hand, because it installs a package first: its suite, and its scan for vector routines with a Raspberry Pi's GNU
  assembler. `simd-asm.sh --check` passes the same way.

## [2.10.4] — 2026-12-23

**The library's lock works on AGNOS.** This is for one kind of program: one that calls sankoch from more than one
thread on AGNOS 1.58.0 or later, built with cyrius 6.8.1 or later. Nobody else is affected. On an older AGNOS, or under
an older cyrius, a program's threads run one after the other, and every other target already had the lock. No API,
output or verdict changes, and on every other target the compiled code is the same, byte for byte.

The cyrius pin stays 6.8.0. This release works with it and with 6.8.1.

### Fixed

- ⚠ **Threads on AGNOS no longer write over each other's tables** (HIGH). The codecs keep their tables in globals, and
  one mutex lets a single call use them at a time. Since 2.4.4 sankoch left that mutex out on AGNOS, where a process had
  one thread. AGNOS 1.58.0 has threads, and cyrius 6.8.1 runs them at the same time. Four threads on AGNOS 1.58.2 with
  2.10.3:
  - ⚠ **compressed data was damaged with no error**, seen on one CPU: streams returned as a success that do not decode
    to their input. With the four threads in one format: 95 of 720 Brotli streams, 49 of 1,440 zstd, 8 of 1,440 gzip, 7 of
    1,440 DEFLATE and 6 of 1,440 zlib. With every format in use at once, in the 10 of 16 runs that did not crash: 84 of
    600 bzip2 streams, 83 Brotli, 78 xz, 23 zstd, 6 gzip, 3 zlib, 3 DEFLATE and 1 LZ4F. Data a program compressed this
    way is worth checking, in any format;
  - raw DEFLATE, which has no checksum, decoded to wrong bytes as a success, up to 4 times in 1,440;
  - on four CPUs, using every codec, the program ended with status 141 or 142, a fault. Threads that only decoded
    had valid streams refused: 1,426 of 1,440 for zlib.

  On a stand-in for that kernel some runs never ended. LZ4 decoding takes no lock and was never affected. LZ4
  compression by itself made other bytes than one thread makes, and they all decoded.

  `_sankoch_lock` and `_sankoch_unlock` (`src/runtime.cyr`) now take the mutex on every target. With that, 118,080
  round trips by four threads on AGNOS 1.58.2 and 1.58.0, on one CPU and on four, were all exact.

A program needs `lib/sync.cyr` or `lib/thread.cyr` for the mutex on AGNOS, as on every other target. Every bundle but
`core` includes the one it needs itself, and did before this release, so there is nothing to add.

⚠ One thing is new on AGNOS 1.58.0 under cyrius 6.8.1, with one thread too, and true on every other target already: an
allocator you hand to a `_via` call must not call sankoch itself. The library asks it for memory while it holds the
lock, so the call would wait for ever.

### Added

- **`tests/tcyr/concurrent_codecs.tcyr`** (33 assertions): four threads at once in all nine formats, with warm tables
  and with tables dropped just before, and in zlib and gzip streaming contexts. Each result must be the bytes one thread
  makes alone. It builds for AGNOS too.
- **`scripts/profile-link-gate.sh` fails a bundle whose lock takes no mutex on AGNOS.** Its lock probe there now
  includes the bundle and nothing else, which shows that the bundle brings the mutex itself.

### Changed

- The comments and documents that said AGNOS has one thread: `src/runtime.cyr`, `src/lib.cyr`, the README's
  `runtime.cyr` row, ADR 0008 and architecture 008. Architecture 003 and the usage guide describe the gate's new row.
- All 12 bundles regenerated. Their stdlib requirements are unchanged, and `core`, which has no lock, differs only in
  its version line.

### Verification

- **The defect was seen first**, on the released AGNOS 1.58.2 kernel under qemu with 4 CPUs and on cyrius's thread
  kernel for tests, then the repair on the same program: 1.58.2 with 4 CPUs and with 1, and 1.58.0 with 4. No
  physical AGNOS machine was used.
- `concurrent_codecs` passes on AGNOS 1.58.2, 1.58.0 and 1.57.20, built by cyrius 6.8.1's tree and by 6.8.0, on Linux
  x86_64, and under qemu-aarch64 and wine. It fails with 2.10.3's bundle on AGNOS 1.58.2, with 4 CPUs and with 1, and
  on Linux with the lock taken out (5 of 5 runs).
- A second program starts four threads with nothing warmed up, so that every first use meets the others, in the
  checksums, ZIP, a gzip tar walk, contexts over each thread's own allocator, the rate estimate, xz, bzip2 and Brotli:
  1,440 results exact on each of the three kernels. With 2.10.3's bundle it ends with a fault.
- No call takes the lock twice, and none returns with it held: every path of the 61 functions that take it was read by
  a script that finds both when they are planted.
- The link gate fails 2.10.3's 11 bundles that have a lock, each for the missing mutex.
- 64 programs (every suite, fuzz harness and smoke driver) built from 2.10.3's source and from this one, for Linux
  x86_64 and aarch64, Windows, both macOS and cx: 383 pairs, all identical (one program does not build for cx by itself,
  before or after). For riscv64, new in cyrius 6.8.1, one program that holds the whole bundle: identical.
- What else could depend on "one thread" was read: the lazy tables, the arena guard and the streaming contexts' block
  pools are all behind this lock, and the checksums that skip it publish their tables last. The
  deepest codec call measured takes 6.6 KB of stack, and an AGNOS thread has 512 KB.
- 41 suites, 4,507,582 assertions. Every CI step passes, run isolated on the 6.8.0 pin. The no-SIMD step was run by hand,
  because it installs a package first: its suite, and its scan for vector routines with LLVM's aarch64 assembler in
  the place of binutils'.

## [2.10.3] — 2026-12-22

**The library outlives a caller's allocation scope, and the ZIP and tar readers agree with the references on what an
archive holds.** The cyrius pin moves to 6.8.0. Two reviews read the library on that toolchain, and every finding was
reproduced before it was fixed. It also carries the 2.10.0 P(-1)'s last four repairs (T-3, T-4, T-5, Z-6).
No public name is added or removed, and no encoder's output changes but one: a ZIP member whose name has a character
past ASCII gets flag bit 11.

⚠ **The toolchain floor is cyrius 6.7.19** (it was 6.7.6): `src/runtime.cyr` calls the allocator's
`_alloc_unscoped` and reads its scope stack, which older toolchains do not have, and a build there stops at an
undefined name.

### Fixed

- ⚠ **What the library keeps no longer comes from a caller's allocation scope** (HIGH). cyrius 6.7.19's
  `alloc_push(al)` sends every `alloc()` to a caller's arena, and the guide's step loop resets that arena at each step.
  sankoch's memoized tables, the arena guard's canary and the streaming DEFLATE contexts' block pools were made with
  `alloc()`. First built inside a scope, they were the scope's, and the next step's reset gave their memory to another
  owner while sankoch kept using it. On 2.10.2 (cyrius 6.8.0):
  - `crc32()` of 4,096 bytes answered 4294967295 for 1388659260 from the second step on, as a success;
  - `xz_compress` wrote 639,818 bytes over the caller's own block in two steps (zstd 319,589, Brotli 681,268, bzip2
    160,068);
  - a gzip stream through a context, and `gzip_compress` into a one-chunk arena, crashed.

  Tables, canary and pools are the process's now. What a call hands its caller (a context, a cursor, a checksum state)
  still follows the scope, so a step's arena contains it; a context opened inside a scope stays out of the pools.
  Present in every sankoch built on cyrius 6.7.19 or later.
- ⚠ **A context opened before the step loop keeps what it holds outside the step** (HIGH). What a context takes after
  its open came from whatever scope was open, and died with it. On 2.10.2:
  - a ZIP writer given a member a step finished with success and a directory of wrong names (of five members, one
    extracted), or crashed: each member's name, past 64 members the records, and a streamed member's encoder were the
    step's;
  - a tar cursor walked an entry a step lost its symlink ledger once 33 links had grown it: an entry behind a symlink,
    which it refuses, came back as a plain one, or `tar_next` never returned;
  - an LZ4F decoder, the buffered `stream_*` decompressor and a gzip tar cursor wrote their grown buffers over the
    caller's own blocks.

  A context records where it was opened, and those blocks come from there: the process heap, the caller's allocator, or
  the scope then open (the process heap once that has closed). An in-memory tar cursor's strings for an entry stay the
  step's.
- ⚠ **ZIP: `zip_open` lists every member the directory holds** (HIGH). It took the end record's 16-bit count, so an
  archive of 65,540 members from a writer without Zip64 listed 4, as a success, and a count set low hid members from a
  caller that decides by the listing. The headers are walked to the directory's end, as bsdtar, 7z and Python's
  `zipfile` do. A count set high no longer refuses the archive. Bytes in the directory that are no header (nor a closing
  digital signature record), or a directory that goes on past its recorded size, are `CORRUPT_DATA`.
- ⚠ **ZIP: the member's name is the one the references extract it under** (MEDIUM, T-5). The Info-ZIP Unicode Path
  field (0x7075) renames a member in unzip, bsdtar, 7z and Python when its CRC-32 is the header name's. sankoch
  reported, and path-checked, the header's name. `zip_entry_name`, `zip_find`, the path guard and the symlink ledger
  take the field's now. Where the references part ways or refuse the archive (the local header's field names another,
  two fields differ, the name is not UTF-8 or holds a NUL) the member lists and does not extract (`CORRUPT_DATA`).
- **ZIP: after a prefix, the archive's own directory comes first** (MEDIUM, T-3). A prefix holding a directory of its
  own at the recorded offset had its members listed in place of the archive's. Where the archive's own headers run on
  from the recorded offset, nothing precedes it and that offset stands.
- **ZIP: the end record is the last one** (MEDIUM, T-4). One inside the comment was skipped where bsdtar and Python
  take it, and a comment cut short refused an archive that unzip, bsdtar, Python and 7z read.
- **ZIP writer: bit 11 on a UTF-8 name** (MEDIUM). Without it Python and unzip read "café.txt" as "caf├⌐.txt".
  `zip_add*`, `zip_add_any*` and `zip_enc_begin` set it in both headers when the name is UTF-8 past ASCII. ASCII names,
  and bytes that are not UTF-8, give the archives they gave.
- ⚠ **tar: a malformed PAX record refuses its entry** (MEDIUM), as `TAR_BAD_HEADER`. The rest of the header was dropped in
  silence, so the entry came back under its header's 100-byte name, or under a name a byte short, with success. GNU
  tar, bsdtar and Python each report an error there. A `size` that is negative or past 2^63 - 1 counts as malformed.
- ⚠ **tar: the archive ends at its first zero block** (MEDIUM). Entries behind a lone one were returned, in no listing
  GNU tar, bsdtar or Python gives. Both cursors; the in-memory one now answers the end again on later calls.
- **tar: an input of 1 to 511 bytes is `TAR_TRUNCATED`** (MEDIUM), not an archive with no entries. An empty input still
  is one.
- **`tar_open_auto` and its forms open a plain tar whose first name begins "BZh"** (MEDIUM). A bzip2 stream is told by its level
  and block magic too. Other input that begins "BZh" now opens as a plain tar and fails at `tar_next`.
- **zstd: a block past Block_Maximum_Size is `CORRUPT_DATA`** (LOW, Z-6), as `zstd -d` has it, under any output limit
  it passes on its way. It was reported as the first limit it met, `BUFFER_TOO_SMALL` or `OUTPUT_LIMIT`.

### Changed

- **The cyrius pin is 6.8.0** (from 6.7.18). The move needed no source change.
- **CI and the release judge compiler warnings on a build without `CYRIUS_DCE`** as well. Since cyrius 6.7.21 that flag
  drops the globals no code reaches, so the static-data gate 2.10.0 added could not fail: a planted 200,000-byte table
  passed.
- Comments: the preprocessor's flag table since cyrius 6.6.20, Windows' mutex since 6.7.21, and two sankoch bundles in
  one program, which cycc now refuses at a constant declared twice.
- The copy loops stay sankoch's own. cyrius 6.7.19's `memcpy` moves a word at a time, as they already do, after
  aligning, and promises nothing for the overlap an LZ copy depends on.
- All 12 bundles regenerated. Their stdlib requirements (the `.deps` sidecars) are unchanged.

### Verification

- The pin moved first, alone: on 6.8.0 with 2.10.2's source every suite passes, the 12 bundles regenerate byte-identical,
  the 63 SIZE rows are identical, the 12 profiles link and run, and the name census finds nothing shared.
- 40 suites, 4,507,549 assertions. New: `alloc_scope` (1,040: every codec, the streaming contexts and the containers
  in the step loop, with the caller's own memory planted and checked, and six contexts opened before the loop). Grown:
  `zip` 513 → 747, `tar` 478 → 852, `zstd_decompress` 74 → 87, `bounded_work` 61 → 65 (W8: 6,553 Unicode Path fields a
  header hash its name once). Each fix has cells that fail on 2.10.2's source, and mutants of the new code were run
  against them; the few that survive change no verdict.
- `alloc_scope`, `zip`, `tar`, `stream`, `lz4f_decompress` and `zstd_decompress` pass on macOS arm64 and x86_64, Windows
  and a Raspberry Pi. They also pass with `CYRIUS_POISON`.
- `zip-smoke` gains seven archives (UTF-8 names, T-3 to T-5, a low and a wrapped count), read by sankoch, re-packed and
  compared with Python's `zipfile` and bsdtar: 23 of 23, where 2.10.2 fails all seven. `unzip` was not on the box, and a
  Python stand-in ran its checks. `tar-smoke` passes, and `zstd-smoke` compared 3,217 frames with 0 mismatches.
- 3,600 mutated ZIP archives compared with Python, bsdtar and their bytes: no content difference. 3,600 mutated tars
  compared with GNU tar, bsdtar and Python.
- `cyrius fuzz`: 12 passed.

## [2.10.2] — 2026-12-15

**The arena guard's comments name the heap cyrius 6.7.21 grows.** A fold patch for cyrius 6.7.21 (⛔ tag it only
after cyrius 6.7.21 is out). No code change: every bundle's code is the same as 2.10.1's, and no API, output or
verdict changes.

cyrius 6.7.21 makes its macOS and Windows heaps grow in chunks: an allocation that does not fit the reserve
(256 MB on macOS, 16 MB on Windows) now goes to a shared spill chunk, which `alloc_reset()` drops and never hands
out again. Through cyrius 6.7.20 each such allocation got a mapping of its own. `src/runtime.cyr` said the old
thing: "an alloc that does not fit gets its own never-recycled mapping".

### Changed

- **The stranded-canary comments** (`src/runtime.cyr`) now describe both heaps. Past the region `alloc_reset()`
  rewinds there is a spill chunk (cyrius 6.7.21 and later) or a mapping of its own (through 6.7.20). Neither is
  ever handed out again, so a reset that goes unseen is still safe. The comments also name what the guard reads:
  `_heap_base` / `_heap_ptr` / `_heap_end` are the reserve on macOS and Windows, and 6.7.21 keeps them so.
- The same wording in `tests/tcyr/arena_reset.tcyr` (the macOS reserve cell), `tests/tcyr/_harness.tcyr` and
  `docs/architecture/002-lazy-globals-and-alloc-reset.md`. That document's predicate entry now covers the reserve
  form (2.9.4, C-42), and its `alloc_used()` reason says the under-count ended with cyrius 6.7.20.
- All 12 bundles regenerated: `# Version: 2.10.2`, and the 9 that carry `runtime.cyr` have the new comments
  (+8 lines each). The `.deps` sidecars are unchanged. The cyrius pin stays at 6.7.18.

### Verification

- **The guard holds on the chunked heap.** The stranded test reads `_heap_base` / `_heap_ptr` / `_heap_end`.
  After 6.7.21 they still name the reserve, and `_heap_ptr` still moves back only through `alloc_reset()`.
  A new cyrius row, `tests/tcyr/crossos/sankoch_reset_guard_past_the_reserve.tcyr`, checks the guard through
  this bundle on real hosts. It fills the region, arms the canary past it, then: no false reset over 1,000 calls;
  an unseen reset is safe; a seen reset re-arms inside the region; and a caller's buffer survives. Results:
  - 35/35 on Windows (wine and cass), macOS arm64 (ecb), macOS x86_64 (ach), Linux x86_64, qemu-aarch64 and the
    Raspberry Pi; 13/13 on cxvm. Also 35/35 under `CYRIUS_POISON` (Linux, wine, ecb, ach).
  - Mutants that each fail it. An allocator that hands out a dropped spill chunk again: crc64 goes wrong on
    wine, ecb, ach and cass. A reserve predicate without its `ptr < armed` line: the canary is not re-armed,
    and the round-trip crashes on wine, ecb, ach and cass. The Linux predicate removed: the same failure on Linux.
- `arena_reset.tcyr` against cyrius 6.7.21's chunked allocator, plain and `CYRIUS_POISON`: 161/161 on ecb and
  on ach. With poison, the macOS reserve cell arms its canary in a spill chunk.
- cyrius 6.7.21's `distlib --all`, run at 2.10.1, reproduces 2.10.1's bundles byte for byte. At this commit, the CI
  passes every step on the 6.7.18 pin, run isolated (cyrius `programs/folds/sibci.cyr`).

## [2.10.1] — 2026-12-10

**A tarball past 16 MiB opens, under a ceiling its caller names.** Filed by takumi: `tar_open_auto` stops at
16 MiB of tar, so it could not unpack 27 of AGNOS's own sources, nor bash, coreutils or binutils. The default
stays; this adds the calls that raise it. Additive: no existing entry changes its verdict or its bytes.

### Added

- **`tar_open_auto_capped(archive, len, max_total)`** and its `_via`: `tar_open_auto` for at most `max_total`
  bytes of tar (<= 0: `TAR_MAX_OUT`, 512 MiB) in any envelope it sniffs, larger or smaller than the default.
  It inflates whole, in RAM, as `tar_open_auto` does. Unlike the other `tar_open*` it says why it failed:
  the cursor (> 0), or a negative code, `SANKOCH_ERR_OUTPUT_LIMIT` when the tar is larger than `max_total`.
- **An `.xz` archive is opened in one buffer of exactly its size.** The size is read from the file's own indexes,
  every stream together, where it used to be guessed at 8 times the file. Most source tarballs compress better
  than that, so they were decoded twice. The decoder still checks the index against the data.
- **A buffer that turns out too short is given back** (`free_via`) before a larger one is taken, when the caller's
  allocator can take it.
- **`xz_decompress_capped`** and **`bzip2_decompress_capped`** `(src, src_len, dst, dst_cap, max_output)`: the
  peers of the zlib, gzip, zstd and brotli ones, with the same rules (`max_output` clamped to `dst_cap`,
  every concatenated stream under one ceiling). Both decoders already took the ceiling from the ZIP reader.

### Changed

- `tar_open_auto` and `tar_open_auto_via` run the same body as the capped form, with `DECOMPRESS_MAX_OUTPUT` as
  the ceiling. Same archives opened, same ones refused. A zstd or xz stream that declares more than the
  ceiling is refused before a buffer is allocated.

### Verification

- Every suite passes. New: `output_cap` 57 → 81 (18 MB through both calls, the ceiling to the byte, the default
  back in force after a capped call), `tar` 421 → 478 (T17: a 17 MiB archive in gzip, xz, bzip2, zstd and LZ4,
  refused by the default and opened capped; exact ceiling, one byte less, damage, OOM, `_via`; T18: the size an
  `.xz` declares, with padding, several streams, every prefix and every bit of the index flipped, and what an
  open holds in memory), `detect_error` 803 → 808 (the NULL census). Eleven mutants of the new code each fail a
  test.
- `tar-smoke`, `xz-smoke` (2,299 compared) and `bzip2-smoke` (3,214): 0 mismatches. `cyrius fuzz`: 12 passed.
- All 12 profiles link and run; the name census finds nothing shared with cyrius 6.7.18's stdlib.
- In takumi: 26 of the 27 sources now build. The eight base sources of 254 to 1,813 MiB (`glibc`, `binutils`,
  `boost`, `nodejs`, `gcc`, `linux`, `linux-firmware`, `amd-ucode`) unpack with every file the same as Python's
  `tarfile` reads it, 367,155 files in all.

## [2.10.0] — 2026-12-09

**The 2.10.x line's P(-1)** (CLAUDE.md's scaffold hardening before a minor; dossier
[`docs/audit/2026-12-09-2.10.0-p1.md`](docs/audit/2026-12-09-2.10.0-p1.md), ADRs 0015 and 0016 new,
0013 amended, benchmark doc [`docs/benchmarks/2026-12-09-2.10.0.md`](docs/benchmarks/2026-12-09-2.10.0.md)).
Five adversarial reviews read what 2.9.17–2.9.22 changed after the cap's audit, the gates ran over the
whole tree, and every finding was reproduced: 1 HIGH, 8 MEDIUM, 12 LOW, 1 INFO. This release fixes the
HIGH, both regressions, every verdict difference, a NULL-buffer class across 69 entries and the gates;
four findings the same at 2.9.16 take 2.10.1. The roadmap is rewritten forward-only, with the 2.10.x
ladder and a 3.0.0 backlog.

### Fixed

- ⚠ **tar: GNU sparse members in a PAX archive** (HIGH, T-2): `tar -S --format=pax` members (sparse
  formats 0.0, 0.1, 1.0) came back as their packed data and, from 0.1, under GNU's placeholder name,
  with success, through both cursors; any `GNU.sparse.*` key in an `x` or `g` record now makes the entry
  `SANKOCH_ERR_TAR_UNSUPPORTED`, as type `S` is. Older than 2.9.18.
- ⚠ **tar and ZIP: the symlink ledgers compare names exactly** (MEDIUM, a 2.9.18 regression, T-1; ADR
  0016). 2.9.18's ASCII case fold refused packages carrying a symlink and a file whose names differ only
  in case (linux-firmware-radeon, openssl's man pages); `tar_set_casefold(cur, on)` and
  `zip_set_casefold(z, on)` fold for a consumer extracting onto a case-insensitive filesystem (ASCII
  only; `O_NOFOLLOW` per component remains the rule there).
- ⚠ **Brotli decode: an IMTF run never costs more than its steps** (MEDIUM, a 2.9.21 regression, B-1).
  2.9.21's run copied the list's first c + 1 bytes out and back whatever the run's length, so a run of
  four at index 255 cost 44x its steps and a two-symbol context-map code of such runs decoded at 2 µs
  an input byte (12x 2.9.20, ~13x libbrotlidec). A run of k ≤ c now moves the shorter side by k, word-wise,
  as a step does; the same streams cost 3–5x a text decode an input byte, against 45–56x.
- ⚠ **gzip after the last member is `gzip -d`'s** (MEDIUM, D-1; ADR 0015): a lone non-zero byte is
  `CORRUPT_DATA` ("unexpected end of file"), not only `1f`; a later member too short for its header and
  trailer is corrupt (was `INVALID_INPUT`); zeros and other pairs are ignored as before. gzip's pre-RFC
  magics (`1f 9e`, pack, compress) are trailing bytes here, a recorded difference. A streaming write that
  ends on the first byte after a member still counts it (D-2, documented).
- **zstd: offset codes 29–31** (MEDIUM, Z-1): an RLE or FSE_Compressed offset table reaching them was
  refused; it decodes, as with `zstd -d`. **An empty Huffman stream** (MEDIUM, Z-2) in a four-stream
  section is refused, as with `zstd -d` (it decoded when Regenerated_Size left it no symbols).
- ⚠ **A NULL buffer with a length, at every entry** (LOW, N-1: B-2, D-3, Z-5, X-1). 2.9.21 refused it in
  the dispatch only; 69 of 124 public calls still read or wrote address 0 (every batch decoder, the
  encoders' `dst`, the capped, ratio, dictionary and consumed forms, `detect_format`, zstd's size readers,
  `tar_open_auto`, `zip_open`, `zip_writer_init`, `zip_add`, `zip_extract`, the nine checksum entries,
  the DEFLATE-family encoder inits). Each refuses it before the lock: `SANKOCH_ERR_INVALID_INPUT`, or a 0
  handle (`zip_open` sets `zip_last_error`). The helper `_sankoch_null_buf` moved from `lib.cyr` to
  `runtime.cyr`, so every profile has it; the kernel-safe decoders and xxHash32 write it out.
- **bzip2's working sets** (LOW, X-2): the encoder's double only to 65,536 entries, then take a 900 KB
  block's at once, and the decoder's vector is sized for levels 1 and 2, then a whole block: rising
  encode sizes held 98 MB (a full set is 45 MB), now 48.6 MB; 369 bytes of streams at levels 1..9 held
  9.9 MB of decode tables (7.5 MB at 2.9.19), now 5.1 MB, and a small decode still takes under 1 MB.
- **tar: a GNU volume label** (type `V`, LOW, T-7) is read past, as libarchive does; it refused the
  archive.
- **The build warning** (G-1): 2.9.20 took the library past cyrius's 128 KiB static-data advisory. The
  xz encoder's ten memo tables (80 KiB of BSS in every bundle that carries xz) are one block of its
  lazily allocated DP scratch, zeroed when allocated, reset with it (`_xze_memo`, in the `arena_reset`
  inventory): the same bytes, +0.02–0.07 % instructions. `_deflate_write_eob` and `_xze_lp`, which
  nothing called, are removed (G-2).

### Added

- `tar_set_casefold`, `zip_set_casefold` (above).
- CI and release fail when the library build prints a `warning` (the P(-1)'s step 1, now enforced).
- `scripts/zstd-smoke.py`: a single-segment frame's content size read as its window (Z-3), and a
  fourth recorded difference, another format's stream where the zstd frames end, found by walking the
  frames (Z-4), with two crafted cases (ADR 0013 amended).

### Documentation

- **The roadmap is forward-only**: the shipped history, per-release notes, the status narrative and the
  File Summary are gone from it (the CHANGELOG and `state.md` hold them; the per-file table is in
  `state.md` § Source). ▶ Next is 2.10.1 (ZIP reader parity: the directory after a prefix, the end
  record, the Unicode Path field; zstd's in-block size check), then the 2.10.x ladder: drain decoders
  for zstd, xz and bzip2 with `tar_open_zstd` / `tar_open_xz` and `tar_open_auto` in bounded memory, the
  drain mode's missing forms, encoder options, compression speed, the cap. A **3.0.0 backlog** records
  the changes that wait for a major: defaults that disagree (`deflate_compress` level 1, bzip2's level
  through `compress`), `deflate_bytes_consumed`, one decode-ceiling rule, one streaming API, batch calls
  without the global lock, `compress_level`'s level.
- New ADRs 0015 (gzip after the last member) and 0016 (the ledgers' case rule); ADR 0013 amended.
- CLAUDE.md: the static-data rule (a codec's kilobytes of working tables go in its arena block, not
  BSS), the build-warning gate, the per-file table's new home.

### SIZE baseline

- Unchanged: 63 rows identical (no encoder's output changed).

### Tests

- `detect_error.tcyr` 676 → 803: `test_null_census_2100`, every public buffer entry with a NULL buffer
  and a length (124 calls; a missing check is a SIGSEGV that fails the suite).
- `tar.tcyr` 317 → 421: T14 on both case rules (the 2.9.18 cells under `tar_set_casefold`, their exact
  twins, linux-firmware's pair, the setter after a symlink); T15, GNU sparse 0.0 / 0.1 / 1.0 and a global
  record, and keys that only look sparse; T16, a volume label on both cursors.
- `zip.tcyr` 506 → 513: z18 exact by default, folding on request, the ledger refilled.
- `gzip_decompress.tcyr` 1,263 → 1,313: gzip 1.15's verdict on eleven tails, batch and at every
  streaming split; a `1f 9e` member; the held byte's count.
- `zstd_decompress.tcyr` 67 → 74: D6, the review's frames for Z-1 and Z-2 judged by `zstd -d`.
- `bounded_work.tcyr` 57 → 61: W7's two run chains (20x budget).
- `brotli_decompress.tcyr`: T12's two new run modes (480 maps against the bytewise reference).
- `heap_growth.tcyr` 406 → 432: bzip2 at rising sizes and levels; `arena_reset.tcyr` 160 → 163: the
  xz memo block (zeroed when allocated, reset).
- 39 suites, 596 functions, 4,505,798 assertions (0 failed).
- Mutation-checked: 28 mutants (the IMTF run's bottom, list start and move; the NULL check at five
  entries of five kinds; Z-1, Z-2; gzip's three rules; tar's sparse, global sparse, volume label (both
  cursors), fold always / never and the late setter; ZIP's fold and refill; bzip2's two growth rules;
  the memo's reset): 27 killed. The survivor, the memo block's zero-fill, is equivalent under cyrius
  6.7.18 (every allocator scrubs what `alloc_reset()` hands out again); its cell holds the property if
  one stops. W7's run cells were measured against 2.9.21's rotation: 45–56x, over their 20x budget.

### Verification

- Full local CI: format and lint over every source, test and fuzz file, the build with no warning, vet,
  the census (1,954 names, none shared), the profile link gate (12), the kernel-safe tripwire and source
  gate, the no-SIMD images, the aarch64 cross-build, 39 suites, both raw-include suites, 12 fuzzers (the
  slowest 17 s), the bench and the SIZE gate (63 rows identical). The same 39 suites and 12 fuzzers pass
  natively on an M5 Pro (macOS arm64).
- The references: `brotli-smoke.sh` 1,014 / 1,014; `zstd-smoke.sh` 3,217 cases, 0 mismatches (its new
  difference recognized twice); `bzip2-smoke.sh` 3,214, `xz-smoke.sh` 2,299, 0 mismatches; `tar-smoke.sh`
  and `zip-smoke.sh` PASS. The reviewers' probes rerun on the release: linux-firmware-radeon (`.tar.zst`,
  `.tar`, `.tar.gz`) and openssl walk to their ends; the three sparse archives are `TAR_UNSUPPORTED`; the
  labelled archive reads its file; every gzip tail gets gzip 1.15's verdict but the recorded `1f 9e`.

## [2.9.22] — 2026-12-08

**xz's BCJ and Delta filters, and the closing documentation pass** (the roadmap's 2.9.22, slotted at
2.9.20's cut on the maintainer's call; ADR 0012 amended, benchmark doc
[`docs/benchmarks/2026-12-08-2.9.22.md`](docs/benchmarks/2026-12-08-2.9.22.md)). The xz decoder decodes
every filter chain `xz` writes before LZMA2: Delta and the BCJ filters for x86, PowerPC, IA-64, ARM,
ARM-Thumb, SPARC, ARM64 and RISC-V, with start offsets, byte for byte as `xz -d` 5.8.5 does, retiring
the second difference ADR 0012 recorded at 2.9.20. A `.tar.xz` or a ZIP method-95 member of executables
(`xz --x86`, the Linux kernel's `xz_wrap.sh`) now reads. With it, the 2.9.x line's documentation was
checked against the code.

### Added — xz decode

- ⚠ **Delta and the eight BCJ filters**, each liblzma's decoder (`simple/<arch>.c` with `is_encoder`
  false, `delta_decoder.c`) run once over a block's LZMA2 output, last filter first, before the block's
  check: liblzma's simple coder feeds a filter in pieces and carries its state, so one pass over the
  block gives the same bytes, and the bytes past the last position a filter can examine stay as they
  are. Up to three filters before LZMA2, in any order `xz` accepts; each block restarts each filter's
  state. The x86 filter's conversion loop ends in at most two passes (a conversion with prior opcodes
  in its window is allowed only where the byte it tests is not 00 / FF; measured over 1.2 M states).
  Decode cost: +41 instructions a byte for x86 (797 → 838 on 1 MiB of x86-64 code), +32 for ARM64.
- A BCJ start offset off its filter's alignment (x86 1, ARM-Thumb and RISC-V 2, PowerPC / ARM / SPARC /
  ARM64 4, IA-64 16, each measured against `xz -dc`) is `CORRUPT_DATA`, as `xz -d` refuses it
  ("Unsupported options"). Through 2.9.21 every BCJ or Delta chain was `UNSUPPORTED_FORMAT`.
- `tests/data/xz/filters` (39 streams `xz` wrote and their `xz -dc` lengths and CRC-32s) and
  `scripts/xz-filter-vectors.py`, which rebuilds them (`--check`): synthetic inputs dense in what each
  filter converts (x86 CALL / JMP crowded with 00 / FF, ARM BL, ARM-Thumb BL pairs, PowerPC B+LK, SPARC
  CALL, IA-64 bundles of every branch template with branch slots planted, ARM64 BL / ADRP, RISC-V JAL and
  AUIPC pairs in all three forms), start offsets aligned and near 2^32, 999-byte blocks, Delta at 1 / 4
  / 256, chains of two and three, inputs shorter than an instruction.
- `scripts/xz-smoke.py`'s `filters` group: 475 streams `xz` wrote through every filter over synthetic
  and random data and real x86-64 / ARM64 code from the build, start offsets, 0-40 byte inputs, blocks,
  chains; 2,299 cases, 0 mismatches, and the filter-chain exception it carried since 2.9.20 removed.

### Fixed — arguments (found by the closing pass)

- `xz_compress`, `bzip2_compress` and `zstd_compress_level` (and `zstd_compress`, which now calls it)
  refuse a NULL `src` or `dst` that comes with a length as `SANKOCH_ERR_INVALID_INPUT`, before the
  lock; through 2.9.21 each read or wrote through NULL (SIGSEGV), where the DEFLATE family and LZ4 have
  refused since 2.9.19 and the `compress` dispatch since 2.9.21. `zstd_compress_level` refuses a
  negative length at its entry too (its encoder already did, so that line changes no verdict).
- `stream_write` refuses a negative length, and a NULL `data` with a length, as
  `SANKOCH_ERR_INVALID_INPUT`; through 2.9.21 a negative length returned 0, as if nothing had been
  asked, and a NULL `data` reached the codec.

### Documentation — the closing pass

The 2.9.x line's documents were read against the code by three independent reviews (CLAUDE.md, the
usage guide and SECURITY; README; the roadmap, state, the ADR and architecture indexes and
doc-health), each claim checked at its source line, and about seventy drifted facts corrected. None
was wrong when written. The substantive ones:

- **The roadmap** said the xz decoder refused BCJ / Delta chains (a line 2.9.22's own edit missed),
  that Brotli encode has no static dictionary (it has since 2.9.8), and that the ratio cap leaves out
  zstd (it has one since 2.9.17); it gave two figures for xz's encode ratio (~0.2 % stays), 504 lines
  for the core modules (508), 88 assertions for `cost.tcyr` (90) and 2,545 for `deflate_decompress.tcyr`
  (2,946). Its File Summary's Profile column now lists every bundle that carries each module, from
  `cyrius.cyml`. ▶ Next is 2.10.0, opened by its P(-1); nothing is scheduled past it yet.
- **state.md**: three fuzz bullets missed 2.9.18-2.9.19's additions (`fuzz_tar` 7,500, `fuzz_deflate`
  2,379, `fuzz_zip` 2,020; the total was right); the gzip, xz and bzip2 bundle rows said decode only
  (each carries its encoder), the tar row left out LZ4, the full row ZIP, `.lzma` and zstd's ratio
  cap, the zlib row said it drops streaming (it drops only the `stream_*` dispatch); the vector
  routines `SANKOCH_NO_SIMD` drops are four since 2.9.12, not two; the suite list missed two suites.
- **The ADRs**: 0012's 2.9.22 amendment had been inserted inside the 2.9.20 one, splitting its bullets;
  0003 (aarch64 keeps slice-by-8) and 0006 (not PMULL) carry status notes naming 0006 and 0010, which
  reversed those clauses; 0004 says the estimate it offered shipped at 2.9.10 (ADR 0009); the index
  names 0001's and 0011's amendments and the real proposals path, in order.
- **The architecture index**: `_sankoch_mtx` has been a BSS cell since 2.8.6, not a lazy global; the
  zlib / gzip wrappers have not rewound the read-ahead since 2.9.19 (`_ddec_done` gives it back); the
  core profile is held by `scripts/core-gate.sh`, which the tripwire cannot replace; 005's entry names
  §5-8.
- **CLAUDE.md**: `_sankoch_mtx` lives in `runtime.cyr`; four programs and six scripts were missing from
  the tree; the tests line lists every suite; "both tcyr suites" (twice) is every suite; the closeout
  regenerates every profile, not two; the CI section names the Build / Vet / Test / Fuzz, raw-include,
  Security Scan and Documentation gates.
- **README**: the zstd ceiling's exceptions (LZ4 frames), bzip2's levels, the encoders' NULL checks, the
  streaming API (LZ4F's init, the dictionary decoders), the per-codec batch entries, a ZIP API section,
  `tar_size` / `tar_mtime`, the checksum row (`crc32_bzip2` has no incremental state).
- **SECURITY**: the ceiling's exceptions (LZ4 frames; `tar_open_gzip`'s `max_total` against
  `tar_open_auto`'s ceiling), the drain ring (96 KiB, at most 64 KiB pending), the stack-buffer scan
  (the bare form only), which CRC entries skip the lock, the differentials, and 2.9.5's pooled contexts.
- **The usage guide**: `cyriusly install`, the suites outside the harness, twelve fuzz harnesses under
  `timeout 60`, the release flow over every profile and the release workflow in its order, `var buf[N]`
  inside a function against top level, `break`, tar-smoke's tools.
- **doc-health**: VERSION read `2.9.14`; "seven ADRs" (14) and "four notes" (10); 60 SIZE rows (63); five
  archived issues and the Brotli sources had no rows; dates corrected from git.
- `src/zip.cyr`'s `zip_bound_member_streamed` comment said the streaming encoder writes no stored
  blocks; it has since 2.9.19 (the bound holds, looser).

### SIZE baseline

- Unchanged: 63 rows identical (the encoders are untouched).

### Tests

- `xz_decompress.tcyr` 7,166 → 7,204. The vectors 2.9.20 judged by `xz -dc` regenerated: a well-formed
  chain now decodes to `xz -dc`'s bytes (or its check's verdict, as `xz -dc` gives it), a misaligned
  start offset is corrupt. New `test_xz_filters_2922`: the 39 streams under `tests/data/xz/filters`, each
  decoded at exact capacity against a guard page to its `xz -dc` length and CRC-32, one byte short
  refused, `decompress(FORMAT_XZ)` agreeing.
- `detect_error.tcyr` 671 → 676: the xz, bzip2 and zstd encoders' NULL buffers and negative lengths,
  `stream_write`'s negative length and NULL `data`, and the context going on after a refusal.
- `fuzz_xz` 4,500 → 24,500: 20,000 filter runs (random or instruction-dense bytes, 0-96 of them, through
  Delta or a BCJ filter at a random aligned start offset, placed against a guard page; each run twice on
  the same bytes must agree).
- Mutation-checked: 25 mutants of the filters (signs, bit fields, offsets, alignment, the x86 mask and
  its allowed states, IA-64's templates, ARM64's ADRP range, RISC-V's pair forms, the chain's order, each
  filter's last examinable position): 24 killed, three of them (the end bounds) by `fuzz_xz`'s guard
  page; one equivalent (ARM-Thumb's skip after a conversion: the halfword it skips holds the pair's second
  half, whose 0xF8 marker the first-half test never matches). Four survived the first vectors, `xz`'s
  output over real binaries (x86's allowed-mask states and its bit test, IA-64's template, RISC-V's pair
  check); the generated streams kill them. The argument checks: six mutants, five killed; the sixth
  (`zstd_compress_level`'s negative-length line) is equivalent, its encoder refusing the same lengths.
- 39 suites, 589 functions, 4,505,470 assertions (0 failed).

### Verification

- Full local CI: format and lint over every source, test and fuzz file, vet, the census (1,946 names,
  none shared), the profile link gate (12), the kernel-safe tripwire and source gate, the no-SIMD images,
  the aarch64 cross-build, 39 suites (589 functions, 4,505,470 assertions, 0 failed), both raw-include
  suites, 12 fuzzers (the slowest 19 s), the bench and the SIZE gate (63 rows identical). Every bundle
  regenerated twice, byte-identical. The same 39 suites and 12 fuzzers pass natively on an M5 Pro
  (macOS arm64).
- The filters against `xz` 5.8.5: a 502-case differential over every filter, start offset and chain
  while building them (0 mismatches; 297 with the filters switched off, so the cases reach them);
  `xz-smoke.sh` 2,299 / 2,299 (the 475 filter cases included, two recorded differences left: the
  reserved check IDs and the `.lzma` CLI header).
- `tar-smoke.sh` (every envelope, the `.tar.xz` among them, byte-identical) and `zip-smoke.sh` (16 / 16
  both ways, methods 0 / 8 / 12 / 93 / 95) pass.

## [2.9.21] — 2026-12-08

**Brotli and the runtime** (the roadmap's 2.9.21: the 2.9.16 dossier's A8, A9 and A10 findings not
already closed; architecture 009 amended, benchmark doc
[`docs/benchmarks/2026-12-08-2.9.21.md`](docs/benchmarks/2026-12-08-2.9.21.md)). A Brotli context map
under a one-symbol code is filled at once and a run of one IMTF index is one rotation, so the chained
meta-blocks the audit built cost 59-79 % fewer instructions (now at or under libbrotlidec's per input
byte); the decoder's tree caps come from its workspace layout and its dictionary check reads the embed's
length first. The encoder's test seam, dead depth rebuild, ladder buffer, pool OOM and declined-candidate
model are fixed, with the same bytes. The dispatch refuses a NULL buffer that comes with a length, for
every format; `simd-asm.sh --check` runs the aarch64 math it promised; the profile, header and constant
comments say what the code does; the rate estimate's stash states and checks its bound.

### Changed — Brotli decode

- **A context map under a one-symbol code is filled at once** (A8-1): a 0-bit table (only NSYM 1 builds
  one) whose symbol is not a run length gives every entry the same value, written directly where it was
  one `_brd_sym` call an entry; a run length still reads its runs. **A run of four or more IMTF steps at
  one index is one rotation** (`_brd_imtf_run`): step j outputs the list's first c + 1 bytes rotated
  right by j, so the run costs c + k byte moves where the steps cost up to 127 k. The audit's chain of
  one-byte meta-blocks (256 literal types, 16,384 map entries each): 2,779 → 612 ns an input byte at 128
  trees with IMTF, 2,930 → 1,238 at 2 trees, 788 → 355 without IMTF (libbrotlidec ~690 and ~2,000 on
  the IMTF shapes); ordinary streams +0.1 % instructions. bounded_work W7 gates it.
- **The tree caps come from the workspace layout** (A8-2): the tree-group totals (161,792, 276,480,
  229,376), the block-type / block-count strides and caps (1,264 / 632, 792 / 396) and the context-map
  cap (646) were literals beside the `BRD_WS_*` enum; they are `BRD_CAP_*`, derived from it and held to it
  by `#assert`s (the context-map cap, BROTLI_HUFFMAN_MAX_SIZE_272, fits its region). The IMTF region's
  last 8 bytes are documented as spare.
- **The dictionary check reads the embed's length first** (A8-3): `_brd_dict_check` refuses an embed
  whose `_brotli_dict_bin_len()` is not 122,784 before the FNV-1a pass reads it (a short embed was read
  past its end, a fault where the check is meant to fail closed with `CHECKSUM_MISMATCH`), and the
  encoder calls it instead of its own copy of the check.

### Changed — Brotli encode (output identical)

- The splitting workspace is allocated whenever the static dictionary is on (A9-2): it holds the word
  index, and the test seam that turns splitting off left it unallocated, so the index was built at
  address 0 (a fault from a cold start).
- `_bre_unsplit_depths` is gone (A9-3): since 2.9.15 `_bre_model_depths` rewrote everything it built
  before anything read it (no measurable change, ±0.2 %).
- The ladder's candidate buffer (64) no longer relies on quality 9's 64-position buckets (A9-4): when
  full it keeps the newest 16, all a ladder can take (`BRE_Z_TMPN`, an `#assert` against `BRE_Z_LMAX`).
- After a declined candidate the next optimal pass's model takes the unsplit literal path (A9-7): it
  walked that candidate's commands through the last written block's literal types (random input with
  occasional spaces at quality 11 reaches it; the bytes stayed the same on every case found).
- Comments (A9-5): qualities 10 / 11 "quality 9 until the optimal parse", and the optimal parse's
  header, which described a sliding-window estimate sankoch never used; both say what runs now.

### Changed — runtime

- ⚠ **`decompress` and `compress_level` refuse a NULL `src` or `dst` that comes with a length** with
  `INVALID_INPUT`, for every format, before the lock (A10-4): `decompress(FORMAT_LZMA, NULL, 13, ...)`
  read address 0 under the lock, where `lzma_decompress` returns `INVALID_INPUT`.
- `scripts/simd-asm.sh --check` runs `tests/tcyr/checksum.tcyr` cross-built for aarch64 under
  `qemu-aarch64` (CRC32X, the PMULL merge, the NEON Adler-32, each against the portable path), as its
  header and CLAUDE.md said it did (A10-5); SKIP without qemu.
- Comments (A10-6, A10-7): `cyrius.cyml`'s package description (Brotli both ways, .lzma, ZIP) and the
  per-codec profiles (decode and encode, not "decode"); `lib.cyr`'s header and API list; the reserved
  reset names (`_brotli_enc_reset_tables`); `checksum.cyr`'s header (CRC-64/XZ, CRC-32/BZIP2, SHA-256)
  and `_crc32_fold`'s (the aarch64 path).
- `LZ4_MAX_BLOCK_SIZE`, `DEFLATE_MAX_MATCH`, `DEFLATE_MIN_MATCH` and `ZLIB_MAX_WBITS` are kept and
  documented as consumer-facing (A10-8: nothing inside sankoch names them; no first-party consumer
  does either, but removing a public name waits for a minor); `LZ4_MAX_BLOCK_SIZE`'s comment says it
  is the largest LZ4F block maximum, not a raw block's limit.
- The rate estimate's stash and restore stop at their slot (`_CST_PROV + 1` nodes), and the bound they
  rely on (at most `_CST_PROV` provisional bytes after a commit) is stated in architecture 009 §4 and
  measured by `cost.tcyr` T11 (A10-10).

### Added

- Three crafted Brotli streams (`scripts/brotli-craft.py`, `tests/data/brotli/MANIFEST.tsv` 217 → 220
  rows, both oracles agreeing): `adv_cmap_chain_128` and `adv_cmap_chain_2` (40 chained one-byte
  meta-blocks with one-symbol context maps and IMTF), `cmap_one_symbol_rle` (a one-symbol code that is
  a run length). `brotli-smoke.sh`: 1,014 / 1,014 against `brotli -d` 1.2.1.
- `fuzz_brotli`'s seeds 13 and 14: three chained one-symbol maps, and the run-length one.

### SIZE baseline

- Unchanged: 63 rows identical (every change above is output-identical).

### Documentation

- Architecture 009 §4 (the provisional bound). Benchmark doc `2026-12-08-2.9.21.md`. CLAUDE.md, roadmap
  (the 2.9.21 slot removed; ▶ Next 2.9.22; *Known limitations*: Brotli decode), state, README, SECURITY,
  doc-health, `cyrius-usage.md`.

### Tests

- Tests: `brotli_decompress` 4,556 → 4,628 (T1 the `BRD_CAP_*` caps; T2 the dictionary's length judged
  before its hash; T12's IMTF differential with runs of one index, 1-40 long and on both sides of the
  step's two paths; T13 a one-symbol context-map code at 2-37 trees, RLEMAX 0-3, IMTF on and off, and
  one that is a run length; the three crafted streams' manifest rows), `brotli_compress` 157 → 165 (E15:
  no splitting with the dictionary on from cold, quality 9's five allocations faulted one by one with
  the literal pool's among them, a declined candidate leaving the literal types unsplit),
  `detect_error` 667 → 671 (every format's NULL `src` / `dst` through the dispatch), `cost` 88 → 90
  (T11 the provisional bound over four kinds of data, both formats), `bounded_work` 50 → 57 (W7 the
  chained one-symbol maps at 2, 128 and 129 trees, at most 80x a text decode an input byte: 93-101x
  through 2.9.20, 19-39x now). 583 → 588 test functions, 4,505,334 → 4,505,427 assertions.
- Every fix fails a test when reverted or broken: 14 mutants (8 Brotli decode, the fill and the run
  reverted among them, caught by W7; 3 encode; 3 dispatch), all caught; a first pass left the
  one-symbol run-length case uncaught until T13's second half. A9-4's full-buffer path and the stash's clamp cannot be reached at
  today's bucket depth and settle rule, and are held by `#assert` and T11 instead of a mutant.

### Verification

- Full local CI: format and lint over every source, test and fuzz file, vet, the census (1,927 names,
  none shared), the profile link gate (12), the kernel-safe tripwire and source gate, the no-SIMD images,
  the aarch64 cross-build, 39 suites (588 functions, 4,505,427 assertions, 0 failed), both raw-include
  suites, 12 fuzzers (the slowest 18 s), the bench and the SIZE gate (63 rows identical). The first
  run's two long lines in new tests were wrapped and those files re-run. The same 39 suites and 12
  fuzzers pass natively on an M5 Pro (macOS arm64).
- `brotli-smoke.sh` (1,014 / 1,014 against `brotli -d` 1.2.1, the corpus under qemu-aarch64 too) and
  `brotli-encode-smoke.sh` (every quality decoded by `brotli -d`); `simd-asm.sh --check` with its new
  aarch64 step (246 checks under qemu).
- The Brotli encoder's output, compared byte for byte with 2.9.20's at qualities 5, 9, 10 and 11 on
  seven inputs: identical.

## [2.9.20] — 2026-12-08

**xz, bzip2 and the stream dispatch** (the roadmap's 2.9.20: the 2.9.16 dossier's A4 and A6 findings not
already closed; ADR 0012 amended, benchmark doc
[`docs/benchmarks/2026-12-08-2.9.20.md`](docs/benchmarks/2026-12-08-2.9.20.md)). The xz decoder refuses
what `xz -d` 5.8.5 refuses behind valid CRCs (padding before a stream, non-minimal integers, an Index
listing other records, a reserved check ID with no block) and reads a filter chain whole, refusing a
BCJ or Delta chain with `UNSUPPORTED_FORMAT` and a malformed one as corrupt; its state reset costs what
the chunk's lc / lp can read. The xz encoder fits a `dst` its stream fits and is 7-53 % cheaper with
the same bytes. The bzip2 decoder reads what bzip2 1.0.8 reads (more than 18,002 selectors, randomised
blocks) and refuses what it refuses (a run of four with no count, a header cut short after a stream),
with a byte MTF list (4.9x fewer instructions on hostile input, 3.6x on random) and a working set sized
to the call. The buffered stream mode refuses an unknown format at init and closes at finish. New local
`scripts/bzip2-smoke.sh`; `xz-smoke.sh` gains edits behind recomputed CRCs.

### Changed — xz decode

- **Stream Padding only after a stream** (A4-1): zeros before the first stream were skipped, so 32 zero
  bytes decoded as an empty .xz, which `xz -d` calls "File format not recognized". `CORRUPT_DATA` now.
- **Non-minimal integers refused** (A4-2): a multibyte integer whose last byte is 0x00 after another
  (`80 00` for 0) is corrupt, as liblzma's `lzma_vli_decode` has it, in the block header (sizes, filter
  IDs, property sizes) and the Index.
- **The Index digest is SHA-256** (A4-3): the blocks as decoded and the records the Index lists were
  compared by count, both sums and a CRC-32 over the (unpadded, uncompressed) pairs. CRC-32 is linear,
  so an Index listing other records could match (the audit's: six blocks of 21,845 and 43,690 bytes
  listed as 36,561, 28,974, 33,690, 31,845, ...); liblzma's index_hash uses SHA-256, and so does sankoch
  now, through the private SHA-256 of 2.9.14.
- ⚠ **Filter chains read whole and judged** (A4-7): a chain other than LZMA2 alone was
  `UNSUPPORTED_FORMAT`, read no further. Now every filter's ID and properties are read, bounded by the
  header, and a well-formed chain that runs BCJ (x86, PowerPC, IA-64, ARM, ARM-Thumb, SPARC, ARM64,
  RISC-V) or Delta before LZMA2, or names a filter xz does not define, is `UNSUPPORTED_FORMAT`: valid,
  decoded by `xz -d`, not by sankoch (ADR 0012's second recorded difference). A malformed chain
  (LZMA2 not last or twice, a BCJ or Delta filter last, wrong property sizes, a reserved ID, fields
  past the header) is `CORRUPT_DATA` (liblzma says "Unsupported options" for most).
- **Reserved check IDs refused before any block** (A4-8): the refusal came with a block's check, so a
  stream with no block under ID 2, 3, 5-9 or 11-15 decoded (empty), and one with blocks was decoded
  whole first. `UNSUPPORTED_FORMAT` at the stream header now (`xz -d` decodes them unchecked with a
  warning: ADR 0012).
- **A state reset writes what the chunk can read** (A4-5): the 1,847 fixed slots and 0x300 << (lc + lp)
  literal coders, as liblzma resets them, four a step; every reset wrote all 14,135 slots one at a time.
  20,000 one-byte chunks, each a reset: 19.2 → 2.4 µs a chunk at lc = 0, 19.2 → 12.5 at lc = 4
  (`xz -dc`: 0.22 and 1.79). Exact: a property change always comes with a reset that covers it.
- The position contexts (pos_state, the literal's lp bits) count from the dictionary's reset, as
  liblzma's (A4-14): the output offset gave the same decode only because every dictionary reset is
  followed by a probability reset (output-identical; +0.1 % instructions).

### Changed — xz encode

- **A `dst` the stream fits is enough** (A4-4): the encoder stops early once the bytes written plus a
  lower bound on the open chunk pass `dst_cap`, and that bound was the chunk's range-coded bytes, which
  a chunk that goes out raw (2.9.9) can exceed: 100,000 random bytes, a 100,064-byte stream, needed a
  `dst` of 100,589. The bound is now the smaller of the range-coded bytes and the chunk's input so far.
- **The optimal parse's relaxation is a function of its own** (A4-6): the inner loop that relaxes up to
  273 lengths for each rep and the longest match keeps its five hottest values in registers and loads
  the length price where it called for it. Same bytes; instructions -12.3 % on source, -7.0 % on
  records, -21.1 % on random, -43.9 % on zeros with a byte every 550 (bounded_work W1: 4.1-4.5x text at
  spacings 300-1,000 through 2.9.19, over its 4x budget; 1.6-2.3x now).
- **Length prices for the pos states pb reads** (A4-10): 4 rows of 16 were filled per window; a 64-byte
  call 14.2 → 6.6 M instructions (-53 %).
- The interior cut's memo keeps the encode's generation in its own array (A4-13: it sat above bit 40 of
  the key and wrapped after 2^24 encodes, so a long-lived process could take a different, still valid,
  cut). `_xze_enc_err`, never set since 2.9.9's raw chunks, and the write-only `_xze_lp` / `_xze_pb`
  (named like two functions) are gone (A4-11). The BT4 head3 table's size is held to DEFLATE's hash
  width by an `#assert`, and the BT4 walk has its own depth cap, `XZE_BT_DEPTH`, where it read DEFLATE's
  level-9 chain depth (A4-9). Stale comments (A4-12: the window, the match finder's name, the build
  bites, where the lock is taken, the DP fill's docstring, the early stop's bound).

### Changed — bzip2

- **More than 18,002 selectors decode** (A6-1), as bzip2 1.0.8 reads them: each of up to 32,767 is read
  and checked against nGroups, the first 18,002 kept (1.0.7's CVE-2019-12900 fix refused more, which
  some encoders write). `CORRUPT_DATA` through 2.9.19.
- **A block ending inside a run of four is refused** (A6-2): libbzip2 reads the count byte past the
  block (BZ_DATA_ERROR); sankoch emitted the four bytes, under a CRC the stream's writer chose.
- ⚠ **Randomised blocks decode** (A6-3), as libbzip2 1.0.8 decodes them: each byte the walk fetches,
  count bytes too, XORed with the mask BZ2_rNums gives (a writer before 0.9.5 could set the bit).
  `UNSUPPORTED_FORMAT` through 2.9.19.
- **A header cut short after a stream is refused** (A6-4): one to three bytes that begin another
  stream's header (`B`, `BZ`, `BZh`) were dropped; `bzip2 -d` reports an unexpected end. Other trailing
  bytes are still ignored, as the CLI ignores a magic mismatch.
- **The MTF list is bytes, moved a word at a time** (A6-5), index 1 swapped in place: a symbol of index
  255 cost 255 i64 moves (under a 1-bit code, 19x `bzip2 -d` under the lock). Decode instructions:
  -79.6 % on 300,000 symbols of index 255, -72.0 % on random, -6.7 % on text, -3.6 % on records, -4.4 %
  on index 1. The walk (inverse BWT and RLE1) is a function of its own with its locals in registers,
  and the transform vector is `u32` (was `i64`).
- **The working set is sized to the call** (A6-11): the encoder's block arrays to min(the level's block,
  5/4 of the input), the decoder's vector to the stream's level, each grown when a larger one comes. A
  10-byte level-1 encode took 45,349,608 bytes of arena from a cold start and its decode 7,525,400;
  now 374,808 and 723,352. A level-9 decode takes 3,923,352 (the vector's 4-byte entries).
- Comments (A6-8): the header ("decode only, no encoder"; the lock), the unreachable `streams_done == 0`
  check removed.

### Changed — stream.cyr

- ⚠ **The buffered decode mode refuses an unknown format at init** (A6-10), as the other two modes do
  (`stream_decompress_init` returned a context that buffered everything and failed at finish), and
  **finish closes it**: a second finish or a write after it is `INVALID_INPUT` until `stream_reset`
  reopens it, empty (a second finish decoded the buffer again, and a write after finish was appended).
  The formats are the ones `decompress` routes (`_decompress_routes`, held to it by `stream.tcyr`).
- The buffer's growth and writes copy with `memcpy` (A6-9's path, now tested), and the comments that
  still had a context hold the lock until finish say what ADR 0008 does (A6-8).

### Added

- `scripts/bzip2-smoke.sh` / `.py` and `programs/bzip2_smoke.cyr` (A6-7): sankoch's bzip2 decoder
  against `bzip2 -dc` 1.0.8 (verdict and bytes) over `bzip2 -1` .. `-9` output of inputs to 2 MB,
  concatenated streams, 40 crafted blocks (selector counts, nGroups, origPtr, RLE1 tails, randomised
  blocks, level-1 block sizes, trailing bytes) and 3,000 mutants; and its encoder's output at every
  level decoded by `bzip2 -dc`. 3,214 cases, no difference recorded, 0 mismatches (2.9.19's decoder: 11).
- `scripts/xz-smoke.py`'s `struct` group (A4-15): 142 edits behind recomputed CRCs (leading and lone
  padding, non-minimal integers in every field, rebuilt Indexes including the CRC-32 collision,
  reserved check IDs with no block, filter chains `xz` writes and malformed ones, LZMA2 at every
  lc / lp / pb, streams at odd output offsets, one-byte reset chunks). 1,824 cases, 0 mismatches
  (2.9.19's decoder: 35); the filter-chain difference recognized from the block header.

### SIZE baseline

- Unchanged: every one of the 63 rows (xz's and bzip2's included; every change above is
  output-identical).

### Documentation

- ADR 0012 amended (the filter-chain difference; the reserved IDs refused at the stream header; the
  Index digest). Benchmark doc `2026-12-08-2.9.20.md`. CLAUDE.md, roadmap (*Known limitations*: xz,
  bzip2; a new 2.9.22 slot on the maintainer's call: the BCJ and Delta filters decoded, retiring the
  filter-chain difference, with the closing documentation pass moved there from 2.9.21), state,
  README, SECURITY, doc-health, `cyrius-usage.md`.

### Tests

- Tests: `xz_decompress` 7,080 → 7,166 (41 vectors judged by `xz -dc` 5.8.5: padding before and
  alone, non-minimal integers in the Index, a block's sizes and a filter ID, reserved check IDs with
  no block, BCJ / Delta chains as `xz` writes them and 15 built ones, the CRC-32 Index collision, LZMA2
  at five lc / lp / pb after an encode leaves the table dirty, a property change without a dictionary
  reset, a stream at an odd offset, `.lzma` at lp = 4; the decoder's reset writes exactly its slots);
  `xz_compress` 110,100 → 110,126 (exact capacity and 70 / 1 / half below it for random, mixed and text
  input; four outputs' bytes pinned); `bzip2_decompress` 6,512 → 6,571 (30 vectors judged by `bzip2
  -dc` 1.0.8 and Python's bz2: selector counts and a bad selector past 18,002, RLE1 tails, nGroups,
  ten kinds of trailing bytes, two streams, level-1 blocks of 100,000 and 100,001, randomised blocks
  with a count byte among the flipped; the ratio cap across two streams; the randomisation mask over
  300,000 bytes; the vector sized by level); `bzip2_compress` 151,060 → 151,067 (the working set from
  a cold start, the arrays over runs of four); `stream` 179 → 290 (every routed format through the
  buffered mode at 300,000 bytes, 3- to 100,000-byte writes; the growth's OOM; the formats against
  `decompress`; finish closes, reset reopens); `bounded_work` 31 → 50 (W1 swept over six spacings; W5
  the xz reset at lc = 0 against lc = 4; W6 bzip2 MTF index 255 against index 1); `decoder_placement`
  303 → 308 (a three-block level-1 bzip2 stream and two streams, placed); `arena_reset` 157 → 160
  (`lzma_decompress` across a reset); `oom_matrix` 26 → 28 operations, 691 → 705 allocations faulted
  (`.lzma` decode, the buffered stream grown past 64 KiB). 575 → 583 test functions, 4,505,018 →
  4,505,334 assertions.
- `fuzz_xz` adds 2,000 block-header rewrites under a recomputed header CRC (1-4 filters, IDs from LZMA2,
  Delta, the BCJ range and anything, property sizes 0-5, non-minimal IDs; a success must be the
  fixture's bytes) each with zeros before the stream (refused); `fuzz_bzip2` sets the randomised bit in
  half its corruption cases.
- Every fix fails a test when reverted or broken: 40 mutants (17 xz, 16 bzip2, 7 stream), 39 caught and
  one equivalent (A4-14's position base: every dictionary reset is followed by a probability reset, so
  the old base gave the same decode). Three needed a test of their own after the first pass: the
  reset's tail (only a count of the slots sees two stale matched-literal slots), a chain both
  malformed and unsupported (which verdict wins), a bad selector past the 18,002 kept. The price rows'
  mutant changes no verdict and is caught by the SIZE gate; a changed tie in the relaxation run keeps
  every size and is caught by the pinned bytes.

### Verification

- Full local CI: format and lint over every source, test and fuzz file, vet, the census (1,915 names,
  none shared), the profile link gate (12), the kernel-safe tripwire and source gate, the no-SIMD images,
  the aarch64 cross-build, 39 suites (583 functions, 4,505,334 assertions, 0 failed), both raw-include
  suites, 12 fuzzers (the slowest 20 s), the bench and the SIZE gate (63 rows identical). The same 39
  suites and 12 fuzzers pass natively on an M5 Pro (macOS arm64).
- The local differentials on the final sources: `xz-smoke.sh` (1,824 cases, 0 mismatches; 13 filter-chain
  and 16 reserved-check differences recognized), `bzip2-smoke.sh` (3,214 cases, 0 mismatches; 72 encoder
  outputs decoded by `bzip2 -dc`), `tar-smoke.sh` and `zip-smoke.sh` (the .tar.xz / .tar.bz2 envelopes
  and ZIP methods 12 / 95).
- The xz encoder's output, compared byte for byte with 2.9.19's on 42 inputs (14 kinds at 300,000,
  70,000 and 4,097 bytes): identical.

## [2.9.19] — 2026-12-08

**The DEFLATE family and LZ4** (the roadmap's 2.9.19: the 2.9.16 dossier's A1, A2 and A3 findings not
already closed, the encoder constructors' pooled block from 2.9.18, and LZ4 decode's word copies;
architecture note [010](docs/architecture/010-deflate-stored-blocks-and-the-bound.md), benchmark doc
[`docs/benchmarks/2026-12-08-2.9.19.md`](docs/benchmarks/2026-12-08-2.9.19.md)). Every DEFLATE encoder
writes a block stored when that is smaller, and every encode has a published bound; a gzip member's
back-references stop at the member, and bytes after the last member follow `gzip -d`; zlib uses a
dictionary only under FDICT; a raw streaming decoder's count ends at the stream's last byte; LZ4F
frames fit their bound with raw blocks, a declared content size of 0 is unknown, and a source gate
holds the kernel-safe modules to no alloc, syscall or mutex. LZ4 decode copies words.

### Changed — DEFLATE, zlib, gzip decode

- **A gzip member's back-references reach only its own output** (A1-4): the streaming decoder (linear
  and drain) took a member whose first match reached into the previous member's output, which batch,
  `gzip -d` and zlib refuse (`MATCH_OUT_OF_RANGE`). Each member's start is recorded at
  `deflate_dec_reset` and both distance checks start there (architecture 008 rule 6).
- ⚠ **Bytes after the last gzip member** (A1-8), one rule for batch and streaming, `gzip -d`'s: a member
  starts only at `1f 8b`; other bytes end the stream and are ignored (`1f 00` was refused by the
  streaming decoder); a lone `1f` as the last byte is a member cut short, `CORRUPT_DATA` (batch took
  it). A `1f` ending a write waits for the next byte.
- ⚠ **The default 16 MiB ceiling covers a whole gzip stream** (A1-9): batch `gzip_decompress` gave each
  member its own 16 MiB, while the streaming decoder and types.cyr's ceiling bound the whole stream.
  Two 9,000,000-byte members are now `OUTPUT_LIMIT` in both; `gzip_decompress_capped` names a larger
  ceiling.
- **zlib applies a dictionary only to a stream that sets FDICT** (A1-6), batch and streaming, as zlib
  and CPython do: a stream without FDICT whose match reached into a caller's dictionary decoded.
  `zlib_dec_init_dict` copies and hashes the dictionary at init (A1-7): it kept the caller's pointer
  and read it when the DICTID arrived, so a reused buffer failed a valid stream.
- **A raw streaming decoder's count ends at the stream's last byte** (A1-10): the write that reaches
  the end gives back the whole bytes its accumulator read past it (up to 7 since 2.9.5), so a caller
  finds what follows at `input + consumed`; the zlib / gzip wrappers no longer rewind themselves.
- `deflate_decompress_dict` refuses a negative `dict_len` and a NULL dictionary with `INVALID_INPUT`
  (A1-5: the first wrote before `dst`, the second read address 0).
- Stale comments (A1-13): the streaming decoder's section header (bite 1's stored-only limit, the lock
  held from init to finish), the CLOSED states, `deflate_dec_produced`, `stream_decompress_finish_inc`,
  huffman.cyr's long-code note.

### Changed — DEFLATE, zlib, gzip encode

- **Stored blocks when smaller** (A2-2): every encoder (raw, zlib, gzip; levels 1-9; batch and
  streaming) prices each block against the stored blocks of its bytes and writes the smaller, as zlib's
  `_tr_flush_block` does. Random input: 105,471 → 100,035 bytes at levels 1-3 and 100,303 → 100,035 at
  4-9 for 100,000 bytes (it grew 5-12 %); text is unchanged but for levels 1-3, which now end a block
  every buffer of symbols (+2 to +5 bytes on 100 KB; streamed, no empty stored block closes the
  stream). A streaming encoder keeps a pending block's bytes in its window while it can (architecture
  010).
- **The lazy parse's inserts start past the waiting match's first byte** (A2-1), as zlib's
  `deflate_slow`: levels 2-3 inserted it twice, so its hash chain pointed at itself. Levels 2-3 shrink
  1.9-8.0 % on the identity corpus (T8 re-recorded).
- **Levels** (A2-6): `-1` is 6 (zlib's `Z_DEFAULT_COMPRESSION`; it was 1), other levels outside 1-9
  clamp; the five settings are documented; `deflate_compress` is level 1, as before, and says so (the
  ZIP batch writer too).
- **Arguments** (A2-3, A2-4): a negative length, a negative capacity or a NULL input with bytes is
  `INVALID_INPUT` in the six batch entries and poisons a stream (`deflate_enc_write` and the wrappers
  returned success, and gzip wrote an ISIZE of ~4 GiB); a capacity near `INT64_MAX` is held to 2^62
  (the emitter's pointer bound wrapped, so every encode failed).
- The length builders' errors are returned (A2-9), and `DENC_LOOKAHEAD == LZ77_MAX_MATCH` is an
  `#assert`. The gzip dictionary encoder's comment says what reads its streams (A2-5: nothing standard;
  zlib's gzip mode does not). Stale and misplaced comments in lz77.cyr, deflate.cyr, huffman.cyr and
  bitwriter.cyr (A2-8); the encoder context's unused slots documented (A2-7).
- `zlib_enc_init` / `gzip_enc_init` give the inner encoder's pooled block set back when their own
  allocation fails (2.9.18's decoder fix, for the encoders), and so does an encoder whose table init
  fails; `deflate_dec_init_dict` gives its pooled table back when the dictionary's scratch fails.

### Changed — LZ4

- **A declared content size of 0 is unknown** (A3-1), as liblz4 reads it: batch and streaming refused
  such a frame with data, which `lz4 -d` decodes.
- **LZ4F blocks that do not compress are written raw** (A3-2): the compressor gets at most the block's
  size minus one, and its `BUFFER_TOO_SMALL` means raw, as in liblz4's `LZ4F_compressBlock`; through
  2.9.18 a frame at exact capacity, or at liblz4's `LZ4F_compressFrameBound`, failed on such a block.
  An empty frame needs 15 bytes (19 were asked). Batch and streaming frames share one block writer
  (A3-10), byte-identical to 2.9.18's when they succeed.
- The streaming decoder reports a failed buffer growth as `OOM` (A3-3; it said `BUFFER_TOO_SMALL`,
  which tells a caller to grow `dst`). A negative length, a NULL input with bytes, or a NULL `dst` is
  refused by `lz4_compress`, `lz4f_compress`, `lz4f_enc_write` and `lz4f_enc_init_via` (A3-5).
- **Decode copies 8 bytes a step** (literals, and matches by offset: 8 or more, 1, 2-7), exactly:
  instructions a byte 63.7 → 48.2 on source text, 55.2 → 24.1 on records, 44.2 → 3.5 on zeros and
  4.4 on random; 204 → 242 MB/s on 2.9.16's source corpus.
- The four-byte accumulators of the streaming decoder are one helper, the little-endian words
  `store32`, a dead clamp gone (A3-10); stale comments on the lock, the buffer's growth and its
  footprint, the enum, the encoder calling a decoder (A3-9).

### Added

- `deflate_compress_bound`, `zlib_compress_bound`, `gzip_compress_bound`, `lz4_compress_bound`,
  `lz4f_compress_bound(n, block_max_id, block_checksum)` (A2-2, A3-2); `deflate_decompress_consumed`
  (A1-11: `deflate_bytes_consumed()` reads a process-wide count another thread's inflate can replace;
  it is documented single-threaded).
- `scripts/core-gate.sh` (A3-4), in CI and release: the `[lib.core]` modules call only each other and
  builtins, and name no alloc, syscall, mutex or lock; `--self-test` plants nine forbidden forms.
  `core_smoke` could not see them (the stdlib is prepended); its comments and CI's now say so.
- `scripts/lz4f-smoke.sh` gains the encode direction (A3-6): every input through both encoders at
  every block maximum, with and without block checksums, decoded by `lz4 -dc`, each block within the
  end conditions; and content-size-0 frames.

### SIZE baseline

- Rewritten for three rows, all A2-2's stored blocks on random input: `deflate6_rand_4K` 4,141 →
  4,101, `deflate6_rand_64K` 65,719 → 65,556, `deflate6_rand_256K` 262,858 → 262,224 (5 bytes a stored
  block). The other 60 rows are unchanged.

### Documentation and comments

- Architecture note **010** (the stored blocks and the bound: the four facts it rests on, what not to
  change without re-reading it); architecture 008's rule 4 (the stream end gives back its read-ahead)
  and a rule 6 (a gzip member's history). README: sizing `dst` (the bounds), the levels, the dictionary
  readers, gzip's rules after the last member, LZ4F's content size and encode direction. Benchmark doc
  `2026-12-08-2.9.19.md`. CLAUDE.md, roadmap, state, SECURITY (the advisory), doc-health,
  `cyrius-usage.md`.

### Tests

- Tests: `gzip_decompress` 1,220 → 1,263 (a member reaching into the one before, through the
  per-symbol path and the fast phase, batch, linear and drain; bytes after the last member, split at a
  `1f` with FHCRC; the whole-stream ceiling at 18 MB); `deflate_decompress` 2,545 → 2,946 (the
  dictionary's arguments; the stream end's exact count at levels 1 / 5 / 9 with 0-12 bytes after, in
  chunks of 1-33 bytes, one write and drain, and `deflate_decompress_consumed`); `zlib_decompress`
  1,316 → 1,327 (a dictionary without FDICT, the buffer reused after init); `detect_error` 621 → 667
  (the encoders' constructors and the dictionary init under OOM, the encode arguments, a capacity of
  INT64_MAX, the level map); `deflate_paths` 74 → 88 (T8 re-recorded for 27 of 70 rows; T17 the bounds
  and stored blocks, 547 encodes, each again into exactly its bound flush against a guard page; T18
  guarded exact capacity, 2,475 cases; T19 a `_via` encoder across a table reset; T20 the length
  builders' Kraft sums and caps on 20,000 sets; T21 a stored block ending at a lazy parse's waiting
  match); `decoder_placement` 299 → 303 (T3d: drain mode, each write placed on both sides, the rest of
  a stopped write moved); `oom_matrix` 24 → 26 operations, 651 → 691 allocations faulted (the drain
  decoders, the dictionary decoder inits); `lz4_decompress` 7 → 17 (the 16 MiB ceiling on literals and
  on a match, nothing written past it; every offset 1-20 against every length 4-80, placed);
  `lz4f_decompress` 328,007 → 328,021 (content size 0; the buffer's growth under OOM, frame and
  legacy); `lz4f_compress` 3,011,474 → 3,011,492 (exact capacity and the bounds at every block maximum,
  with and without checksums, batch and streaming; the arguments; every block's end conditions). 553 →
  575 test functions.
- `fuzz_deflate` adds 150 drain-mode decodes placed on both sides of each write (inputs up to 200 KB,
  some ending within 258 bytes of the ring's limit; changed streams must get one verdict from drain,
  linear and batch) and 120 dictionary streams with batch work between their writes (byte-identical to
  the same stream alone; decoded with the dictionary both ways). `fuzz_lz4` re-wraps a share of its
  frames as encoders other than sankoch's write them (a content size, true or 0; a dictionary id; linked
  blocks with a block whose match reaches into the one before).
- Every new rule's test fails against a mutant of it: 62 mutants, 58 caught. Two are equivalent by
  construction (after a slide the pending block's start is at least 32,510 bytes in, so stored never
  wins with it either, architecture 010; a run of one byte also copies right through the 2-7 path,
  which the special case only speeds). Two are 2.9.16's A1-1 (the drain give-back off), which the new
  drain harnesses do not reach and `deflate_stream`'s sweep catches. The first pass caught 52 of 61;
  each gap was a test's: a fast-phase vector that stopped before its match, a waiting match at a
  buffer's end that needed constructing, a ceiling check whose verdict the trailing literals repeat
  (now: nothing is written past it), the wrappers' negative capacity.

### Verification

- Full local CI: format and lint over every source, test and fuzz file, vet, the census (1,897 names,
  none shared), the profile link gate (12), the kernel-safe tripwire and the new source gate (its
  self-test too), the no-SIMD images, the aarch64 cross-build, 39 suites (575 functions, 4,505,018
  assertions, 0 failed), both raw-include suites, 12 fuzzers (the slowest 18 s), the bench and the
  SIZE gate (63 rows, the three above rewritten). The first run's three long lines in new tests were
  wrapped and those files re-run.
- The local differentials: `lz4f-smoke.sh` (5,035 decode cases, 0 mismatches; 207 encoded frames
  decoded by `lz4 -dc`, every block within the end conditions), `deflate-flush-smoke.sh` (RFC 7692
  frames both ways against Python's zlib), `zip-smoke.sh` and `tar-smoke.sh`; 1,350 DEFLATE-family
  outputs (every level, batch and streamed, raw / zlib / gzip) decoded by Python's zlib.
- Natively on the M5 Pro (macOS arm64): 39 suites and 12 fuzzers, 51 of 51 pass. Its scratch directory
  was removed.

## [2.9.18] — 2026-12-08

**tar and ZIP** (the roadmap's 2.9.18: the 2.9.16 dossier's A7 findings and A10-3, with the research note
on libarchive 3.8.10; [ADR 0014](docs/adr/0014-tar-pax-global-records.md), benchmark doc
[`docs/benchmarks/2026-12-08-2.9.18.md`](docs/benchmarks/2026-12-08-2.9.18.md)). The tar cursor reads
what GNU tar writes and refuses a PAX global path, linkpath or size as bsdtar does; both symlink ledgers
take a seeded hash and fold case; a ZIP member decodes into its declared size, so members past 16 MiB
extract and a forged size writes nothing past itself; the non-recursive zip bomb is refused; a ZIP
with bytes before or after it reads; `detect_format` and `tar_open_auto` know LZ4 frames and streams
led by skippable frames.

### Changed — tar

- ⚠ **A PAX global `path`, `linkpath` or `size` refuses the next entry** (`SANKOCH_ERR_TAR_UNSUPPORTED`;
  ADR 0014). Through 2.9.17 the cursor applied them to every later entry, as GNU tar does; bsdtar
  3.8.10 refuses them (a global `size` splits an archive differently for two tools). That also ends
  A7-2's cost: a 1 MiB global path was re-checked for every later entry (10.9 ms a 512-byte header).
  Other global keys (git archive's `comment`) are read past; an empty value deletes the key.
- **What GNU tar writes reads** (A7-8, A7-9, A7-25): base-256 sizes and mtimes (GNU's default format
  for a file of 8 GiB or more; a negative or past-2^63 size is `BAD_HEADER`, a negative mtime -1);
  signed-char header checksums (pre-POSIX tars; GNU tar accepts either sum); typeflag `7` as a file;
  GNU incremental `D` (dumpdir) entries as directories, their data passed over and not returned by
  `tar_read`; an empty PAX value as no override (it made the entry `UNSAFE`).
- **The symlink ledger** (A7-3, A7-11): buckets come from MurmurHash3's finalizer over the hash and a
  per-ledger seed from `getrandom` (the archive's addresses where it fails), not FNV-1a's low bits,
  which names can be chosen to share: 8,192 such names left one probe run of all 8,192; now the
  longest is 23-50 (tar) and 6-9 (ZIP), and 32,768 take a tar walk 1,455 → 90 ms and `zip_open`
  1,098 → 26 ms (random names 78 → 90 and 19 → 26 ms, the mix and the case fold). ASCII case is folded, so on a
  case-insensitive filesystem `ESC/x` no longer writes through a planted `esc` (on a case-sensitive one
  this only refuses more). Unicode normalization is not folded; the header says so.
- **Windows drive names** (A7-24): a path or symlink target starting `C:` is `UNSAFE`; a `:` later in a
  name (`File::Spec.3pm`) stays a name.
- `tar_open_auto` sniffs LZ4 frames (`tar -I lz4`, legacy `lz4 -l` frames too) and zstd or LZ4 led by
  skippable frames (pzstd, libarchive 3.8.10's research note; A10-3); `[lib.tar]` carries the
  kernel-safe LZ4 decoder for it.

### Changed — ZIP

- **Each member decodes into its declared size** (A7-4, A7-5): the decoder's capacity and ceiling,
  every method. Through 2.9.17 DEFLATE, bzip2 and xz members over 16 MiB could not be extracted (the
  writer writes them), and a zstd member decoded up to `dst_cap` past a forged size and the ratio cap.
  A member that decodes past its declared size is `CORRUPT_DATA`, with nothing written past it.
  (2.9.17's note that method 93 would use the zstd ratio cap: the declared size bounds every method
  alike, so it does not.)
- ⚠ **Overlapping members are refused at `zip_open`** (A7-6): records sharing data (the non-recursive
  zip bomb: 1,000 records naming one member made 1 GB from 52 KB, each under the ratio cap) or a member
  running into the directory are `CORRUPT_DATA`, as Info-ZIP unzip refuses them. The check reads every
  local header and sorts the spans only when they are out of order: `zip_open` of 65,600 members
  9.4 → 11.7 ms.
- **Bytes before or after an archive** (A7-16): a self-extractor's stub, or trailing bytes, read as
  unzip, bsdtar and Python read them (the directory's offset corrected by the gap, the Zip64 record
  found before its locator). A directory running past its end record is refused.
- **Local and central headers compared** (A7-17): the name, the method and the encryption bit must
  agree, or the member is `CORRUPT_DATA` (`UNSUPPORTED_FORMAT` encrypted), as Python's zipfile has it.
- **The writer** (A7-13 to A7-15, A7-19): a size or offset equal to 0xFFFFFFFF takes Zip64 (sankoch's
  reader refused such an archive); the directory's "version needed" follows the method and Zip64
  (4.6 bzip2, 6.3 zstd / xz, 4.5 Zip64; it said 2.0 for every member) and its flags the local header's
  (bit 3 for a streamed member); a streamed member stops before 4 GiB - 1 with `OUTPUT_LIMIT` (its data
  descriptor kept the sizes mod 2^32); a streamed member's CRC state and encoder come from the writer's
  allocator.
- The ZIP name guard refuses Windows drive names (A7-24); the ledger is seeded and case-folded as tar's
  (A7-3, A7-11), and its verdict is returned apart from the hash (A7-12, refuted but tidied: -1 meant
  both "unsafe" and a hash).

### Added

- `tar_close(cur)` (A7-18): a walk that stops early gives the gzip cursor's ring and tables back to the
  pools, as the end or an error does (an abandoned cursor kept about 115 KB); an open that fails after
  making its decoder gives it back too, as does a gzip / zlib drain decoder whose own constructor fails
  part-way (`_gdec_new`, `_zdec_new`, `_ddec_new_drain`).
- `zip_bound_member_streamed(nlen, ulen)` (A7-7): a streamed member's bound. `zip_bound` covers members
  `zip_add` writes, which fall back to STORE; a streamed DEFLATE member cannot, and the streaming
  encoder writes no stored blocks until 2.9.19's A2-2, so 1 MiB of random bytes needed 2.7 KB more than
  `zip_bound` gave. The new bound covers 9 bits a byte plus a block's header every 16,381 symbols.
- `detect_format` returns `FORMAT_LZ4F` for LZ4 frames and legacy frames, and classifies a stream led
  by skippable frames by the frame after them (A10-3).
- The xz and bzip2 decoders' inner entries take an output ceiling (`out_max`, 0 = the 16 MiB default),
  as DEFLATE's and zstd's do, for the ZIP reader.
- Tests: `tar` 198 → 317 (T3 / T7 rewritten for global records; T10 global records and A7-2's shape;
  T11 header variants; T12 drive names; T13 a PAX copy under every allocation failure, both cursors;
  T14 the ledger under 8,192 chosen collisions, and case; T15 `tar_close` and failed opens; T16
  `tar_open_auto` over LZ4, legacy and skippable-led streams); `zip` 315 → 506 (17 MiB members in every
  method, forged sizes in four methods, overlaps and directory order, prefixes and trailing bytes with
  Zip64, local mismatches, the sentinel values, version needed and flags, the 4 GiB stream limit, the
  streamed bound on random and 9-bit input, an arena writer streaming, the ledger flood, case and
  drives); `detect_error` 605 → 621 (frames, skippable frames, the decoder constructors' pools).
  `fuzz_tar` builds the new header shapes and walks 1,500 archives placed against a guard page;
  `fuzz_zip` reshapes 400 archives of every method (a prefix, trailing bytes, reordered or shared
  records, a changed local name), placed against guard pages, each member extracted at and one byte
  under its size. Every new rule's test fails against a mutant of it (79 mutants run). W14, the end
  record's Zip64 at exactly 0xFFFFFFFF, needs a 4 GiB archive: by inspection, as is the streamed
  member's compressed size reaching 4 GiB. One mutant was equivalent (the directory's span with its
  length zeroed still overlaps a member), and two checks the mutants showed redundant were removed
  (`detect_format`'s return for skippable frames only, the skippable stepper's bound).
- `scripts/tar-smoke.sh` adds pzstd, `lz4` and `lz4 -l` archives and archives whole incremental trees
  (directories as `D` entries); `scripts/zip-smoke.sh` adds prefixed and trailing archives, a
  must-refuse overlap (unzip refuses it too) and checks version needed and flags against the local
  headers.

### Documentation and comments

- ADR 0014 (PAX global records), an amendment to ADR 0011 (memory, `tar_close`, the dumpdir
  difference). The tar header's usage loops compile (A7-20: assignment in an expression); stale
  comments in `tar.cyr`, `zip.cyr` and `zip_methods.cyr` fixed (A7-21: the 512 MiB ceiling that is 16
  MiB through `tar_open_auto`, `TAR_ERR_*`, the context sizes, the duplicated and misplaced docs,
  method 14's reason). `zip_writer_init` is `zip_writer_init_a(0, ...)`, `zip_add` and `zip_add_any`
  share one body, and the per-byte copies are `memcpy` (A7-22). README, CLAUDE.md, roadmap, state.

### Verification

- Full local CI: lint, format, vet, the census (1,876 names, none shared), the profile link gate (12),
  the kernel-safe tripwire, the no-SIMD build, the aarch64 cross-build, 39 suites (553 functions,
  4,504,457 assertions), 12 fuzzers (the slowest 18 s), the bench and the SIZE gate (63 rows, none
  changed). `scripts/tar-smoke.sh` (11 envelopes and formats, byte-identical trees) and
  `scripts/zip-smoke.sh` (16 archives) pass on the final tree. Every suite and fuzzer natively on the
  M5 Pro (49 / 49).

## [2.9.17] — 2026-12-08

**zstd conformance** (the roadmap's 2.9.17: the 2.9.16 dossier's A5 findings and the external research's
Z cases; [ADR 0013](docs/adr/0013-zstd-decoder-verdicts.md), benchmark doc
[`docs/benchmarks/2026-12-08-2.9.17.md`](docs/benchmarks/2026-12-08-2.9.17.md)). The zstd decoder now
accepts and refuses what `zstd -d` 1.6.0 does, measured by a new standing differential, with three
recorded differences; its errors are `SANKOCH_ERR_*` codes, its output has the 16 MB ceiling every
other decoder has, and an OOM latch, an encoder epoch slip and a level-ladder inversion are gone.

### Changed — the decoder's verdicts (ADR 0013)

- **Frames are independent** (A5-5; CVE-2026-124851's class): a match may not reach the previous
  frame's output. Through 2.9.16 one could, copying the last frame's bytes.
- **Frame header rules** (A5-10): a nonzero Dictionary_ID (RFC 8878 erratum 9223; sankoch has no
  dictionaries), the reserved header bit, and a windowLog over 31 are `SANKOCH_ERR_UNSUPPORTED_FORMAT`.
  Through 2.9.16 a dictionary frame decoded as if it had none.
- **Bytes after the last frame are `SANKOCH_ERR_CORRUPT_DATA`** (A5-10), as the reference has them.
  Through 2.9.16 decoding stopped there with success. A lone skippable frame decodes to nothing.
- **Block_Maximum_Size** (A5-7), min(Window_Size, 128 KiB): no block, RLE block output, literals
  section or block output beyond it. A 4-byte RLE block made 2 MiB through 2.9.16.
- **The window** (A5-13): no offset past the frame's Window_Size (format document 0.4.6). The decoder
  now enforces what an encoder's frame declares; sankoch's own never reaches it.
- **Sequences** (A5-8): Number_of_Sequences 0 by its value, in either form, with nothing after it
  (erratum 9267: the 2-byte form was refused, bytes after the 1-byte form accepted); the reserved
  mode bits must be 0; the bitstream must be consumed exactly, none left and none read past its start.
- **Huffman literals** (A5-8, A5-9): each stream must end exactly; the weights must leave a power of
  two for the implied last weight and give an even count, at least two, of weight-1 symbols, with at
  most 255 sent. A tree that broke these came out short, its tail from an earlier table.
- **Errors** (A5-3): every return is a `SANKOCH_ERR_*` code. A full `dst` is
  `SANKOCH_ERR_BUFFER_TOO_SMALL` (it was -1 or -52), so `tar_open_auto` grows its buffer for a `.tar.zst`
  with no content size (`tar --zstd`, a pipe into `zstd`), which failed to open past
  max(8 × its length, 1 MiB); an allocation failure is `SANKOCH_ERR_OOM`; a reserved block type
  `SANKOCH_ERR_INVALID_BLOCK_TYPE`; input that is not zstd `SANKOCH_ERR_INVALID_INPUT`; the rest
  `SANKOCH_ERR_CORRUPT_DATA`.
- ⚠ **The 16 MB `DECOMPRESS_MAX_OUTPUT` ceiling** (A5-3): `zstd_decompress` and
  `decompress(FORMAT_ZSTD)` stop at it with `SANKOCH_ERR_OUTPUT_LIMIT`, as every other decoder here does.
  Through 2.9.16 zstd alone was bounded only by `dst_cap`. A caller decoding more uses the new
  `zstd_decompress_capped(src, len, dst, cap, max_output)`.
- **Recorded differences** (ADR 0013): a Huffman stream that does not end exactly is refused (RFC 8878,
  and the reference's next release; 1.6.0's fast four-stream path decodes it); a window over 2^27 is
  decoded (the CLI refuses it without `--long`; sankoch decodes in one shot); an offset past
  Window_Size is refused. 12-bit Huffman codes stay refused (RFC 8878's limit is 11; 1.6.0 accepts 12).

### Added

- `zstd_decompress_capped(src, src_len, dst, dst_cap, max_output)` and
  `zstd_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio)`, the peers of the gzip / zlib /
  xz / bzip2 forms (2.9.18 uses the ratio cap for ZIP method 93, A7-5).
- `scripts/zstd-smoke.sh` is a verdict differential (it was 40 valid frames under `/tmp`):
  `scripts/zstd-smoke.py` builds about 3,200 cases (the CLI's frames at four levels, with and without
  checksums and content sizes, small windows, `--long`, concatenations and skippable frames; 43 frames
  built by hand for every rule above; dictionary frames; 3,000 seeded mutations), asks `zstd -d -c` for
  each verdict, and `programs/zstd_smoke.cyr` decodes them. 0 mismatches over four seeds (12,860
  cases), outside the recorded differences, each recognized from the stream: the window from the
  frame header, the Huffman end by a second decode with only that check off (`_z_huff_endchk`, a seam
  only the driver sets), which must succeed with the reference's length. Floor: zstd 1.6.0.
- Tests: `zstd_decompress` 12 → 67 (D3 frames, D4 blocks, D5 errors and limits); `zstd_compress`
  196 → 199 (A5-12's epoch after an OOM, A5-14's journal against a full copy at every level);
  `oom_matrix` 5 → 7 (a Huffman-literal zstd stream, so the sweep faults the Huffman table's slabs:
  A5-2); `heap_growth` 401 → 406 (200 frames of Predefined and RLE tables decode with no growth:
  A5-4); `tar` 189 → 198 (T9: a `.tar.zst` with no content size, 2.5 MiB). `fuzz_zstd` gains 300 frame
  streams with known verdicts (skippable frames between frames, a dst one short, the cap at and under
  the output, junk after the last frame, the reserved bit, a Dictionary_ID), and every fuzzed decode
  must return a length or a `SANKOCH_ERR_*` code. Every new check fails against a mutant of the rule it
  pins (19 decoder rules; the literal-size and weights-power-of-two rules are each backed by another,
  recorded as equivalent).
- SIZE rows `zstd2_ints_108K`, `zstd6_ints_108K` and `zstd9_ints_108K` (63 rows; the baseline rewritten
  for these three alone, no existing row changed).

### Fixed

- **The Huffman table's OOM latch** (A5-2): a failed second slab left the first set, and the next
  decode stored through a NULL table. Each slab is allocated on its own now, and every decoder
  allocation failure reports `SANKOCH_ERR_OOM`.
- **The encoder's epoch after an OOM** (A5-12): a call whose first allocation failed still ran a
  sequence parse, which allocated the LZ tables at epoch base 1, and the next call read that call's
  entries as its own (level 3 wrote 4 bytes more than a cold call). A call that has failed to allocate
  no longer parses.
- **The head journal's silent cut-off** (A5-14): its capacity is a knob (`_ze_jcap`), an insert it
  cannot record is counted (`_ze_jover`), and a test holds the journal's bytes to a full copy's.
- **`zstd_content_size`'s overflow** (A5-11): frame sizes summing past 2^63 - 1 are unknown (-1); they
  wrapped to a small size.
- **The level ladder on ascending integers** (A5-17): levels 7–9 also try level 2's shallow parse in
  their per-block best-of, keeping the smallest block. On 108,890 bytes of `printf "%d "` integers
  levels 7–9 wrote 14,422 bytes to level 2's 13,898; they now write 13,898 (`zstd -9`: 14,251), at
  about 3 % more time on mixed source, where the output is unchanged. Levels 5 and 6 still write
  14,422: the extra parse cost them 43 % and changed nothing on other data.

### Documentation and comments

- ADR 0013 (the verdict policy and its differences). The zstd module's stale comments (A5-15: "decode
  only", single-segment frames only, lock-free, the reader allocations, the reset at frame start,
  Predefined-only sequence coding) rewritten; `_zs_lastll` (written, never read) removed; the constant
  tuning knobs' dead branches kept on purpose and said so (A5-16). `cyrius.cyml`'s `[lib.zstd]` comment
  names the runtime it carries. README (the zstd paragraph, the capped and ratio-capped forms),
  CLAUDE.md, the usage guide, roadmap, state.

### Verification

- Full local CI: lint, format, vet, the census (1,857 names, none shared), the profile link gate (12),
  the kernel-safe tripwire, the no-SIMD build, the aarch64 cross-build, 39 suites (532 functions,
  4,504,131 assertions), 12 fuzzers, the bench and the SIZE gate (63 rows). `scripts/zstd-smoke.sh` 0
  mismatches on the final tree. Every suite and fuzzer natively on the M5 Pro (49 / 49).

## [2.9.16] — 2026-12-08

**The 2.9.x cap: a deep P(-1) audit of the whole library, and its HIGHs repaired** (the roadmap's 2.9.16;
dossier [`docs/audit/2026-12-08-2.9.x-closeout.md`](docs/audit/2026-12-08-2.9.x-closeout.md), benchmark
doc [`docs/benchmarks/2026-12-08-2.9.16.md`](docs/benchmarks/2026-12-08-2.9.16.md)). Ten adversarial
reviews, one per area, each finding verified by a second reviewer with probes of its own, and external
research since the last audit: **7 HIGH · 22 MEDIUM · 35 LOW · 57 INFO**. All seven HIGHs are fixed
here, with two MEDIUMs, a LOW and four INFOs (five more partly); every other finding has a release,
2.9.17–2.9.21, one area each, and 2.10.0 opens after the last. Every fix is pinned by a test and every
test mutation-checked. Before the cut, four more reviewers read the release itself (the dossier's
*Release review*): they found one regression in it, fixed below, a test gap and 15 stale document
claims, all corrected.

### Fixed

- **zstd: Repeat mode after a Predefined or RLE table (A5-1, HIGH).** Only an FSE_Compressed table was
  recorded as a stream's "previous table", so Repeat after Predefined or RLE reused an older table
  (silently wrong: `abababcdcdcdededef` where `zstd -d` gives `abababcdcdcdefefef`) or none (refused).
  Every mode now sets the slot: the three Predefined tables are built once and kept (they were built
  fresh, about 3.9 KB from the arena, in every block that used them: A5-4), RLE builds into the
  stream's pooled table.
- **zstd: the content checksum and Frame_Content_Size are verified (A5-6, HIGH; RFC 8878 erratum
  9228).** Neither was read: 104 of 150 single-bit corruptions of a reference frame decoded to wrong
  bytes with success. A frame whose output is not its declared size is `SANKOCH_ERR_CORRUPT_DATA`; one
  whose XXH64 (a private implementation, low 32 bits, ~4.2 GB/s) does not match is
  `SANKOCH_ERR_CHECKSUM_MISMATCH`. An 8-byte size of all ones means unknown, as `zstd -d` and
  `zstd_frame_content_size` read it (the first cut refused it; the release review caught that). A
  checksummed CLI frame decodes 3 % slower.
- **tar: an old-GNU header's atime / ctime read as a ustar prefix (A7-1, HIGH).** GNU tar's default
  format keeps them at offset 345, and `--listed-incremental` fills them, so `file.txt` came back as
  `15306072067/file.txt`. The prefix is joined only under POSIX's `ustar\0` magic, as GNU tar and
  libarchive read it.
- **DEFLATE drain mode: the end-of-stream rewind (A1-1, HIGH) and a stall (A1-3).** A drain-mode write
  that stopped on a full ring kept the bytes in its bit accumulator; the next write could finish the
  stream from them alone, and the zlib / gzip wrappers' rewind to the trailer then pointed before that
  write's input (up to 7 bytes: a fault against a guard page, a valid stream refused when the caller
  reuses one buffer for its chunks, a negative return from `zlib_dec_write`). A raw stream whose last
  symbols sat there could never be finished. Such a stop now gives back every byte of the write still
  held, the partly read one included (`_ddec_give_back`; the next write drops the bits already
  decoded, `ctx + 288`, `DDEC_CTX_SIZE` 288 → 296), and the wrappers refuse a rewind larger than the
  write. Architecture 008 rule 4 corrected.
- **DEFLATE: a decoder suspended in a dynamic header across `alloc_reset()` (A1-2, HIGH).** The
  code-length order table was a lazy arena global the reset hook zeroed under a context suspended in
  `DYN_CL_LENS`: its next write read through NULL. The table is BSS now, filled once; the two length
  workspaces, which only ever lived in a context's own block, are no longer arena slabs (A1-12).
- **The checksum entries and threads (A10-1, A10-2, HIGH).** `crc32`, `crc32_update`, `crc64`,
  `crc64_update` and `crc32_bzip2` ran the arena guard without the lock, so after an `alloc_reset()`
  one could drop tables a locked call on another thread was building (SIGSEGV, 3 of 3 runs); CRC-64
  and CRC-32/BZIP2 published their tables before filling them (375 and 1,133 wrong of 6,000 concurrent
  first uses) and rebuilt them on every call (A10-9). Every public checksum entry now takes the lock
  around an `_inner` body (the codecs call the `_inner` forms and the `_build` builders), and skips it
  only when `_sankoch_arena_quiet()`, a read-only check, finds the canary armed and intact and the table
  published, so the reset path runs only under the lock; builders build in a local and publish last,
  and `_sankoch_arm_canary` stores the magic (after a barrier) before it publishes the canary. A 1 KB
  `crc32()`: 117 ns at 2.9.15, 182 with the lock alone, 122 with the fast path. The xz and bzip2 rows
  of the bench run 7–11 % faster for A10-9's early return.
- **Brotli encode: context-map codes chosen from clobbered counts (A9-1).** `_bre_complex_plan`
  recounted the code-length symbols into the buffer `_bre_store_cmap` had counted the map into, before
  the smoothed-or-raw choice read it: 174 of 3,000 synthetic maps cost more with smoothing (up to 34
  bits). It has its own scratch now. No bench input changes size.

### Added

- `tests/tcyr/zstd_decompress.tcyr` (12 assertions): frames the encoder never writes, against
  `zstd -d` 1.6.0 (Repeat after each mode; content size, the all-ones and 2^63 sizes; checksums at 13
  lengths from 0 to 100, each flipped).
- `scripts/size-gate.sh` and `tests/bcyr/size-baseline.txt`: CI compares the bench's SIZE rows, now
  60 (13 new: zstd, xz, bzip2 and Brotli on records; xz and bzip2 on text; Brotli at qualities 1, 4, 6,
  9, 10 and 11 on alice29), with the baseline: a change in the size of any of the 60 pinned outputs
  (every encoder, at the levels and inputs listed) fails until the baseline is rewritten with the
  reason here. The Brotli, xz and bzip2 encoders were not gated before.
- Cells: `deflate_stream` (the ring's limits: 601 output lengths × 3 formats × 2 corpora, with and
  without bytes after the stream, the rest of the input in place or in a fresh buffer after a guard
  page; 13 assertions), `arena_reset` (an unlocked `crc32` during a detected reset; concurrent first
  uses of all three tables; a suspended dynamic header across `alloc_reset()`; the inventory warms all
  three Predefined zstd tables; 143 → 157),
  `tar` (old-GNU and v7 headers' bytes at 345; 180 → 189), `brotli_compress` (E14: no context map
  dearer with smoothing; 155 → 157), `deflate_paths` (the public bit-stream helpers; 56 → 74), `zip`
  (`zip_entry_is_dir` / `_csize` / `_crc`; 311 → 315).
- `scripts/tar-smoke.sh`: a GNU incremental archive (`inc`, `--listed-incremental`).

### Changed

- `scripts/xz-smoke.sh` refuses an xz older than 5.8.5 and `scripts/lz4f-smoke.sh` an lz4 older than
  1.11.0 (older releases give verdicts the corpora are not measured against); `brotli-smoke.sh`
  accepts brotli 1.2.1.
- `scripts/tar-smoke.sh` and `programs/tar_smoke.cyr` keep their files under `build/tar-smoke/`
  (they wrote under `/tmp`); `scripts/compare-sizes.sh` reads `tests/bcyr/sankoch.bcyr` (it named a
  path that no longer exists).
- `oom_matrix`'s floor 695 → 651 allocations (A1-2's three slabs in each of the 19 operations that
  decode DEFLATE; the tar cursor no longer copies a v7 header's prefix bytes).

### Removed

- `_deflate_write_literal`, `_deflate_write_match` (deflate.cyr) and `_cst_llp`, `_cst_lpart`
  (cost.cyr): private, unreferenced. The public helpers nothing in the tree called (`br_byte_pos`,
  `br_remaining`, `bw_write_bit`, `bw_write_bits_msb`, `bw_write_u16le`, `bw_write_u32le`,
  `zip_entry_crc`, `zip_entry_csize`, `zip_entry_is_dir`) are kept as API and now tested.
- `scripts/cross-compat.sh`, an empty stub.

### Documentation

- Roadmap: 2.9.16 shipped; **2.9.17 zstd conformance, 2.9.18 tar and ZIP, 2.9.19 the DEFLATE family
  and LZ4, 2.9.20 xz / bzip2 / stream, 2.9.21 Brotli / runtime / docs**, each listing its finding ids;
  *Known limitations*: the speed against the references (the dossier's table: compress from 1.2×
  (gzip -6) to 204× (zstd -9) slower than the CLIs, decompress 1.3–6.2×), xz's refused filter chains
  (A4-7), bzip2's identity claim corrected (A6-6) and randomised blocks (A6-3), zstd's verdicts, GNU
  dumpdir entries (A7-25, found writing A7-1's smoke).
- CLAUDE.md: the lock rule for the checksum entries (`_inner`, `_sankoch_arena_quiet`, publish last),
  the SIZE gate. Architecture 002 (its lock claim, false for the checksum entries until now), 003 (it
  still taught the unlocked guard) and 008 (rule 4) corrected. README and roadmap: the xz and LZ4F
  parity sentences qualified by the cap's findings (A4-1, A4-2, A4-3, A4-7, A4-8; A3-1), the zstd
  profile's runtime, the tar example made compilable. SECURITY.md: the concurrency and output-ceiling
  bullets. `docs/guides/cyrius-usage.md` lists every local script; the architecture index
  names 008; doc-health gains the 2.7.12 toolchain audit's row. SECURITY.md: the 2.9.16 advisory.

### Verification

- Full local CI: lint, format, vet, the name census (1,841 names, none shared), the profile link gate,
  the kernel-safe tripwire, the no-SIMD build, the aarch64 cross-build, 39 suites (525 functions,
  4,504,057 assertions) and 12 fuzzers, the bench and the SIZE gate. The bench against 2.9.15's, side
  by side on two pinned cores and swapped: median -0.3 %, 89 of 92 rows within ±5 %. Differentials: `xz-smoke` 1,682 / 0 mismatches, `lz4f-smoke` 5,031 / 0,
  `brotli-smoke` 1,008 / 1,008, `zstd-smoke` 40 / 40, `tar-smoke` 8 modes, the encoder smokes.
- Every suite and fuzzer natively on a Raspberry Pi 4 (cross-built) and an M5 Pro (built there),
  before the repairs (48 / 48 each) and after (49 / 49 each; the Pi reran the six binaries the release
  review's last two changes touch, the M5 the whole final tree).

## [2.9.15] — 2026-12-08

**Encoder speed and the Brotli encoder's literal modeling** (the roadmap's 2.9.15: what 2.9.9 measured
and left; [`docs/benchmarks/2026-12-08-2.9.15.md`](docs/benchmarks/2026-12-08-2.9.15.md)). DEFLATE's
small blocks cost what their symbols cost; the Brotli encoder loses its fixed costs, models binaries'
literals with more context and gives qualities 10 and 11 a second way to price literals. Work is counted
in instructions (the box was loaded).
- **DEFLATE on small inputs.** A dynamic block's length builder, fixed-or-dynamic pricing, header plan
  and code builder walk the symbols the block uses (listed from its frequencies, four slots per test),
  not the 286- and 30-symbol alphabets.
  - A 64-byte `zlib_compress`: 9.35 → 6.49 µs (185,890 → 127,545 instructions).
  - 20 RFC 7692 messages of 200 bytes: 282 → 211 µs. 1 KiB -10 % instructions; 64 KiB and up unchanged.
  - Output-identical: 6,200 DEFLATE / zlib / gzip streams (batch and streaming with flushes, levels
    0–9) hash as 2.9.14's.
- **Brotli, the same bytes faster** (2.9.14's bytes on all 144 streams of the frozen fixtures before
  the ratio steps):
  - the literal context clusterer counts into its slots and merges in place, with no 64 × 256 copy. Each
    row keeps its cheapest partner, so a merge reads 64 minima instead of scanning 2,016 pairs;
  - qualities 10 and 11 undo a trial parse's hash inserts from a journal, where they copied the 8.1 MiB
    hash out and back two or three times a meta-block (12.7 KB of text: -26 % at 10; 17.7 KB: -74 %);
  - the ladder sweep's dictionary search skips words and transforms that cannot pass the position's
    longest copy;
  - the parse's update prices once per copy code, and skips an offer that beats neither of the node's
    two paths.

  Qualities 10 and 11 -1 to -13 % instructions on the frozen fixtures (small inputs to -74 %), 4–9 up to
  -3 %.
- **Brotli ratio**, no stream larger than 2.9.14's (58 of 144 smaller):
  - **codes built from counts smoothed into runs** (google/brotli `OptimizeHuffmanCountsForRle`), from
    quality 4, kept per code only when that codes the histogram, description included, in fewer bits:
    font -0.33 to -0.40 %, elf -0.16 to -0.27 %;
  - **a split's per-type literal model past 512 inputs**, from quality 9: the font's split of 37 types ×
    28 context classes was never given one. Up to 2,048 inputs now, clustered within each type and then
    across: font -1.63 % at 9–11;
  - **a candidate pass at 10 and 11 that prices literals without their contexts** (Shannon bits of the
    written block's literals, google/brotli `ZopfliCostModelSetFromCommands`), kept when it writes
    smaller: at 10 alice29 -1.15 %, mixed -1.02 %, elf -0.84 %; at 11 records -5.57 %, elf -0.64 %.
    It is what moved the roadmap's short dictionary references: alice29 at 11 makes 1,825 references
    to `brotli -q 11`'s 1,837 (2.9.14: 1,666).

  Against `brotli -q N -w 24`: q11 font +3.5 → +1.4 %, elf +2.8 → +2.0 %, alice29 +1.5 → +1.3 %; q10
  smaller than the reference on alice29 (-0.6 %) and source's first meta-block (-0.3 %).
- **What it costs.** Qualities 4–9 +2 to +10 % instructions (the smoothed code's second build), the
  font at 9 +39 % (the larger pool); 10 and 11 +24 to +48 %, the font at 10 +75 % (the added candidate
  pass and write), small inputs at 10 and 11 still faster than 2.9.14. `cyrius bench`: q10 0.3 → 0.2
  MB/s, q11 0.1 MB/s. Memory: quality 6 unchanged (11.1 MiB), 9 15.2 → 19.1 MiB (the 4 MiB pool), 11
  55 → 53.4 MiB (the hash journal replaces the snapshot).

### Added

- `src/huffman.cyr`: `_huff_nz_list` (a table's nonzero slots, four a test), `_huff_lengths_list` and
  `_huff_lengths_core` (the length builder from a used-symbol list; the scan form calls the same core),
  `_huff_enc_codes_list`, `_huff_rev_len`, `_huff_zero64`. `src/deflate.cyr`: `_dyn_lens_list`, the plan's
  `_dh_put` / `_dh_put_zeros` / `_dh_put_vals` / `_dh_plan_finish`.
- `src/brotli_enc.cyr`:
  - `_bre_rle_opt`, `_bre_rle_choose`, and `_bre_complex_plan` (the code-length description's plan and
    its exact bits, split from `_bre_store_complex`);
  - `_bre_model_depths`, `_bre_zmodel_flat`, `_bre_zundo` and the journal (`_bre_jn`), `_bre_lsnap`,
    `_bre_row_best`, `_bre_dict_scan_from`, `_bre_cc_next`, `_bre_lpool`;
  - the literal pool `_bre_lpbig`, registered in `_brotli_enc_reset_tables` and the `arena_reset.tcyr`
    inventory;
  - test seams `_bre_lsnap_test`, `_bre_flat_test`, `_bre_lpn_test`, `_bre_offer_test`, and counters
    `_bre_lsnap_n`, `_bre_lpool_n`.
- Tests:
  - `deflate_paths` 49 → 56. T15 holds the list forms to the full-alphabet forms on 3,000 table pairs,
    with the header plan's code-length symbols against a copy of 2.9.14's pass. T16 holds 1,200
    small-block outputs to a hash recorded from 2.9.14.
  - `brotli_compress` 130 → 155, E14, cells for:
    - **smoothing:** never a dearer code, cheaper on smooth histograms, every code read back, no used
      count dropped, nothing moved below 16 symbols;
    - **the journal:** the hash exactly as it was, at most one entry a position;
    - **the pruned dictionary scan:** equal to the full scan past its length at every position of English;
    - **the clusterer:** equal to a copy of 2.9.14's full scan, including tied merge costs;
    - **the copy-code boundaries;**
    - **the offer pre-check:** changes no byte against the seam that makes every offer;
    - **the snapshot:** writes the rebuilt split's bytes;
    - **the flat pass:** quality 10 never larger, smaller on English;
    - **the larger pool:** used, and smaller on 64 literal kinds.
  - `arena_reset` 142 → 143: the literal pool built and cleared.
  - Mutation-checked: 11 of 13 DEFLATE mutants and 17 of 18 Brotli mutants fail a cell. The rest are
    equivalent or, for the clusterer's tie rule, never decide a clustering in the cell's tied sets.
- Architecture 005 gains rule 8 (one tree builder for counting and writing, the journal, the snapshot,
  the flat candidate) and its memory figures.

### Changed

- `bounded_work.tcyr` W4's budget 2.5x → 3.5x of text: from quality 9 the per-type literal model takes
  up to 2,048 inputs (its work bounded by those caps). The 64-kinds input that fills them measures 3.16x
  at 9 and 1.04x at 11 (2.9.14: 1.75x and 0.83x).
- The Brotli encoder's main workspace is 2.16 MiB (2.28), the splitting workspace 4.85 MiB (4.82), the
  optimal parse's 34.3 MiB (39.9); from quality 9 a 4 MiB literal pool.
- Quality 11's candidates are no longer a superset of 2.9.14's: the flat-priced pass sits between the
  two context-priced ones, so the third is priced from its block. It is never larger than 2.9.14 on the
  frozen fixtures, and never larger than quality 9 (architecture 005, rule 5).

### Verified

- 38 suites, 4,503,985 assertions; 12 fuzz harnesses (`fuzz_brotli_enc` 19 s of its 60); the 47 SIZE
  rows identical to 2.9.14's; `brotli-encode-smoke.sh`: 19 fixtures × 12 qualities decoded byte-exact by
  `brotli -d` 1.2.1; the profile link gate.

### Roadmap

- 2.9.15's slot is shipped. ▶ Next: 2.9.16, the 2.9.x cap: a deep P(-1) sweep and its repairs. The
  cap's optimization scope names the Brotli encoder's match finder at 4–9 and the cost of qualities 10
  and 11.

## [2.9.14] — 2026-12-08

**Format completeness: the LZ4 legacy frame, xz's SHA-256 check, `.lzma`** (the roadmap's 2.9.14; ADR
0012). Three formats sankoch refused that its decoders could read, each held to its reference by a
local differential, measured case by case:
- **The LZ4 legacy frame** (`lz4 -l`, magic 0x184C2102; the Linux kernel's initramfs format), in
  `lz4f_decompress` (still alloc-free, in `[lib.core]`) and the streaming `lz4f_dec_*`, read as `lz4 -d`
  1.11.1 reads it.
  - Blocks of up to 8 MiB decoded, each independent.
  - The frame ends at the end of the input, at a zero size, or at a size word over
    `LZ4_COMPRESSBOUND(8 MiB)` = 8,421,520, which must be the next frame's magic.
  - A bare magic is an empty frame. After an LZ4F frame a legacy magic is not a frame, as `lz4` 1.11.1
    reads everything after an LZ4F frame as LZ4F and skippable frames.
  - The streaming block buffer grows by doubling to the blocks it meets.
  - `scripts/lz4f-smoke.sh` gains a legacy group: 5,031 cases (1,069 legacy), no mismatch.
- **SHA-256** (FIPS 180-4), private in `checksum.cyr` (`_sha256*`: an integrity check, not a crypto
  API), and **xz `--check=sha256` verified**: refused since 2.5.9, accepted unverified before that.
  - The round constants go to the stack per call, not into a table built at first use (aarch64
    publication, the 2.9.12 lesson).
  - 48.5 MB/s: a SHA-256-checked xz decode takes 476.9 against 340.2 ms for CRC-64 on 7.56 MB.
  - The reserved check IDs are still refused (`xz -d` decodes them unverified with a warning).
- **`.lzma` (LZMA_Alone)**: `lzma_decompress(src, len, dst, cap)` and `FORMAT_LZMA` (decode only; no
  magic, so `detect_format` never returns it), read as liblzma's `lzma_alone_decoder` reads it:
  - properties over 224 are corrupt, and lc + lp over 4 unsupported;
  - any dictionary size, enforced with liblzma's rounding (the 2.8.6 rule);
  - an unknown size to the end marker; a known size exactly, then a finished range decoder or the
    marker;
  - code 0 at the end, and no trailing bytes.
  - One recorded difference: the `xz` CLI refuses a header whose dictionary is not 2^n, 2^n + 2^(n-1)
    or UINT32_MAX, its format-detection heuristic; the library and sankoch decode it. 319.4 ms on the
    7.56 MB that `.xz` takes 340.2 ms for.

### Added

- `lzma_decompress`, `FORMAT_LZMA` (and its `decompress` dispatch; `compress(FORMAT_LZMA)` is
  `SANKOCH_ERR_UNSUPPORTED_FORMAT`); `LZ4F_LEGACY`, `LZ4F_LEGACY_BLOCK`, `LZ4F_LEGACY_BOUND`; `_sha256`,
  `_sha256_init` / `_update` / `_final`.
- `scripts/xz-smoke.sh` / `.py` and `programs/xz_smoke.cyr` (local; `xz` and python3), 1,682 cases with
  no mismatch:
  - `.xz` from `xz` with every check, multi-block and concatenated; SHA-256 streams changed and cut;
    reserved check IDs;
  - `.lzma` across presets and lc / lp / pb / dict, known sizes with and without the end marker;
  - dictionaries just big enough and too small, bad headers, cuts, changed bytes.

  A `.xz` case is held to `xz -dc`, a `.lzma` case to liblzma's decoder (the CLI asked too, its only
  difference the header heuristic). Nine of ten mutants of the new decoders fail it; the tenth is
  equivalent.
- Tests:
  - `lz4f_decompress` 327,907 → 328,007: the legacy rules batch and streaming at three chunkings, the
    8 MiB limit, the buffer's growth.
  - `checksum` 222 → 243: the FIPS examples, `hashlib` digests at every block-boundary length and of
    1 MiB, updates split at every point.
  - `xz_decompress` 7,052 → 7,080: SHA-256 streams, a changed check, a reserved check ID, and `.lzma`
    with and without the end marker, its sizes, dictionaries, header errors, an unfinished range
    decoder.
  - `decoder_placement` 296 → 299: a legacy stream placed.
  - Every mutant of the new code fails a cell, apart from the equivalent ones: 9 for the legacy frame,
    9 for `.lzma` and the xz check, 4 for SHA-256.
- Fuzz: `fuzz_lz4`'s frame streams carry legacy frames; `fuzz_xz` gains 1,500 changed-or-cut `.lzma`
  and SHA-256 streams, placed against guard pages, and three prefix sweeps. A SHA-256-checked stream
  that decodes must decode to its text.
- `core_smoke` decodes a legacy frame (the kernel-safe tripwire). A bench row for SHA-256.
- ADR 0012; `docs/sources/compression.md` cites the legacy frame, `.lzma` and FIPS 180-4.

### Changed

- `lz4f_decompress` accepts a 4-byte input that is a legacy frame's bare magic (an empty frame, as
  `lz4 -d` reads it); other inputs under 8 bytes are still `SANKOCH_ERR_INVALID_INPUT`.
- The LZ4F streaming context is 168 bytes (160).

### Verified

- 38 suites, 4,503,952 assertions; 12 fuzz harnesses; the 47 SIZE rows identical to 2.9.13's; the
  profile link gate; `lz4f-smoke.sh`, `xz-smoke.sh` and `tar-smoke.sh` locally.

### Roadmap

- 2.9.14's slot is shipped. ▶ Next: 2.9.15, encoder speed and the Brotli encoder's literal modeling.
  The 2.9.16 cap's optimization scope names SHA-256.

## [2.9.13] — 2026-12-08

**The tar cursor: a caller allocator, and a `.tar.gz` of any size through a drain decoder** (the
roadmap's 2.9.13; ADR 0011). The cursor was the last allocating object without a `_via`, and
`tar_open_auto` inflated every archive whole; mela built its own walker over 2.9.5's drain decoder to
avoid that, duplicating the cursor's checks and guards.
- **`_via`**: `tar_open_via(a, buf, len)` and `tar_open_auto_via(a, archive, len)` take the cursor, the
  symlink ledger (the roadmap called it a hard-link ledger: hard links stay `UNSUPPORTED`), every copied
  name and (auto) the decompressed archive from allocator `a`, so `reset_via(a)` takes it all back;
  nothing comes from the process heap (`tar.tcyr` T8). `tar_open` / `tar_open_auto` are the `a = 0`
  forms, unchanged for takumi and agnova.
- **`tar_open_gzip(src, src_len, max_total)`** / `_via`: a gzip archive held in memory, inflated a block
  at a time through `gzip_dec_init_drain`'s 96 KiB ring. The cursor pulls more input only when the ring
  is empty; the same `tar_next` and accessors walk it, and a file's data is read with **`tar_read`**
  (new, on every cursor), what is not read skipped by the next `tar_next`. A 33.5 MiB tar of 3,000
  entries walks in the 38,656 heap bytes one small entry takes (the decoder's ring and tables from the
  pools; 159,880 B from an arena), where `tar_open_auto` holds the whole archive. On the bench (an 8 MiB
  tar of 128 files, gzip level 6, the bytes read and summed): record data 44.5 → 27.1 ms, random
  83.8 → 69.4 ms against `tar_open_auto_via` (measured, not profiled).
- What a gzip cursor holds: an entry's strings until the next `tar_next` (a per-entry area, reused), a
  global PAX value in a reused buffer; one entry's PAX / GNU records at most 1 MiB in all (`TOO_LARGE`
  past it), in a scratch that grows by doubling. `max_total` (<= 0: `TAR_MAX_OUT`) bounds the
  decompressed bytes. Errors are sticky, and the first finishes the decoder so a heap decoder's ring
  and tables go back to the pools.
- What it checks: gzip's CRC-32 and ISIZE as each trailer arrives; `tar_next` returning 0 has read the
  stream out and finished the decoder, so the whole stream is verified. Data read before that is not:
  a consumer that must not act on unverified bytes walks twice (mela's validate-then-write).
- The two cursors agree entry for entry and byte for byte. They differ only where the stream cannot look
  ahead (a file whose data runs past the archive is `TRUNCATED` at its header in memory, at the read on
  the stream) or holds less (a record over 1 MiB: `TRUNCATED` in memory, `TOO_LARGE` on the stream).
  Padding the archive cuts short ends either walk.
- xz, bzip2 and zstd archives still inflate whole through `tar_open_auto`: sankoch has no streaming
  decoder for them (a slot when a consumer asks).

### Added

- `tar_open_via`, `tar_open_auto_via`, `tar_open_gzip`, `tar_open_gzip_via`, `tar_read`. The cursor is
  256 B (128 through 2.9.12); the walk's entry logic is one `_star_entry` both cursors call.
- `tests/tcyr/tar.tcyr` (8 functions, 180 assertions), the cursor's first suite of its own, its
  archives built block by block: T1 ustar entries (files, directories, a symlink, the prefix, v7
  headers, `tar_read` in pieces, the end); T2 the gzip cursor at every read size, skips, partial reads,
  two members split mid-file, bytes after the stream; T3 PAX 'x' / 'g' and GNU 'L' / 'K'; T4 the guards
  on both cursors and sticky errors; T5 a gzip cursor's failures (short data, a cut stream at every
  seventh byte, bad CRC-32 and ISIZE, not gzip, `max_total` to the byte, padding cut short); T6 the
  1 MiB record cap; T7 memory (33.5 MiB, 2,000 'g' records, 2,000 long names and records of rising size
  against one small entry; a failed walk gives its decoder back); T8 `_via`. Ten mutants each fail a
  cell (padding read into the record's buffer, no per-entry cap, no 'g' reuse, the decoder kept on
  failure, scratch grown to each size, short padding as `TRUNCATED`, the end unverified, no
  `max_total`, a short read not `TRUNCATED`, the area never reset).
- `fuzz/fuzz_tar.fcyr`: 3,000 mutated archives (byte flips with and without the checksum refitted,
  hostile size fields, cuts) walked by both cursors in lockstep with random read sizes and skips, half
  as two gzip members split at a random byte; 3,000 mutated streams (deflate bytes, unchecked header
  bytes, trailing bytes, cuts) against `gzip_decompress` + `tar_open`, or failing where it fails;
  ~3 s. Six mutants each fail it.
- `oom_matrix.tcyr` op 21 walks the `.tar.gz` with the gzip cursor too (every allocation faulted, then
  retried without a reset).
- `scripts/tar-smoke.sh` (local) adds GNU tar's `pax` and `gnu` formats and a 161-byte path; the driver
  walks every `.tar.gz` with both cursors and compares them.
- Bench: tar cursor rows (`tar_open_auto_via` against `tar_open_gzip_via`, record and random data, the
  arena's high-water mark).
- ADR 0011.

### Verified

- 38 suites, 4,503,800 assertions (2.9.12's 4,503,620 and `tar.tcyr`'s 180); 12 fuzz harnesses; the 47
  SIZE rows identical to 2.9.12's; the profile link gate; `scripts/tar-smoke.sh` in all seven
  envelopes. `tar.tcyr` and `fuzz_tar` also natively on an M5 Pro (macOS arm64; the same 38,656-byte
  walk) and under qemu-aarch64. Besides the version line, only `dist/sankoch.cyr` and
  `dist/sankoch-tar.cyr` change.

### Roadmap

- 2.9.13's slot is shipped. ▶ Next: 2.9.14, format completeness (the LZ4 legacy frame, xz's SHA-256
  check, `.lzma`).

## [2.9.12] — 2026-12-07

**aarch64 checksums** (the roadmap's 2.9.12; ADR 0010): a NEON Adler-32 kernel on aarch64 Linux and
macOS, and three interleaved CRC32X chains merged by PMULL where the CPU has it. Measured on the
hardware the roadmap named (per-thread CPU time; a Raspberry Pi 4's Cortex-A72, an Apple M5 Pro), not
under qemu, which times its translator:
- **Adler-32, NEON** (`docs/sources/adler32-simd/adler32_neon.S`): the SSSE3 kernel's sums (byte,
  weighted, prefix) with `uaddlp` / `uadalp` and `umull` / `umlal`, 32-byte blocks, two weighted-sum
  accumulators. A72: 1 MiB 5.7 → 0.41 ms (14x), 64 KiB 281 → 26 µs, 4 KiB 16.5 → 1.8 µs, and
  `zlib_decompress` of 1 MiB of text 13.2 → 8.4 ms. M5: 64 KiB 45.1 → 2.05 µs (22x), 4 KiB 2.77 →
  0.11 µs, `zlib_decompress` 1.81 → 1.12 ms. On for aarch64 Linux and macOS (their LP64 ABI requires
  NEON) after a known answer; AGNOS, Windows and cx keep SWAR.
- **CRC-32, three chains** (`docs/sources/crc32-arm/crc32_arm3.S`): one CRC32X chain waits on the
  instruction's latency; a 1,536-byte group now runs three chains over 512-byte runs and merges them as
  `shift(rA, 1024) ^ shift(rB, 512) ^ rC`, each shift one PMULL by a constant and one shared CRC32X
  (`scripts/crc32-arm3-k.py` derives the constants and checks merged groups against zlib). M5, against
  one chain: 64 KiB 5.35 → 2.03 µs (2.6x, about one CRC32X a cycle), 4 KiB 344 → 182 ns, 1 MiB 85 →
  42-56 µs. Where ID_AA64ISAR0_EL1.AES >= 2 (Linux 4.11+, read with the CRC32 field) or on macOS; the
  A72 has no PMULL and keeps one chain. A merge by tables (no PMULL needed) was written first and
  dropped: tables built at first use are shared data that aarch64's weak memory model does not order
  for another thread without barriers on both sides; PMULL's constants are immediates.
- Both are vector routines: `SANKOCH_NO_SIMD` compiles them out, and `simd-asm.sh --no-simd` now checks
  the aarch64 image as well as the x86_64 one.

### Added

- `_adler32_neon`, `_crc32_arm3`, `_crc32_pmull` (the probe's choice, a test switch);
  `_adler32_simd` merges whichever kernel the arch has. `scripts/simd-asm.sh` lists both routines,
  assembles aarch64 with `+crypto`, and `--no-simd` builds and checks both arches.
  `scripts/crc32-arm3-k.py` (local).
- Tests: `checksum.tcyr` (225 on aarch64 with PMULL, 222 elsewhere): the probes expect NEON on aarch64
  Linux and macOS and the three chains exactly where PMULL is; `test_crc32_arm3` runs three chains and
  one against the table at every alignment 0..15 around one to thirteen groups, and chunked updates
  across groups. `fuzz_crc32` runs the three chains on every other case where PMULL is, and
  `fuzz_adler32` the NEON kernel on aarch64. Three mutants each fail three cells (a merge constant off
  by one, chain B merged from chain A's register, the kernel on the wrong half of the weights).
- CI: the qemu-aarch64 step runs `fuzz_adler32` and the checksum suite built with `-D SANKOCH_NO_SIMD`;
  the no-SIMD step (CI and release) installs binutils-aarch64-linux-gnu for the aarch64 image check.
- ADR 0010; architecture 006 (two routines, the aarch64 vector registers, the new contracts and probe).

### Verified

- Natively: the checksum suite, `fuzz_crc32` and `fuzz_adler32` on the Pi 4 (222, no PMULL) and the M5
  Pro (225); under qemu-aarch64 (225, and 221 in the no-SIMD build); `simd-asm.sh --check` (each block
  as assembled, found in the aarch64 binary).

### Roadmap

- 2.9.12's slot is shipped. ▶ Next: 2.9.13, tar `_via` and a drain-fed cursor.

## [2.9.11] — 2026-12-07

**Streaming encoder memory** (the roadmap's 2.9.11, for bote, whose server holds one encoder per
connection): a DEFLATE / zlib / gzip encoder context holds **395,984 B, was 723,664** (zlib 396,040,
gzip 396,024), every output byte unchanged and every encode a little faster.
- **The LZ77 hash head and chain are 4-byte entries** (8 through 2.9.10): 128 KiB each instead of 256.
  A position is now bounded by an epoch limit of 2^31 (2^62 before). A run of calls that would pass
  it clears the tables, as before; a stream, or a batch input over 2 GiB, that passes it
  **renormalizes**: every live entry moves down by a multiple of 32,768 (so its chain slot, a
  position modulo 32,768, stays put), an entry no match can reach becomes empty, and the window base
  moves with them, so the walk sees exactly what it saw. 65,536 entries once per 2 GiB of input.
  An empty entry is 0xFFFFFFFF, which the walk's `c >= abs_pos` test already ends a chain on.
- **A pending symbol is a 4-byte record** (8 before): the code in bits 0-8, its extra-bit count in
  9-12, its extra value in 13-25 (a distance's is at most 13 bits). The 16,384-symbol buffer is 64 KiB.
- **The batch path's tables halve too**: its first call allocates 282,176 B, was 544,320.
- **Output-identical**: a fingerprint of every output over batch levels 0-9 (raw DEFLATE, zlib and
  gzip), streams at levels 1 / 5 / 9 in 777- to 100,000-byte writes with and without flushes, preset
  dictionaries, 2.5 MB of four kinds of data, an ELF and source, equals 2.9.10's; the 47 SIZE rows
  are identical; `deflate_paths.tcyr` T8 still matches the 2.9.0 identity table.
- **Faster, not slower** (the risk the roadmap named: `load32` / `store32` in `_lz77_walk`): 1 MiB of
  text at levels 1 / 6 / 9 15.0 → 14.4, 24.4 → 23.3, 31.0 → 30.1 ms; an ELF 2-3 % faster; a 4 MiB
  stream at levels 6 / 1 46.2 → 44.4 and 35.8 → 34.8 ms (the tables fit the cache better; two pinned,
  interleaved A/B runs, averaged).
- The roadmap's estimate was about 330 KB; it left out the 64 KiB window. Going below 387 KiB would take
  zlib's 2-byte window-relative entries, which must be rewritten at every 32 KiB slide: the cost 2.x
  removed from the streaming encoder (about 22 % of its time then).

### Added

- `_lz77_renorm`, `_lz77_room` (a batch input's check before each 1 MiB block), and a test seam
  `_lz77_set_epoch_limit`; the epoch limit is `_lz77_epoch_limit` (the `LZ77_EPOCH_LIMIT` enum is
  gone). `scripts/name-census.sh`: none of the bundle's 1,739 names in another stdlib leaf.
- Tests: `deflate_paths.tcyr` T14 (7 assertions): with the epoch limit lowered to 256 KiB every
  encoder renormalizes (streams as they slide, a 3 MiB batch input at each block) and a run of sixty
  batch calls clears, and every output (levels 1 / 3 / 6 / 9 batch, the sixty calls, levels 1 / 6 / 9
  streamed with flushes and a context reset, a zlib stream with a preset dictionary) equals the
  default limit's; the renormalization moves live entries by 98,304 and empties stale and empty ones;
  an encoder context holds under 400,000 B. Four mutants each fail a cell (the chain not moved, the
  delta not rounded to 32,768, no check in the batch loop, none at a slide).

### Changed

- `_dyn_sym`, `_dyn_extra_bits` and `_dyn_extra_val` (unused) are gone; `_dyn_pack` packs the 4-byte
  layout.

### Roadmap

- 2.9.11's slot is shipped. ▶ Next: 2.9.12, aarch64 checksums.

## [2.9.10] — 2026-12-07

**A block's rate estimate, for mabda's texture encoders** (the roadmap's 2.9.10; ADR 0009): what a
block would cost after LZ + entropy coding, given the bytes before it, under a zstd or a DEFLATE
model. A rate-distortion-optimized BCn encoder costs a few candidate encodings of a block, keeps the
one minimizing distortion plus lambda times bits, and commits it. The slot waited on mabda filing the
shape it needs; mabda had not, and it opened on the maintainer's call, so the shape is derived from
mabda's v4.5.2 encoders (8- and 16-byte blocks, raster order, KTX2's Zstandard and ZLIB schemes).
- **`sankoch_cost_init(format, wlog)`** (FORMAT_ZSTD, or FORMAT_DEFLATE / _ZLIB / _GZIP; `_via` for a
  caller allocator), **`sankoch_cost_block(ctx, src, n)`** (up to `SANKOCH_COST_MAX_BLOCK`, 4,096;
  Q16 bits, never negative; the context unchanged), **`sankoch_cost_commit`** (any length; returns
  what the block call returned) and **`sankoch_cost_reset`** (the next mip level in the same memory).
- **How a block is priced**: the history's last 16 bytes stay provisional, and they and the block are
  parsed optimally together; the block costs that path's price less the provisional bytes' own. A
  commit settles the steps that start before them. Prices are zstd's own optimal parser's model
  (log2 of settled counts per alphabet, clamped to what a Huffman or FSE code can spend; exact extra
  bits; zstd's three repeat offsets as RFC 8878 §3.1.2.5 shifts them), without table descriptions.
  Parsed a block at a time, the same model summed to 1.09-1.28x of what `zstd -9` writes; the
  provisional tail brought it to 1.02-1.07x on the same data.
- **Never negative, and summing to the stream**: whatever a later block may still change is priced at
  a floor it only rises from (an open match or literal run at the cheapest code it can still end on;
  the last bytes, too short for a match, as a repeat match's start; the settled match continued by
  its extra bits). Clamping negative costs instead had lost the refunds: 8-byte commits of record
  data summed to 6,352 bytes where the unclamped costs came to 3,126.
- **Accuracy**, summed over 16-byte commits against what the coders write: text 1.04x of `zstd -9`
  and 0.95x of `zlib -9`, BC1-like blocks 0.94-1.05x and 0.88-0.97x, source 1.02x, an ELF 1.07x,
  random bytes 1.00x (an optimal parse undercuts zlib's lazy one). Known misses: decimal-counter
  records, 1.56x (the model learns the digits as cheap literals early and keeps a repeat plus
  literals where the coders take a farther match), and long runs under DEFLATE (each new 258-byte
  match's first, short length: zeros 3.3x, a few hundred bytes a 64 KiB).
- **Speed**: about 4.7 µs a 16-byte candidate under zstd and 3.2 µs under DEFLATE, 11 and 8 µs a
  commit (x86_64, one core); repetitive data 9.8 µs. The provisional bytes parse the same with or
  without a block, so the base parse after each commit stashes their nodes and the matches that
  reach the tail, and a candidate extends those instead of re-parsing them (a fingerprint of every
  result over mixed data and windows down to 256 bytes is identical with and without the cache).
- **A context owns its memory**, one allocation (1.3 MB for DEFLATE's 32 KiB window, 6.2 MB for
  zstd's 512 KiB): no lock, no lazy global, nothing to register with the arena reset. A candidate's
  hash-chain inserts are journaled and undone, as 2.9.9's zstd head table does. In `[lib]` (the full
  bundle) only.
- **Found while building it**: a provisional position's later neighbours are already in the hash
  chain, and positions a window apart share a chain slot, so a walk bounded by its own position
  could follow a slot forward, even to the position itself (a free "match", with 256-byte and 1 KiB
  windows). A candidate is now bounded by the tail's window; T7 and the fuzzer each fail without it.

### Added

- `src/cost.cyr` (1,335 lines) and its public names (`sankoch_cost_*`, `SANKOCH_COST_MAX_BLOCK`;
  `scripts/name-census.sh` finds none of them in another stdlib leaf).
- ADR 0009 (the estimate's shape and what was measured against it); architecture 009 (a block call
  leaves no trace; the provisional tail parses alike with or without a block; why costs are never
  negative).
- Tests: `cost.tcyr` (9 functions, 88 assertions): T1 the formats and windows taken and refused,
  `_via`, the stated memory, an allocation fault; T2 arguments; T3 the closed-form codes against
  zstd's and DEFLATE's own tables and the Q16 log2; T4 a block call leaves no trace (a context that
  costs candidates commits what a shadow that never does commits, four formats and windows, two of
  them sliding); T5 a commit returns its block call's cost, and a long commit is its 4,096-byte
  pieces; T6 a reset context costs as a new one; T7 every step of every parse is real (a 256-byte and
  a 1 KiB window), a repeat under a quarter of fresh bytes, a continued match under two bits, a
  repeat past the window as fresh, zstd's repeat offset worth at least 8 bits; T8 accuracy against
  `zstd_compress_level(9)` and `zlib -9` on five kinds, the records miss held in place; T9 no
  allocation after init. `fuzz_cost.fcyr`: 24,000 operations over 80 sessions (both formats, windows
  from 256 B, six byte distributions; ~7 s). Bench: `cost` rows (ns a candidate and a commit, the
  summed estimate beside what the coder wrote).

### Roadmap

- 2.9.10's slot is shipped, ahead of 2.9.11 on the maintainer's call. mabda's filing still asks for
  the shape (`mabda/docs/development/issues/2026-10-13-gpu-texture-compression-encoder.md`); it can
  now point at ADR 0009. ▶ Next: 2.9.11, streaming encoder memory.

## [2.9.9] — 2026-12-07

**Encoder polish** (the roadmap's 2.9.9): zstd's fixed cost per call is gone (C-38), xz stores what it
cannot compress (C-39) and survives what it could not, DEFLATE's tables are their real size, and the
Brotli encoder's remaining ratio candidates were measured.
- **zstd: 392 → 9 µs for 64 bytes at level 1** (566 → 47 µs at 9; 1 KB 471 → 91 µs at 1), output
  byte-identical (2,790 streams against 2.9.8). Every call reset the 65,536-bucket head table
  (512 KiB) and every block copied it out and back (1 MiB) around its parse attempts. Positions now
  carry an epoch base, so the last frame's entries read as empty without a reset, and a block of up
  to 32 KiB undoes its attempts from a journal of the values they replaced (kept in the old snapshot
  buffer: no new memory). Inputs of 64 KiB and up keep the copy (unchanged times).
- **zstd: a farther match must pay for its offset.** The chain search kept the longest candidate;
  it now keeps a farther one only when its extra length is worth more than its extra offset bits
  (the lazy step's own rule): 0.06-0.9 % smaller at levels 1-6 on text, source and the ELF (the font
  and mixed fixtures 0.01-0.04 %), none larger; levels 7-9 (the optimal parse) unchanged. The level-ladder inversion C-38 recorded on token data was not reproducible from the
  record (the input was not kept); on `numbers` levels 2-6 still grow with depth (13,901 → 14,424
  bytes), as the reference zstd 1.6.0 is not monotone either (json: its level 3 13.9 KB against level
  1's 10.3 KB; `numbers`: its level 9 14.2 KB against level 6's 13.0 KB).
- **xz: incompressible data is stored** as LZMA2 uncompressed chunks, as liblzma does: random input
  grew 1.38 %, now by 3 bytes per 64 KiB; inputs under ~100 bytes are 4-12 % smaller; every
  compressible input of the identity set is byte-identical (95 of 155; the 60 others all smaller).
  After a raw chunk the next LZMA chunk resets the state (with new properties after a first one),
  the encoder resets its own to match, and a rep match the parse planned before the reset is
  rewritten against the reset registers. (The first cut skipped that last step: `xz -d` and
  sankoch's decoder both rejected text, random, text; found by the reference before release.) A
  chunk whose range-coded bytes would overflow is now stored instead of failing the call, and the
  pending carry bytes count against the chunk's soft cap.
- **DEFLATE: the length and distance tables are their real size** (29 and 30 slots; they reserved
  232 and 240), 6,592 bytes off every DEFLATE-bearing image. A dynamic header is priced from the
  same code-length symbols its emit writes instead of being written into a scratch stream and
  measured, and is written once, when dynamic wins; the literal and distance codes are built only
  then. Output byte-identical (6,200 streams, batch and streaming with flushes, against 2.9.8). A
  64-byte zlib compress moved only 10.2 → 10.0 µs: the rest is per-symbol passes over the 286-symbol
  alphabet (2.9.15).
- **Brotli, measured and not taken**: NPOSTFIX / NDIRECT (the best pair, ideally coded, saves 446
  bytes on the font, 0.25 %, 31 on the ELF and 38 on source, before a 300-symbol distance code's
  larger description); an exact-cost merge pass after literal clustering (a brute-force ceiling of
  0.3-0.4 % on the ELF and 0.1 % elsewhere, alice29 at 11 +0.1 %); offering dictionary references
  below the parse's minimum copy length (no byte changed: the reference's extra short references
  come from its pricing). The Brotli items not yet tried move to 2.9.15.
- Qualities 0-11 of the Brotli encoder write the same bytes as 2.9.8; the bench's 47 SIZE rows are
  identical to 2.9.8's. Its throughput rows: `zstd c text 4K` 512 → 162 µs, `zstd c zeros 4K` 184 →
  67 µs, `xz c rand 4K` writes 4,156 bytes (was 4,220).

### Added

- Tests: `zstd_compress.tcyr` (an input encodes the same whatever was encoded before it, at five
  levels; a new frame sees no bucket of the last; the journal returns every bucket); `xz_compress.tcyr`
  (random stored as uncompressed chunks and growing by headers only; text and random in three
  layouts, the chunk rules after a raw chunk checked and round-tripped, including the input that needs
  a short rep and the one that needs a long rep rewritten); `deflate_compress.tcyr`'s 3,000
  adversarial headers now check the priced bits equal the emitted bits. Eight mutants each fail a
  cell (the epoch base not advanced, stale entries read as live, the journal not replayed; the rep
  rewrite skipped, no state reset declared, the encoder state not reset; the header price without
  its extra bits, the codes never built).

### Changed

- The dynamic-header pricing scratch (`_dyn_cost_buf` / `_dyn_cost_bw`, two allocations) is gone;
  `oom_matrix.tcyr` sweeps 695 allocations (700).
- `_huff_sort_keys` sorts 64 keys or fewer by insertion (the same order).

### Roadmap

- 2.9.9's slot is shipped. A new 2.9.15 takes what it measured and left (the Brotli encoder's literal
  modeling on binaries, its speed, DEFLATE's tiny-input passes), and the 2.9.x cap moves to 2.9.16.

## [2.9.8] — 2026-12-07

**The Brotli encoder's static-dictionary references** (the roadmap's 2.9.8, the last of the three
ratio steps): from quality 4 a copy may name one of RFC 7932's 13,504 dictionary words under one of
its transforms, so text the stream has not seen yet still codes as a copy.
- **Smaller on text, never larger.** Against 2.9.7 on the frozen fixtures: alice29 -0.9 to -1.0 % at
  4-9 and -3.2 / -3.4 % at 10 / 11, one meta-block of source -0.7 % and -2.1 %, source -0.2 % and
  -1.2 / -1.3 %, mixed text and noise -0.2 to -1.0 %, records -0.2 to -1.7 %, UTF-8 text -2.2 to
  -2.8 %; binaries and fonts at 4-9 unchanged, 0.0-0.3 % at 10-11; no fixture larger at any
  quality, and qualities 0-3 write the same bytes as 2.9.7. Against `brotli -q 11 -w 24` 1.2.1 the
  gap closes on alice29 +5.0 → +1.5 %, source +4.1 → +2.8 %, one meta-block of source +4.0 → +1.7 %,
  and mixed text and noise is now 0.4 % smaller than the reference; at 9, sankoch is at or under the
  reference on every fixture but the ELF (+0.4 %).
- Every stream at every quality still decodes byte-exact through `brotli -d` (19 fixtures) and
  through sankoch's decoder; a reference past the 24-bit window (max_distance = 2^24 - 16) is tested.
- Speed (thread CPU against 2.9.7): qualities 4-9 within 2 % on 1 MB of source and 4 % on alice29; 10
  1.37x on source and 1.59x on alice29, 11 1.11x and 1.20x (the per-position dictionary search and a
  third candidate). Small inputs: the bench's repetitive 4 KB text 92 → 110 µs at 6 (the lookups
  before the first copy exists); the first 4 KB of alice29 1.74 → 0.54 ms at 4, because the
  dictionary leaves it under the 1,024 literals at which literal context modeling starts.
- Memory: +128 KiB at every quality (the commands' word lengths), +233 KiB from quality 4 (the word
  index), +0.9 MiB at 10 and 11.

### Added

- **The word index and the matcher** (`_bre_dict_build`, `_bre_dict_scan`): the 13,504 words in
  2^15 buckets by their first four bytes, built once per workspace after the dictionary passes the
  same FNV-1a self-check the decoder runs (a dictionary that fails is never referenced). At a position,
  each of the transforms' nine prefixes the input starts with is followed by a lookup of the next four
  bytes, exact (identity, omit-last 1-9) or with the first or every ASCII capital lowered (the
  upper-casing transforms); a word that matches far enough yields every transform of that prefix and
  core whose suffix follows, recorded per output length at its smallest word id. Exact cores are
  compared byte by byte; an upper-cased one is expanded with the decoder's own code and compared
  whole. The omit-first transforms are not searched.
- **`_brd_dict_into`**: the decoder's dictionary expansion takes its destination, so the encoder
  expands words with exactly the code that will decode them (architecture 005, rule 4).
- **Qualities 4-9** (`_bre_find`): where the hash finds no copy, the ten transforms with no prefix or
  suffix, by google/brotli's score, giving up in a meta-block where fewer than one lookup in 128
  matches (google counts over the stream; 16 MiB of binary before text then left the text with none).
- **Qualities 10 and 11** (`_bre_zdict`, `_bre_zupdate`): every dictionary match longer than a
  position's longest copy joins its ladder at its one length (google/brotli
  `BrotliFindAllStaticDictionaryMatches`), priced with an explicit distance code and no ring push;
  the lazy parse that prices the optimal parse stays without the dictionary, and quality 9's own
  parse, dictionary included, is one more written-and-measured candidate, so 10 and 11 are never
  larger than 9. (Pricing by the dictionary parse moved json's quality 10 by 7.6 % for 5 bytes of
  difference in it.)
- A dictionary reference is coded with an explicit distance and never pushes the encoder's ring, as
  the decoder never does; its command carries the word's length (the copy length the decoder reads,
  and the distance context) apart from the bytes it writes (`BRE_WS_CLEN`).
- Tests: `brotli_compress.tcyr` E13 (every match the scan records at every position of English
  expands, through the decoder, to exactly the input, with identity, cut, first-capital, all-capitals,
  prefix and suffix matches all seen; the dictionary makes English smaller from quality 4 and nothing
  changes below; a dictionary failing its self-check is never referenced; references past a 24-bit
  window round-trip); the index flag in `arena_reset.tcyr`'s inventory; `fuzz_brotli_enc` gains an
  English-words generator. Ten mutants each fail a cell (a reference pushing the ring in either
  parse, the distance context from the output length, the distance from the position instead of
  max_distance, an unchecked suffix, an unverified capital, the kept candidate or a node losing its
  word length, an ignored self-check, a scan past the block's end), and the reset hook fails
  `arena_reset`.
- `_bre_dict_test`, a test seam: 1 turns the dictionary off (E13).

### Changed

- The decoder's `_brd_dict` is `_brd_dict_into` at the output position (output-identical).
- Architecture 005: rule 2 names dictionary references; rule 7 (the dictionary).

### Roadmap

- 2.9.8's slot is shipped, and with it the Brotli ratio steps; ▶ Next is 2.9.9 (encoder polish),
  which gains what the dictionary left (short references, the omit-first transforms) and the speed
  figures.

## [2.9.7] — 2026-12-07

**The Brotli encoder's block splitting** (the roadmap's 2.9.7): from quality 4, literals, commands
and distances each switch among block types with their own prefix codes (RFC 7932 §6), and each
category is written split only when that costs fewer bits, counted exactly.
- **Smaller at every quality from 4, never larger.** On the frozen fixtures, against 2.9.6: json
  -10 to -22 %, numbers -10 to -69 %, records -17 to -25 %, mixed text and noise -2 to -3 %, a font
  -1.3 to -2.3 %, alice29 -0.3 to -1.2 %, source and an ELF binary -0.1 to -0.4 %; no fixture is
  larger at any quality. Against `brotli -q N -w 24` 1.2.1, quality 9 is now at or under the
  reference on every fixture but ELF (+0.4 %) and source (+0.1 %), and quality 11 beats it on json
  (-22.1 %), records (-13.6 %) and numbers (-87.5 %); mixed closes +3.6 → +0.5 % and the font
  +6.0 → +3.9 %. The rest of the gap at 11 (source +4.1 %, alice29 +5.0 %, one meta-block of source
  +4.0 %) is where the reference writes static-dictionary references (2.9.8; 1,837 of them in
  alice29).
- Every stream at every quality still decodes byte-exact through `brotli -d` (19 fixtures) and
  through sankoch's decoder.
- Speed (thread CPU against 2.9.6): qualities 4-9 within a few percent on text (alice29 at 6 and 9
  measured no slower), up to 1.3x on a font at 4-6; at 10 and 11 1.1-1.2x on source and 1.5-2.5x on the
  font (the block DP runs once per candidate; the all-pairs clustering is 0.3 s of the font's 1.25 s
  at 10).
- Memory: 4.59 MiB more from quality 4 (the splitting workspace), and the optimal parse's workspace
  grows 35.9 → 39.0 MiB.
- Qualities 0-3 write the same bytes as 2.9.6 (they do not split), and no other codec's output changed
  (the 47 SIZE rows are identical).

### Added

- **The greedy block splitter** (`_bre_gs_*`, google/brotli's `BlockSplitter`, integer Q16 bits):
  per category, a block of 512 symbols (1,024 for commands) opens a new type when coding it with
  either of the last two types' statistics costs more than 400 / 500 / 100 bits (literals / commands /
  distances), joins the type before last when that is 20 bits closer, else extends the last block.
  Up to 128 literal and 64 command and distance types.
- **Per-type models, chosen by exact bits** (`_bre_split_lits` / `_cmds` / `_dists`): literals as one
  code per type, or the unsplit model's context classes per type clustered into at most 256 codes;
  commands one code per type; distances one code per type, or the four copy-length contexts per type
  clustered, or (unsplit) the four contexts clustered. Each candidate's bits are counted exactly (its
  prefix codes and context maps written to a scratch stream, the block-type and block-count codes,
  every symbol), and the category is written the cheapest way, unsplit included: splitting never
  makes a block longer.
- **The block-switch writer** (`_bre_split_head`, `_bre_switch`): NBLTYPES, the block-type and
  block-count prefix codes and the first count in the header; type codes against the decoder's
  two-entry type ring (next = 1, previous = 0, else the type + 2), counts by the decoder's own
  26-code table; a switch before the command, the literal or the explicit distance it governs.
- **A general clusterer** (`_bre_gcluster`, google/brotli `HistogramCombine`): up to 512 histograms
  of any alphabet, each keeping its cheapest partner so a merge recomputes one row; literal inputs in
  two stages below quality 10 (within each type, then across: 2.5x faster on the font at 4), all pairs
  at 10 and 11 (0.3-0.5 % smaller on the font than two stages, for 0.3 s of its 1.25 s at 10).
- **The block DP at qualities 10 and 11** (`_bre_hq_split`, google/brotli `SplitByteVector`): up to
  64 / 50 / 50 sampled histograms refined by three rounds of a per-symbol shortest path with a switch
  cost (28.1 / 13.5 / 14.6 bits), its types merged by the clusterer; kept against the greedy split by
  exact bits. google/brotli's ten rounds at quality 11 measured 0.19 % on the font only, for 0.9 s
  more per 410 KB.
- **Quality 11 prices literals with the split model** (`_bre_zmodel_lsplit`): each position's literal
  block type in the candidate written before, its code under that type's context map. At quality 10's
  single pass the unsplit model stays (json was 7 % larger with the split model there).
- Tests: `brotli_compress.tcyr` E12 (a stream is never longer than unsplit at qualities 4-9, 36
  pairs; forced splits round-trip on every kind at 4-11 and reach all three categories; a crafted
  order switches by every type code; `_bre_split_cost` and each category's counted bits equal what the
  writer writes), E8's fourth allocation; `bounded_work.tcyr` W4 (64 literal kinds cost at most 2.5x
  text at 9 and 11; measured 1.68x and 0.78x); the splitting workspace in `arena_reset.tcyr`'s
  inventory. Nine mutants each fail a cell (type code, count code, switch ring, first count, the
  literal block end, the distance context, the split cost, the per-type context model's mode, a block
  with no distances), and the reset hook fails `arena_reset`.
- `_bre_split_test`, a test seam: 1 turns splitting off, 2 keeps every split whatever it costs (E12
  and `fuzz_brotli_enc`, which forces it on one input in five).

### Fixed (before release)

- A meta-block with no distance symbol counted zero distance types (`NBLTYPESD - 1` underflowed
  into a 2-type header); E4's 16-byte counters found it on the first run.

### Changed

- `_bre_pcost` reads the log2 table inline (output-identical): the clusterer's inner loop.
- Architecture 005 gains rule 6 (block splitting) and the new memory.

### Roadmap

- 2.9.7's slot is shipped; ▶ Next is 2.9.8 (the static dictionary), with the gaps 2.9.7 measured.
  2.9.9 gains what block splitting left on binaries (the literal model's code count and per-type
  context modes, NPOSTFIX / NDIRECT) and the new speed figures.

## [2.9.6] — 2026-12-07

**The Brotli encoder's optimal parse** (the roadmap's 2.9.6): qualities 10 and 11, which were quality
9 through 2.9.5, run a priced shortest-path parse, and the 2.9.x line's cap is scheduled.
- **Smaller at 10 and 11, never larger than 9.** Against `brotli -q 11 -w 24` 1.2.1 the gap closes from
  +13.2 % to +3.0 % on an ELF binary, +16.2 % to -4.7 % on JSON (now smaller than the reference),
  +8.0 % to +4.2 % on source, +9.6 % to +6.0 % on a font, +9.2 % to +4.2 % on one meta-block of source,
  +15.9 % to +11.7 % on records; quality 11 is 3-18 % smaller than quality 9 on those, and alice29
  51,283 → 48,987 bytes. Each meta-block keeps the smallest of quality 9's lazy parse and the optimal
  parses, all written and measured, so the reference's own regressions at 10 and 11 (`numbers` 8.8 KB
  at its quality 9, 34 KB at 11) do not happen here.
- Every stream at every quality still decodes byte-exact through `brotli -d` (19 fixtures, the 18 MiB
  window case included) and through sankoch's decoder.
- Speed: 0.7 MB/s at 10 and 0.2 MB/s at 11 on alice29, 3-4x the reference's time (quality 9 is 3.75x);
  the worst input found costs about what text does (`bounded_work.tcyr` W3).
- **The 2.9.x cap is scheduled**: 2.9.15 is a deep P(-1) audit, refactor, hardening, optimization,
  security and gap sweep with its repairs, taking 2.9.16 and on if they need them; nothing it finds is
  carried into the next minor.
- No other codec's output changed (the 47 SIZE rows are identical to 2.9.5's).

### Added

- **`_bre_zcompressed`**: at quality 10 and 11 a meta-block's candidates are written one after another
  from the same writer, ring and hash state and the smallest is kept with its ring: quality 9's lazy
  parse, then one optimal parse (quality 10) or two (11), each priced by the prefix codes of the block
  written just before it (`_bre_zmodel_written`: a command, a distance and a literal in its context
  under that block's context map each cost their code length there; a symbol the code lacks costs 17
  bits). The hash is snapshotted at the block's start and restored for the ladder sweep (the lazy
  candidate has inserted the block's positions): 0.3-0.8 % on multi-block text.
- **`_bre_zladders` / `_bre_zpass` / `_bre_zupdate`**: google/brotli's Zopfli path
  (`backward_references_hq.c`) on sankoch's bucket hash. One sweep records every position's match
  ladder (the strictly longer matches at increasing distance, up to 16, from a 2^20-entry pool) while
  filling the hash; a shortest path over the block's positions with a start queue of 8 (from 1 start
  at quality 10, 5 at 11), the 16 distance-cache candidates tried against each start's own ring
  (rebuilt through per-node shortcuts), the ladder from the best two starts, and google/brotli's
  minimum-copy-length bound. Distance codes are recomputed forward against the real ring when the
  commands are stored, so architecture 005's ring rule holds by construction.
- **Two paths per position** (`_bre_zoffer`): the cheapest, and the cheapest whose last distance
  differs from it, each queued with its own ring. With one, record data (a line equal to the one seven
  lines back but for a digit) lost: the farther copy that every later line repeats at short code 0
  reached its node a little dearer than two copies from the line before and was dropped (the optimal
  parse came out 15 % larger than the lazy parse there).
- Tests: `brotli_compress.tcyr` E10 (every generated kind at 4 KiB, 64 KiB and 300 KiB: 10 and 11
  round-trip and are never larger than 9, smaller on text and counters, and on records at 11; the hash
  restore on three-block text) and E11 (the second path on seven-line records), E6's ring across a
  stored block and E8's workspace fault at 11; `bounded_work.tcyr` W3 (zeros with a byte every 320 and
  148 bytes cost at most 1.4x text at 11; measured 0.04x and 0.68x); the optimal parse's workspace in
  `arena_reset.tcyr`'s reset inventory. Seven mutants each fail a cell (no second path, keeping the
  last candidate, the last candidate's ring after a rewrite, no hash restore, the 325-byte cap, the
  reset hook, the workspace fault).
- `bench`: quality 10 and 11 rows on alice29.

### Changed

- **A copy longer than 150 bytes is priced whole** at both qualities, and the positions it covers are
  skipped (google/brotli prices to 325 at quality 11). At 325, zeros with a byte every 320 made every
  position offer ~170 copy lengths: 15 s per MiB, 11x the reference; at 150 the worst input found
  costs about what source text does, for 19 bytes on 970 KB of source. A long distance-cache copy is
  taken whole too (google/brotli skips past a long ladder match only), so a repeat the hash missed
  cannot make every position rescan it.
- Memory: qualities 10 and 11 allocate a 35.9 MiB workspace once (two paths' node arrays for a 256 KiB
  meta-block, ladders, the best candidate's commands, the hash snapshot); peak at 11 about 46 MiB.
  Cleared by `_brotli_enc_reset_tables` (`_bre_zws`).
- `fuzz_brotli_enc` keeps qualities 10 and 11 on a quarter of its large inputs (~20 s, inside CI's
  60 s per harness).
- Architecture 005 gains rule 5 (the optimal parse only chooses commands) and the workspace.

### Roadmap

- 2.9.6's slot is shipped; ▶ Next is 2.9.7 (block splitting), with the gaps 2.9.6 measured. 2.9.15 is
  the 2.9.x cap (above); 2.9.9 notes the optimal parse's speed.

## [2.9.5] — 2026-12-07

**Streaming contexts own their state** (the roadmap's 2.9.5: RFC 7692 in both directions, the 2.8.6
closeout's C-11, mela's bounded-memory inflate, and INFO-D's streaming half; ADR 0008), plus the test
suites running natively on macOS arm64 and aarch64 Linux, and 2.9.4's checksum claims measured on that
hardware.
- **Any number of streaming contexts, interleaved on one thread.** Each context owns its tables, and
  every call takes the library lock for that call only. An RFC 7692 connection's encoder and decoder
  can be open together (through 2.9.4 the second init deadlocked), a process serves many compressed
  connections, and on AGNOS, where the lock is a no-op, two open contexts no longer share tables.
- **Drain mode** for the DEFLATE, zlib and gzip decoders: a 96 KiB ring the caller empties with
  `*_dec_drain`, so a stream of any length decodes through fixed memory, with gzip's members, CRC-32 and
  ISIZE (and zlib's Adler-32) checked as before. Tested to 18 MiB, past the linear decoder's 16 MiB
  ceiling.
- **A caller allocator for every streaming family** (`*_init_via`: DEFLATE, zlib, gzip, LZ4F, the
  `stream_*` dispatch, and the drain inits). Sixteen cycles of opening, using and finishing one of each
  through an arena, reset between cycles, take nothing more from the process heap and reuse the same
  addresses. **The plain inits keep less than 2.9.4's**: a finished DEFLATE / zlib / gzip context gives
  its large blocks back for the next plain init, so a `zlib_enc_init` → finish cycle keeps 240 B
  (2.9.4: 65,728 B, INFO-D's measured case) and a zlib decoder 408 B (312).
- **The streaming decoder runs 2.9.0's inflate loop.** On alice29 at level 6, 619 → 102 instructions
  per output byte (6.1×; 725 → 110 at level 1), within 6 % of batch; 4 KiB writes the same, 64-byte
  writes 2.9×. In time: 5.77 → 0.94 ms (x86_64), 6.18 → 1.38 ms (Apple M5 Pro), 73.0 → 8.8 ms
  (Raspberry Pi 4). Batch inflate is unchanged (109,563 instructions per 1,000 bytes at level 1,
  identical), and so are the streaming encoders (within 0.1 % at 16 and 128 KiB, 0.8–1.5 % fewer at
  1 KiB).
- No compressed output changed (the 47 SIZE rows are identical to 2.9.4's).

### Added

- **`deflate_dec_init_drain(a)`, `zlib_dec_init_drain(a)`, `gzip_dec_init_drain(a)`** and
  **`deflate_dec_drain` / `zlib_dec_drain` / `gzip_dec_drain(ctx, out, cap)`**. The ring holds 32 KiB
  of history and up to 64 KiB of output not yet drained. A write consumes input until 64 KiB wait
  (less one match), then returns what it consumed: fewer bytes than given, with the stream not done,
  means "drain, then write the rest". The ring slides only when the drained bytes reach past its first
  32 KiB (at most 96 KiB moved per 32 KiB drained). The output ceilings are kept relative to the ring
  and lowered at each slide, so every limit check is the linear mode's compare; drain mode has no
  default ceiling (its memory is the ring), and `produced` / `finish` count the whole stream. Drain
  works after finish (the last bytes) and after an error (what decoded before it). In the zlib / gzip
  wrappers the checksum covers `[last_out, dp)` of each write (the ring may slide at a write's start)
  and ISIZE is checked against the stream's totals, not the ring position.
- **`deflate_enc_init_via` / `deflate_dec_init_via`, `zlib_enc_init_via` / `zlib_dec_init_via`,
  `gzip_enc_init_via` / `gzip_dec_init_via`, `lz4f_enc_init_via(a, dst, cap, block_max_id,
  block_checksum)` / `lz4f_dec_init_via`, `stream_compress_init_via`, `stream_decompress_init_via`,
  `stream_decompress_init_inc_via`**: the context, its tables, its buffers (the LZ4F block buffer, the
  buffered stream's input buffer and its growth) and its checksum state, all from `a`. Measured per
  context: a DEFLATE / zlib / gzip encoder 723,656 B (roadmap 2.9.11 halves it), a decoder 23,208 B
  (121,512 in drain mode), LZ4F 65,680 / 65,760 with 64 KiB blocks.
- **`tests/tcyr/deflate_stream.tcyr`** (new suite, 1,454 assertions): a stored block after a Huffman
  block in one write (the fast phase's read-ahead), batch and streaming agreeing at every output limit
  near the end, at levels 0 / 1 / 6 / 9, fed whole and in pieces; drain mode for all three formats ×
  four levels × three feeding patterns × three drain patterns, byte at a time, a full ring stopping a
  write, gzip members (one larger than the ring, a stored one) with a bad CRC-32 and a bad ISIZE, a
  bad Adler-32, 18 MiB, the ring flush against a PROT_NONE page (with 65,535-byte stored blocks);
  two RFC 7692 connections on one thread in alternation (one decoder draining); three decoders of
  three formats interleaved; two encoders interleaved, byte-identical to each alone; pooled blocks
  reused (a reused encoder set gives a cold encoder's bytes; a finished context stays closed and
  readable while its table block serves another; a finished ring returns only after its last byte).
  Eight mutants of the new code each fail it (one by a fault at the guard page, one by a hang CI's
  timeout catches).
- `heap_growth.tcyr` gained the arena cycle above and the plain-init cycle (six contexts a cycle keep
  under 4 KiB); `arena_reset.tcyr` the pools in its reset inventory and a context from before a reset
  dropping its blocks (both generation mutants fail it); `lz4f_compress.tcyr` two LZ4F encoders and an
  arena-backed decoder interleaved, each frame byte-identical to its solo frame.
- **`docs/architecture/008-streaming-context-swap.md`**: how a streaming call reaches its context's
  state through the module globals, and the rules (a global that keeps streaming state joins the swap;
  no return between enter and leave; batch never enters; the fast phase's read-ahead).
- `bench`: a streaming-decoder section (batch, linear streaming and drain, zlib L6 on alice29 and on
  random data, 4 KiB writes, contexts from an arena).

### Changed

- **The lock is held per call** (ADR 0008). Through 2.9.4 every streaming init took the lock and its
  finish released it. Now each call (init, write, flush, reset, finish) takes it for itself; drain and
  finish touch only the context and take none. A context abandoned without finish holds nothing.
  Finishing still closes a context once: a second finish, or a write after one, is refused. Two
  threads must not drive the same context at once.
- **A context owns what outlives a call**: the decoder its Huffman tables and dynamic-header workspaces
  (22,920 B), the encoder its LZ77 head and chain, window base and high-water mark, chain depth,
  pending symbols and frequencies. Each call points the module globals at them on entry and restores
  them on its one exit path (`_ddec_enter` / `_ddec_leave`, `_denc_enter` / `_denc_leave`), so the
  helpers and the batch paths are unchanged. What a call builds and finishes using (the encoder's tree
  scratch, the fixed and length / distance tables, the CRC tables) stays shared.
- **`_inflate_fast`'s output-limit checks come before the bits they guard are consumed** (a short
  literal stops at the limit, anything else when 258 bytes would pass it), so reaching the limit stops
  it between symbols (`INFLATE_FAST_FULL`) instead of returning the limit's error. Batch's careful loop
  then names the limit (same verdicts: `deflate_stream.tcyr` compares batch and streaming at every
  limit near the end); the streaming decoder stops there to drain. The first design, a soft limit
  checked at each refill, cost batch 1.7 % of its instructions, because a refill runs nearly every
  step; moving the existing compares cost nothing.
- **The streaming decoder runs `_inflate_fast`** on a Huffman block's body while 16 input bytes remain
  (it stops at 8), from the context's accumulator, and the per-symbol states finish what it leaves (not
  with a preset dictionary, whose history is outside the buffer). The fast phase reads up to 7 bytes
  ahead into the accumulator: a following stored block's copy takes them first, and the zlib / gzip
  wrappers' end-of-stream rewind (`bits >> 3`) already covered the trailer.
- A stored block's data is copied 8 bytes a step (`_deflate_copy_fwd`), not a byte at a time.
- **Finished bump-arena contexts pool their large blocks** (architecture 008, rule 5): `_ddec_recycle`
  at finish (the table block; a drain ring once drained), `_denc_recycle` whenever a call leaves an
  encoder closed (window, head, chain, symbols, frequencies, bit writer, with the high-water mark, so
  the next encoder continues the epoch and clears nothing). The pools are emptied by the deflate reset
  hook, which advances a generation; an older context drops its blocks. The harness's OOM warm-up
  empties them (`_alloc_fail_cold_pools`), so an injected failure still lands on the allocation a test
  names.
- `_deflate_build_enc_dist` keeps a built flag (`_deflate_enc_dist_built`, cleared by the reset hook):
  it rebuilt its constant table on every call, and 2.9.5's per-call shared-scratch check ran it on
  every streaming write (5 % of a 1 KiB level-1 stream).
- `deflate_dec_produced` and every streaming decoder's finish return the whole stream's output, which
  in drain mode is more than the ring holds (identical in the linear mode).
- **The test suites run natively on macOS arm64 and aarch64 Linux** (an Apple M5 Pro and a Raspberry Pi
  4): `_harness.tcyr` gained `_harness_heap` (brk on Linux; the allocator's own reserve elsewhere: raw
  brk was SIGSYS on macOS, so through 2.9.4 almost no suite ran there), `_harness_cpu_ns` (Darwin's
  thread CPU clock), `_harness_anon` and `_harness_guard_map` (`MAP_PRIVATE | MAP_ANONYMOUS`, guard
  regions at 64 KiB, a multiple of every page size); the fuzzers' guard helpers likewise; the
  stranded-canary cells that read Linux's brk chunks are Linux-only, with a macOS cell for its single
  reserve; `arena_reset`'s Brotli-workspace span reads the bump pointer (`alloc_used` is the shadow
  count under `CYRIUS_POISON`). All 36 suites and the 10 fuzzers pass natively on both hosts.

### Verified on hardware (2.9.4's claims)

- **CRC32X**: 1 MiB 12,409 → 167 µs on the Pi 4's Cortex-A72 (74× the table), 2,142 → 85 µs on the M5
  Pro (25×); 4 KiB 47,169 → 546 ns and 8,354 → 343 ns. The SWAR Adler-32: 1 MiB in 5,194 µs (A72) and
  732 µs (M5): roadmap 2.9.12 is its NEON kernel.
- **INFO-C** (the 8-byte compares at any alignment): flat on both, 2,876–2,913 µs (A72) and
  345–346 µs (M5) across offsets 0..7.
- **C-42** on a macOS host under `CYRIUS_POISON`: 2.9.3's stranded-canary predicate rebuilt the tables
  on 1,000 of 1,000 calls, 2.9.4's on none.
- **Code placement on the A72**: 2.9.5's batch inflate reads ~3 % slower than 2.9.4's on the Pi while
  executing the same instructions (x86_64 counts identical; on the M5 the two are within noise). It
  is placement: 2.9.4 itself, shifted by one unused function, reads +1 %, +3 % and +5 % depending on
  its size, and 2.9.4's own fast loop inside the 2.9.5 tree reads as 2.9.5 does.

### Roadmap

- 2.9.5's slot is shipped; ▶ Next is 2.9.6 (the Brotli encoder's priced parse), and the scheduled
  slots keep their numbers. New slots for limitations that can be lifted, before the closeout (now
  2.9.15): **2.9.11** streaming encoder memory (32-bit chains, about 330 KB a context), **2.9.12**
  aarch64 checksums (a NEON Adler-32, interleaved CRC32X), **2.9.13** tar (`_via`, a cursor over a
  drain decoder), **2.9.14** format completeness (the LZ4 legacy frame, xz's SHA-256 check, `.lzma`).

## [2.9.4] — 2026-12-07

**Checksum dispatch** (the roadmap's 2.9.4: selah's Adler-32 gap, the closeout's C-40, C-41 and C-42,
and INFO-C), plus the CI workflows on the current majors of their actions.
- **Adler-32 runs an SSSE3 kernel on x86_64**: 12× the SWAR core on 1 MiB (1,031 → 85 µs), and
  `zlib_decompress` of a 1 MiB screenshot-like stream 1.68 → 0.78 ms. Adler-32 was most of a
  compressible PNG's inflate (selah's filing); it is now about a ninth of it.
- **CRC-32 on aarch64 uses the CRC32X instruction** where the CPU has it: Linux 4.11 and later (which
  emulate the ID-register read) and macOS. Checked under `qemu-aarch64`, in CI too.
- **`SANKOCH_NO_SIMD`** (C-40): a build define that compiles out every routine touching a vector
  register, for code that may not use SIMD state (the AGNOS kernel). CI checks the image.
- **Machine-code provenance to the binary** (C-41): every asm block now comes whole from a source
  under `docs/sources/` (pushes, pops and `param_load` placement included), and `scripts/simd-asm.sh
  --check` finds each block, byte for byte, in a binary cyrius builds.
- **The stranded-canary test is exact on macOS and Windows** (C-42): under `CYRIUS_POISON` the old test
  read every call as an `alloc_reset()`.
- No compressed output changed (the 47 SIZE rows are identical to 2.9.3's).

### Added

- **`_adler32_ssse3`** (`docs/sources/adler32-simd/adler32_ssse3.S`, ADR 0007): 32-byte blocks,
  `psadbw` for the byte sums, `pmaddubsw` + `pmaddwd` for the sums weighted 32..1, and a third
  register for the prefix sums; up to 173 blocks a call (ADLER_NMAX / 32, so no lane overflows), and
  Cyrius combines the three into (s1, s2). xmm0..5 only (Win64). Its weights are memory operands,
  which legacy SSE wants 16-byte aligned: `_adler32_keys()` places them in a BSS buffer. Used from 64
  bytes of an NMAX block; decided once per process by CPUID.1:ECX bit 9 and a known-answer check
  against a bytewise sum (173 blocks of 0xFF, the lane bound, and 31 blocks from an odd address).
  `_adler32_hw` is the switch (0 SWAR, -1 re-probe). Measured in one binary, SWAR → SSSE3, best of 7
  under load: 1 MiB 1,031 → 85 µs (8.7 M → 0.75 M instructions), 4 KiB 3.6 → 0.31 µs, 64 B 251 → 91
  ns; `zlib_decompress` of a 1 MiB screenshot stream 1.68 → 0.78 ms, of 1 MiB of text 10.6 → 8.6 ms.
  No AVX2 kernel: after SSSE3 it could save at most ~40 µs of the screenshot's 775, and would need
  an XGETBV gate and ymm-state handling (ADR 0007).
- **`_crc32_arm`** (`docs/sources/crc32-arm/crc32_arm.S`, ADR 0006): 32 bytes a pass (`ldp` ×2,
  `crc32x` ×4), then words; the table finishes the last `len % 8` bytes from the register CRC32X
  leaves (the same reflected register). Used from 16 bytes. The probe: on Linux, uname(2) must show
  4.11 or later (the kernels that emulate EL0 reads of the ID registers; before them the read is
  SIGILL), then `ID_AA64ISAR0_EL1.CRC32 >= 1` (`_checksum_isar0`); on macOS, always (every Apple
  arm64 CPU is ARMv8.4+, where CRC32 is mandatory); then the same known-answer check as the x86
  fold. AGNOS, Windows and cx keep the table. This is the first syscall `src/` makes directly; it
  reads no file (ADR 0003 had ruled out AT_HWCAP because it lives in `/proc/self/auxv`).
- **`SANKOCH_NO_SIMD`** (C-40): `cyrius build -D SANKOCH_NO_SIMD`, or `#define SANKOCH_NO_SIMD` before
  including a bundle. The PCLMULQDQ fold and the SSSE3 kernel (their asm blocks, probes and dispatch)
  sit under `#ifndef SANKOCH_NO_SIMD`, so their bytes are absent even without DCE, and slice-by-8 and
  SWAR do everything. CRC32X (general-purpose registers) and CPUID stay.
- **`scripts/simd-asm.sh`** replaces `scripts/crc32-clmul-asm.sh` (C-41). A routine's source is its
  whole asm block, and a `#@ param_load(reg, i);` line in it becomes that Cyrius line. `--check`, per
  routine: the transcription in `src/` equals a fresh assembly; the block, its `param_load`s
  assembled as the frame loads they must compile to (`[rbp - 8(i+1)]`, `[x29, #-8(i+1)]`), occurs in
  a binary cyrius builds from `src/lib.cyr` for its arch (x86_64 and aarch64), so the compiler kept
  the bytes and the parameters land where the routine reads them; and the math natively (CRC fold,
  Adler kernel). `--no-simd` builds with `-D SANKOCH_NO_SIMD` and requires every `simd` routine's
  bytes to be absent; it needs only the x86_64 binutils and runs in CI. The CPUID helper is
  `_checksum_cpuid(leaf, out)` from `docs/sources/cpu/checksum_cpuid.S` (was `_crc32_cpuid1`, typed).
- **CI**: a no-SIMD step (ci.yml and release.yml: the checksum suite built with `-D SANKOCH_NO_SIMD`,
  then `simd-asm.sh --no-simd`), and an aarch64-under-qemu step (ci.yml: `qemu-user` from apt; the
  checksum and gzip suites and `fuzz_crc32` cross-built and run, so CRC32X is executed in CI).

### Changed

- **The stranded-canary test on one-reserve targets (macOS, Windows) is exact** (C-42,
  `_sankoch_reserve_stranded`). Arming a canary outside the reserve now records the bump pointer, and
  the canary reads as stranded when the pointer is below it, which only `alloc_reset()` does. Through
  2.9.3 the test was "the reserve has room for 8 bytes again": under `CYRIUS_POISON` an 8-byte alloc
  needs its header and red zones too, so a canary armed with 8 to 95 bytes left read as stranded on
  every call, and every call reset the tables and armed another outside canary. Shown by reading,
  not on a host (none here), and held to its cases by a pure-function cell that runs on Linux. A
  reset followed by a refill past the arm point goes unseen, safely: the room left is then too small
  for any sankoch allocation.
- **INFO-C closed, kept.** The LZ77 chain walk's 8-byte compare loads unaligned, as the SWAR Adler-32,
  slice-by-8 and the inflate word copies (2.9.0) do. Measured under `qemu-aarch64`: aligned and every
  misalignment cost the same (1.90–1.94 ms per MiB of compares), which is what a translator shows and
  says nothing of hardware. ARMv8-A permits unaligned loads to normal memory at EL0 on Linux and
  macOS, a load inside one cache line costs what an aligned one does on current cores, and aligning
  would put byte loads into every compare. The kernel-safe `[lib.core]` decoder reads bytes only.
- **CI actions on their current majors**: `actions/checkout` v4 → v7, `actions/upload-artifact` v4 → v7,
  `actions/download-artifact` v4 → v8, `softprops/action-gh-release` v2 → v3. The breaking changes
  are Node 24 (GitHub-hosted runners have it), checkout refusing fork PRs under `pull_request_target`
  / `workflow_run` (not used here), and downloads by artifact ID and digest mismatches (downloads here
  are by name; a mismatch now fails, which is what a release wants).
- The CRC-32 fold's source now holds its pushes, pops and `param_load` lines (`crc32_fold.S`); the
  emitted bytes are unchanged.

### Tests

- `checksum.tcyr` (216 → 221): the SSSE3 probe is on exactly when CPUID has SSSE3; forced on, the
  kernel equals SWAR at every block count 1..173 (all-0xFF and random, from an odd address) and across
  NMAX through `adler32_update`; the 2.9.0 differential (every length 0..700 × 8 alignments, NMAX
  boundaries, chunked updates) runs with SWAR forced and with the probed path. The suite runs in the
  `-D SANKOCH_NO_SIMD` build (220; no kernel or fold to probe) and under `qemu-aarch64` (220, the CRC
  cells on CRC32X). Mutants fail it: a weight, the prefix coefficient, a block too many, a kernel
  byte (`paddq` from the wrong register), and on aarch64 a `crc32x` turned into `crc32cx`.
- `arena_reset.tcyr` (130 → 131): C-42's predicate over its cases (just armed, small allocs since,
  a reset, a reset then use, a refill past the arm point, inside the reserve, its edges); 2.9.3's
  predicate fails it.
- **New `fuzz/fuzz_adler32.fcyr`**: 5,000 kernel-vs-SWAR cases (3,000 buffers of 0..4 KiB or up to
  1 MiB at any offset in seven distributions, 2,000 of them again through `adler32_update` in random
  chunks). `fuzz_crc32` compares CRC32X with the table on aarch64 (6,000 cases under qemu, 41 s).

### Docs

- ADR 0006 (CRC32X on aarch64, and how the CPU is asked without a file) and ADR 0007 (the SSSE3
  kernel; AVX2 not taken); architecture 006 rewritten for every routine (sources, registers,
  contracts, probes, `SANKOCH_NO_SIMD`, the check layers); README (the paths and the build define);
  CLAUDE.md (the asm rule for every marker, `simd-asm.sh`, the CI steps).
- The roadmap moves to 2.9.5; *Known limitations* says what aarch64 does not get (NEON Adler-32, an
  interleaved or PMULL CRC, a hardware measurement).

## [2.9.3] — 2026-12-07

**LZ4F frame completeness and decoder placement coverage** (the roadmap's 2.9.3: the 2.8.6 closeout's
C-43, and the guard-page cell the coverage matrix left open).
- **LZ4F frame streams.** `lz4f_decompress` and the streaming decoder read what `lz4 -d` reads:
  concatenated frames, each decoded on its own, and skippable frames passed over. Through 2.9.2 one
  call decoded the first frame and ignored (batch) or left unconsumed (streaming) everything after it.
  The kernel-safe `[lib.core]` decoder does it with no allocation.
- **One output rule** (C-43): every block, raw or compressed, decodes to at most its frame's block
  maximum, and the stream to at most `dst_cap`. The streaming decoder no longer also holds raw blocks
  to 16 MiB of output frame-wide.
- **Measured against `lz4 -d`**: a new local differential (`scripts/lz4f-smoke.sh`, 3,960 seeded
  cases through `lz4 -dc` 1.11.1, batch decoding and streaming in three chunkings) agrees on every
  frame-stream case. It found that sankoch accepted a block that ends on a match, which `lz4 -d`
  rejects in every path; that is now `SANKOCH_ERR_CORRUPT_DATA`. ADR 0005 records the differences that
  stay: offset 0 (refused here; `lz4 -d` writes zeros), blocks breaking the format's other end
  conditions (decoded here; `lz4 -d`'s verdict depends on its decode loop), and an empty input.
- **Every decoder against guard pages in CI**: the new `decoder_placement.tcyr` runs the batch LZ4,
  LZ4F, gzip, xz, bzip2, zstd and Brotli decoders and the streaming deflate, zlib, gzip and LZ4F
  decoders with input and output flush against `PROT_NONE` pages; the xz, bzip2 and zstd fuzzers now
  place every decode, and fuzz_deflate and fuzz_lz4 gained placed streaming sections. No decoder read
  or wrote out of bounds.

### Changed

- ⚠ **`lz4f_decompress` decodes every frame of its input** and returns their bytes concatenated.
  Each frame starts with no history (a linked block may not reach into the frame before it, as the
  LZ4F library resets its dictionary between frames), and its content size and content checksum count
  its own output. Skippable frames (magic 0x184D2A50..0x184D2A5F, a 4-byte size, that many bytes) are
  passed over. The input must end where a frame ends: trailing bytes that are not a whole frame (a
  partial magic, zeros, a skippable frame cut short, the start of another frame) are
  `SANKOCH_ERR_CORRUPT_DATA`, as they make `lz4 -d` fail; through 2.9.2 they were ignored. An input
  shorter than the smallest frame (8 bytes) is `SANKOCH_ERR_INVALID_INPUT` (was: shorter than 11), so an
  8–10-byte LZ4F frame is now `SANKOCH_ERR_CORRUPT_DATA`. The per-frame body is `_lz4f_frame`, which
  returns a frame's length on the wire through a stack cell, so the decoder stays alloc-free and
  global-free.
- ⚠ **The streaming LZ4F decoder (`lz4f_dec_*`) reads the same streams.** A write consumes all its
  input (it returned short after the first frame through 2.9.2); `LDEC_STATE_DONE` is now a frame
  boundary that the next byte leaves, through new skippable-frame states; `lz4f_dec_finish` succeeds
  only at a boundary. Each frame resets the content checksum (`_xxh32_reset`, factored out of
  `xxhash32_init`), its history start and its block maximum. The block buffer grows once, to the
  largest maximum a frame declares, while each frame is still held to its own. The context is 152
  bytes (was 136): `frame_start` and `buf_cap`.
- **One output rule for raw blocks** (C-43): the streaming decoder's raw-block check against
  `DECOMPRESS_MAX_OUTPUT` (16 MiB, frame-wide) is gone. A raw block is held to the block maximum (its
  size is checked against it on the wire) and to `dst_cap`, as a compressed block is and as batch
  decoding always held it. A 17 MiB frame of raw blocks decoded batch and failed streaming through
  2.9.2. The rule goes this way, not to a 16 MiB cap on every block, because `lz4 -d` decodes frames
  of any size (an initrd past 16 MiB, say), and the caller's `dst_cap` already bounds the output.
- ⚠ **A block that ends on a match is corrupt** (`_lz4_dec_block`: `lz4_decompress` and both LZ4F
  decoders). The block format's first end condition is that the last sequence has no match;
  `lz4 -d` rejects such a block in every path, and sankoch's encoder never writes one. Through 2.9.2
  the decoder returned the bytes so far. The format's other end conditions (at least 5 last literals, the last
  match at least 12 bytes from the end) are still not enforced: the format allows but does not require
  a decoder to, and `lz4 -d` enforces them only on some paths (ADR 0005). An empty block is no output,
  as before.

### Added

- **`scripts/lz4f-smoke.sh`** (local; needs `lz4` and python3), with `scripts/lz4f-smoke.py` (a seeded
  corpus: CLI frames at every block maximum and flag combination, 0 B to 1.1 MB; concatenations with
  skippable frames; trailing bytes; truncations; 2,000 mutated checksum-free frames; 994 hand-built
  blocks around the end conditions and the 64 KiB block maximum; cross-frame matches) and
  `programs/lz4f_smoke.cyr` (the driver). Each case goes through `lz4 -dc` and through sankoch's batch
  decoder and streaming decoder in one write, 1-byte and 13-byte writes. A difference passes only when
  a structural walk of the case shows one of the recorded classes (empty input, offset 0, a broken end
  condition); everything else fails. At the cut: 3,960 cases, 0 mismatches, the recorded differences
  5 empty, 4 offset 0 and 120 end-condition cases.
- **ADR 0005** — the LZ4 decoder rejects a block that ends on a match and a match at offset 0, and
  accepts the format's other end-condition breaches, with the probes that show `lz4 -d`'s verdict
  there depends on its decode loop and build.

### Tests

- **New `tests/tcyr/decoder_placement.tcyr`** (5 functions, 296 assertions) over 128 streams (nine
  encoders on text, random, zero and mixed inputs of 0 B to 150 KB, an LZ4F stream of three frames
  at three block maxima with skippable frames, two gzip members), the input copied flush against one
  `PROT_NONE` page and the output flush against another with 64 guard bytes before it:
  - T1: every batch decoder (LZ4, LZ4F, gzip, xz, bzip2, zstd, Brotli) exact at exact capacity, and
    one byte short refused;
  - T2: sampled prefixes (every prefix up to 400 bytes, a stride and the trailer bytes past that) fail;
  - T3: the streaming deflate, zlib, gzip and LZ4F decoders in 1-, 7-, 64- and 4,096-byte writes,
    each write's chunk placed over the one before, exact at exact capacity;
  - T4: streaming prefixes fail;
  - T5: 16 corruptions of each stream (4 past 40 KB), batch and streaming, any verdict, no guard
    byte changed and no output past capacity.
  The LZ4F streaming decodes rewind the arena first (`alloc_reset()`; the suite's own buffers are a
  private mapping), so a few thousand contexts with up to 4 MiB block buffers stay in one chunk. Six
  injected faults each crash it on a guard page: LZ4F's checksum read 3 bytes past the input, the LZ4
  literal copy 1 byte past the output, xz's footer read, bzip2's bit reader, gzip's trailer read, and
  the streaming skippable-frame path.
- `lz4f_decompress.tcyr` (327,824 → 327,907): frame streams (a skippable frame, the `lz4` CLI vector
  after another frame so its content size counts its own output, a 4 MiB-maximum frame with block
  checksums, an empty skippable frame) batch and in 1-, 7- and whole-stream writes, at exact capacity
  and one byte short; one write consumes every frame; a skippable frame alone, cut, and inputs too
  short for a frame; the second frame's checksum; seven kinds of trailing bytes; no match into the
  frame before; a block ending on a match; each frame's own block maximum after a larger one; and 17
  MiB of raw blocks batch and streaming. 13 mutants (one frame per call, a terminal `DONE`, history
  from 0 in either decoder, the largest block maximum kept, the 16 MiB raw cap, checksum or content
  size over all output, no checksum reset, a block allowed to end on a match, trailing bytes ignored,
  the skippable size unchecked) each fail it.
- `lz4_decompress.tcyr` (2 → 7): a block ending on a match, an empty last sequence, offset 0, an empty
  block, a lone zero token.
- `programs/core_smoke.cyr` (the kernel-safe tripwire) decodes a skippable frame and two frames from
  stack buffers and refuses the stream cut by a byte; its output is unchanged, so CI's `cmp` holds.
- Fuzz: `fuzz_lz4` adds 600 placed LZ4F frame streams (1-4 frames and skippable frames from both
  encoders at every block maximum, intact, mutated, cut or with trailing junk; batch and streaming
  must agree); `fuzz_deflate` adds 300 placed streaming deflate / zlib / gzip decodes and gzip batch
  decodes (exact, one byte short, mutated, cut); `fuzz_xz`, `fuzz_bzip2` and `fuzz_zstd` place every
  decode (`_fg_decode`). Each section was mutation-checked; the cross-frame history mutant survives the
  fuzzer (sankoch's encoder never writes linked frames) and fails `lz4f_decompress.tcyr`.

### Docs

- README: LZ4F decode reads frame streams; the recorded differences from `lz4 -d`; the legacy frame
  (`lz4 -l`) is not decoded.
- CLAUDE.md: `lz4f-smoke.sh` in Quick Start and the tree, `decoder_placement` among the cross-cutting
  suites, the reference rule points at ADR 0005 for LZ4F's allowed differences.
- The roadmap moves to 2.9.4; *Known limitations* says what LZ4F decode does and does not.

## [2.9.2] — 2026-12-07

**Bounded work per input byte** (the roadmap's 2.9.2: the 2.8.6 closeout's C-29, C-30 and C-37, all
costs paid under the library lock, so each one stalled every other sankoch call). No API change and no
output change: the 47 SIZE rows are identical, and an xz identity gate (15 inputs, including the
adversarial ones) gives every stream byte for byte as 2.9.1 did.
- **xz** (C-29): zeros with a byte every few KB no longer cost the optimal parse O(4 W²) a window:
  9× the time of text at 64 KiB through 2.9.1, now 2.0–2.8×.
- **Brotli decode** (C-30): the context map's inverse move-to-front moves at most 127 bytes a step
  (was 255) in 32-byte steps; the 76-byte adversarial stream decodes 4.6× faster, and the worst
  possible map about 3×.
- **Encoders stop on a full `dst`** (C-37): xz at its next window, zstd / bzip2 / Brotli at the end of
  the block they are in. Any `dst_cap` too small for the stream used to cost the whole encode, in xz
  and zstd (the finding) and in bzip2 and Brotli (found checking every encoder); the one exception was
  xz with a `dst_cap` under its first 20 header bytes, which it already refused at once.

### Changed

- **xz encoder: the interior-cut check is memoized per rep distance** (`_xze_tail_matches`). The cut at
  slot j asks whether a rep at distance d covers the rest of the window: `src[x] == src[x - d]` for
  every x in [pos, E), where E, the window's end, is the same for all its slots. The memo keeps, per
  (d, E), how far down from E the tail is known to match or where its last mismatch is, and extends
  the scan only below that; the slots ask with increasing pos, so each distance is scanned at most
  once per window. Through 2.9.1 the check extended forward from every slot for each of the four reps
  (a last-byte quick reject passed on near-uniform data). The answers are identical, so the parse is.
- **xz encoder: rep-match lengths are memoized per distance** (`_xze_rep_len`). From one slot to the
  next a rep's run only shifts by one, so the DP re-extended ~273 bytes per rep per slot on
  near-uniform data (531 compares per input byte on the C-29 input, 11 on source text); the memo keeps
  each distance's known-matching span and first mismatch, and the DP's positions only increase across
  the encode. Same lengths, same output.
- Both memos are BSS tables (direct-mapped by distance, keyed by the encode's generation), so nothing
  is added to the arena or the reset dispatchers. On the C-29 input (256 KiB, a byte every 3,500)
  the encode went 5.45 → 1.87 s CPU; the rest is the DP's own relaxations (each slot, rep and length
  is a candidate), bounded per byte.
- Both keep an O(1) reject in front of the memo: the cut tests the window's last byte (2.9.1's own
  quick reject), the rep length its first byte. Without them the memo calls cost text more than the
  extends they replace (a rep on text usually misses at once): +6.5 % instructions on 4 KiB of text,
  +1.9 % on 256 KiB, found by the cut's bench and fixed before it. With them every input measured
  is at or below 2.9.1 in user-space instructions per encode (`perf_event_open`): source text 0.98,
  an ELF binary 0.96, a screenshot 0.66, the CHANGELOG and CSV records 1.00, 4 KiB of text 1.00,
  and the C-29 input 0.24.
- **Brotli decoder: a two-sided inverse move-to-front** (`_brd_imtf`). Moving the element at index
  idx to the front now shifts whichever side is shorter: the prefix up (as before) when idx < 128, or
  the suffix down when idx >= 128, after which the list starts one byte lower; the list floats in a
  region with 1,024 bytes below it and is copied back up when it reaches the bottom. At most 127
  bytes a step where it was 255 (libbrotlidec still moves up to 255), in 32-byte unrolled steps, with
  five register-resident locals. The workspace grows by those 1,024 bytes (1,373,616 → 1,374,640).
  Measured in thread CPU time for 16,384 entries: the worst index costs ~1.0–1.3 ms, against 3.0 ms
  for 2.9.1's worst (index 255); the adversarial 76-byte stream 3.4 → 0.72 ms.
- **Encoders stop once `dst` is full.** zstd checks its sticky overflow flag after each block (trial
  encodings go to scratch and only the winner is copied), bzip2 after each block, Brotli after each
  meta-block once its compressed-or-stored choice is settled. xz checks after each optimal-parse window,
  and asks more than its flag (`_xze_dst_full`): an LZMA2 chunk is built in scratch and reaches `dst`
  only when it closes, at ~60 KB of output, so the flag alone stays clear for a whole chunk (a 128 KiB
  input of text is one). The bytes written plus the open chunk's range-coded bytes are a lower bound on
  the stream (the range coder never takes a byte back), so once they pass `dst_cap` the result can only
  be too small. The verdict is the same `SANKOCH_ERR_BUFFER_TOO_SMALL` it would have been, sooner (zstd
  keeps its OOM-before-overflow precedence for what it knows at that point). At level 9 on 512 KiB of
  text, a 64-byte `dst_cap`: xz 2.1 s → 10 ms, zstd 4.7 → 0.95 s, Brotli 185 → 89 ms.
- `_huff_rev` (2.9.0) is declared `i64[512]`: a bare top-level `var a[N]` is N 8-byte slots, so the
  `[4096]` 2.9.0 wrote reserved 32 KiB where 4 KiB was meant (and the xz memos use the explicit form).

### Tests

- **New `tests/tcyr/bounded_work.tcyr`** (22 assertions), the closeout's adversarial inputs as
  relative work budgets (thread CPU time, best of 3, same process):
  - W1: zeros with a byte every 3,500 B cost the xz encoder at most 4× text of the same size
    (measured 2.0–2.8×; the 2.9.1 check measures 8.3× and fails); both decode.
  - W2: a 64-byte `dst_cap` (past the headers) costs at most half a full encode for xz, zstd, bzip2
    and Brotli on inputs of four blocks (measured xz 2 %, the others 24–26 %; 2.9.1 ran each to the
    end), with `SANKOCH_ERR_BUFFER_TOO_SMALL`; and since an early exit must never fire on a stream
    that fits, each encoder writes the same bytes into a `dst` of exactly its size and refuses one
    byte less. Mutants fail it: zstd without its exit, xz with its flag alone (100 %), xz with a
    bound that over-counts the open chunk (the exact fit).
- `brotli_decompress.tcyr` T12 (4,555 → 4,556): the IMTF checked against the bytewise reference on
  random, high, low and all-255 maps (no store outside the list's region), and a new budget: at its
  worst index (127, 128 or 255) `_brd_imtf` costs at most 1/8 of the reference at 255 (measured about
  1/15; 2.9.1's IMTF fails it). The workspace-layout cell and `arena_reset.tcyr`'s span check follow
  the new size.

### Docs

- The roadmap moves to 2.9.3; the four DEFLATE code tables declared as bare top-level arrays
  (`var _deflate_len_base[232]` and three more, meant as bytes, reserving 8× as slots) go to 2.9.9.
- CLAUDE.md's array-sizing rule now says what a top-level `var a[N]` is.

## [2.9.1] — 2026-12-07

**DEFLATE compression throughput** (the roadmap's 2.9.1: sit's `add-1MB` row, and selah / soorat on
PNG writing), plus a fix for a silent truncation the new tests found. Every compressed output is
byte-identical to 2.9.0's: a new identity cell checks 70 outputs against 2.9.0, and a local gate
checked 328 over an 8 MB corpus after every change. No API change.
- Compression is **1.6–2.0× faster** at every level on text, records, binaries and noisy image data
  (sit's 1 MiB level-6 shape: 58.5 → 34.8 ms), and a 1 KiB compress 1.8× (68 → 38 µs). Against
  2.8.9, which sit vendors, with 2.9.0's LZ77 work included: 1 MiB 68.7 → 35.2 ms (1.95×), 64 KiB
  2.0×, 1 KiB 165 → 38 µs (4.3×).
- **Fixed:** batch DEFLATE / zlib / gzip, and the streaming encoders at levels 4–9, reported success
  with a stream one byte short when `dst_cap` was exactly one partial byte too small.

### Fixed

- **A stream one byte too long for `dst` came back as a success, truncated.** `bw_finish` ignored
  `bw_align`'s overflow: when everything but the final partial byte fit, the encoder returned
  `dst_cap` bytes as a complete stream with its last bits (the end of the final block) missing. It
  decodes as `SANKOCH_ERR_CORRUPT_DATA` (-3), and nothing at compress time said so. Affected:
  `deflate_compress*`, `zlib_compress*`, `gzip_compress*` and `compress()` for those formats at every
  level, and `deflate_enc_finish` / `zlib_enc_finish` / `gzip_enc_finish` at levels 4–9 (the fixed
  streaming path wrote its trailer bytes after the align, which failed in its place). Reproduced on
  2.9.0: a 40,000-byte input whose zlib stream is 14,234 bytes compresses into 14,233 "successfully".
  The other codecs refuse correctly (checked for every format). It needs the output to overrun
  `dst_cap` by its last partial byte exactly, so it is rare; a caller that sizes `dst` with room to
  spare never sees it. Present since the bit writer's first version. Found by the new exact-capacity
  cell (T13). `bw_finish` now returns `SANKOCH_ERR_BUFFER_TOO_SMALL`, and the streaming fixed path's
  own align is checked.

### Performance

Output-identical throughout. The work, in the order it landed (each step gated and A/B-timed):
- **The bit writer.** `bw_write` takes the value in with one OR and writes whole bytes in one loop
  (it looped over byte-sized pieces), and a dynamic or fixed block's symbols go out through
  `_deflate_emit_run`: a local 64-bit accumulator, 32 bits stored at a time, byte by byte against the
  capacity only in the last 4 bytes of `dst`. Emission was 15–39 % of a dynamic compress.
- **Symbol collection in one call per run** (`_dyn_collect_run`, replacing `_dyn_collect_at`, which
  was three to four calls per input byte), with the symbol packing and code lookups inline, and the
  distance code from a two-part table (zlib's `d_code` split; it was a binary search above 256).
- **The match finder.** The chain walk is its own function with five register-resident locals
  (`_lz77_walk`, architecture 007); the separate end-of-chain tests are one bounds test against
  `max(base, abs_pos - 32768)`; a candidate is compared only if its byte at the current best length
  and its first two bytes match (a stricter filter than before that rejects only candidates that
  could not win); `_lz77_find_match` is folded into `_lz77_find_insert`.
- **Levels 1–3** (fixed Huffman) collect into the same symbol buffer and emit with the fixed tables:
  level 1 is the same greedy parse as the dynamic collector, levels 2–3 keep their lazy parse step for
  step (`_fix_lazy_run`), and the streaming fixed path does the same.
- **Per-block tree work**: the code-length builder's insertion sort is a merge sort over
  `freq << 10 | symbol` keys (the insertion sort's stable order is exactly that key's; 208 → 53 µs
  for a 270-symbol table), the counting and key passes are one, `_huff_redistribute` is skipped when
  no length passes the cap (it changed nothing then), code reversal uses the shared bit-reversal table,
  and a winning dynamic header is copied from the bits its pricing wrote instead of being built again.

Measured in per-thread CPU time (`CLOCK_THREAD_CPUTIME_ID`), the minimum of three runs of each
build interleaved on one pinned core (the machine was shared with other jobs; wall-clock A/B swung 2×
under that load). `zlib_compress_level`; the corpus is local (`build/perf/corpus/`):

| input | level | 2.9.0 | 2.9.1 | |
|---|---:|---:|---:|---:|
| 1 MiB of source text (sit's `add-1MB` shape) | 6 | 58.5 ms | 34.8 ms | 1.68× |
| … 64 KiB / 1 KiB of it | 6 | 3.66 ms / 68 µs | 2.14 ms / 38 µs | 1.71× / 1.79× |
| the same 1 MiB | 1 / 9 | 33.2 / 78.3 ms | 20.5 / 47.1 ms | 1.62× / 1.66× |
| 2 MiB smooth image data with noise | 1 / 6 | 117 / 168 ms | 63.5 / 89.8 ms | 1.84× / 1.87× |
| 1 MiB random | 6 | 83.8 ms | 42.1 ms | 1.99× |
| 496 KB CSV records | 6 / 9 | 31.1 / 44.8 ms | 19.0 / 27.8 ms | 1.64× / 1.61× |
| 219 KB compiled binary | 6 | 10.9 ms | 6.27 ms | 1.74× |
| 1 MiB screenshot-like (long matches) | 1 / 6 | 6.37 / 6.66 ms | 5.91 / 6.12 ms | 1.08× / 1.09× |
| 64 B | 1 / 6 | 3.05 / 13.9 µs | 2.14 / 13.0 µs | 1.43× / 1.07× |

A tiny input at a dynamic level is still ~13 µs, nearly all of it per-block tree work over the whole
alphabet; that is in the roadmap's 2.9.9.

The bench (68 rows, wall clock, 2.9.1 / 2.9.0): geometric mean **0.947**, 47 SIZE rows identical. Its
DEFLATE rows are 4 KiB inputs, where the per-block work still weighs: compress rows 0.80–0.90,
`deflate c rand 4K` 0.43, `stream deflate L1 rand 128K` 0.62. One row rose, `deflate d text 4K`
(1,786 → 2,140 ns) on a decode path 2.9.1 does not touch; in CPU time, interleaved, 2.9.1 decodes it
in 1.46–1.55 µs against 2.9.0's 1.63–1.82, so noise. Record:
[`docs/benchmarks/2026-12-07-2.9.1.md`](docs/benchmarks/2026-12-07-2.9.1.md).

The screenshot-like row barely moves: every level inserts every position inside every match, to keep
the output identical, and that is most of its time. The decompression side is unchanged.

### Removed (internal)

`_dyn_collect_at`, `_lz77_find_match` (folded into `_lz77_find_insert`), `_lz77_last_hash` and
`_lz77_insert`; the binary search in `_deflate_dist_code`. None was public.

### Tests

`deflate_paths.tcyr` 29 → 42 assertions:
- **T8 identity**: five generated 100 KB inputs (text, records, structured binary, smooth noise,
  random) compressed fourteen ways (levels 1–9 batch, levels 1 / 6 / 9 streamed, a sync-flushed
  stream, a zlib stream with a preset dictionary): all 70 outputs' lengths and CRC-32s equal 2.9.0's,
  recorded from the 2.9.0 bundle, and every output decodes. This puts the byte-identity contract in
  CI. A walk that stops one candidate early changes 44 of the 70; reversing the tree sort's tie order
  changes 50.
- **T9** the fixed path's buffer never passes `DYN_SYM_MAX` at the end of a lazy run (a sweep).
- **T10** the distance-code table against a base scan for every distance 1..32768.
- **T11** `bw_write` against a bit-at-a-time reference over 20,000 random writes, and a refused write
  leaves the writer unchanged.
- **T12** the tree builder against a copy of 2.9.0's insertion-sort builder on 600 random tables
  (ties, sparse, dense, deep enough for the 15- and 7-bit caps); reversing the tie order fails 313.
- **T13** exact capacity at every level, for DEFLATE, zlib, gzip and the streaming encoder; the
  pre-fix `bw_finish` fails it.

## [2.9.0] — 2026-12-07

**Opens the 2.9.x line.** Four pieces, each verified on its own:
- **cyrius 6.7.16 → 6.7.18**, with no source change (the baseline-first run, identical on both pins).
- **The three open filings.** mela's gzip ceiling: `gzip_decompress_capped` /
  `gzip_dec_init_output_capped`. selah's compress fixed cost: the LZ77 tables are no longer cleared per
  call (64 B: 104 → 13.5 µs). selah's and chitra's inflate speed: a new batch inflate loop and a SWAR
  Adler-32 (`zlib_decompress` 5.8–9.5× faster on PNG data, the photo within 5× of fdeflate).
- **The public names as 6.7.x types** (the roadmap's 2.9.0 slot). ⚠ **Breaking**: the error codes are
  `SANKOCH_OK` / `SANKOCH_ERR_*` / `SANKOCH_ERR_TAR_*`; the Huffman / LZ77 primitives and
  `zstd_set_level` are private; `TAR_*` / `ZIP_*` are `const`; the predicates return `bool`.
- **C-28**: the checksum read entries rebuild their own table after `alloc_reset()`.

No compressed output changed: the 47 SIZE rows are identical, and every DEFLATE output the perf probe
checks has the same CRC-32 as 2.8.9's.

### Changed (breaking)

- **Error codes in the `SANKOCH_` namespace.** The stdlib is one global namespace, and the bare `OK` /
  `ERR_*` names collided with any other library's (cyrius's lint reserves bare `ERR_*` for sakshi, and
  has noted the 12 members since 6.7.10). Same values:

  | 2.9.0 | through 2.8.9 |
  |---|---|
  | `enum SankochError { SANKOCH_OK; SANKOCH_ERR_<NAME> }` | `enum Error { OK; ERR_<NAME> }` |
  | `SANKOCH_ERR_TAR_<NAME>` (`const`, tar's own 1..7) | `TAR_ERR_<NAME>` (`var`) |

  A consumer migrates with one `sed` (README § *Error codes*): it rewrites `TAR_ERR_` to
  `SANKOCH_ERR_TAR_` and the twelve `ERR_<NAME>` to `SANKOCH_ERR_<NAME>`, and is idempotent. The Brotli
  manifest's verdict column (`tests/data/brotli/MANIFEST.tsv`) keeps its `ERR_*` labels; they are
  strings the suite maps to codes.
- **Public integer constants are `const`**: `TAR_FILE` / `TAR_DIR` / `TAR_SYMLINK` / `TAR_MAX_OUT`,
  the 25 `ZIP_*` (methods, signatures, Zip64 sentinels, context sizes, mode bits, bounds) and
  `SANKOCH_ARENA_MAGIC`. Same names and values; assigning one, or taking its address, no longer
  compiles. The census (`scripts/name-census.sh`, new) finds none of sankoch's 1,280 top-level names
  in any other leaf of 6.7.18's stdlib, so no `var` elsewhere blocks a `const` here.
- **`: bool`** on `zip_entry_is_symlink`, `zip_entry_is_dir`, `zip_method_supported` and the five
  path / checksum safety predicates (`_star_path_safe`, `_star_symlink_safe`,
  `_star_ledger_prefix_unsafe`, `_star_checksum_ok`, `_zip_path_safe`). They still read as 0 / 1.
- **The Huffman and LZ77 primitives are private** (C-08's follow-through). They share the library's
  tables, so a consumer could not use them safely beside other sankoch calls, and no other repo calls
  them (checked again across ~/Repos):
  - removed: `huff_build_litlen`, `huff_build_dist`, `huff_build_cl`, `huff_build_fixed`,
    `huff_compute_lengths`, `lz77_init` (the locked wrappers; the codecs use the `_inner` forms);
  - renamed: `huff_decode_litlen` / `_dist` / `_cl`, `huff_build_enc_codes`, `lz77_rebase` and
    `lz77_set_level` gain a leading `_`.
- **`zstd_set_level` is private** (C-36, now `_zstd_set_level`): it took no lock, and every compress
  entry overwrote it with its own level. `zstd_compress_level` is the knob.
- **The Huffman fast-table entry** is `(symbol << 8) | length` (was `length << 16 | symbol`), and a slot
  no short code fills holds `HUFF_FAST_LONG`; `HUFF_FAST_SHIFT` is 8. Internal, but the enum is visible.

### Added

- **`gzip_decompress_capped(src, src_len, dst, dst_cap, max_output)`** and
  **`gzip_dec_init_output_capped(dst, dst_cap, max_output)`** (mela's filing, 2026-10-28). The gzip
  peers of 2.7.13's zlib pair, with the same rules: `max_output` clamped to `dst_cap`, the defaults
  unchanged (16 MiB per member), and the ceiling bounding **every concatenated member together**. In
  the batch form the headroom shrinks member by member and a spent ceiling starves the next member,
  whose `SANKOCH_ERR_BUFFER_TOO_SMALL` reports as `SANKOCH_ERR_OUTPUT_LIMIT`, as the ratio cap does; in
  the streaming form the inner context's `out_max` persists across `deflate_dec_reset`. mela's second
  ask, bounded-memory inflate, is roadmap 2.9.5, which now counts mela as a consumer.
- **`scripts/name-census.sh`**: every top-level name a bundle declares (fn, var, const, struct, enum and
  member) against every other leaf of the pinned stdlib. Exit 1 on a shared name. Run at each pin move.

### Fixed

- **The checksum read entries after `alloc_reset()`** (C-28, the 2.8.6 closeout). `crc32`,
  `crc32_update`, `crc64`, `crc64_update` and `crc32_bzip2` read a table that only `*_init_table()`
  built and that a reset left pointing at reused arena memory: after a reset, a consumer that
  checksummed without calling the builder again got the wrong value (the new cell measured `crc32`
  returning 0x5A5AC3C3 for "123456789"). Each now runs the arena guard and builds its table when
  absent: one compare and the guard's canary check per call. If the table cannot be allocated the CRC
  is computed bit by bit, slower and still right (the entries have no error return; before, a call with
  no table read through NULL). `*_init_table()` stays, now optional.

### Performance

All output-identical: the 47 SIZE rows, and the CRC-32 of every compressed output in the perf probe
(`build/perf/`, local), match 2.8.9.

- **Inflate** (selah's and chitra's filing, 2026-11-14: 12–49× slower than Rust's fdeflate, and most of
  a PNG decode). The batch loop (`_deflate_decode_block`, shared with the dictionary path):
  - keeps a 64-bit bit buffer in locals, refilled 7 bytes at a time by `load64`, so a symbol is a
    table load and a shift instead of two calls and a bit-at-a-time peek;
  - runs a fast phase (`_inflate_fast`) while a refill can load 8 bytes (its only refill is at the top,
    so no consume is checked, and it takes up to two literals per check), then a careful phase for the
    last bytes that sends a symbol lacking bits to the old bit-reader decode, so truncated and invalid
    streams fail with the same codes;
  - resumes codes over 9 bits at level 10 of the canonical walk (`_inflate_long`);
  - folds `dst_cap`, the absolute ceiling and the ratio cap into one compare, the error still naming
    the first that trips in the original order;
  - copies matches 8 bytes a step (`_inflate_copy`): directly at distance >= 8, as a byte fill at 1,
    and from the nearest multiple of the distance >= 8 for 2..7, never writing past the match;
  - and is laid out for cyrius's five registers (architecture 007).

  The dynamic block header decodes its code lengths the same way (`_deflate_read_cl`), the shared
  bit-reversal table replaces a per-symbol reversal loop in `_huff_build`, the fast-table clear is
  skipped for a complete code with no code over 9 bits, and the fixed tables are no longer rebuilt at
  the start of every call (only when a fixed block needs them). Stored blocks and the dictionary
  staging copy 8 bytes a step.
- **Adler-32** runs SWAR: 128-byte chunks of 16-bit lanes from `load64`, the s2 weights folded once per
  chunk, both entries on one core (`_adler32_core`).
- **The compress fixed cost** (selah's filing, 2026-11-14: ~110 µs of every call). The LZ77 tables are
  no longer cleared per call: `_lz77_init_inner(extent)` starts the window at a high-water mark above
  every entry they hold, so the `chain < base` check a slide already relies on rejects the old ones. The
  tables are cleared when allocated and when the epoch would pass 2^62.
- **The compress per-byte rate.** Match interiors are inserted in one call per match with the hash
  inline (`_lz77_insert_run`; it was two calls per byte), the finder's hash is reused by the insert
  (`_lz77_find_insert`), and the streaming encoder's window copies are 8 bytes a step.

The filed measurements (x86_64; minimum of 5–30 runs; fdeflate 0.3.7 built from its crate on the same
machine; the PNG streams regenerated from the filings' recipes):

| | 2.8.9 | 2.9.0 | |
|---|---:|---:|---|
| `zlib_compress` 64 B | 103.7 µs | 13.5 µs | 7.7× |
| `zlib_compress` 256 KiB ramp | 3.89 ms | 1.53 ms | 2.5× |
| soorat's frame (263,168 B) | 3.95 ms | 1.60 ms | 2.5× |
| 1 MiB screenshot, levels 1 / 3 / 6, batch | 16.2 / 17.1 / 15.8 ms | 6.0 / 6.8 / 6.6 ms | |
| the same through `zlib_enc_*` | 20.4 / 20.3 / 20.3 ms | 6.4 / 6.6 / 6.9 ms | |
| `zlib_decompress`, 1080p screenshot (16,779 B → 6.2 MB) | 30.1 ms | 4.41 ms | 6.8×; fdeflate 0.58 ms |
| `zlib_decompress`, 1080p photo (3.25 MB → 6.2 MB) | 300.7 ms | 31.5 ms | 9.5×; fdeflate 8.45 ms |

The screenshot's 4.41 ms is 1.69 ms of inflate and 2.70 ms of Adler-32; a SIMD Adler-32 is roadmap
2.9.4. The streaming decoder (`deflate_dec_write`) is unchanged; its rewrite onto this loop is part of
2.9.5.

The bench (68 rows, 2.9.0 / 2.8.9 on 6.7.18): geometric mean **0.614**; `deflate d text 4K` 8.7×,
`zlib d text 4K` 4.0×, `adler32 *` 3.6–4.5×, the small compresses 3.9–5.7×, the streaming encoders
2.7–2.9×. The one row above 1.05, `zstd c zeros 4K` (1.10), is untouched code and measures 182 vs
178–180 µs in an interleaved A/B of the two bundles on one core. The `CYRIUS_DCE` library binary is
186,232 → 218,768 B. Record: [`docs/benchmarks/2026-12-07-2.9.0.md`](docs/benchmarks/2026-12-07-2.9.0.md).

### Changed

- **cyrius pin 6.7.16 → 6.7.18** (`cyrius.cyml`), verified before any source change, on 6.7.16 first and
  then on 6.7.18, with identical results: lint / fmt / vet clean, every bundle regenerated with no diff,
  the 12-profile link gate, all 32 suites, the raw-include builds, the aarch64 cross-build, the 9 fuzz
  harnesses.
  - `cyrius deps` re-vendored 10 of the 28 `lib/` leaves (`alloc_windows`, `fmt`, `fnptr`, the aarch64 /
    Windows / x86_64 syscall peers, `thread_agnos`, `thread_local`, `thread_macos`, `vec`): comments, a
    growable TLS slot registry, `vec`'s `_vec_die_hook` / `_vec_abort`. Nothing collides.
  - 6.7.17's new refusals (a value builtin as a statement, text after an `include` name, anything but
    `;` after an `#assert` message, undefined names in unparsed bodies) find nothing here; 6.7.18
    changed no language rule.
  - Both releases fold sankoch **2.8.9** (`lib/sankoch.cyr` identical between them).

### Tests

- **New `tests/tcyr/deflate_paths.tcyr`** (29 assertions), the 2.9.0 paths:
  - T1: round trips at levels 1 / 6 / 9 over periodic, text, random, zero and mixed inputs up to
    200 KB, the stream and the output each flush against a `PROT_NONE` page, and one byte short of
    `dst` refused;
  - T2: every proper prefix of four streams fails;
  - T3: distances 1..40 × lengths 3..1000 against the guard page;
  - T4: the batch decoder agrees with the (unchanged) streaming one;
  - T6: 300 hand-built dynamic blocks whose literal, length and distance codes run to 15 bits. During
    review it caught a fast-phase refill that could read up to 7 bytes past the input on such a stream
    (fixed before release: the refill now happens only at the top of the loop); the cell faults on that
    version;
  - T7: a single 1-bit distance code built over a full table reads its unused code as no code (the
    fast-table clear the build now skips for complete short codes must not be skipped here);
  - T5: compresses over an earlier call's LZ77 entries, batch and after a sliding streaming encoder, are
    byte-identical to compresses from cleared tables, and the clear still happens past the epoch limit.
- `output_cap.tcyr` 27 → 57: the gzip pair, including the cumulative ceiling over two members (a
  per-member ceiling fails two of the cells).
- `checksum.tcyr` 214 → 216: Adler-32 against a byte-at-a-time reference over every length 0..700 at
  every alignment, NMAX boundaries, 0xFF / random / zero bytes and chunked updates (a wrong lane weight
  fails 9,186 of 16,851 cases).
- `arena_reset.tcyr` 124 → 130: C-28 (the read entries after a reset, and with every table allocation
  failing); the builder cells reach the now-private builders under the lock, as a codec does.
- The suites that called the removed public builders call the `_inner` forms.

### Docs

- README: § *Error codes* (the table and the migration `sed`), the gzip capped entries, the checksum
  entries' self-initialisation.
- New architecture note **007**: hot loops are shaped around cyrius's five registers.
- The three filings are archived with their resolutions; the roadmap moves to 2.9.1 and gains mela
  (2.9.5), the SIMD Adler-32 (2.9.4) and the streaming decoder's speed (2.9.5).

## [2.8.9] — 2026-10-22

**Repairs.** Every item of the roadmap's 2.8.9 slot, found by the 2.8.8 review or filed by sit. No API
change and no output change (the 47 SIZE rows are identical).
- Batch inflate and deflate no longer keep 32 / 40 B on every call. A new suite pins every batch
  entry at zero heap growth.
- INFO-B is documented on the dictionary entries and pinned by a test.
- The kernel-safe tripwire no longer prints a NUL, and CI checks its output.
- The link gate no longer misreports its AGNOS step on hosts that cannot build AGNOS images.
- A stale zstd comment and cyrlint's false deferrals are cleaned up.

### Fixed

- **Batch inflate and deflate no longer keep memory on every call** (sit's filing, 2026-10-20).
  - **What was wrong.** sankoch allocates from the process's bump `alloc`, which never frees.
    `br_init` took a 32-byte bit reader from it on every batch inflate (`_deflate_decompress_inner`,
    `_deflate_decompress_dict_inner`). `bw_init` took a 40-byte bit writer on every batch deflate
    (`_deflate_compress_level_inner`). So every batch `deflate_*` / `zlib_*` / `gzip_*` call, and
    `compress` / `decompress` for those formats, kept 32 or 40 B for the life of the process. A
    long-lived sit process kept 63,968 B over a 2,000-commit push. Present since 2.3.x.
  - **The fix.** Each reader or writer lives exactly as long as its call, so both are on the codec's
    stack now (`var brs[32]`, `var bws[40]`). The new private `_br_init_at` / `_bw_init_at`
    initialise them in place, and the three sites lose an OOM exit they no longer need. `br_init` and
    `bw_init` are unchanged. The streaming encoder still keeps its writer in its context, for as long
    as the context lives (roadmap 2.9.5).
  - **No output changed:** the 47 SIZE rows are identical. Speed is neutral: an interleaved A/B, two
    runs each on an idle machine, gives the DEFLATE / zlib / gzip rows 0.957–0.997 (min of two) and
    all 68 rows a geomean of 1.002. Run-to-run noise is about ±3 %.
- **The kernel-safe tripwire printed a NUL.** `programs/core_smoke.cyr` wrote 60 bytes for its 59-byte
  PASS line, so a NUL followed the newline. CI's tripwire step (in `ci.yml` and `release.yml`) checked
  only the exit code, which is why it went unseen. The length is 59, and both steps now compare the
  output byte for byte (`cmp`). The new check fails on the 2.8.8 program and passes on the fixed one.
- **The link gate's AGNOS step on a host that cannot build AGNOS images.** Only an x86_64 Linux cyrius
  CLI builds `--agnos`.
  - From cyrius 6.7.11 (macOS, Windows: TL-10) and 6.7.12 (aarch64 Linux: TL-30) the other CLIs
    refuse it with rc 1. `scripts/profile-link-gate.sh` printed that as an AGNOS FAIL for each of
    the 11 alloc-bearing profiles.
  - Before those releases they wrote a non-AGNOS binary at rc 0, so a local run there checked the
    wrong image's dead list and could pass.
  - The gate now checks the host once (`uname -sm`; `PG_HOST` overrides it for testing). On any
    other host it skips the AGNOS builds, says so on each profile and in the summary, and exits
    **77** (could not run), never 0. A real failure still exits 1 first.
  - On x86_64 Linux, which is what CI runs, nothing changes: exit 0, 11 profiles reach the reset on
    AGNOS. With `PG_HOST="Linux aarch64"`: exit 77, 11 NOT RUN lines, no FAIL.

### Docs

- **INFO-B on the dictionary entries** (raised by the pre-2.3.0 audit, carried since with no
  release). `deflate_decompress_dict` and `zlib_decompress_dict` now say what the code does: the
  dictionary is staged in `dst`, so `dst_cap` must hold `dict_len` **plus** the output. One byte
  short is `ERR_BUFFER_TOO_SMALL` even when the output alone would fit, and on failure `dst` holds the
  staged prefix. INFO-B said only `dst_cap >= dict_len`, which understated it.
- **A stale `src/zstd.cyr` comment** said 4-stream literals and FSE sequences "are later bites; they
  fall back to store mode here". Both shipped in 2.5.5. The comment now names the functions that
  emit them.
- **cyrlint's untracked-deferral list is empty.** It had 9 lines, unchanged from cyrius 6.7.10 to
  6.7.16. One was the zstd comment above. The other 8 tripped on ordinary words, now reworded with
  the same meaning:
  - Adler-32's "deferred modulo" (`src/checksum.cyr`, 4) is now "batched modulo" / "reduced mod
    65521 once per NMAX window";
  - "not yet offered" (`src/brotli_enc.cyr`);
  - "not yet reached" (`src/deflate.cyr`);
  - "follow-up call" (`tests/tcyr/deflate_decompress.tcyr`, 2, one of them an assertion label).

  A real deferral now shows up on its own.

### Tests

- **New `tests/tcyr/heap_growth.tcyr`** (394 assertions), which makes INFO-D's claim checkable.
  - **What it runs:** every public batch entry, on a text input and an incompressible one. That is
    21 compressors and levels, 18 decoders, `compress` / `decompress` for all 9 formats, and the 5
    batch checksums.
  - **What it checks:** one warm-up call, then 16 more. `alloc_used()` must not move across the 16,
    and each result must equal the warm-up's, which is checked first.
  - **Before the fix** it failed 48 rows: exactly the 24 DEFLATE-family entries on both inputs
    (512 B per 16 inflates, 640 B per 16 deflates). Every other entry kept nothing already: LZ4, LZ4F,
    xz, bzip2, zstd, Brotli and the checksums.
  - It also passes built for aarch64 under `qemu-aarch64`, as do `deflate_decompress` and
    `zlib_compress`.
- **`detect_error.tcyr`** (+8): INFO-B pinned for both dictionary entries. A decode at
  `dst_cap = dict_len + n` returns `n` with the exact bytes; one byte less is `ERR_BUFFER_TOO_SMALL`.
- **`oom_matrix.tcyr`**: the swept-allocation floor goes from `> 700` to `>= 700`. The sweep now
  faults 27 fewer allocations (727 → 700), which are the per-call ones this fix removed.
- **Totals: 32 suites, 4,501,380 assertions, 0 failed** (was 31, 4,500,978). The 47 SIZE rows are
  identical after every item.
- **`dist/` regenerated.** The 7 bundles that carry DEFLATE change for the stack reader / writer
  (`full`, `zlib`, `gzip`, `tar`, `zip`, `zipall`, `woff`). `xz`, `bzip2` and `zstd` change only in
  comments (`checksum.cyr`, `zstd.cyr`). `core` and `brotli` are unchanged. The version line stays
  `2.8.8` until the cut.

## [2.8.8] — 2026-10-22

**The cyrius pin moves 6.7.10 → 6.7.16.** `lib/` is re-vendored to 6.7.16's stdlib, and the roadmap is
reviewed for repairs. No source change, and no API or behaviour change. The move was verified on its
own, against a baseline run of the same tree on 6.7.10 made first:
- every gate gives the same result;
- all 12 bundles are byte-identical apart from their `# Version:` line;
- the 47 SIZE rows are identical, and speed is neutral.

### Changed

- **cyrius pin 6.7.10 → 6.7.16** (`cyrius.cyml`).
  - `cyrius deps` re-vendored 12 of the 28 `lib/` leaves: `alloc`, `alloc_cx`, `mmap`, the seven
    syscall peers, `thread` and `thread_local`. The changes are comments, the cx heap, and poll /
    epoll / errno work in the peers. `alloc.cyr`'s `_heap_*` globals, which `src/runtime.cyr` reads,
    are unchanged, and no added name collides with one of sankoch's. `lib/` and `cyrius.lock` stay
    untracked.
  - None of the 6.7.11–6.7.16 behaviour changes in cyrius's `ecosystem-migration.md` reaches this
    tree:
    - cyrlint's constant-offset / write-length checks: 0 warnings;
    - the duplicate-global warning, the one that found `_bre_err` (2.8.7): no duplicates;
    - the one-owner distlib rule;
    - enum members need `;` or `,`: every member already ends in `;`;
    - `param_load` needs whole register names: sankoch uses `rdi` / `rsi` / `rdx` / `rcx` / `r8`;
    - `cyrius tests` was removed: CI runs `cyrius test <file>`.
  - No reserved word was added.
  - 6.7.16's stdlib vendors **2.8.7** (`lib/sankoch.cyr` is byte-identical to the 2.8.7 tag's
    `dist/sankoch.cyr`, refolded at 6.7.11). So stdlib consumers have had 2.8.6's two HIGH fixes since
    6.7.11.
- **Verified before any other change**, first on 6.7.10 and then on 6.7.16, with identical results:
  - lint / fmt / vet clean;
  - every bundle regenerated with no diff;
  - the 12-profile link gate;
  - all 31 suites (4,500,978 assertions, 0 failed);
  - the raw-include `--no-deps` builds;
  - the aarch64 cross-build;
  - all 9 fuzz harnesses.

  The bench gives 47 identical SIZE rows. Its 68 timing rows have a geomean ratio of 1.004; the one
  row outside ±10 % is `adler32 4KB text`, already known to be noisy. The `CYRIUS_DCE` binary is
  190,328 → 186,232 B. Record:
  [`docs/benchmarks/2026-10-22-2.8.8-toolchain-6.7.16.md`](docs/benchmarks/2026-10-22-2.8.8-toolchain-6.7.16.md).
- **`dist/` regenerated** (cyrius 6.7.16 `distlib`): all 12 bundles read `# Version: 2.8.8`, and no
  other line changed.

### Docs

- **Roadmap reviewed for repairs.** ▶ Next is now **2.8.9, repairs**, placed ahead of 2.9.0 because
  none of its items needs an API change and 2.9.0 is a surface change. Its items:
  - **Batch inflate and deflate keep memory on every call.** This is sit's `br_init` filing (was the
    2.9.11 slot), widened to its encoder twin `bw_init`. Measured on 6.7.16: 1,000 `zlib_decompress`
    calls keep 32,000 B and 1,000 `zlib_compress` calls keep 40,000 B. The fix is stack readers and
    writers, plus a zero-growth test over every batch entry.
  - **INFO-B** on the dictionary entries' comments.
  - **`programs/core_smoke.cyr`** writes 60 bytes for a 59-byte line (a NUL on stdout).
  - **A stale `src/zstd.cyr` comment** says 4-stream literals and FSE sequences "fall back to store
    mode".
  - **cyrlint's untracked-deferral list**: 9 lines, 8 of them ordinary words.
  - **The link gate's AGNOS step on non-x86_64-Linux hosts.** cyrius 6.7.11 / 6.7.12 refuse
    `--agnos` there; before that, they silently built a non-AGNOS image.

  Two other placements:
  - **INFO-C** is pinned to 2.9.4.
  - **Per-context streaming memory** is pinned to 2.9.5: measured, 65,728 B per `zlib_enc_init`,
    never reclaimed.

  The closeout moves back to 2.9.11. The collision survey that 2.9.0's `const` item asks for was run
  against 6.7.16's `lib/`: no other leaf declares any of the bundle's 1,036 top-level names or 223
  enum members. The bzip2 bundle's line count is corrected (2,535 → 2,548), and *Toolchain notes*
  covers the 6.7.16 move.
- **`state.md`**:
  - v2.8.8 and pin 6.7.16;
  - the 2.8.7 and 2.8.8 recent-releases rows (2.8.7's was missing);
  - ▶ Next is 2.8.9;
  - INFO-B, INFO-C and INFO-D each have a release now. Until 2.8.8 they were carried with none,
    although the roadmap said every item had one.
  - **INFO-D corrected.** From 2.5.10 it said no public API grows memory with repeated use. That was
    false when written: `br_init` and `bw_init` have allocated per call since 2.3.x.
- **SIZE row count corrected.** The bench prints 47 `SIZE` rows. 2.8.6's CHANGELOG and benchmark doc
  said 49, because `grep -c SIZE` also counts the two marker lines; no row was added after 2.8.4. The
  dated 2.8.6 artifacts are left as written. Count with `grep -c '^SIZE '`.
- **`doc-health.md`**: the `VERSION` row read `2.8.5` through 2.8.7. Refreshed with the CHANGELOG,
  `cyrius.cyml`, roadmap and state rows.

## [2.8.7] — 2026-10-14

**The Brotli encoder's overflow flag renamed: `_bre_err` → `_bre_ovf`.** No API or behaviour change.

### Fixed

- **A global shared with niyama** (found by cyrius 6.7.11's distlib owner-rule census when it refolded
  2.8.6). The encoder's "a flushed byte did not fit in `dst_cap`" flag was a top-level `var _bre_err`,
  and niyama — another fold in the cyrius stdlib — declares a top-level `var _bre_err` of its own (its
  regex engine's error code). cyrius accepts a repeated top-level `var`, so a program including both
  `lib/sankoch.cyr` and `lib/niyama.cyr` compiled clean with ONE cell for both. Each resets it at the
  start of its own operation (niyama's compile, the encoder's encode) and niyama reports through its
  own `_bre_last_err`, so a single-threaded program saw nothing; a niyama compile and a Brotli encode
  running at once on two threads could each read the other's value. cyrius's distlib owner rule also
  refuses the name as an every-target tie (a bundle reaching it gets `Sidecar NOT written`). The flag is
  `_bre_ovf` now (src/brotli_enc.cyr, 11 sites; the `brotli_compress.tcyr` row that resets it; the
  name in architecture 005). Only `dist/sankoch.cyr` (the full bundle) carries the encoder; every
  bundle is regenerated for the version line.

## [2.8.6] — 2026-10-13

**The 2.8.x-closeout P(-1) pass** — the hardening release that closes the 2.8.x line: six adversarial
reviews (the 2.7.x xz and zstd encoders, the Brotli decoder, the runtime seam, the CRC-32 fold, the
DEFLATE 2.7.9 additions), external research, and reference differentials. **2 HIGH · 10 MEDIUM · 19
LOW · 12 INFO; both HIGHs, 9 MEDIUMs, 16 LOWs and 4 INFOs fixed here, each of the rest pinned to a
2.9.x release** ([audit dossier](docs/audit/2026-10-13-2.8.x-closeout.md)). No public signature
changes; the LZ4F and xz decoders now reject what `lz4 -d` and `xz -d` reject, and accept what they
accept. The 49 SIZE lines are identical.

### Security

- **HIGH — the zip streaming writer called through a byte offset** (C-01). `zip_enc_begin` kept the
  member's local-header offset in the writer slot that has held its allocator since 2.7.7, so
  streaming any member but the first made the next name copy or record-table growth call
  `alloc_via(offset)`: a SIGSEGV, or for an offset of 4 MiB or more an indirect call through the
  (non-PIE) program image; arena-backed writers silently lost their arena. The offset has its own
  slot (`ZIP_W_CTX` 128 → 136).
- **HIGH — the API lock could be created twice** (C-02). `_sankoch_mtx` was an arena pointer made by
  `mutex_new()` on first use and zeroed by the arena guard on a detected `alloc_reset()`, so threads
  arriving together each made a mutex and ran inside the critical section at once (measured: hangs and
  wrong round-trips). It is now one 8-byte BSS cell, which every `lib/sync.cyr` backend treats as
  unlocked when zero, and the arena guard runs under it. This also ends a crash when `mutex_new()`
  hit a real OOM, and a guard nested in a locked call zeroing the held mutex.
- **The public Huffman / LZ77 builders take the lock** (C-08). `huff_build_litlen` / `_dist` / `_cl` /
  `_fixed`, `huff_compute_lengths` and `lz77_init` rewrote the shared tables without it, under a
  locked inflate in another thread (289 of 300 decodes wrong). Each is now lock + `_inner` + unlock;
  the codecs call the `_inner` builders (18 call sites). The `_inner` builders fail with ERR_OOM
  where the public ones wrote through NULL (C-24), and a distance build drops the cached fixed tree,
  which a later fixed block used to decode with (C-23).
- **A streaming context finishes once** (C-21, C-22). A second `*_finish` released the lock again, out
  from under whichever context held it; write, flush and reset ran on a finished context without the
  lock; a gzip decoder finished between members could start the next member and decode unlocked; and
  `zip_enc_end` after a failed inner finish unlocked twice. Every finish of the deflate, LZ4F and gzip
  streaming contexts now closes its context on every exit, and a closed context is refused.
- **DEFLATE decodes long codes in bounded work** (C-07). Codes longer than the 9-bit fast table were
  matched by comparing every symbol at every length (15 × 286 checks per symbol): a valid 937 KB
  stream with a 15-bit literal code took 3.4 s against zlib's 3 ms, holding the lock. The slow path is
  zlib `puff.c`'s canonical count/offset decode now, from tables `_huff_build` writes into the existing
  `codes` slabs: 0.155 s. Decoded bytes and verdicts are unchanged (103,000-stream zlib differential).
- **Kraft completeness** (C-04, carried since 2.7.14). `_huff_build` validates a code-length set as
  zlib's `inflate_table` does (over-subscribed and incomplete sets rejected; a lone 1-bit litlen or
  distance code and an empty set allowed), empties the table on rejection, and every DEFLATE caller
  checks the result: five classes of stream that zlib rejects no longer decode. `hdist` 31 / 32 is
  rejected like zlib (C-31).
- **OOM paths** (C-05, C-06, C-09): `stream_compress_init` / `stream_decompress_init_inc` no longer
  return holding the lock when their wrapper allocation fails; the zstd encoder no longer stores
  through a NULL `_ze_pnorm` or uses NULL predefined FSE tables after a partial failure; and its
  optimal parser's 15 arrays (levels 7–9) come through the allocation seam, each checked, instead of
  raw `alloc()` unchecked behind a flag that latched on failure.

### Changed

- **LZ4F decode is as strict as `lz4 -d`** (`src/lz4_decode.cyr` batch, `src/lz4.cyr` streaming; C-03,
  C-13, C-14):
  - a frame cut before its end mark, or before a content checksum it declares, is ERR_CORRUPT_DATA
    (the batch decoder returned the prefix as a success);
  - the header checksum is checked (ERR_CHECKSUM_MISMATCH), and BD's reserved bits, the declared
    content size, and a block decoding past the declared block maximum are rejected;
  - **linked-block frames decode** (FLG bit 5 clear, the LZ4F library's default; they were rejected):
    a block may match into the frame decoded so far. `lz4_decompress` is now a wrapper over the shared
    `_lz4_dec_block` core, unchanged in behaviour. Bytes after the frame are still not read.
- **xz decode is as strict as liblzma** (`src/xz.cyr`; C-15 to C-18):
  - the Index must describe the decoded blocks (count, unpadded and uncompressed sizes, as liblzma's
    `index_hash`), and its padding must be zero;
  - block-header size fields must match, reserved flag bits are unsupported options, header padding
    must be zero, the dictionary byte must be ≤ 40, and the header's fields must fit it;
  - an LZMA chunk must decode to exactly its size (no match past its end), consume exactly its packed
    bytes, and leave the range decoder at `code == 0`;
  - an uncompressed chunk that resets the dictionary requires new properties next; and **the LZMA state
    carries across uncompressed chunks** (it was zeroed, which no reference does: a valid stream was
    rejected);
  - a match may not reach past the dictionary the block declares, rounded as liblzma rounds it.
- **zstd frames larger than the 512 KiB match window declare it** (C-10): a Window_Descriptor instead
  of a single-segment header (whose window is the whole content). A frame over 128 MiB no longer needs
  `zstd -d --long`; such frames grow by one byte.
- **CRC-32** (`src/checksum.cyr`; C-25, C-27, C-32): the fold and the CPUID helper push and pop rdi /
  rsi (callee-saved on Win64) around their asm, outside the provenance markers; the fold dispatch is
  compiled for x86 only; `crc32_init_table` builds its table in a local and publishes it last.

### Removed

- Dead code: `_ze_lz_reconstruct` (no callers; it wrote without a bound), the never-read
  `_dyn_lit_fast_tmp` / `_dyn_dist_fast_tmp` slabs (8 KB), `_zip_led_new` and `_zip_cstr` (superseded
  by their 2.7.7 `_a` forms), `_zo_boff`.
- A `while (1)` → `loop { … }` sweep (17 sites in bzip2, deflate, gzip, huffman, lz4, xz, zlib), proven
  by a digest of every codec's output and verdicts, identical before and after.

### Tests

- **New suite `oom_matrix.tcyr`**: 24 round-trip operations, every allocation each makes from cold
  tables faulted in turn, then retried without a reset: the retry must succeed (it found C-05 / C-06).
  A level 9 zstd compress joined it with C-09.
- **Every suite and harness exits nonzero on failure** (C-19, C-20): five fuzz harnesses returned 0, and
  exit status keeps 8 bits, so 256 failures read as success; nonzero is clamped to 1 (38 files).
- New cells (31 suites, 4,500,683 → 4,500,978 assertions): Kraft vectors with zlib's verdicts and the
  `_dyn_header_bits` bound; the long-code decode bound; the public builders (a thread race, the fixed
  cache, OOM at every allocation); `test_stream_finishes_once` over eight streaming APIs; the lock
  under 4 threads after a detected reset; the zip writer streaming after a member and unlocking once;
  LZ4F frame conformance (a linked-block `lz4` CLI vector and its mutants); 24 xz vectors with
  `xz -d`'s verdicts, including a 3,000,064-byte state-carry stream; xz encoder streams past 2 MiB,
  across chunks and at the window edge; the zstd window descriptor.
- **Mutation-checked**: every new gate was removed or weakened and seen to fail its test.

### Docs

- [`docs/audit/2026-10-13-2.8.x-closeout.md`](docs/audit/2026-10-13-2.8.x-closeout.md) (the dossier),
  [`docs/benchmarks/2026-10-13-2.8.6-closeout.md`](docs/benchmarks/2026-10-13-2.8.6-closeout.md).
- **The roadmap is a pinned 2.9.x ladder**: everything that was in the Backlog and every deferred
  finding has a release.
- **GPU texture compression moved to mabda** ([ADR 0004](docs/adr/0004-gpu-texture-compression-in-mabda.md)).
  The roadmap's 2.8.6 item (BC1–BC7 / ASTC encode) started with a home decision; the decision is
  mabda, which owns the texture formats, the DDS / KTX2 loaders, the capability masks and compute.
  sankoch stays lossless and supplies primitives: KTX2 supercompression schemes 2 (Zstandard) and 3
  (ZLIB) need no sankoch change; a cost estimate for a rate-distortion-optimized BCn encoder is on the
  Backlog, to be built when mabda asks. Filed in mabda as
  `docs/development/issues/2026-10-13-gpu-texture-compression-encoder.md` plus a backlog line in its
  roadmap. The closeout P(-1) pass becomes 2.8.6 and ▶ Next. Docs only: no source, test or bundle
  change.
- README: the RFC 7692 limits (one lock from init to finish), LZ4F linked blocks, the stricter LZ4F /
  xz decoders. Architecture 002, 006, ADR 0003 and the `.S` header: the lock is BSS; Win64's rdi / rsi.

## [2.8.5] — 2026-10-13

**CRC-32 folds with PCLMULQDQ on x86_64** — the roadmap's SIMD CRC-32 item. Where the CPU has the
instruction, CRC-32 runs 15–21× faster (256 KiB: 358 → 16.7 µs, about 15.7 GB/s), which every gzip
and ZIP member, read or written, goes through. The result is bit-identical to the slice-by-8 table
by construction and by test; everywhere else (aarch64, `cx`, a CPU without PCLMULQDQ) the table runs
as before. No API change; the 47 SIZE lines are identical.

### Added

- **The fold** — `src/checksum.cyr` ([ADR 0003](docs/adr/0003-crc32-pclmulqdq-fold.md), [architecture
  006](docs/architecture/006-crc32-pclmul-asm.md)):
  - `_crc32_fold` (shared by `crc32`, `crc32_update`, gzip, zip) now dispatches: runs of ≥ 64 bytes on
    a PCLMULQDQ CPU go to `_crc32_fold_hw`, the rest to `_crc32_fold_table` (the 2.3.4 slice-by-8 code,
    unchanged).
  - `_crc32_clmul`: the Intel (Gopal et al., 2009) carry-less-multiply fold — four 128-bit lanes over
    64-byte blocks, merged, then 16-byte blocks — as 67 x86_64 instructions in an `asm { }` block (Cyrius
    has no SSE mnemonics). Constants as in Linux `crc32-pclmul_asm.S`. It touches only xmm0..xmm5
    (Win64-safe) and loads with `movdqu` (no alignment needed).
  - **No Barrett reduction**: the fold leaves a 128-bit remainder R with `CRC_reg(data) == CRC_0(R ||
    tail)`, and the table finishes R and the tail. The step whose published variants disagree with the
    paper is not there to get wrong.
  - **Gate**: CPUID leaf 1 ECX bit 1, then a known-answer check (fold == table on a 1,077-byte pattern
    that runs every stage) once per process; either failing keeps slice-by-8. `_crc32_hw` (-1 unprobed,
    0 table, 1 fold) is also the test switch. The folding constants are written by
    `crc32_init_table()`.
  - The threshold is the fold's own 64-byte minimum: it already beats the table there (44 vs 95 ns).
- **Machine-code provenance**: `docs/sources/crc32-pclmul/crc32_fold.S` (Intel syntax, GNU as) is the
  source of the bytes; `scripts/crc32-clmul-asm.sh` prints them as Cyrius lines, and `--check` requires
  the bytes between the `BEGIN` / `END crc32_fold.S` markers in `src/checksum.cyr` to equal a fresh
  assembly, then links the `.S` into `docs/sources/crc32-pclmul/check.c` and compares fold + table
  finish against a bitwise CRC-32 on 20,000 random buffers (64 B .. 70 KB, random registers): 0
  mismatches. Local only (binutils, gcc, a PCLMULQDQ CPU).
- **Bench**: `crc32 256K text (slice-by-8)` (the fold forced off) beside the existing CRC rows, and a
  `crc32 path:` line saying which path ran.

### Not done (decided)

- **aarch64 keeps slice-by-8.** The PMULL / CRC32 extensions are optional in ARMv8.0, and userland's
  supported feature check (AT_HWCAP) reads `/proc/self/auxv`, which `src/` may not open (CI security
  scan) and AGNOS does not have. Verified under `qemu-aarch64`: the aarch64 build keeps the fold off
  and computes the zlib reference values; `fuzz_crc32` runs clean there.

### Tests

- **`checksum.tcyr`** (+3 functions, 209 → 214): the probe turns the fold on exactly when CPUID has
  PCLMULQDQ; zlib reference vectors (1 MiB of zeros, 10^6 `a`, two patterns, computed by Python
  `zlib.crc32`) with the fold forced on and off, after the constants were wiped and re-made by
  `crc32_init_table()`; fold == table for every length 0..1,100 at all 16 alignments plus 2,000 runs up
  to 300 KB from random 32-bit registers (19,616 comparisons); `crc32_update` in random chunks equals
  one batch. The fold is forced on only when CPUID says so.
- **New `fuzz/fuzz_crc32.fcyr`** (9th harness): 6,000 cases — 3,000 random buffers (seven byte
  distributions, any offset, up to 1 MiB, random registers), 2,000 random chunkings through
  `crc32_update`, 1,000 single-bit flips that must change the CRC identically on both paths. About 5 s;
  ends `return assert_summary();`. It found a real fragility before release: the constants were only
  written by the probe, so a fold forced on before any probe folded with zero keys. They now come from
  `crc32_init_table()`, and a `checksum.tcyr` cell pins it.
- **Mutation-checked**: 7 planted bugs, all fail the suite — a wrong K1, K3 / K4 swapped, a corrupted
  fold instruction (pclmulqdq imm 0x11 → 0x10 in the one-lane loop), that corruption with the known-answer
  check removed, the tail split off by 8, the finish started from the running register, and the
  threshold at 63 (the suite crashes: the kernel needs 64). The corrupted-instruction mutant also trips
  the in-process known-answer check, which turns the fold off; `fuzz_crc32` fails on it too. Writing
  them showed the first known-answer length (1,029 bytes) never entered the one-lane loop; it is now
  1,077.
- **Totals: 4,500,683 assertions across 30 suites, 0 failed** (was 4,500,678); 9 fuzz harnesses clean;
  the 12-profile link gate (9 bundles carry the fold), the core tripwire, the aarch64 cross-build
  (including `fuzz_crc32`), lint / fmt / vet all green.

### Changed

- **`dist/` regenerated**: all 12 bundles read `# Version: 2.8.5`; the nine that carry `checksum.cyr`
  (full, zlib, gzip, xz, bzip2, zip, zipall, tar, woff) take the fold.
- **Docs**: [ADR 0003](docs/adr/0003-crc32-pclmulqdq-fold.md), [architecture 006](docs/architecture/006-crc32-pclmul-asm.md),
  `docs/sources/crc32-pclmul/`, [`docs/benchmarks/2026-10-13-2.8.5-crc32-pclmul.md`](docs/benchmarks/2026-10-13-2.8.5-crc32-pclmul.md);
  `checksum.cyr`'s header no longer calls the fold deferred.

## [2.8.4] — 2026-10-13

**The Brotli encoder (RFC 7932)** — the encode half of the codec 2.8.0 started, completing Brotli as
2.5.5 completed zstd — and **the cyrius pin moves 6.7.5 → 6.7.10**, the move 2.8.3 had to block. The
pin move was made and verified on its own first (no source change, every gate green, all 12 bundles
byte-identical); the encoder followed on that toolchain. The 47 `SIZE` lines are identical to
2.8.3's: no existing encoder changed.

### Added

- **Brotli encoder** — new `src/brotli_enc.cyr` (1,865 lines), listed in `[lib]` only, after
  `src/brotli.cyr` ([ADR 0002](docs/adr/0002-brotli-encoder-placement-and-quality.md)):
  - **API**: `brotli_compress(src, src_len, dst, dst_cap)` (quality 6),
    `brotli_compress_level(…, quality)` (0..11, the `brotli -q` scale; out-of-range values clamp),
    `brotli_compress_bound(src_len)` (google/brotli's `BrotliEncoderMaxCompressedSize`, a
    guarantee here: architecture [005](docs/architecture/005-brotli-encoder-invariants.md)).
    `compress(FORMAT_BROTLI)` / `compress_level(FORMAT_BROTLI, …, level)` now encode, the level
    passed through as the quality; through 2.8.3 they returned `ERR_UNSUPPORTED_FORMAT`.
  - **Interop**: every quality's output decodes byte-exact through the reference `brotli -d` 1.2.0
    and through `brotli_decompress`. New `scripts/brotli-encode-smoke.sh` +
    `programs/brotli_encode_smoke.cyr`: 19 fixtures × 12 qualities (empty, 1 byte, meta-block
    boundaries, random, zeros, records, JSON, a deep-tree Fibonacci input, UTF-8, an ELF binary,
    LiberationSans, and an 18 MiB input whose repeat lies past the 24-bit window), each also
    self-checked through sankoch's decoder and against the bound.
  - **Shape** (first cut, no static dictionary — a valid RFC 7932 stream needs none): WBITS 16 when
    it covers the input, else the smallest of 18..24; 256 KiB meta-blocks, each written compressed
    only when no larger than storing it (else rewound and stored, the ring restored);
    google/brotli's H5 bucketed hash (2^15 buckets × 2^bb positions), the distance cache checked
    first, its backward-reference score, a lazy step from quality 3 and the incompressible-run
    skip; `ShouldCompress` (an incompressible meta-block is stored without being modeled); one
    block type per category, NPOSTFIX = NDIRECT = 0; literal context modeling from quality 4 —
    each candidate mode (UTF8 and SIGNED; all four from quality 9) is clustered by an estimate,
    then the candidates and a single tree are compared by **exact** cost, so context modeling never
    costs literal bits; length-limited (15) Huffman with count-limit doubling, simple and complex
    prefix codes with run-length-coded lengths; context maps with MTF + zero runs + IMTF.
  - **Ratio** (informational, not SIZE-gated): smaller than `brotli -q N -w 24` at q1–q6 on source
    text, an ELF binary and a TTF font (by 1.5–12 %); within 1 % at q9 on those; 10–13 % larger at
    q11, where the reference adds the static dictionary, block splitting and its optimal parse. On
    record-structured data the reference leads from q5. Qualities 10 and 11 equal 9 at 2.8.4. Full
    tables: [`docs/benchmarks/2026-10-13-2.8.4-brotli-encoder.md`](docs/benchmarks/2026-10-13-2.8.4-brotli-encoder.md).
  - **Speed** (this machine): alice29 152 KB at 18.6 MB/s (q1), 7.3 MB/s (q6), 5.4 MB/s (q9).
  - **Memory** (arena, first use, memoized): a 2.15 MiB workspace + 128 KiB of hash counters + a
    128 KiB × 2^bb bucket table — about 2.4 MiB at quality 0, 6.3 MiB at 6, 10.3 MiB at 9–11. The
    table grows when a later call needs more, never shrinks.
  - **Profiles**: `[lib.brotli]` and `[lib.woff]` stay decode-only (rekha reads fonts; nothing asks
    to write Brotli from a profile). `_brotli_enc_reset_tables` is registered in `lib.cyr` only.
- **Bench**: a `brotli encode` section (alice29 at q1 / q6 / q9; 4 KB text / zeros / random at q6;
  a decode of the q6 stream). Informational, outside the SIZE block.
- **Docs**: [ADR 0002](docs/adr/0002-brotli-encoder-placement-and-quality.md) (placement, the
  quality scale, exact-cost context modeling) and [architecture 005](docs/architecture/005-brotli-encoder-invariants.md)
  (the bound, the mirrored distance ring, the window limit, the shared decoder tables, memory).

### Changed

- **cyrius pin 6.7.5 → 6.7.10** (`cyrius.cyml`). The 2.8.3 blocker is gone: cyrius 6.7.6 no longer
  counts the project's own fold as an `[embed]` owner, so this repo builds against a stdlib whose
  `lib/sankoch.cyr` is the 2.8.3 fold declaring `_brotli_dict_bin` (6.7.10 ships exactly that).
  `cyrius deps` re-vendored `lib/` (19 of 28 leaves changed: alloc, atomic, fmt, fnptr, mmap, the
  syscall peers, thread*, vec; `lib/` and `cyrius.lock` stay untracked). The move needed **no source
  change**, verified before any encoder work: lint / fmt / vet clean, all 12 bundles regenerated
  byte-identical to 2.8.3, the 12-profile link gate, all 29 suites (4,500,567 assertions, 0 failed),
  raw-include `--no-deps` builds, the aarch64 cross-build, all 7 fuzz harnesses, and the 47 SIZE
  lines identical. 6.7.6–6.7.10's behaviour changes (packed narrow struct fields and the struct
  "handle line", `dyn` reserved, arity checks on forward calls, slice element widths) reach nothing
  here: sankoch declares no struct and no such name. cyrius 6.7.10's lint adds a *note* (not a
  warning; CI gates on warnings) on `types.cyr`'s bare `ERR_*` members, which the 2.9.0
  `SANKOCH_ERR_*` item already covers.
- **`compress(FORMAT_BROTLI)` encodes** (above). Three checks that pinned the old
  `ERR_UNSUPPORTED_FORMAT` now pin a round trip instead: `detect_error.tcyr`,
  `brotli_decompress.tcyr` T6, and the full bundle's probe in `scripts/profile-link-gate.sh`, whose
  `pg_rt` loop now covers `FORMAT_BROTLI` (encode → decode before and after `alloc_reset()`).
- **`src/types.cyr`**: the `FORMAT_BZIP2` / `FORMAT_ZSTD` / `FORMAT_BROTLI` comments said "decode
  only"; bzip2 and zstd have encoded since 2.4.3 / 2.5.5, and Brotli does now.
- **`dist/` regenerated** (cyrius 6.7.10 `distlib`): all 12 bundles read `# Version: 2.8.4`. The full
  bundle gains the encoder (18,392 → 20,265 lines); every profile bundle changes only in its header
  and the `types.cyr` comments.

### Fixed

- **The raw-include suites' stray header lines** (a 2.8.3 closeout finding): `sankoch_raw_include.tcyr`
  and `sankoch_zlib_raw_include.tcyr` each carried a second, truncated copy of their header,
  including a live duplicate `include "dist/<bundle>.cyr"` line. Removed; the files compile and run
  as before.

### Tests

- **New `tests/tcyr/brotli_compress.tcyr`** (16 functions, 77 assertions): E1 tables against the
  decoder's own (length codes vs its command LUT, every insert-and-copy cell, distances 1..70,000
  plus samples to 2^24 vs its distance LUT, short codes vs its ring arithmetic, the Q16 log2); E2
  every prefix-code shape written by the encoder and read back by the decoder's `_brd_read_code`
  (1,600 random histograms over alphabets 2..704, the one-symbol code-length code, repeat chains,
  the length limiter on Fibonacci counts), each symbol decoding in exactly its length; E3 2,000
  context maps through `_brd_read_cmap`; E4 round trips at every quality (0..4,096 B × 8 kinds, and
  64 KiB..600 KB across the WBITS and meta-block boundaries) with `src` and `dst` flush against
  PROT_NONE pages and `dst` at exactly the bound, dispatch parity and determinism; E5 every shorter
  `dst_cap` is `ERR_BUFFER_TOO_SMALL` with no write past it, and argument errors; E6 the stored
  fallback, and the distance ring across a stored meta-block; E7 the 24-bit window (18 MiB); E8 OOM
  at each of the three allocations and at the hash growth, with no latch; E9 each of the four
  context modes chosen for the input built for it.
  - **Mutation-checked**: 14 planted encoder bugs, 13 fail the suite (wrong ring rule, a writer
    store 4 bytes past `dst_cap`, no window limit, a match reading past the meta-block, a code-length
    trim off by one, an unreversed repeat chain, an untracked previous length, IMTF bit 0, a dropped
    second context byte, unsorted simple codes, the ring not restored after a stored block, a wrong
    short-code table, a bound one byte short). The 14th (recording a position in the hash before
    looking it up) costs only ratio: the lookup skips distance 0.
- **`arena_reset.tcyr`** (+12): the encoder's four memoized values in the inventory cell, and a
  survival cell (encode, `alloc_reset()`, the whole arena handed to a victim, encode again: the same
  stream, the victim untouched). Without the `lib.cyr` registration it fails with 20,695 victim
  words overwritten.
- **`detect_error.tcyr`** (+19): `FORMAT_BROTLI` in the OOM sweeps (quality 1 and 9) and the
  partial-OOM retry sweep.
- **`sankoch_raw_include.tcyr`** (+3): a quality-9 encode and decode from the bundle alone.
- **New `fuzz/fuzz_brotli_enc.fcyr`** (8th harness, auto-discovered by CI): 2,000 encodes of eight
  input generators (0..4,096 B, one in ten up to 300,000 B) at random qualities, `src` and `dst`
  guard-paged, every stream decoded exactly; every 7th re-encoded into a random shorter cap and at the
  exact length; every 11th through `compress_level` / `decompress(FORMAT_BROTLI)`. It ends `return
  assert_summary();`, so a failed check fails CI (the 2.8.3 finding about the older five harnesses
  still stands for the closeout). About 12 s.
- **Pre-release review**: an independent adversarial review of `brotli_enc.cyr` (workspace bounds
  against their worst cases, out-of-bounds reads / writes, the bitstream field by field against the
  decoder, shifts and overflow, the rewind and the bound proof, OOM / arena reset, termination) found
  **no HIGH or MEDIUM issue**, and 1,500 further random inputs, a repeat at exactly the 24-bit
  window edge, and five 1 MiB pathological inputs at quality 9 (10–382 ms each) all decoded through
  `brotli -d`. One LOW, fixed: `brotli_compress_bound` gave a size for `src_len > 2^32 - 1`, which
  the encoder rejects; it now returns `ERR_INVALID_INPUT` too (two E5 rows). Dead code removed:
  `_bre_cluster`'s unused total. Recorded, not changed: raising the quality step by step strands each
  smaller bucket table (0 → 7 strands about 7.9 MiB until the next `alloc_reset()`), and every call
  zeroes 128 KiB of hash counters (architecture 005, *Memory*).
- **Totals: 4,500,678 assertions across 30 suites, 0 failed** (was 4,500,567 across 29); 8 fuzz
  harnesses clean; the 12-profile link gate, core tripwire, aarch64 cross-build (including
  `fuzz_brotli_enc`), lint / fmt / vet all green.

## [2.8.3] — 2026-10-08

The cyrius W2 stdlib-wave release: the pin moves to **6.7.5**, and three 6.7.x features replace code
they make unnecessary. **No public API change and no behaviour change**: the 47 `SIZE` lines of
`cyrius bench` are identical to 2.8.2's, and 120 zstd compressions across levels 1–9 hash identically
before and after. Folded back into the cyrius stdlib by the cyrius 6.7.6 refold.

### Changed

- **cyrius pin 6.6.18 → 6.7.5** (`cyrius.cyml`). The move alone needed no source change; the stdlib
  `lib/` re-resolves from the toolchain (28 locked entries; `lib/` and `cyrius.lock` stay untracked).
- **The Brotli dictionary is a `cyrius.cyml [embed]`** (cyrius ≥ 6.6.19) — the 6.6.19 filing in the
  roadmap. `[embed] _brotli_dict_bin = "docs/sources/brotli/dictionary.bin"`: cyrius renders the
  122,784 bytes (NUL-terminated) into every compile in this project and into each bundle whose
  `[lib...] embed` lists the name — `[lib]`, `[lib.brotli]`, `[lib.woff]`, the three that carried the
  literal before. `src/brotli_dict.cyr` keeps the NDBITS / DOFFSET geometry and the pinned FNV-1a
  self-check (the decoder still verifies the bytes once per process and fails closed with
  `ERR_CHECKSUM_MISMATCH`); it no longer holds the literal, so nothing generated is committed under
  `src/`. CI's dist gate is now the dictionary's freshness check: a changed `dictionary.bin` is a
  drifted bundle.
  - **The accessor is renamed `_brotli_dict_data` → `_brotli_dict_bin`** (private; no caller outside
    this repo). cyrius refuses an `[embed]` name that any leaf of the pinned stdlib declares, and the
    6.7.5 stdlib's folded `lib/sankoch.cyr` (2.8.2) declares the old one.
  - ⚠ **The same check will refuse this repo's own build once cyrius refolds 2.8.3**: the refolded
    `lib/sankoch.cyr` declares `_brotli_dict_bin`. Measured by installing the 2.8.3 bundle as a
    throwaway stdlib's `lib/sankoch.cyr`: `cyrius build src/lib.cyr` stops with `_brotli_dict_bin is
    already declared by the stdlib leaf sankoch`. It is a cyrius-side fix (skip the leaf the project
    itself folds), reported with this release; the pin must not move past 6.7.5 until it lands
    (roadmap *Toolchain notes for the next pin move*).
  - Every compile here now carries the dictionary, tests and programs included (cyrius `[embed]`
    semantics). A build that also includes a bundle carrying it (three link-gate probes,
    `sankoch_raw_include.tcyr`) warns `duplicate fn '_brotli_dict_bin'` and links the bundle's — the
    later — definition; expected, and documented in `scripts/profile-link-gate.sh`.
- **The optimal parser's backtrack walk is `loop { … break; }`** (cyrius 6.7.5) instead of the
  `more` flag 2.8.2 renamed (`_zo_lz_parse`, `src/zstd.cyr`).
- **The 11 private never-written knobs are `const`** (cyrius 6.7.2): `_ze_maxwin`, `_zo_optlevel`,
  `_zo_suff`, `_zo_chain_cut`, `_zo_chain_gate`, `_zo_predef`, `_zo_globalrep` (`src/zstd.cyr`) and the
  FNV-1a constants `_STAR_FNV_OFF` / `_STAR_FNV_PRIME` (`src/tar.cyr`) / `_ZIP_FNV_OFF` /
  `_ZIP_FNV_PRIME` (`src/zip.cyr`). No storage; a write or `&` is now a compile error instead of a
  silent retune. Same-box interleaved zstd A/B (7 rounds each, medians, output sizes identical): L6
  text 256 KB 8.44 → 8.38 ms, L9 text 256 KB 10.07 → 10.05 ms, L6 records 256 KB 16.52 → 16.17 ms, L9
  records 256 KB 1,940.7 → 1,932.7 ms, L9 random 64 KB 13.71 → 13.47 ms — noise-level, no regression.
  `build/sankoch` shrinks 80 B.
- **`dist/` regenerated** (cyrius 6.7.5 `distlib`): all 12 bundles read `# Version: 2.8.3`; `sankoch`,
  `-brotli` and `-woff` carry the `[embed]` module in place of the generated literal, and the zstd /
  tar / zip carriers take the `loop` and `const` edits. Regeneration is deterministic (a second run is
  byte-identical).
- **Docs**: the roadmap's status line and version ladder (the feature releases renumbered: Brotli
  encoder 2.8.4, SIMD CRC-32 2.8.5, GPU texture 2.8.6 — the toolchain releases took 2.8.1–2.8.3), the
  stale "pin to 6.6.6" and "cyrius 6.6.19" sections replaced by notes for the next pin move, and
  `docs/guides/getting-started.md`'s platform line, which said "macOS / Windows are not supported"
  while `src/runtime.cyr` carries macOS and Windows arms: it now says what CI covers (Linux x86_64 +
  an aarch64 cross-build) and that the library compiles for PE and Mach-O. ADR 0001 is amended for the
  dictionary's new form; architecture note 004 is retired (below).

### Removed

- **`scripts/brotli_dict2cyr.py`, `scripts/nul-literal-gate.py` and their two CI steps** — no Python
  runs in CI any more. The generator is replaced by `[embed]`; the NUL-literal gate guarded the cycc
  6.6.4 string-interning hazard, which cyrius fixed in **6.6.15** (a literal is only matched against a
  committed window), so at a 6.7.5 pin the rule (`docs/architecture/004-string-literal-nul-rule.md`,
  kept as a record) is retired. Both scripts are recoverable from the `2.8.2` tag.

### Tests

- `brotli_decompress.tcyr` T2: `_brotli_dict_bin_len() == _brotli_dict_size()` — the embedded file
  is the RFC's 122,784 bytes. Against the 2.8.2 tree it does not compile (`_brotli_dict_bin_len`
  undefined).
- `zstd_compress.tcyr` `test_zc_optimal_backtrack` (38 assertions): the backtrack walk had almost no
  coverage — none of the suite's level 7–9 round-trips builds a multi-node DP chain, and of
  fuzz_zstd's 500 only two do (narrow skew at level 8, seed 98; wide skew at level 9, seed 48). The
  test rebuilds those two inputs with fuzz_zstd's generator plus a 17-row sweep around them. A walk
  that breaks at its first node fails both named rows (mutation-verified); the old `while (more == 1)`
  and the new `loop` both pass.
- **Totals: 4,500,567 assertions across 29 suites, 0 failed** (was 4,500,528); all 7 fuzz harnesses
  run clean (0 `FAIL` lines); the 12-profile link gate, core tripwire, aarch64 cross-build, lint /
  fmt / vet all green.

### Found, not fixed here (roadmap: 2.8.x closeout)

- **Five of the seven fuzz harnesses exit 0 on a failed assertion** (`fuzz_lz4`, `fuzz_deflate`,
  `fuzz_xz`, `fuzz_bzip2`, `fuzz_zstd` end `return 0;`, not `return assert_summary();`), so CI's fuzz
  step only catches crashes and timeouts. The backtrack mutant above made `fuzz_zstd` print 10 `FAIL`
  lines and exit 0. All five run clean at 2.8.3, so the fix is safe to land.
- A `while (1)` → `loop` sweep (18 `src/` sites) and the raw-include suites' stray header lines.

## [2.8.2] — 2026-10-08

A naming release beside cyrius 6.7.5's new `loop { … }` statement. No behaviour change: every codec compiles and
behaves exactly as at 2.8.1, and the cyrius pin stays **6.6.18**.

### Changed

- **`src/zstd.cyr`: the sequence-reversal flag `var loop` is now `var more`** (the encoder's back-reference walk,
  one declaration and two uses) — the only identifier named `loop` in any stdlib cyrius vendors. The rename was
  made while `loop` was planned as a fully reserved word; cyrius 6.7.5 settled on reading `loop` as a keyword only
  as `loop {` at the start of a statement, so the old name would also have compiled. The flag loop itself becomes
  `loop { … }` when sankoch moves its pin to 6.7.5.
- **`dist/` regenerated** (cyrius 6.6.18 `distlib`): the four bundles that carry zstd (`sankoch`, `-zstd`, `-zipall`,
  `-tar`) take the rename; every bundle's `# Version:` header reads 2.8.2.

## [2.8.1] — 2026-10-06

A toolchain release for the cyrius 6.6.18 sibling regeneration wave. No source change: every codec
compiles and behaves exactly as at 2.8.0. The 2.8.x feature ladder (Brotli encoder next) moves up one
patch.

### Changed

- **cyrius pin 6.6.4 → 6.6.18** (`cyrius.cyml`).
- **`dist/` regenerated by the 6.6.18 distlib.** Each `.deps` sidecar (gitignored here; consumed by
  `cyrius deps`) now names exactly the stdlib leaves the compile-verify fixpoint proves the bundle needs,
  instead of copying `[deps] stdlib`. Before (6.6.4 distlib) → after:
  - **base** `sankoch.deps`: `syscalls string alloc fmt vec fnptr thread assert` →
    `syscalls string alloc fmt vec fnptr thread` — **`assert` dropped** (nothing in the bundle calls it).
  - `zlib` / `gzip` / `woff`: `alloc assert vec sync` → `alloc sync` — `assert`, `vec` dropped.
  - `tar` / `zip` / `zipall`: `alloc assert vec string sync` → `alloc string sync` — `assert`, `vec`
    dropped.
  - `zstd` / `xz` / `bzip2` / `brotli`: `alloc syscalls sync` → `alloc sync` — `syscalls` dropped.
  - `core`: `alloc` → none — the kernel-safe profile needs no stdlib leaf at all.
- **Every bundle now opens with a compile-verified requires block** (`# Requires (compile-verified; the
  leaves of dist/<bundle>.deps):` then one `include "lib/<leaf>.cyr"` per leaf), so
  `include "dist/<bundle>.cyr"` alone compiles. `sankoch-core.cyr` has no leaves and so no block. The
  full bundle was already raw-includable at 2.8.0 (`lib.cyr`'s own include chain survives distlib at the
  bundle's tail); the profiles were not — `dist/sankoch-zlib.cyr` included with only `lib/assert.cyr`
  failed with `mutex_lock` / `mutex_unlock` undefined (leaf `sync`).

### Added

- **Raw-include suites**: `tests/tcyr/sankoch_raw_include.tcyr` (full bundle) and
  `tests/tcyr/sankoch_zlib_raw_include.tcyr` (`[lib.zlib]`), each including one bundle plus
  `lib/assert.cyr` and nothing else (CRC-32 check value + a zlib round-trip). The zlib suite fails to
  compile against the 2.8.0 bundle and passes against 2.8.1. Because `cyrius test` auto-prepends
  `[deps] stdlib` — which would hide a missing leaf — `ci.yml` and `release.yml` gain a **Raw-include**
  step that builds every `*_raw_include.tcyr` with `cyrius build --no-deps` and runs it. Tests:
  **4,500,528 across 29 suites** (was 4,500,520 across 27).

## [2.8.0] — 2026-09-16

The profile bundles link again, and Brotli decode is added for rekha's WOFF2. Next up is
**2.8.1, a Brotli encoder**.

### Fixed

- **Every alloc-bearing profile bundle was unlinkable from 2.7.10 through 2.7.15.**
  - `runtime.cyr`'s arena guard called `_sankoch_reset_tables`, which only `lib.cyr` defined.
  - Any program that called into `dist/sankoch-{zlib,gzip,xz,bzip2,zstd,tar,zip,zipall}.cyr` was
    refused: "refusing to emit binary with 1 reachable undefined function(s)".
  - The fix:
    - each memoizing module owns `_<module>_reset_tables`;
    - `lib.cyr` and a new `src/reset_<profile>.cyr` per profile define the bundle's dispatcher over
      exactly the modules it carries.
  - Rule: [`docs/architecture/003-per-profile-reset-dispatch.md`](docs/architecture/003-per-profile-reset-dispatch.md).
  - Filing (rekha), archived:
    [`issues/archived/2026-09-15-profile-bundles-call-sankoch-reset-tables-outside-their-closure.md`](docs/development/issues/archived/2026-09-15-profile-bundles-call-sankoch-reset-tables-outside-their-closure.md).
- **Once the profiles linked, the reset turned out to be incomplete even in the full bundle.** The
  filing did not see this. Measured on 2.7.15 sources:
  - **Memoized globals the 2.7.10 reset missed.** After `alloc_reset()`, caller memory was overwritten
    by xz BT4 (**229,370 words**), zstd L9 (**712**) and zstd L6 (**14**). All are now zeroed.
  - **Unlocked public builders had no guard**, and consumers call them directly:
    - `crc64_init_table` / `crc64_init` (2,043 caller bytes rewritten);
    - `crc32_bzip2_init_table` (2,042);
    - `lz77_init` (524,288);
    - `huff_build_*` (8,701), while `huff_build_fixed` kept tables that sat inside a caller's buffer.

    Each now calls `_sankoch_arena_guard`.
  - **Stranded canary.** A caller that filled the first 256 MB arena chunk before sankoch's first call
    got a canary that `alloc_reset()` never zeroes, and 475,882 caller bytes were overwritten or
    `mutex_lock` hung. `_sankoch_canary_stranded` closes this exactly.
  - **AGNOS.** The guard ran after `_sankoch_lock`'s AGNOS early return, so on AGNOS the reset was
    dead code. It now runs first on every target.
  - **A failed 8-byte canary alloc disarmed detection** (review). A later `alloc_reset()` went unseen
    and `crc32` came out wrong. The canary now bypasses the fault-injection seam, and a genuine
    failure makes the next guard treat the unarmed epoch as reset.

### Added

- **Brotli decoder (RFC 7932, decode only)**:
  - `brotli_decompress(src, src_len, dst, dst_cap)`;
  - `brotli_decompress_capped(…, max_output)`: clamped to `dst_cap`, may exceed 16 MiB, same argument
    rules as `zlib_decompress_capped`;
  - `FORMAT_BROTLI = 9` via `decompress()`. `compress(FORMAT_BROTLI)` is `ERR_UNSUPPORTED_FORMAT`.

  Coverage and behaviour:
  - All of RFC 7932 with errata 6977: context modes, block switching, WBITS 10..24, the static
    dictionary and its 121 transforms.
  - Output bounds are checked at every meta-block header, so a bomb fails in O(1) and never returns
    a truncated success. The tighter of `dst_cap` and the ceiling reports first, as with zlib.
  - Bytes after the final padding are `ERR_CORRUPT_DATA`, as `brotli -d` does: Brotli has no checksum
    and no magic, so exact consumption is the integrity signal.
  - Large Window Brotli is `ERR_UNSUPPORTED_FORMAT`.

  Decisions: [`docs/adr/0001-brotli-decoder-placement.md`](docs/adr/0001-brotli-decoder-placement.md).
  Filing (rekha), archived as shipped:
  [`proposals/archived/2026-09-15-brotli-decoder-for-woff2.md`](docs/development/proposals/archived/2026-09-15-brotli-decoder-for-woff2.md).
  - **Profiles.**
    - Brotli is in the full `[lib]`.
    - `[lib.brotli]` → `dist/sankoch-brotli.cyr`.
    - `[lib.woff]` → `dist/sankoch-woff.cyr`: the `[lib.zlib]` closure + Brotli, so rekha gets
      WOFF 1.0 and WOFF2 from one bundle. One sankoch bundle per program: two profile bundles collide
      on `runtime.cyr`'s globals, and zlib+zstd segfaults after a reset.
    - 12 bundles total.
  - **Dictionary.** `src/brotli_dict.cyr` is generated by `scripts/brotli_dict2cyr.py` from
    `docs/sources/brotli/dictionary.bin`:
    - 122,784 B, sha256 `20e42eb1…5c70`, CRC-32 **`0x5136cb04`** (RFC 7932 Appendix A);
    - byte-identical to google/brotli v1.2.0;
    - CI regenerates it and `cmp`s; the decoder FNV-1a-checks it once per process.

    Constant tables are pinned by CRC against `docs/sources/brotli/tables.txt`. The extractor is
    re-runnable: `--src`, with input sha256 pins in the README.
  - **Validation.**
    - A 22,042-stream reference differential against `brotli -d` and a strict Python decoder:
      0 mismatches, same error classes.
    - `scripts/brotli-smoke.sh`: **1008/1008** (217 corpus rows, google testdata 45/45, a q0–11 x
      w10–24 sweep, the LiberationSans `-q 11 -w 22` stream of 169,278 B decoded exactly, and
      aarch64 under qemu).
    - `tests/tcyr/brotli_decompress.tcyr`: **4,554** assertions. Exact-cap decodes run with src
      flush against a PROT_NONE page and guard bytes after dst.
    - `fuzz/fuzz_brotli.fcyr`: 5,013 inputs, with guard-page src/dst.
  - **Throughput** (`cyrius bench`, Ryzen 7 5800H): alice29 q11 **113.8 MB/s**, LiberationSans q11 w22
    **83.1**, records **167.8**. See
    [`docs/benchmarks/2026-09-16-2.8.0-brotli.md`](docs/benchmarks/2026-09-16-2.8.0-brotli.md).
    SIZE rows unchanged.
- **Profile link gate.** `scripts/profile-link-gate.sh` runs in CI and release, on every profile
  parsed from `cyrius.cyml`. For each it checks:
  - reset registration;
  - a reachable-call link probe;
  - reference-CLI vectors decoded before and after `alloc_reset()`, with a victim buffer holding the
    old arena;
  - a lock-only `--agnos` DCE probe that must keep the reset alive.

  A profile with no probe fails the gate.
- **Gates**:
  - `scripts/nul-literal-gate.py` (CI): no string literal may decode to NUL, except the generated
    dictionary ([`docs/architecture/004-string-literal-nul-rule.md`](docs/architecture/004-string-literal-nul-rule.md));
  - a CI dictionary regen `cmp`;
  - `git ls-files` tracking checks for every bundle.
- `arena_reset.tcyr` cells for the builder guards, the stranded canary (both directions) and the
  failed canary arm.

### Changed

- **Toolchain `6.6.2` → `6.6.4`, `lib/` re-vendored.**
  - The stdlib syscall peers gained `SYS_FLOCK` and `O_DIRECT` / `O_LARGEFILE` / `O_DIRECTORY` /
    `O_NOFOLLOW`.
  - `cyrius.lock` gains a pin trailer. It is still gitignored here: stdlib-only, no lock gate.
- CI's dist gate and release's regenerate and archive steps take the profile list from
  `profile-link-gate.sh --list-profiles`, not from hand-kept YAML.
- `tests/tcyr` now 27 suites, **4,500,520 passed / 0 failed**. Source **16,471 → 18,503** lines
  (23 domain modules + 10 reset dispatchers); full bundle 16,518 → 18,375 lines.
- **Upstream cyrius issues filed, with sankoch stopgaps:**
  - string-literal interning aliases NUL-bearing literals → the NUL-literal rule + gate;
  - DCE keeps dead literal and global data (a `zlib_compress`-only full-bundle consumer with
    `CYRIUS_DCE=1` grows **74,352 → 213,072 B**) → the lean profiles do not carry Brotli;
  - the `#define` table is capped at 16 → per-profile reset files instead of module markers.

### Security

- The reset fixes above are memory-safety fixes. Before 2.8.0, calling `alloc_reset()` under a
  consumer of xz, zstd, the unlocked builders, or a stranded canary let sankoch write through
  caller-owned memory.
- **Pre-release review**
  ([`docs/audit/2026-09-16-2.8.0-brotli-and-reset.md`](docs/audit/2026-09-16-2.8.0-brotli-and-reset.md)):
  0 HIGH · 4 MEDIUM · 15 LOW · 4 INFO, all fixed except one upstream-doc note (R-22). The mediums
  were:
  - `fuzz_brotli` and the tcyr could not detect out-of-bounds reads or writes: no guard-placed
    buffers, and two mutants passed. Both now crash the harnesses.
  - The link gate's AGNOS check missed the 2.7.10–2.7.15 regression in 9 of 11 profiles. The
    lock-only probe now fails 11/11, and every alloc-bearing 2.7.15 bundle fails.
  - T12's wall-clock IMTF budget failed under load and qemu. It is now a thread-CPU ratio against a
    bytewise reference.

  The libbrotlidec 200k mutation differential was not run for this release.

## [2.7.15] - 2026-09-12

### Changed

- **Toolchain `6.6.0` → `6.6.2`.** No source change: this repo was already on the
  value form, so the flip cost it nothing. Re-verified on every surface it ships —
  build, tests, and any bench/fuzz/distlib target, including every
  `[lib.<profile>]` bundle.

## [2.7.14] — 2026-09-07 — streaming decoder: infinite-loop (DoS) fix

**Security fix.** `zlib_dec_write` and `gzip_dec_write` could loop forever on ordinary,
valid input — input this library's own encoder produces. Because
`*_dec_init` takes `_sankoch_mtx` and only `*_dec_finish` releases it, a wedged
decode holds the library-wide lock for the life of the process: every other
sankoch call in that process blocks behind it. This is a **process-wide denial of
service, not a single hung call**, and it is reachable without any hostile input.

Present since the 2.3.0 streaming arc. The batch decoders were never affected.

### The defect

Three sites in the streaming decoder pre-filled the bit accumulator to **9** bits —
`HUFF_TABLE_BITS`, the fast-table *peek* width — with the comment reasoning "fixed
litlen codes are 7-9 bits". True of **fixed** Huffman blocks; **dynamic** codes run
to `HUFF_MAX_BITS` = 15 (RFC 1951 §3.2.7). When the next code was longer than 9 bits
and the accumulator held exactly 9, `_ddec_fill` was a no-op (`bits >= n` already),
`_ddec_decode_huff` returned `DDEC_NEED_MORE`, and `deflate_dec_write` returned
having consumed **zero** input. Both envelope decoders retry inside `while (1)` with
no no-progress guard, so they reissued the identical call forever.

An 848-byte stream from sankoch's own `zlib_compress` that the **batch** decoder
returns byte-exactly hangs the streaming decoder permanently. On real source text at
level 6 the wedge fired in **142 of 286** sampled inputs — roughly half.

Underneath the fill depth sat a second, narrower defect: `_ddec_decode_huff` could
not tell "ran out of bridge" from "conclusively invalid". `_huff_decode`'s slow path
burns a full `HUFF_MAX_BITS` before returning `ERR_INVALID_HUFFMAN`, and
`if (consumed >= bits)` relabelled that completed scan as `NEED_MORE`. Since
`_huff_build` never verifies Kraft completeness, an incomplete table is buildable and
reaches exactly that path.

**Attribution, stated precisely, because it is easy to get wrong** (an earlier draft of
this entry did): raising **all three** pre-fills is what guarantees liveness — with
`bits >= 16` at every Huffman site, `consumed <= 15 < bits`, so the mislabel is
unreachable and a partial-progress return is structurally impossible. The
often-quoted "321 of 12,000 corrupt streams still hang" figure measured raising only
**two** of the three sites, which was this release's first (wrong) plan; it is not a
measurement of the three-site fix. The verdict hunk therefore improves error
*classification* and provides margin — it is what would keep a 15-bit fill safe — and
the liveness assertion is a tripwire. All three are kept deliberately, but only the
first is load-bearing for the hang.

### Fixed

Three hunks, all in `src/deflate.cyr`:

- **All three Huffman pre-fills `9` → `HUFF_MAX_BITS + 1`** — `DDEC_STATE_DECODE_SYM`,
  `DDEC_STATE_DECODE_DIST`, and the code-length-alphabet site. The distance site
  carried an independently reachable copy of the bug (its comment reasoned only about
  the *fixed* table, but a dynamic `HDIST` alphabet emits 15-bit codes). The
  code-length site is raised too: CL codes are ≤ 7 bits so 9 sufficed to *decode* one,
  but not to disprove an invalid one. The `+ 1` over `HUFF_MAX_BITS` is load-bearing —
  at exactly 15 bits a conclusive failure is indistinguishable from a short bridge.
- **A conclusive-failure verdict in `_ddec_decode_huff`** — `if (bits >= HUFF_MAX_BITS)
  { return sym; }` ahead of the `NEED_MORE` path. With 15 bits available, a failure to
  match is final; no further input can change it.
- **A no-progress liveness assertion in `deflate_dec_write`**, which is now a thin
  wrapper over `_deflate_dec_write_inner`. A non-negative return that consumed less
  than the whole chunk without reaching `DDEC_STATE_DONE` is by construction a stuck
  decoder — every suspend point drains the chunk before returning — so it fails closed
  with `ERR_CORRUPT_DATA`. It sits at the **DEFLATE** level rather than in the two
  envelopes because `src/stream.cyr` hands raw `deflate_dec_write` straight to caller
  loops, which would spin identically. It should never fire; it exists so a future
  state-machine bug surfaces as an error at the offending call instead of an
  unkillable spin.

The `cp = cp - overpull` rewind in `zlib.cyr` / `gzip.cyr` was audited and
**deliberately left unchanged** — it is provably safe (`overpull ≤ p − 1` where `p` is
the bytes pulled in that call, so `cp − overpull ≥ base + 1`), and the bound holds for
any fill target ≤ 17.

### Testing

- **New `tests/tcyr/deep_huffman.tcyr`** (26th suite, 598 assertions). Every test
  **hangs** — not fails, hangs — against 2.7.13: the filed reproducer through zlib and
  gzip streaming, raw-DEFLATE liveness (asserting `deflate_dec_write` never returns
  short without finishing), 1/7/64-byte and whole-stream feeds, a 4-alphabet × 4-size ×
  3-level sweep, concatenated gzip members with a pathological member 2, and 400
  mutated streams that must all terminate.
- **`fuzz_tree_shape_roundtrip` and `fuzz_skewed_freq_roundtrip` now also decode through
  the streaming path.** Both already generated hanging data and decoded it with the
  batch decoder; routing either through `zlib_dec_write` would have caught this in
  2.3.0. New shared `_fuzz_stream_rt` helper.
- **`fuzz_output_cap`'s streaming half restored to mixed data** — 2.7.13 pinned it to a
  uniform fill to dodge this hang.
- Ad-hoc verification: 15,632 exhaustive single-bit flips plus 3,000 random multi-byte
  corruptions of a rich-alphabet stream all terminate (all wedge against 2.7.13); a
  240-case valid-stream sweep (5 alphabets × 12 sizes × 4 chunkings) passes.
- Full suite **4,495,843 assertions across 26 suites**, 0 failures; all 6 fuzz
  harnesses green.
- **Ablation matrix — measured, so the coverage claim is exact rather than implied.**
  Each element of the fix was reverted alone against the committed suite:

  | Reverted | `deep_huffman.tcyr` result | Pinned? |
  |---|---|---|
  | litlen pre-fill → 9 | 49 failures | ✅ |
  | distance pre-fill → 9 | 31 failures | ✅ |
  | code-length pre-fill → 9 | 1 failure (batch/stream differential) | ✅ |
  | conclusive-failure verdict removed | 598 pass | ❌ redundant by design |
  | all three fills 16 → 15 | 598 pass | ❌ redundant by design |
  | full 2.7.13 revert | **hangs** | ✅ |

  The last two are unpinned because they are genuinely *unreachable* given the fills:
  at `bits >= 16` the mislabel cannot occur, so no input distinguishes those builds.
  They ship as margin, not as untested code paths, and this table says so rather than
  letting a green suite imply coverage it does not have.
- **The first cut of this suite repeated the very mistake it documents.** It tested deep
  *distance* alphabets only with whole-stream feeds, and chunked feeds only with an
  alphabet whose distance codes never exceed 8 bits — the two axes never crossed, so it
  was 100 % green against a build with the distance pre-fill reverted. Caught by
  adversarial review, not by the suite. `test_dh_deep_distance_chunked_crossing` now
  crosses them explicitly and `test_dh_alphabet_size_sweep` sweeps chunk size alongside
  level.
- **The liveness assertion was proven to be live code, not decoration.** Reverting
  only the litlen pre-fill to `9` while keeping the guard and the verdict fix makes
  `deep_huffman.tcyr` exit with **49 assertion failures instead of hanging** (exit 49,
  not a 124 timeout). So if a future change reintroduces an under-fill, CI reports it
  as a normal test failure rather than as a job that never finishes — which matters
  here because `cyrius test` does not propagate a hung child as a failure, it simply
  stops producing output.

### Why it survived fifteen releases

Not thin assertions — a **two-axis coverage gap**, and neither axis looked wrong alone.
Every harness with a rich alphabet (`fuzz_tree_shape_roundtrip`,
`fuzz_skewed_freq_roundtrip`) decoded with the **batch** decoder, which reads through a
bitreader spanning the whole input and is structurally immune. Every harness that
reached `*_dec_write` used a **degenerate alphabet** — a single repeated byte, or the
8–12 byte fixtures in `stream.tcyr`, too small to emit a dynamic block at all. Nothing
crossed the two. Chunk size, the variable that looks most relevant, is irrelevant; the
load-bearing variables are compression **level** (1–3 emit fixed blocks and are safe)
and **input size**.

### CI

- **The dist-bundle gate covered 8 of 10 bundles.** `dist/sankoch-zip.cyr` and
  `dist/sankoch-zipall.cyr` both bundle `src/deflate.cyr`, but neither `ci.yml` nor
  `release.yml` regenerated or verified them — so a decoder fix could regenerate clean
  in the eight checked bundles while those two silently shipped the old code, and
  `release.yml` never published them as artifacts at all. Both workflows now cover all
  nine profiles. Six of the ten bundles carry this fix
  (`sankoch`, `-zlib`, `-gzip`, `-tar`, `-zip`, `-zipall`); agnosai's `[lib.zip]`
  profile is among them.

## [2.7.13] — 2026-09-07 — caller-overridable output ceiling (`zlib_decompress_capped`)

Closes the chitra/crab filing
([`2026-08-31-decompress-max-output-has-no-caller-override.md`](docs/development/issues/archived/2026-08-31-decompress-max-output-has-no-caller-override.md)).
`DECOMPRESS_MAX_OUTPUT` is a 16 MB backstop chosen for a caller inflating untrusted
input with no independent bound on the result. It was also an absolute wall for a
caller that *has* one: chitra parses a PNG IHDR, validates the dimensions against
its own caps, and knows exactly how many bytes a correct stream must produce — yet
could not decode an ordinary phone photograph (~5.6 MP RGB and up), and the
streaming API was no escape hatch, since `deflate_dec_write` enforces the same
ceiling on every emit path.

**The default is deliberately unchanged.** `zlib_decompress` is byte-for-byte what
it was, and 16 MB is still what a caller who cannot bound its input gets. This adds
a way to *ask*, not a new global default — which is what the filing requested, and
it explicitly did not ask for the default to be raised.

### Added

- **`zlib_decompress_capped(src, src_len, dst, dst_cap, max_output)`** — batch
  decode under a caller-supplied absolute ceiling. `max_output` is a byte count,
  not a multiplier (contrast `zlib_decompress_with_ratio_cap`, which remains the
  right tool for a bound *relative* to input size). Values below 16 MB are equally
  valid and tighten the bound.
- **`zlib_dec_init_output_capped(dst, dst_cap, max_output)`** — the streaming peer.
  Like the ratio cap, the ceiling persists across `deflate_dec_reset`, so it bounds
  cumulative output across a multi-member stream rather than per member.

`max_output` is **clamped to `dst_cap`**: the caller has already allocated that
buffer, no decode may write past it, and a larger ceiling therefore cannot mean
anything. The clamp also keeps the ceiling arithmetic well inside i64. Bad
arguments (`max_output < 1`, `dst_cap < 1`, `src_len < 0`) return
`ERR_INVALID_INPUT` before any parsing; the batch entry rejects them without
taking the API lock.

The filing's fallback proposal — publish `DECOMPRESS_MAX_OUTPUT` as a documented
public constant so consumers can pre-check — was **not** adopted. It would leave
every consumer's supported image size a function of a sankoch internal, which is
the thing the filing objected to in the first place.

### Changed

- `out_max` is threaded through the DEFLATE batch decoder (`_deflate_decode_block`,
  `_deflate_decompress_inner`, `_deflate_decompress_dict_inner`) beside the existing
  `ratio_max`, following that parameter's established 0-sentinel convention: `0`
  resolves to `DECOMPRESS_MAX_OUTPUT` once at function entry, so every existing
  caller passes `0` and is unchanged, and the hot-loop guard remains a **single
  compare against a parameter** exactly where it was a compare against a constant.
  No new branch on the emit path.
- Streaming grows one ctx slot: `DDEC_CTX_SIZE` 184 → 192, with `+184` holding an
  always-resolved absolute ceiling (`deflate_dec_init` stores
  `DECOMPRESS_MAX_OUTPUT`), so the three streaming guard sites need no sentinel
  check either.
- In the preset-dict path the ceiling is offset by `dict_len`, matching what the
  ratio cap already does and for the same reason — `dp` there counts the dict
  prefix that is shifted out at the end.

### Fixed (documentation, carried from the 2.7.12 review)

- **`sankoch-core.cyr`'s distribution model was documented wrong.** `CLAUDE.md` and
  `state.md` read as though the core profile folds into the Cyrius stdlib
  "alongside" `sankoch.cyr`. It does not — it is consumed as a **direct dep**, so a
  consumer declares it and pulls this repo's `dist/` artifact. Its absence from
  `~/.cyrius/lib/` is therefore correct and expected. The 2.7.12 entry's claim of a
  "Cyrius-side packaging gap" was wrong and is corrected there too; these edits
  missed the 2.7.12 commit and land here.

### Testing

- **New `tests/tcyr/output_cap.tcyr`** (25th suite, 27 assertions). It is the only
  suite that materialises more than 16 MB, so it sets its own 96 MB heap rather
  than using the harness's 4 MB `_test_init`. It pins both halves of the contract:
  the same 18 MB stream that `zlib_decompress` and `zlib_dec_init` **must** still
  refuse with `ERR_OUTPUT_LIMIT` decodes byte-exactly through the capped entries.
  Also covers the exact crossover (cap == size decodes, cap == size − 1 does not),
  tightening below the default, the `dst_cap` clamp, capped/uncapped equivalence,
  and argument validation.
- **New `fuzz_output_cap`** in `fuzz/fuzz_deflate.fcyr` (120 iterations, raising the
  fuzz total 7,589 → 7,709): an exact-crossover sweep across eight sizes, batch and
  streaming.
- Full suite green: **4,495,245 assertions across 25 suites**, 0 failures; all 6
  fuzz harnesses pass. The uncapped assertion total is unchanged at 4,495,218,
  which is the evidence that threading `out_max` altered no existing behaviour.

### ⚠ Discovered, not fixed here — a pre-existing streaming hang

Writing the fuzz harness surfaced a **High-severity infinite loop** that has nothing
to do with this release and predates it by many versions. Filed as
[`2026-09-07-streaming-zlib-decoder-hangs-on-dynamic-huffman-codes.md`](docs/development/issues/archived/2026-09-07-streaming-zlib-decoder-hangs-on-dynamic-huffman-codes.md)
and **reproduced against pristine 2.7.12** with `src/` reverted, so it is not
introduced by the changes above:

`DDEC_STATE_DECODE_SYM` pre-fills the bit accumulator to 9 bits, reasoning (in the
comment) that "fixed litlen codes are 7-9 bits". Dynamic Huffman codes run to **15**
(RFC 1951 §3.2.7). When one exceeds 9 bits and the accumulator holds exactly 9,
`_ddec_fill` pulls nothing, the decode returns `NEED_MORE`, and `deflate_dec_write`
returns having consumed **zero** input — whereupon `zlib_dec_write`'s
`ZDEC_STATE_DEFLATE` arm, which has no no-progress guard, re-calls it with identical
arguments inside `while (1)`, forever. An 848-byte stream from sankoch's own
`zlib_compress` that the **batch** decoder returns byte-exactly hangs the streaming
decoder permanently. `DDEC_STATE_DECODE_DIST` has the same defect one site over.

It went unseen because **every** existing streaming fuzz harness fills its source
with a single repeated byte, and a one-symbol alphabet never produces a code longer
than 9 bits — the gap was in the input distribution, not the assertions. Kept out of
this release under the one-change-at-a-time rule; `fuzz_output_cap`'s streaming half
is pinned to uniform fill with a pointer to the issue, to be restored when it lands.

## [2.7.12] — 2026-09-07 — toolchain re-verification on cyrius 6.6.0 + ledger repair

**No source change.** `src/` is byte-identical to 2.7.11; all ten `dist/` bundles
regenerate identical apart from the version stamp. This release is the evidence
that the tree is correct under the toolchain actually installed today, plus the
repair of a documentation ledger that had fallen behind — `state.md` by two
releases, `roadmap.md` and `doc-health.md` by three.

The request that opened it was "update to cyrius 6.6.0 and update libs to latest".
Both were already true — and confirming that is the substance here rather than a
reason to skip the release: the pin has read `6.6.0` since 2.7.11, upstream's
latest release *is* `6.6.0`, and all 26 vendored files under `lib/` are
byte-identical to the 6.6.0 stdlib. What had changed is the **6.6.0 toolchain
binaries themselves**, rebuilt in place on 2026-09-07 (the `cycc` / `cyrius` /
`cyrfmt` set) after 2.7.11 was cut against the 2026-09-06 build. A same-version
in-place rebuild is exactly the case a version pin cannot detect, so the tree was
re-verified end to end against it.

### Changed

- **`VERSION` 2.7.11 → 2.7.12**; all ten dist bundles regenerated
  (`cyrius distlib` + the nine profiles). **Zero content drift** — diffing each
  regenerated bundle against its 2.7.11 predecessor with the `# Version:` header
  line excluded produces an empty diff for all ten. That is the release's main
  claim: the 2026-09-07 compiler build emits the same bundle text as the
  2026-09-06 one.
- **Toolchain pin unchanged at `6.6.0`** — deliberately not bumped. Upstream's
  latest release is 6.6.0 (confirmed against the GitHub releases API, not
  assumed), and `~/.cyrius/current` reports 6.6.0. There is no newer version to
  move to.
- **Stdlib re-vendored — no bytes changed.** `cyrius deps` re-resolved against
  the 6.6.0 stdlib and left every one of the 26 files under `lib/` untouched.
  Recorded as a verified result, not skipped work: 2.7.11's re-vendor was checked
  against the 2026-09-06 stdlib tree, and this one re-checks against the
  2026-09-07 rebuild.

### Verified

Every gate, run against the current toolchain rather than carried forward:

- **Tests** — 24 suites (25 files including the shared `_harness.tcyr`),
  **4,495,218 assertions, 0 failures**.
- **Fuzz** — all **6** harnesses pass (`lz4`, `deflate`, `xz`, `bzip2`, `zstd`,
  `zip`).
- **Build** — `cyrius build src/lib.cyr` clean, 0 warnings.
- **Lint** — `cyrius lint` per source file: **0 warnings** across all 21 modules
  and all 6 programs. (4 untracked deferrals in `checksum.cyr`/`deflate.cyr` and
  the `types.cyr` bare-`ERR_*` notes are pre-existing notes, not warnings; the CI
  gate is warnings-as-errors and is green.)
- **Format** — `cyrfmt --check` diff-clean across `src/`, `programs/`, `tests/`,
  `fuzz/`.
- **Vet** — `cyrius vet src/lib.cyr` clean: 27 deps, 0 untrusted, 0 missing.
- **Kernel-safe tripwire** — `programs/core_smoke.cyr` links against `[lib.core]`
  only and reports `PASS`.
- **aarch64 cross-build** — `cyrius build --aarch64` produces valid ARM aarch64
  ELFs for both `src/lib.cyr` (672,168 bytes) and `programs/core_smoke.cyr`
  (199,920 bytes).
- **Downstream** — the Cyrius stdlib's `lib/sankoch.cyr` matches `dist/sankoch.cyr`
  in content. `sankoch-core.cyr` is correctly absent from the stdlib: it is a
  direct dep, not a stdlib fold-in (see the documentation fix below).
- **Benchmarks** — full run recorded in
  [`docs/benchmarks/2026-09-07-2.7.12-toolchain-verify.md`](docs/benchmarks/2026-09-07-2.7.12-toolchain-verify.md),
  the first **full** SIZE table committed since `2026-06-16-pre-2.4.0.md` (2.7.0
  through 2.7.11 shipped focused benchmark docs or none). Of the 43 rows shared
  with that baseline, **40 are byte-identical and 3 improved** —
  `deflate6_text_1K` 58 → 55, `zlib6_text_1K` 64 → 61, `gzip6_text_1K` 76 → 73 —
  which are precisely the rows 2.7.9's fixed-vs-dynamic block chooser was
  expected to move, and no others. That independently corroborates 2.7.9's
  "3 of 43 improved, 40 unchanged" claim, which had been asserted from a run that
  was never committed as a table. Four zstd rows are new fixtures (2.5.5), for 47
  rows total. Timings are recorded as a machine-local baseline only, not a
  throughput claim.

### Fixed (documentation)

The release ledger had drifted, and each of these was pointing at a version that
is no longer current:

- **`state.md` was stuck at 2.7.10** — its Version block, tag, release date and
  pin (`6.5.35`) all predated 2.7.11, so the file **disagreed with `cyrius.cyml`**
  about which toolchain the library builds against. That is the worst of these to
  leave stale: it is the file a consumer reads to answer exactly that question.
  Refreshed to 2.7.12 / 6.6.0, with 2.7.10, 2.7.11 and 2.7.12 rows added to Recent
  releases, the In-flight section rewritten, and source re-counted **16,265 →
  16,326** (+61, entirely 2.7.10's arena canary: `runtime.cyr` +58,
  `checksum.cyr` +3) alongside all ten dist bundle counts and the fuzz harness
  function count (**38 → 39**; the 7,589 iteration total was already correct).
- **`roadmap.md` was stuck at 2.7.9** — status line, "Last Updated", and the File
  Summary. Re-counted against `wc -l`: the **Total** read **15,745** against an
  actual **16,326**, and two per-file rows had drifted — `zip.cyr` **1,206 →
  1,386**, which had never recorded 2.7.7's `zip_bound` / reclaimable-reader /
  `zip_last_error` work, and `runtime.cyr` **73 → 155**, missing 2.7.10's arena
  canary. All 21 rows now sum to the Total. The `(at 2.3.0)` heading was left
  **unchanged on purpose**: CLAUDE.md and `state.md` both deep-link
  `#file-summary-at-230`, so retitling it would have broken two cross-links; the
  re-count note went into the body instead.
- **The "wire-format gate" is not a CI gate.** `state.md` listed it under
  CI / release gates, but `ci.yml` runs `cyrius bench` at its Benchmarks step and
  never diffs the SIZE lines against a stored baseline — nothing fails on drift.
  Relabelled a review convention, and its count corrected **43 → 47** (four zstd
  fixtures were added at 2.5.5 and never counted).
- **The open-issue queue was 1, not 0.** Both `roadmap.md` and its ▶ Next section
  asserted an empty queue — and the ladder's "nothing preempts 2.8.0" reasoning
  rested on that — while
  `docs/development/issues/2026-08-31-decompress-max-output-has-no-caller-override.md`
  sat **OPEN** in the tree. It was filed 2026-08-31, eight days after the last
  roadmap refresh, and never folded in. `DECOMPRESS_MAX_OUTPUT` is an absolute
  16 MiB with no caller override, and the streaming path enforces the same ceiling
  (`deflate.cyr:1020`), so no entry point emits past it; chitra cannot decode an
  ordinary PNG photograph above ~5.6 megapixels. Recorded in both files as open
  and **deliberately left unscheduled** — sizing it belongs to whoever opens the
  next release, not to a documentation-repair release.
- **Two broken relative links** repaired: roadmap's `../cyrius-usage.md` (the file
  is at `docs/guides/cyrius-usage.md`) and this changelog's 2.7.9 link to the bote
  issue, which had moved to `issues/archived/` when it was closed.
- **The core profile's distribution model was documented wrong.** `CLAUDE.md` and
  `state.md` both read as though `sankoch-core.cyr` folds into the Cyrius stdlib
  "alongside" `sankoch.cyr`. It does not: the core profile is consumed as a
  **direct dep**, so a consumer declares it and pulls this repo's `dist/`
  artifact. Its absence from `~/.cyrius/lib/` is therefore correct and expected,
  not a packaging gap. Both files now say so explicitly.
- **`doc-health.md` was stuck at 2.7.9** — refreshed with a 2.7.12 row.
- **Test-total counting basis corrected.** The recorded total of **4,495,243** was
  **25 too high**: the tally summed every `N passed, 0 failed` line, and the
  runner's own final `25 passed, 0 failed` (a count of *files*, not assertions)
  was being added to the assertion sum. The true figure is **4,495,218**. This is
  the mirror image of the error noted in the 2.7.9 doc-health sweep, where the
  same pattern ran 21 *low* by dropping a suite whose summary omits the
  `(N total)` suffix; the tally now counts only lines carrying that suffix.

## [2.7.11] — 2026-09-06 — cyrius 6.6.0 (Result value form): pin bump + re-vendor

Cyrius 6.6.0 makes `Result` / `Option` / `Either` `: stack` types — a payload
variant is now a **register pair** (tag in `rax`, payload in `rdx`) that
allocates zero bytes, replacing the 16-byte heap box. That is a hard API break
across the ecosystem: `payload(r)` and `tagged_new()` are deleted, the
tag-reading helpers gained an argument, and a single-variable bind
(`var r = f();`), a plain assignment, and `store64(&slot, f())` are now
compile errors rather than silent payload drops.

**sankoch needed no source change to adopt it, and that is a verified result
rather than an assumption.** This library's public surface returns plain `i64`
error codes from `enum Error` (`src/types.cyr`) — it has never included
`lib/result.cyr` or `lib/tagged.cyr`, and it constructs no `Ok` / `Err` /
`Some` / `None`. The release is therefore the pin bump, the re-vendor, and the
evidence that nothing regressed under the new compiler.

### Changed

- **Toolchain pin `6.5.35` → `6.6.0`** (`cyrius.cyml`). The pin drives a
  re-exec of the pinned compiler, so it has to move before anything else is
  meaningful: every cyrius before 6.5.55 cannot even parse the value form.
- **Stdlib re-vendored from 6.6.0** (`cyrius deps`). All 26 files under `lib/`
  are now byte-identical to the 6.6.0 source tree. The re-vendor changed no
  bytes, and the reason is worth recording rather than reading as a no-op:
  **nine of those 26 modules do differ between 6.5.35 and 6.6.0** —
  `sync_macos.cyr`, `syscalls_aarch64_linux.cyr`, `syscalls_macos.cyr`,
  `syscalls_x86_64_agnos.cyr`, `thread.cyr`, `thread_agnos.cyr`,
  `thread_local.cyr`, `thread_macos.cyr`, `thread_win.cyr` — and the copies
  committed here already carried the newer content. The vendored tree had been
  refreshed from a post-6.5.35 toolchain while the pin still read 6.5.35, so it
  was silently ahead of the version this repo claimed to build against. The pin
  now describes what is actually vendored.
- `lib/result.cyr` is absent by design — `result` is not in this repo's
  `[deps] stdlib` list, because nothing here consumes it. `result.cyr` and
  `tagged.cyr` are where the 6.6.0 break landed, and sankoch vendors neither.
- **All ten dist bundles regenerated** against 6.6.0: the full
  `dist/sankoch.cyr` plus every profile (`core`, `zlib`, `zstd`, `bzip2`, `xz`,
  `gzip`, `zip`, `zipall`, `tar`). No bundle contains a `payload(` call or a
  one-argument `result_unwrap(`.

### Verified

- **No boxed-`Result` reads survive anywhere in the tree.** The dangerous shape
  under this break is a hand-rolled `load64(r)` / `load64(r + 8)` pair, which
  does not fail to compile — a register pair dereferenced as a pointer is a
  plausible-looking address. Eight variables in `src/` are read at both `+0` and
  `+8`, and all eight were inspected and cleared: they are sankoch's own
  documented multi-field heap structs — the bit reader (32 B), the bit writer
  (40 B), the adler32/xxhash32 checksum states, and the lz4 / zlib / gzip
  codec contexts (32–96 B) — each allocated by `_sankoch_alloc` with a field
  map in its header comment. None is a two-slot tag/payload box.
- **Full suite green on 6.6.0**: 24 `.tcyr` suites, **4,495,218 assertions
  passing, 0 failing**, checked per file by exit code rather than by scraping a
  summary line. Six fuzz harnesses pass. The kernel-safe tripwire
  (`programs/core_smoke.cyr`) passes, so `dist/sankoch-core.cyr` stays fit for
  the AGNOS initrd path. `lint`, `fmt --check` and `vet` are clean; the aarch64
  cross-build produces a valid ARM ELF. No test asserted the old boxed layout,
  so no test was rewritten or weakened.


## [2.7.10] — 2026-08-24 — surviving a caller's `alloc_reset()`

Closes a consumer report from **chitra**, which reproduced it as "calling
`alloc_reset()` between decodes breaks the next PNG decode". The decode error
was the benign symptom; the defect is a wild write.

**Every lazy global in this library is a raw pointer into the stdlib bump
arena, memoized behind an `if (ptr == 0)` guard** — the CRC-32 table, the
Huffman tables, the LZ77/LZ4 hash tables, and **`_sankoch_mtx` itself**.
`alloc_reset()` rewinds that arena without telling anyone, so every one of those
pointers goes dangling while staying non-zero. The guards read "already built",
and sankoch then reads and writes through memory a different owner holds.

Measured at this library's own boundary, against 2.7.9:

- A caller that allocated 32 KB after `alloc_reset()` and made **one ordinary
  `crc32_init_table()` call** had **16,351 of its own bytes overwritten**.
- A `zlib_compress` / `zlib_decompress` round-trip after `alloc_reset()`
  returned `clen = -2`, `dlen = -1` — and kept failing on every subsequent
  call.

The mutex is the worst of them: `mutex_lock()` on re-owned memory.

### Fixed

- **sankoch now detects that its arena was reset, and rebuilds.** The detection
  is exact rather than heuristic, and it works because `alloc_reset()` already
  **zeroes the span it rewinds** (an information-leak mitigation it performs for
  its own reasons). A canary allocated from that arena and stamped with a magic
  is therefore guaranteed to read back as zero afterwards. Checking it costs one
  load and one compare.

  The check runs at the top of `_sankoch_lock()` — **before `_sankoch_mtx` is
  touched**, since that pointer is dangling too — and again inside
  `crc32_init_table()`, which consumers call directly without going through the
  lock. When it fires, every memoized pointer is dropped (the existing
  `_sankoch_reset_tables()`, no longer test-only) and the canary re-arms, so the
  ordinary lazy-init guards rebuild from scratch.

  Residual, named rather than left implicit: a caller could reset, take the
  canary's address, and happen to write exactly the magic at exactly that
  offset. That is a 1-in-2^64 coincidence and the same bargain every guard value
  in systems software makes.

- **`crc32_init_table()` is now idempotent.** It allocated once but **rebuilt
  the 16 KB table on every call**, which is why a consumer calling it per decode
  (as chitra does per PNG) was both wasting the work and driving the wild write.
  It now returns immediately when the table is already built.

### Added

- `tests/tcyr/arena_reset.tcyr` — 21 assertions, all of which **fail against
  2.7.9**: caller memory intact across a reset, CRCs still correct afterwards
  (detection must *rebuild*, not merely decline to write — a table that is
  neither would produce silently wrong checksums), a full public-API round-trip
  across two resets, and eight consecutive resets to prove the guard re-arms
  rather than firing once.

### Notes

- No public API changed and no format behaviour changed. A caller that never
  calls `alloc_reset()` sees one extra load and compare per API entry.
- This makes the arena boundary usable again for consumers that decode in a
  loop — which for a bump allocator with no per-block free is the only
  reclamation story there is.


## [2.7.9] — 2026-08-23 — DEFLATE sync flush for RFC 7692; toolchain catch-up to 6.5.35

Closes the bote consumer report
([`docs/development/issues/2026-08-23-bote-rfc7692-needs-public-sync-flush.md`](docs/development/issues/archived/2026-08-23-bote-rfc7692-needs-public-sync-flush.md)):
the machinery for a sync flush already existed, only the exposure was missing. Measuring the
newly-exposed path immediately showed it shipping **+64 % over reference zlib**, so this
release also changes how the level ≥ 4 encoder picks a block type. Both halves are
reference-verified against Python `zlib` in each direction.

### Added

- **`deflate_enc_flush(ctx)` — public DEFLATE sync flush.** Ends the current block sequence
  at a byte boundary with **BFINAL=0** and emits the RFC 1951 sync-flush marker (an empty
  stored block — `00 00 FF FF` on the wire), leaving the stream open and the LZ77 window
  intact. Returns the **cumulative** bytes written to `dst`, which a sync flush makes exact
  because the stream is byte-aligned, so a caller slices `dst[prev..cur)` as the frame it
  just closed.

  This is the RFC 7692 §7.2.1 send algorithm verbatim: compress, sync flush, strip the
  trailing four bytes. Before it, `deflate_enc_finish` was the only public way to close out
  a message and it emits BFINAL=1 — so a consumer got a fresh stream per message
  (`no_context_takeover` at best) with the wrong trailer bytes. Not ending the stream is
  what "context takeover" means, and it is where the ratio on repetitive JSON-RPC comes from.

- **`deflate_enc_reset_context(ctx)`** — drop the LZ77 history without ending the stream,
  for RFC 7692's negotiated `client_no_context_takeover` / `server_no_context_takeover`.
  Without it a consumer would rebuild the encoder per message, and since the encoder holds
  `_sankoch_mtx` for its lifetime that is a lock cycle and a fresh `dst`, not just an
  allocation. Must be called with the block sequence closed; pending symbols, an open fixed
  block, or unconsumed input each return `-ERR_INVALID_INPUT` and leave the ctx untouched —
  checked rather than documented, because resetting mid-block would strand symbols
  referencing the history being discarded.

- **`deflate_dec_produced(ctx)`** — bytes emitted so far, the second gap the report flagged
  as worth confirming. The decoder already emitted incrementally, but `deflate_dec_finish`
  was the only way to read the length and it demands a BFINAL=1 block **and** releases the
  mutex — both wrong for a stream that deliberately never ends. ⚠ A `permessage-deflate`
  consumer still calls `deflate_dec_finish` to release the lock and must ignore its
  `-ERR_CORRUPT_DATA` return; `deflate_dec_produced` is the length oracle.

### Changed

- **The level ≥ 4 path now prices dynamic against fixed and emits the cheaper block.**
  Through 2.7.8 `_dyn_flush_subblock` always emitted BTYPE=10. Across a 16 K-symbol
  sub-block a dynamic Huffman header is noise — but `deflate_enc_flush` closes a sub-block
  per message, so a ~60-byte WebSocket frame was shipping a ~70-byte header to describe
  itself. Reference zlib has always priced both.

  The dynamic header's cost is measured **exactly**, by writing it into a scratch bitwriter
  and reading the bit count off, rather than re-deriving it: the size is decided by the
  code-length RLE and CL tree inside `_deflate_write_dynamic_header`, and any drift between
  an independent estimate and that code would silently mis-price every block. Extra bits are
  identical under both encodings and cancel.

  On the RFC 7692 corpus at 200-byte messages: **4,764 → 2,908 bytes (−39.0 %)**, closing a
  **+64 %** gap against reference zlib to **+0.1 %**, and to +0.0/+0.1 % at 1000/4000-byte
  messages. On the batch path, 3 of 43 gated SIZE rows improve (1 KB text: deflate 58→55,
  zlib 64→61, gzip 76→73) and **40 are unchanged** — only the 1 K rows move, because above
  that the header already amortises. The chooser can never inflate a block: fixed is emitted
  only when `fix_bits <= hdr_bits + dyn_bits`.

  ⚠ Costs ~3 % throughput on 4 KB batch compresses (one extra header write per sub-block,
  O(hlit + hdist) not O(symbols)) and ~0 % on the 128 KB streaming path. Accepted
  deliberately; numbers in
  [`docs/benchmarks/2026-08-23-2.7.9-sync-flush.md`](docs/benchmarks/2026-08-23-2.7.9-sync-flush.md).

- **Toolchain pin 6.5.26 → 6.5.35** (nine patch releases).

- **CI format gate moved to `cyrius fmt --check`.** 6.5.35 changed both halves of the
  invocation this gate was built on: `--check` now reports drift through its exit code
  (2.2.4 moved *off* it because it then emitted nothing and exited 0), and the bare
  `cyrius fmt <file>` form **rewrites the file in place** instead of printing to stdout.
  The 2.2.4–2.7.8 gate — `diff <(cyrius fmt "$f") "$f"` — therefore diffed empty-vs-file
  under 6.5.35, reporting drift on every file *while silently mutating the checkout*. A
  comment in `ci.yml` now says not to reintroduce the stdout form.

- **Tree-wide reformat under 6.5.35's cyrfmt** — 24 files, continuation-line indentation
  only (`+2` relative rather than a flat 4/8 spaces). Mechanical and verified idempotent;
  no semantic change.

### Fixed

- **OOM latch in `_deflate_build_enc_fixed` (the M-8 class, 2.5.9).** When the second of its
  two allocations failed, `_deflate_enc_lit_codes` stayed set with `_deflate_enc_lit_lens`
  NULL, so a retry skipped the init block and stored through a NULL pointer. Latent since the
  function was written: the fixed tables were only ever built from the level 1–3 path, which
  the OOM sweep reaches with both allocations unfaulted. The fixed-vs-dynamic chooser calls
  it from the level ≥ 4 path too, and `detect_error.tcyr`'s `_oom_retry_path` sweep found it
  immediately — **SIGSEGV**, caught before the release rather than after.

- **`_sankoch_reset_tables` now clears the three new lazy globals** (`_deflate_enc_dist_lens`,
  `_dyn_cost_buf`, `_dyn_cost_bw`). The chooser's scratch bitwriter latches on
  `_dyn_cost_buf`, so a reset clearing only one of the pair would leave `_dyn_header_bits`
  writing through a stale bitwriter.

### Removed

- **`lib/keccak.cyr` and `lib/unicode/`** — vendored stdlib nothing in the tree references.
  `.gitignore`'s `lib/*.cyr` glob missed subdirectories (so `lib/unicode/` was committed by
  accident at `c93cefe`) and a `!lib/k*.cyr` un-ignore kept keccak tracked. 6.5.35's dep
  resolution no longer materialises either — neither is in `[deps] stdlib` — and `lib/` is
  now ignored wholesale, since `cyrius deps` owns it.

### Added (tests)

- **`tests/tcyr/deflate_sync_flush.tcyr`** — 24th suite, 2,543 assertions. Marker bytes,
  running totals, flush-then-finish across levels 1–9, empty and repeated flushes, buffer
  overflow, the reset-context guards, and `deflate_dec_produced` monotonicity. The
  load-bearing case runs the RFC 7692 §7.2.1 wire algorithm end to end against a decoder ctx
  that never reaches a BFINAL=1 block.
- **`scripts/deflate-flush-smoke.sh` + `programs/deflate_flush_smoke.cyr`** — reference
  interop both ways against Python `zlib`. A sync flush that sankoch both writes and reads
  can be wrong in the same direction twice and still round-trip; only the reference decoder
  settles it (the 1.6.1 xxHash32 bug is the precedent).
- **`fuzz_deflate.fcyr`** gains 36 sync-flush round-trips (random flush points and context
  resets, levels 1/6/9) and 24 RFC 7692 framing cases (per-message flush, trailer stripped
  and re-appended, replayed through one never-terminated decoder ctx).
- `test_dynamic_huffman_rt` was asserting BTYPE=10 on a 256-byte input — an
  implementation detail of the always-dynamic encoder, not a spec requirement. Reference
  zlib picks BTYPE=01 for that exact input at level 6. Now asserts **both** branches of the
  pricing: fixed on the tiny block, dynamic on an 8 KB skewed one.

### Verified

- **4,495,197 assertions / 0 failures** across 24 `.tcyr` suites.
- **6 fuzz harnesses / 0 failures**, including the new sync-flush and RFC 7692 sweeps.
- **Reference interop both directions** — `zlib.decompressobj(-15)` decodes every sankoch
  frame at levels 1 and 6; sankoch's streaming decoder reproduces Python's `Z_SYNC_FLUSH`
  frames byte-for-byte.
- All ten `dist/` bundles regenerate cleanly; `[lib.core]` correctly excludes the new API.
- `cyrius lint` 0 warnings per file; `cyrius fmt --check` clean tree-wide; `cyrius vet` clean.
- Kernel-safe tripwire + aarch64 cross-build pass; clean
  `rm -rf build lib && cyrius deps && cyrius build`.


## [2.7.8] — 2026-08-18 — toolchain catch-up to 6.5.26; backlog cleared

Housekeeping. **No source change** — every one of the ten `dist/` bundles regenerates
**byte-identical** to 2.7.7, which is the evidence that the toolchain move is behaviour-neutral
rather than merely untested.

### Changed

- **Toolchain pin 6.5.16 → 6.5.26** (nine patch releases; supersedes the unreleased 6.5.17
  bump this entry replaces). Source needed no change to build or pass.

### Verified

- **4,484,562 assertions / 0 failures** across the full `.tcyr` set.
- **6 fuzz harnesses / 0 failures**, including the zstd optimal-parse, cross-block and
  corruption sweeps.
- **All ten `dist/` bundles byte-identical** to 2.7.7 apart from the version stamp
  (`cyrius distlib --all` → 10 regenerated, 0 drift).
- Clean `rm -rf build lib && cyrius deps && cyrius build`.

### Housekeeping

- **Issue queue emptied.** Both remaining open issues were already resolved in-place and had
  simply never been archived — `2026-06-30-zlib-compress-segfault-under-cyrius-6.3.18`
  (✅ resolved 2026-06-30; the defect was a 4-byte-vs-4-slot array declaration in the *test
  harness*, not the library) and `2026-08-09-zip-consumer-report-from-agnosai`
  (✅ fixed in 2.7.7 — `zip_bound`, `zip_open_a`, `zip_last_error`). Moved to
  `docs/development/issues/archived/`; the open queue is now **0**.

## [2.7.7] — 2026-08-09 — ZIP: a sizing API, reclaimable readers, and discriminated open failures

All three from a consumer report filed by agnosai while porting `.agpkg` off the Rust
`zip` crate — `docs/development/issues/2026-08-09-zip-consumer-report-from-agnosai.md`.
Every one of them was a consumer working around a gap in production code.

### Added

- **`zip_bound(count, total_name_bytes, total_payload_bytes)` and
  `zip_bound_member(nlen, ulen)`.** The writer never allocates and never grows `dst`, and
  there was no way to ask how big `dst` had to be — so a consumer either guessed and
  retried, or re-derived the record layout. agnosai did the latter, reproducing the
  30/46/22-byte header arithmetic and the Zip64 extra sizes in its own source: a consumer
  maintaining a private copy of this file's internals. Retrying is worse than it sounds,
  because there is no resize, a partly written `dst` is not reusable, and a retry
  re-compresses every member.

  ⚠ **The bound is computable only because DEFLATE degrades to STORE when it does not
  shrink.** That makes the stored payload never larger than its input, and everything
  else fixed-size headers. If that fallback ever goes, so does this contract — stated in
  the source next to the constants.

- **`zip_open_a(a, buf, len)` and `zip_writer_init_a(a, dst, dst_cap)`**, plus
  `zip_allocator(z)`. The reader's context, entry table, per-entry name copies and
  symlink ledger — and the writer's context, record table and name copies — now come
  from a caller-supplied allocator, so an arena reclaims either in one `reset_via`.
  `a == 0` is the process allocator and the bare forms are byte-identical to what they
  were.

  ⚠ **The filing asked for `zip_close`. That would have been the wrong answer**: on a
  bump allocator it can only be a no-op that reads like a reclaim. This actually frees,
  and it is the shape the rest of the ecosystem already uses. The leak it closes was
  real — ~12 KB per `zip_open` on a 100-entry archive, including on a **malformed**
  archive, which is the rate an attacker controls.

  ⚠ `buf` is still not copied and must outlive the reader; entry names are copied and
  survive it. Pinned by a test that resets an arena between two opens and asserts the
  second reader lands on the same address — proof the first was reclaimed rather than
  merely abandoned.

- **`zip_last_error()`.** `zip_open` answered a bare `0` for two dozen distinct reasons —
  truncated, multi-disk, bad central directory, an **encrypted** member, or OOM — so a
  caller could not tell "not a zip" from "out of memory". agnosai had to collapse every
  failure into one error variant and record the encrypted case as a deliberate
  divergence, because there was nothing to branch on. Now `ERR_INVALID_INPUT`,
  `ERR_CORRUPT_DATA`, `ERR_UNSUPPORTED_FORMAT` (multi-disk and encrypted) and `ERR_OOM`
  are distinguishable. `zip_open` still returns 0; the reason is read after, as with
  `bayan_json_last_error`.

### Performance

- **`zip_find` computes the needle's `strlen` once**, not three times per entry. Looking
  up N names in an N-member archive — the shape a name-keyed reader encourages —
  re-scanned the needle O(N²) times.

### Changed

- `ZIP_R_CTX` names the reader context size, which was a bare `alloc(40)` at its one call
  site; it is 48 now, for the allocator slot.
- The **writer's 128-byte slot map is written down** next to `ZIP_W_CTX`. Adding the
  allocator required grepping `w + N` across two files to find the one free slot, and a
  wrong guess would have silently aliased the streamed-member encoder's state.
- `zip_find`'s **first-match** contract and `zip_count`'s **absent null guard** are now
  documented as choices rather than left as omissions. Name-keyed readers elsewhere
  (Rust's `zip`, Python's `zipfile`) answer with the LAST record for a duplicated name;
  a consumer reproducing one has to walk the indices itself.

### Changed — toolchain

- **Pin 6.4.69 → 6.5.16.** No source change came with the bump itself; it was verified
  rather than assumed, and `cyrius distlib` regenerated `dist/sankoch.cyr`
  **byte-identical** under the new toolchain, so nothing downstream moved for it.
- **`cyrius.lock` is now gitignored.** sankoch has zero git deps, so a lock pins nothing
  the `cyrius = "X.Y.Z"` manifest pin does not already pin. Through 6.4.69 `cyrius deps`
  generated no lock at all; 6.5.16 locks the stdlib snapshot too, so one appears whether
  or not it says anything — 107 lines rewritten on every toolchain bump. `.gitignore`
  already carried the recipe for exactly this case as a commented line.

### Verified

- 23 suites, **4,484,562 assertions, 0 failures** (zip's own suite 135 → 253).
- `cyrius bench` runs clean; fmt / lint / doc / vet / deny clean.
- **All ten `dist/` bundles regenerated** — the umbrella plus the nine `[lib.*]`
  profiles. ⚠ A bare `cyrius distlib` writes only `dist/sankoch.cyr`; each profile needs
  its own `cyrius distlib <name>`, and skipping them ships a bundle stamped with the
  previous version and none of the fixes.

## [2.7.6] — 2026-07-26 — batch deflate/gzip: block-boundary byte duplication (silent corruption)

**Severity: High — silent data corruption.** Any input larger than `DEFLATE_BLOCK_SIZE` (1 MiB)
compressed with the BATCH API (`deflate_compress`, `deflate_compress_level`, `gzip_compress`)
produced a stream that did not decode back to the input. Reported by **stiva**, where it meant every
container image over ~1 MiB was written to disk corrupt: `stiva import` succeeded and `stiva run`
then failed with `layer unpack error`, arbitrarily far from the cause. 849 KB worked; 1.69 MB did
not. GNU `gunzip` rejected the same streams at the same offset, confirming an encoder defect rather
than a decoder disagreement.

### Fixed — encoder

- **The outer chunker discarded the per-block encoder's overshoot.** Both block encoders
  (`_deflate_compress_fixed_block`, levels 1-3; `_deflate_compress_dynamic_block`, levels 4-9)
  deliberately match against the **full** `src` rather than just their slice — back-refs spanning
  blocks is what keeps the ratio — so a match beginning just below `block_end` can extend up to
  `LZ77_MAX_MATCH` (258) bytes **past** it. `_deflate_compress_level_inner` then resumed the next
  block at `block_end` regardless, so every byte of that overshoot was encoded a **second** time:
  the stream decoded longer than the input and the gzip trailer's CRC-32 no longer matched. Both
  Huffman paths were affected, so lowering the compression level was never an escape.

  Each block encoder now publishes the offset it actually consumed (`_deflate_block_reached`) and
  the chunker resumes **there**. This is the contract the STREAMING encoder always had —
  `_denc_consume` stores the offset its LZ77 loop reached back into the encoder context, which is
  exactly why `deflate_enc_*` never had this bug.

  The fixed path's trailing lazy-match flush needed care: that match *starts* at `sp - 1`, so the
  consumed end is `sp - 1 + prev_match`, not `sp`. Getting only that case wrong would have left the
  duplication for lazy-matched input alone — the hardest variant to notice.

- **Empty final block when the overshoot reaches the end.** `BFINAL` is decided from `block_end`
  *before* the block is encoded, so a block with `block_end < src_len` (hence `BFINAL = 0`) can now
  consume through to `src_len` when the tail is shorter than a max match. Every byte is encoded but
  no block carries `BFINAL`, leaving the stream truncated from a decoder's point of view. The
  chunker now closes it with an empty final fixed block (header + EOB, ~10 bits) — legal regardless
  of the block types used above, since DEFLATE permits mixing.

### Added — tests

- `tests/tcyr/deflate_block_boundary.tcyr` — 21 assertions: byte-exact round-trip at levels 1 / 6 /
  9 over 2 MB, plus exactly-one-block, one-block-plus-short-tail (the empty-final-block path), three
  blocks, and the `gzip_compress` wrapper (which adds the CRC-32 that turned the duplication into a
  hard failure). Asserts **byte-exactness, not just length** — a length-only check would pass on a
  stream that duplicated N bytes and dropped N others.

  **Why the suite missed this:** every pre-existing deflate/gzip test used an input *smaller* than
  `DEFLATE_BLOCK_SIZE` — the largest was 80000 bytes — so the outer chunker never took a second
  iteration and the boundary was never crossed. ~160K assertions, none over 1 MiB.

  Mutation-proven: restoring `sp = block_end` turns these red with `decoded length 2000153, expected
  2000000` and first divergence at offset **1048729**, just past the boundary.

- Externally validated: a 2 MB `gzip_compress` stream is now accepted by **GNU `gunzip`** and its
  output is byte-exact against the original (previously `differ: char 1048797`).


## [2.7.5] — 2026-07-21 — zstd L9 optimal parse: hash-chain saturation cutoff (repetitive-data cliff)

2.7.4's frame-global hash chain unlocked cross-block matches but also made the chain span *all*
prior blocks, so on maximally-repetitive record data (CSV / logs, where a constant field recurs
thousands of times) the chain for that field's 4-byte hash grew to thousands of links. The L9
DP optimal parser (`_zo_lz_parse`) calls the match finder (`_zo_getmatches`) roughly **once per
input byte**, and each call walked the full `chain_max` (512 at L9) — but past the first handful,
every candidate yielded the *same* saturated match length at an ever-larger, hence strictly
*worse*, offset. That was **~2.6 s to compress a single 256 KiB record input at L9** (~100× the
L6 greedy parse), which had forced the cross-block fuzz strategy down to 3 L9 spot-checks to fit
CI's per-harness `timeout 60`.

### Changed — encoder

- **Hash-chain saturation cutoff** in the L9-optimal match finder (`_zo_getmatches`,
  `src/zstd.cyr`). The chain walk now bails after `_zo_chain_cut` (**128**) *consecutive*
  candidates fail to extend the best match — but **only once the best match is already
  substantial** (`>= _zo_chain_gate`, **32**). Any improvement resets the counter. The length
  gate is load-bearing: diverse data (text / prose / object code) climbs `best` in small steps
  and can hold a longer match deep in the chain, so the cutoff must not fire while `best` is
  short — it only trips once we hold a long match whose deeper same-length duplicates are dead
  weight. A pure depth-warmup cutoff (no length gate) was measured **10–30× worse** on object
  code; the *length*, not chain position, is what separates saturated duplicates from useful
  depth. `_zo_chain_cut = 0` restores the pre-2.7.5 exhaustive walk.

### Performance

- **L9 record data 256 KiB: 2.76 s → 1.86 s (1.48×)**; at the fuzz's 163840-byte 2-block size,
  **1.64 s → 1.11 s**. Chain-walk iterations on the 256 KiB record input drop **106.6 M → 61.8 M**.
  (The residual floor is the DP parser's ~1-call-per-byte match-finder invocation, which the
  chain cutoff cannot reduce — that would require lowering the `_zo_suff` sufficient-match
  threshold, a ratio trade-off on *all* data, so it is deliberately left alone.)
- **Ratio impact is negligible.** L9 compressed size vs the exhaustive walk, 256 KiB:
  records / mixed-English / pure-text / zeros / random / prose all **0 bytes**; real source code
  **+6 B (+0.010 %)**; a compiled binary (object code, the most search-sensitive corpus)
  **+17 B (+0.043 %)**. The 43 gated benchmark SIZE lines are unaffected — they are all L6 greedy,
  which this change does not touch. Config is one-constant-tunable toward more speed (e.g.
  `cut=64` → 1.63× at binary +0.13 %) if a consumer profile ever wants it.

### Testing

- **Cross-block L9 fuzz coverage restored: 3 → 10 calls** (`fuzz/fuzz_zstd.fcyr`, 8 salts on the
  163840-byte 2-block input + 2 full 256 KiB exact-2-block runs). The harness now runs ~14 s
  standalone (was 5 s) — a comfortable margin under the 60 s per-harness timeout.

## [2.7.4] — 2026-07-21 — zstd encoder: cross-block match window (beats `zstd -19` on records)

The zstd analogue of the 2.7.2 xz window growth. sankoch's zstd encoder emitted data in 128 KiB
blocks and parsed each block *in isolation* (per-block hash reset, block-relative positions), so
no sequence could reference a match in a prior block — the effective match window was the 128 KiB
*block*, not the chain size. On record-structured data (CSV / logs, where records recur far beyond
128 KiB) this cost ~1.7× vs `zstd -19`. 2.7.4 restructures both parses (greedy + DP-optimal) to
**frame-global coordinates** with a persistent, window-bounded hash chain, so a block's sequences
may reference matches in prior blocks. Design + adversarial review ran as a workflow first;
sweep + decision in
[`docs/benchmarks/2026-07-21-2.7.4-zstd-window.md`](docs/benchmarks/2026-07-21-2.7.4-zstd-window.md).

### Changed — encoder
- **Cross-block match window**, default **512 KiB** (`_ze_maxwin`; `_ze_prev` = 4 MiB, one-time
  encode-only). The hash chain resets once per frame (not per block); each block's parse runs on
  the global frame base + a persistent chain, snapshot/restored around each parse attempt so the
  canonical advance (`_ze_chain_fill`) is parse-independent. A block's `literal_length` stays
  block-local; the match **offset** is a global distance; match bytes clamp to the block boundary.
- **No frame-header or offset-encoding change.** The encoder already emits **single-segment
  frames** (`Window_Size == Frame_Content_Size`), so reference `zstd -d` accepts any distance up to
  the content size, and offset codes 0–31 span multi-GB. (Inputs ≥ 128 MiB trip `zstd -d`'s default
  windowLog-27 limit at header-parse time — pre-existing, orthogonal to this change; the
  decodability claim is scoped to `< 128 MiB`.)
- **The dominant lever is cross-block repcodes.** The 3 recent offsets already carried across blocks
  but were *unreachable* — the block-relative `ro <= pos` guard failed at each block's start; global
  positions unlock them (and repcodes are never window-bounded under single-segment).
- **Result** (level 9): record data **227,721 → 125,886 B (−44.7 %)** — sankoch now **beats
  `zstd -19`** (131,820 B) and beats it on a 4.3 MB record fixture (278,528 vs 312,714); source
  **149,200 → 133,590 B (−10.5 %)**. Single-block inputs (≤128 KiB, incl. the whole source/text
  corpus and the `bench` fixtures) are **byte-identical** to 2.7.3 (the global parse with
  `bstart = 0` reduces exactly to the block-relative parse) — the 43 gated wire-format SIZE lines
  are unchanged. Every stream (records / 4.3 MB records / source / large) round-trips through
  reference `zstd -d` (zstd-utils 1.5.7).
- Fixed a crash the OOM fault-injection sweep caught: on a partial alloc failure the new
  `_ze_head_save`/`_ze_prev` could be NULL while the chain ops deref'd them — added M-8 guards
  (chain ops no-op on OOM; `_ze_try_seq_block` ensures the tables before any snapshot).

### Added
- `zstd-encode-smoke.sh`: a ~840 KB (~7-block) record fixture (`bigrec`) — the reference `zstd -d`
  cross-block gate (16 cases now). `fuzz/fuzz_zstd.fcyr`: a 512 KiB multi-block cross-block
  round-trip strategy (40 cases, levels 6 + 9).

## [2.7.3] — 2026-07-21 — zstd encoder: DP optimal / 2-pass parse (levels 7–9)

The last item on the 2.7.x ladder. The zstd encoder's greedy+lazy parse leaves ratio on the
table vs zstd's optimal parse, especially on real source/binary. 2.7.3 adds a **DP optimal
parser** (a shortest-path over positions pricing literals + matches under an evolving statistics
model with per-node repcode state — mirroring `ZSTD_compressBlock_opt_generic`), gated behind
`zstd_compress_level` **7–9** so the default level 6 stays the fast greedy+lazy parse. Benchmarks
+ correctness detail:
[`docs/benchmarks/2026-07-21-2.7.3-zstd-optimal.md`](docs/benchmarks/2026-07-21-2.7.3-zstd-optimal.md).

### Added — encoder
- **DP optimal parser** (`_zo_lz_parse` + helpers in `zstd.cyr`, ~540 lines). Writes the same
  sequence output as the greedy parse, so the FSE/Huffman encoder is unchanged. This is the DP
  probe built during the 2.5.8 investigation, now integrated and hardened.
- **Ratio-monotonic via best-of**: the 2.5.8 probe was *worse than greedy on some fixtures*
  (very-regular records), which would break the `higher level ⇒ better ratio` contract. So at
  levels 7–9 the encoder runs **both** parses per block and keeps the smaller
  (`_ze_try_seq_block`, rolling back the losing parse's recent-offset advance). Levels 7–9 are a
  **strict improvement** over level 6 — never worse.
- **Result**: real-source corpus **74437 → 70785 B at level 9 (−4.9 %)**; record data is
  best-of-neutral (−0.9 %). Default level 6 is unchanged (greedy parse).

### Correctness
- The optimal parse (a DP with known-hard repcode-state / price-model edge cases) is validated
  against **reference `zstd -d`** (sankoch's own decoder is lenient): 40 adversarial real files
  across 5 distributions at level 9 all decode byte-identical; 800 sankoch round-trips at levels
  7–9, 0 failures. **Permanent coverage added**: `fuzz_zstd.fcyr` +500 optimal-parse round-trips
  (levels 7–9); `zstd-encode-smoke.sh` now reference-decodes every fixture at **both** level 6
  and level 9 (15/15).

## [2.7.2] — 2026-07-20 — xz encoder: dictionary / window growth (closes the real-source ratio gap)

2.7.1's BT4 finder narrowed the real-source *speed* gap; 2.7.2 closes the residual *ratio* gap.
sankoch was +7 % vs `xz -6` on real source, almost entirely because its 32 KB match window could
not reach cross-file matches that xz's multi-MB dictionary finds. 2.7.2 grows the xz match window
to **256 KB**.

### Changed — encoder
- **xz match window 32 KB → 256 KB**, via a new **xz-private** `XZE_WINDOW` (262144). DEFLATE's
  shared `LZ77_WINDOW` (32 KB) is **untouched** (the BT4 finder was already xz-private; proven by
  the deflate/gzip/zlib suites). The BT4 son[] grows to 2×window (8 MB, allocated lazily on first
  `xz_compress`, encode-only). `XZE_DICT_CODE` → 12 (advertises a 256 KB LZMA2 dict).
- **Decodability**: the advertised dict (256 KB) is ≥ the max emitted distance (256 KB), so
  reference `xz -d` (xz-utils 5.8.3) accepts every stream; sankoch's own decoder is dict-agnostic
  (it retains the full output as the window). Corpus / 595 KB source / text / zeros all round-trip.
- **Result**: real-source corpus **58704 → 54976 B (−6.4 %)** — the gap to `xz -6` (54856 B) closes
  from **+7.0 % to +0.2 %**. Encode speed dips ~10 % (665 vs 727 kBps corpus, deeper trees) but
  stays above 2.7.0. Repetitive data (text/zeros) unchanged. Window size vs ratio/memory swept in
  [`docs/benchmarks/2026-07-20-2.7.0-baseline.md`](docs/benchmarks/2026-07-20-2.7.0-baseline.md):
  256 KB fully closes the representative corpus at a conservative 8 MB; larger windows (512K/1M,
  for larger inputs) are a one-line constant change.

## [2.7.1] — 2026-07-20 — xz encoder: BT4 binary-tree match finder (real-source speedup)

2.7.0 closed the *repetitive-data* half of the xz-encode gap. 2.7.1 closes part of the
*real-source* half. The 2.7.0 baseline measured a source corpus at 0.6 MB/s vs `xz -6`'s 4.4 —
and profiling had blamed "the match finder" (78 %). That figure counted **operations, not time**:
the hash-chain nodes are cheap quick-rejects, so an HC4 (4-byte-hash) chain — the first attempt —
gave only +4 % while regressing repetitive −25 %. The genuine fix is **BT4**: a binary-tree match
finder that finds the longest match + every shorter length in O(match_len + tree_depth), never
re-comparing bytes across candidates (it remembers the matched prefix on each tree branch). Design
was research-backed and adversarially reviewed (three verifiers, all *sound*) before any tree code
was written; the HC4 detour and BT4 results are recorded in
[`docs/benchmarks/2026-07-20-2.7.0-baseline.md`](docs/benchmarks/2026-07-20-2.7.0-baseline.md).

### Changed — encoder
- **BT4 binary-tree match finder** (`_xze_get_matches`, `_xzbt_skip`, `_xzbt_hash4` in `xz.cyr`)
  on **xz-private** tables (65536-slot son[] tree + hash4/hash3 heads, +1.75 MiB one-time).
  DEFLATE's shared 3-byte lz77 (`_lz77_head`/`_lz77_prev`/`_lz77_insert`) is **byte-for-byte
  untouched** (proven by the deflate/gzip/zlib suites). Distances stay ≤ 32768 (65536-slot period
  + strict `delta > WINDOW` prune) so reference `xz -d` accepts every stream.
- **Result**: real-source corpus **0.60 → 0.73 MB/s (+21 %)** *and* smaller (58872 → 58704 B); the
  speed gap to `xz -6` narrows **7.1× → 5.8×**. Repetitive data (text/zeros) is unchanged — the
  greedy-covered skip range uses a **seed-only O(1) insert** (`_xzbt_skip`) instead of a full tree
  walk, so BT4's per-insert cost never touches the repetitive path. Full parity is not reached: the
  residual +7 % ratio vs `xz -6` is mostly the 32 KB window vs xz's 8 MB dictionary (a later item).
- **Dropped `lz77_init()` from the xz encode path** — BT4 is fully xz-private, so xz no longer
  allocates/clears DEFLATE's shared tables (saves a 512 KB per-encode clear). DEFLATE still inits
  them on its own path.

### Changed — toolchain
- **Toolchain pin 6.4.68 → 6.4.69** — tracks the current Cyrius snapshot (2.7.1 was built and
  tested on it). Clean rebuild + all gates green; no source/API/wire-format change from the pin
  (43 gated SIZE lines byte-identical).

## [2.7.0] — 2026-07-20 — xz encoder: optimal-parse greedy shortcut (repetitive-data speedup)

The .xz **encoder** was the largest measured performance gap in the tree. Profiling split it
into two disjoint regimes (baseline + attribution:
[`docs/benchmarks/2026-07-20-2.7.0-baseline.md`](docs/benchmarks/2026-07-20-2.7.0-baseline.md)):
on **repetitive** data (300–750× slower than `xz -6`) the cost is the windowed optimal parse
pricing a ~273-length match at every one of the 4096 window positions; on **real source** data
(7.3× slower) the HC3 hash-chain walk dominates. 2.7.0 ships the fix for the *repetitive*
regime — the bigger prize, and the one the roadmap had not named (it assumed "match finder").
The HC4 match finder for the real-data regime is scheduled as 2.7.1.

Design was research-backed and adversarially reviewed before implementation; the review caught
that a **normal-match** greedy shortcut would *regress* real-source ratio (the longest recorded
match sits at the largest distance, so greedy loses to the windowed DP when a shorter-but-nearer
match exists). The shipped shortcut is therefore **rep-only** and gated on a **saturated** rep.

### Changed — encoder speed
- **`nice_len` greedy shortcut** (`_xze_lzma2_emit`): at a window start, if a rep match saturates
  to the full match length (`XZE_NICE = XZE_MATCH_MAX = 273`), emit it as one op instead of
  running a full DP window over the covered span. A saturated rep has zero distance cost and
  maximal coverage, so it is unconditionally optimal — safe to take greedily. **Rep-only**: a
  mid-length or normal-match greedy is not ratio-safe (a full `XZE_NICE`-value sweep 64→192 all
  lost 4 bytes on real source; the saturated-rep trigger lost none).
- **Interior DP cut** (`_xze_dp_fill` now returns a cut index): when a rep at a reachable interior
  slot covers the *entire* remaining window (`crl == avail`), end the window there and let the
  next iteration's greedy take it. Gated on full-window coverage (not merely ≥ `nice_len`) because
  an interior cut forces the path through that slot — only safe when the remainder is a single
  repeated run. A cheap O(1) last-byte quick-reject keeps this check off the real-source hot path.
- **Result**: text 256K **0.15 → 44.6 MB/s (~290×)**, zeros 256K **0.07 → 31.7 MB/s (~473×)**,
  each **smaller** than before (240→216, 192→172); real-source corpus exactly neutral in both
  ratio (74132) and speed. Every stream still decodes via reference `xz -t` / `xz -dc` (xz-utils
  5.8.3); the 43 gated wire-format SIZE lines are byte-identical (xz encode is informational).

### Changed — toolchain
- **Toolchain pin 6.4.67 → 6.4.68** — tracks the current Cyrius snapshot. `cyrius deps`
  re-resolved; clean rebuild + all gates green. No stdlib API surfaced; no source/API/wire-format
  change from the pin bump itself (all 43 SIZE lines byte-identical across 6.4.67 → 6.4.68).

## [2.6.4] — 2026-07-20 — P(-1) hardening: first security audit of the ZIP surface

The scaffold-hardening pass (P(-1)) turned its first-ever adversarial audit on the ZIP
container built across 2.6.0–2.6.3 — the pre-2.6.0 pass could not have covered it because
none of that code existed yet. Full dossier: [`docs/audit/2026-07-20-zip-container.md`](docs/audit/2026-07-20-zip-container.md)
(0 HIGH · 3 MEDIUM · 1 LOW confirmed; one HIGH symlink claim rebased to LOW because the ZIP
surface is memory-only and performs zero filesystem operations, so the tar-style on-disk
traversal has no reachable analogue). Every finding was reproduced by execution and every
fix carries a verified patch. No behavioural change for any well-formed archive.

### Fixed — reader (attacker-controlled input)
- **i64 additive-overflow defeated four Zip64 bounds checks** (`_zip_le64` fields near 2⁶³).
  A guard written `field + const > len` wraps two's-complement to a negative i64 and falls
  through to a dereference at `buf + field` — proven to SIGSEGV from `zip_open` /
  `zip_extract` with 42/81/98/117-byte crafted archives. All four sites (Zip64 EOCD locator
  offset, EOCD `cd_off + cd_size`, member local-header offset, and `data + csize` in
  `_zip_prepare`) rewritten to the overflow-safe subtraction form
  (`x > len || len - x < n`). Algebraically identical for every legitimate value — no
  well-formed archive is newly rejected. `_zip_prepare` is the single choke point, so the
  fix closes STORE/DEFLATE **and** the method-12/93/95 decoders at once.

### Fixed — streaming writer
- **Abandoned DEFLATE stream leaked `_sankoch_mtx` → library-wide deadlock.** A streamed
  DEFLATE member abandoned before `deflate_enc_finish` (via `zip_writer_finish` on an open
  member, or a sticky `ERR_BUFFER_TOO_SMALL` short-circuiting `zip_enc_end`) never hit the
  sole unlock site, deadlocking the next `deflate_compress` process-wide (host builds; AGNOS
  locks are no-ops). New `_zip_abandon` funnels every abandon path through
  `deflate_enc_finish` to release the lock — a no-op for STORE and guarded against
  double-unlock.
- **`zip_add` / `zip_add_any` while a stream is open produced a silently corrupt archive.**
  The batch-add path reused the stale write cursor and emitted an overlapped local header
  returned with success codes (`unzip -t`: "overlapped components"). Both entry points now
  reject a mid-stream add with `ERR_INVALID_INPUT`.

### Fixed — writer (consumer input)
- **Member name > 65535 bytes silently truncated** the u16 name-length field into an
  unreadable archive. All three writer entry points now reject `nlen > 0xFFFF`
  (`ERR_INVALID_INPUT`); a 65535-byte name still round-trips.

### Added
- **`fuzz/fuzz_zip.fcyr`** — the previously-missing ZIP fuzz harness (six strategies:
  random, truncation prefix-sweep, corruption, hostile-field **incl. Zip64 injection**,
  writer round-trip, streaming round-trip). Auto-discovered by `cyrius fuzz` (raises the
  harness count 5 → 6) and wired into CI. Reliably SIGSEGV'd the pre-fix Zip64 path and
  goes green post-fix, so it doubles as the overflow-class regression gate.
- **`tests/tcyr/zip.tcyr`** grew to 206 assertions — deterministic hostile-archive
  regressions for the i64-overflow class (byte-built 42/98-byte archives), the streaming
  deadlock (finish-with-open + oversized-write paths), mid-stream add rejection,
  cross-entry symlink escape, and the long-name refusal.

## [2.6.3] — 2026-07-19 — ZIP: streaming write + per-entry metadata (the ZIP arc completes)

Final bite of the 2.6.x arc. ZIP gains **per-entry Unix metadata** (mode, mtime, symlinks)
for tar-parity extraction, and a **streaming writer** using general-purpose bit 3 + data
descriptors — the format's own answer for a producer that does not know a member's size or
CRC until it has seen all of it. **The ZIP container is now feature-complete against the
roadmap.**

### Added — per-entry metadata
- **`zip_entry_mode` / `zip_entry_mtime` / `zip_entry_is_symlink`** — a member's Unix mode
  (with file-type bits, like `tar_mode`), modification time in **Unix seconds**, and the
  symlink predicate. Mode is read from the external-attributes field *only when* "version
  made by" says Unix (high byte 3); a DOS/NTFS writer leaves MS-DOS attribute bits there,
  which would be nonsense as a mode, so those report 0 rather than a fabricated one.
- **`zip_add_meta` / `zip_add_any_meta`** — write a member with an explicit mode and mtime.
  A **symlink** is `S_IFLNK` in the mode with the target path as the member's content,
  matching the bsdtar/Info-ZIP convention.
- **MS-DOS ↔ Unix time conversion** (`_zip_dos_to_unix` / `_zip_unix_to_dos`) over the
  standard proleptic-Gregorian day count — integer only, no floating point. Pre-1980 and
  unset times clamp to the format's 1980-01-01 floor, and that floor stamp reads back as
  *absent* rather than as a spurious 1980 timestamp.

### Added — streaming write
- **`zip_enc_begin` / `zip_enc_write` / `zip_enc_end`**, mirroring the codec `*_enc_*`
  shape. The member is written with bit 3 set and zero sizes in the local header, followed
  by a data descriptor carrying the real CRC and sizes. DEFLATE streams through
  `deflate_enc_*`; STORE copies. Streamed and non-streamed members mix freely in one
  archive, and metadata flows through the streaming path.
- Misuse is refused rather than allowed to emit a corrupt archive: nested `begin`,
  `write`/`end` with no member open, a non-streamable method, an unsafe name, and —
  importantly — **`zip_writer_finish` while a member is still open**, which would
  otherwise leave a local header with no descriptor and no directory entry.

### Notes on reading
sankoch's reader already handled data-descriptor (bit-3) archives, because it takes member
sizes from the central directory and reads only the name/extra lengths from the local
header. 2.6.3 adds a regression fixture for it (a Python archive written to a non-seekable
sink, which is what makes Python emit descriptors) so that property is now pinned.

### Verified
- **Metadata round-trip**: sankoch writes mode `0754`, a symlink, a directory and an
  mtime; Python `zipfile` reads back `create_system=3`, modes `0o100754 / 0o120777 /
  0o40755` and the exact timestamp — and **`bsdtar` extracts it to a real filesystem as
  `-rwxr-xr--`, a genuine `lrwxrwxrwx link.txt -> f.txt` symlink, and `drwxr-xr-x`**, all
  stamped 2021-06-15 12:34:56.
- Reading bsdtar-written metadata gives an mtime of **1623760496** — matching the
  reference computation to the second.
- **Streaming**: the emitted archive carries bit 3 and the `0x08074b50` descriptor
  signature, and `unzip -t`, `bsdtar` and Python `zipfile` (`testzip()` clean) all accept
  it with content byte-identical.
- `scripts/zip-smoke.sh` grows to **13 checks**, adding metadata and data-descriptor
  fixtures, a streaming-write check, and metadata-preservation assertions across the
  read → re-pack round-trip.

### Testing
`tests/tcyr/zip.tcyr` → **20 tests / 175 assertions** (from 16 / 123): metadata
round-trip incl. the no-metadata case, exact DOS-time conversion at known instants plus
the clamping behaviour, streaming write with chunked feeds, and the streaming misuse
guards. Suite total **4,484,410 → 4,484,462 assertions** across 22 suites, 0 failures.

## [2.6.2] — 2026-07-19 — ZIP: Zip64 (read + write), and a latent name-aliasing fix

Third bite of the 2.6.x arc. ZIP now handles **Zip64** on both sides: archives with more
than 65,535 members, directories larger than 4 GB, and members whose sizes or local-header
offsets overflow their 32-bit fields.

### Added
- **Zip64 EOCD record + locator (read)** — `zip_open` looks for the locator immediately
  before the EOCD and, when present, takes the entry count, directory size and directory
  offset from the Zip64 record instead of the 16/32-bit fields. An archive whose EOCD
  count reads `0xFFFF` is no longer truncated to whatever fit the sentinel.
- **Zip64 extended-information extra field (read)** — per-member sizes and local-header
  offsets flagged with the all-ones sentinel are resolved from the header ID 0x0001
  record. The parse is driven by *which* sentinels were seen, because each field is
  present only if its base field overflowed — length alone does not tell you what is in
  the record.
- **Zip64 on write** — `zip_writer_finish` emits the Zip64 EOCD record + locator when the
  archive needs them (>65,535 members, or a directory whose size/offset overflows 32
  bits), and stamps the plain EOCD with sentinels. Per-member Zip64 extra fields are
  written in both the local and central headers when a size or offset overflows.
  `ZIP_MAX_ENTRIES` rises from 65,535 to 16,777,216 — the u16 ceiling is gone, and what
  remains is the practical limit of fitting the archive in the caller's buffer.
- Shared **`_zip_emit_local` / `_zip_record`** helpers. 2.6.1 had left local-header
  emission duplicated between `zip_add` and `zip_add_any`; Zip64 would have made that
  three copies of the layout, so both now go through one implementation.

### Fixed
- **The writer aliased caller-supplied member names instead of copying them** (latent
  since 2.6.0). The central directory is not emitted until `zip_writer_finish`, so the
  record kept a pointer into the caller's buffer. A caller that formats names into one
  reusable buffer — the natural way to add many members — silently got the **last name on
  every entry**, and the resulting archive was *clean by every external check*: valid
  CRCs, correct member count, accepted by `unzip`, `bsdtar` and Python `zipfile`. Only the
  duplicate names gave it away. Found while writing the 70,000-entry Zip64 test; names are
  now copied into the arena, and `test_zip_name_not_aliased` scribbles over the caller's
  buffer before `finish` to prove it (reverting the fix fails the test).

### Verified
- **Read**: a Python `force_zip64=True` member (sentinels + extra field on a small file)
  extracts correctly, and a real 70,000-entry Python archive — whose EOCD count is
  `0xFFFF` — reads all 70,000 members with first/middle/last extracting correctly.
- **Write**: sankoch emits a 70,000-entry archive at **6,230,098 bytes — byte-for-byte the
  size Python produces for the same content**. It carries a Zip64 EOCD record + locator,
  its plain EOCD defers with `0xFFFF`, and Python `zipfile` (70,000 unique names,
  `testzip()` clean), `bsdtar` (70,000 listed) and `unzip -t` all accept it.
- `scripts/zip-smoke.sh` grows to **10 checks**, adding both Zip64 read fixtures and a
  Zip64 write check that asserts the records are present and the EOCD defers.

### Notes
- `tests/tcyr/zip.tcyr` → 16 tests / 123 assertions. The 65,536-entry Zip64 trigger needs
  ~6 MB, which does not fit the 4 MB tcyr harness heap, so the write path is covered in
  the smoke script (standalone program, own heap) and the aliasing regression — which
  needs only five members — lives in the suite.
- Suite total **4,484,385 → 4,484,410 assertions** across 22 suites, 0 failures.
- Multi-disk/spanned archives remain a non-goal: the Zip64 record's disk fields are
  validated as zero and anything else is rejected rather than mis-read.

## [2.6.1] — 2026-07-19 — ZIP: every method sankoch owns (bzip2 / zstd / xz, both ways)

Second bite of the 2.6.x arc. ZIP's method field now carries every codec in the tree —
**12 (bzip2)**, **93 (Zstandard)**, **95 (xz)** — on read *and* write, joining 0 (store)
and 8 (DEFLATE) from 2.6.0. Method 14 (LZMA "alone" format) stays unsupported: the same
non-goal as the codec, which owns the `.xz` container, not `.lzma`.

For each of these the ZIP payload is the codec's **own standalone stream** — a `.bz2`,
`.zst` or `.xz` file body verbatim — so a member's compressed bytes can be handed straight
to the reference CLI.

### Added
- **`src/zip_methods.cyr`** (174 lines) — `zip_extract_any` / `zip_extract_any_capped`,
  `zip_add_any`, and `zip_method_supported`. Store and DEFLATE delegate back to
  `zip.cyr`, so there is exactly one implementation of each method.
- **`[lib.zipall]` distlib profile** → `dist/sankoch-zipall.cyr` (10,698 lines): ZIP with
  every method. Ten bundles total.
- Correct **version-needed** stamps per APPNOTE (4.6 for bzip2, 6.3 for zstd/xz), so a
  reference reader refuses an archive it cannot handle rather than mis-decoding it.

### Why a separate module (the profile split)
`zip.cyr` still references **only** deflate + crc32. That is what keeps CLAUDE.md's
*Modular by profile* promise — "adding a compression format never bloats consumers that
don't use it". agnosai round-trips DEFLATE members, so it keeps the lean profile:

| profile | lines | methods |
|---|---:|---|
| `[lib.zip]` (agnosai) | **4,969** | 0, 8 |
| `[lib.zipall]` | 10,698 | 0, 8, 12, 93, 95 |

The lean bundle contains **zero** bzip2/xz/zstd symbols and compiles standalone —
verified, not assumed. `zip_extract` returns `ERR_UNSUPPORTED_FORMAT` for a method
`zip.cyr` does not carry; `zip_extract_any` handles it. A function-pointer seam was
considered and rejected: `fnptr` availability in a lean profile depends on the consumer's
`[deps] stdlib` list, and it carries per-target ABI caveats — not worth it in a path that
validates untrusted archives.

### Verified — reference parity in both directions
- **sankoch writes → reference reads.** `bsdtar` (libarchive) extracts all five methods
  from one sankoch archive, every member byte-identical. Python `zipfile` confirms 0/8/12/93
  (it cannot decode 95 at all — its own limitation, which bsdtar covers).
- **reference writes → sankoch reads.** Python `zipfile` method 12 and method 93, and a
  `bsdtar --options zip:compression=xz` method-95 archive, all extract byte-identically.
- **`scripts/zip-smoke.sh` extended to 7 archive shapes**, now including an all-methods
  archive and a bsdtar-written xz archive (the only way to exercise 95 on the read side,
  since Python cannot write it). A member's method survives read → re-pack: an xz member
  goes back out as method 95 and bsdtar re-verifies it.

### Testing
`tests/tcyr/zip.tcyr` grows to **15 tests / 98 assertions** (from 11 / 59): all five
methods round-trip with their method preserved, the lean reader *refuses* the extra
methods (the contract that keeps `[lib.zip]` free of xz/bzip2/zstd), `zip_method_supported`
including method 14's rejection, and the zip-slip guard + ratio cap on the extra-method
path. Suite total **4,484,346 → 4,484,385 assertions** across 22 suites, 0 failures.

## [2.6.0] — 2026-07-19 — ZIP archive container: agnosai `.agpkg` core (store + DEFLATE, read + write)

Opens the 2.6.x ZIP arc. New `src/zip.cyr` (487 lines) — the PKZIP `.zip` container as an
in-memory reader **and** writer, scoped directly from the consumer: agnosai's
`definitions/packaging.rs` round-trips an `.agpkg` bundle (a ZIP of `manifest.json` + one
JSON per agent definition, `ZipWriter` with `CompressionMethod::Deflated` on `export()`,
`ZipArchive` on `import(&[u8])`). **This is the whole agnosai filing.** Methods 0 (store)
and 8 (DEFLATE); the other methods, zip64 and streaming follow across 2.6.1–2.6.3.

Where `tar.cyr` is a forward pull-cursor over a stream, ZIP is random-access — the End Of
Central Directory record at the tail indexes every member — so the reader is an **index**
(enumerate / find by name / extract one member), not a cursor. Both sides work over plain
byte buffers; a consumer's file I/O stays on its side.

### Added
- **`zip_open` / `zip_count` / `zip_entry_*` / `zip_find`** — parse the EOCD (scanning
  backward past a trailing comment) and the central directory into an index. Every offset
  and length is validated against the buffer before use; multi-disk (spanned) and
  encrypted archives are rejected rather than mis-read.
- **`zip_extract` / `zip_extract_capped`** — extract one member by index, store or
  DEFLATE, with the member's **CRC-32 always verified**. The capped form bounds expansion
  through the shared `ERR_RATIO_LIMIT` machinery, so agnosai's hand-rolled 1 MiB/file
  zip-bomb guard is absorbed natively. The data offset is taken from the **local** header
  (whose name/extra lengths may differ from the central directory's).
- **`zip_writer_init` / `zip_add` / `zip_writer_finish`** — emit local file headers, the
  central directory and the EOCD. DEFLATE falls back to STORE when compression would not
  shrink the member, so a pathological input cannot inflate the archive.
- **Zip-slip guards** mirroring `tar.cyr`: absolute paths, any `..` component, empty
  interior components (`a//b`), NUL/control bytes and **backslash** (Windows-produced
  separators, which a POSIX consumer joining onto a root could escape with) are refused —
  on write by `zip_add`, and on read by `zip_extract*`, so a consumer that writes by name
  is protected even if it never inspects the name itself. New shared `ERR_UNSAFE_PATH`.
- **`[lib.zip]` distlib profile** → `dist/sankoch-zip.cyr` (4,935 lines): the DEFLATE
  closure + crc32 + `zip.cyr`. Deliberately excludes `tar.cyr` and the codecs its
  `tar_open_auto` dispatches to — `zip.cyr` carries its own path guard so the profile stays
  lean, the same tradeoff `zstd.cyr` makes for its bit reader. Nine bundles total.

### Testing
- **`tests/tcyr/zip.tcyr`** — 11 test functions / 59 assertions: round-trip (store +
  DEFLATE, nested names), empty archive, empty member, `zip_find` hit/miss, all six
  zip-slip shapes, the ratio cap, CRC-32 catching a flipped **stored** byte (one that
  decodes cleanly, so the checksum path is genuinely exercised), malformed/truncated/garbage
  input, out-of-range and negative indices, undersized destination, and writer
  buffer-overrun refusal. (`tar.cyr` still has no tcyr suite — a gap the P(-1) audit
  flagged; zip does not repeat it.)
- **`scripts/zip-smoke.sh`** — reference-CLI parity, both directions, over five archive
  shapes (agnosai `.agpkg`, mixed methods, edge shapes incl. a 40-member archive and a
  5-deep nested name, incompressible payload, and an archive with a trailing comment that
  exercises the EOCD backward scan): Python `zipfile` writes → sankoch reads → sankoch
  re-packs → **`unzip -t` and Python `zipfile` accept it with every member byte-identical**.
  5/5.

### Notes
- Suite total **4,484,286 → 4,484,346 assertions** across **22** suites, 0 failures.
- Non-goals, unchanged from the roadmap: encryption (ZipCrypto is broken; AES-in-ZIP needs
  a real AES primitive sankoch deliberately doesn't carry), multi-disk/spanned archives,
  and Deflate64.

## [2.5.10] — 2026-07-19 — P(-1) hardening: the audit remainder (clears 2.6.0)

Closes the deferred half of the [2026-07-19 P(-1) audit](docs/audit/2026-07-19-pre-2.6.0.md).
2.5.9 landed the security-critical subset; this release lands the resource-exhaustion,
interop and testability cluster that was held back because it all touches `zstd.cyr`
memory lifetime and `tar_open_auto` sizing. **With this, every confirmed audit finding is
resolved and 2.6.0 (the ZIP container arc) is cleared to open.**

### Fixed — resource exhaustion

- **M-9 / M-10 — zstd leaked its working memory on every call** — the bump arena never
  frees, and both directions re-allocated per call/block: `zstd_decompress` zeroed the
  `_z_lit` guard in its per-call reset (forcing a fresh 256 KiB scratch every call) and
  rebuilt the FSE/Huffman decode tables, weight arrays and bit readers per block; the
  encoder rebuilt its FSE coding tables per block. Measured on a 200 KB JSON corpus:
  **decode 349,552 B/call, encode 90,208 B/call** — 4,000 frames ≈ 1.4 GB, reachable from
  repeated *valid* public-API calls. **Fixed by pooling**: one persistent decode-table slot
  per sequence stream (Repeat mode still returns the same pointer, so cross-block table
  reuse is unchanged — this changes lifetime, not semantics), pooled readNCount/weight
  scratch, an 8-slot round-robin for the 40-byte bit-reader structs, and four slot-indexed
  encoder coding tables (the one-time Predefined tables keep their own permanent
  allocation). **Both leaks are now 0 B/call**, and encoder output is byte-identical
  (verified against the 2.5.8/2.5.9 sizes and reference `zstd -d`).
- **M-1 — `tar_open_auto` burned ~1 GiB of arena on a hostile stream** — the retry ladder
  treated `ERR_OUTPUT_LIMIT` as growable, but that error is the codec's fixed 16 MiB
  `DECOMPRESS_MAX_OUTPUT` ceiling and is independent of `cap`, so growing could never
  change the outcome; the ladder doubled to 512 MiB anyway, re-running a full decode at
  each rung. A 51-byte bzip2 bomb consumed **1030 MB**. Now only `ERR_BUFFER_TOO_SMALL`
  retries and the ladder is clamped to `min(TAR_MAX_OUT, DECOMPRESS_MAX_OUTPUT)`:
  **1030 MB → 38 MB (−96 %)**. A forged gzip ISIZE above the ceiling is likewise rejected
  before allocating.

### Fixed — correctness / interop

- **M-2 — multi-frame `.zst` was silently truncated to the first frame** — RFC 8878 §3
  defines a `.zst` file as a *concatenation* of frames (sankoch's own gzip/xz/bzip2
  decoders already handled concatenation; zstd was the outlier, undocumented). A 3-frame
  archive returned frame 1's bytes **as success**. `zstd_decompress` now loops over frames,
  stepping over skippable frames (magic `0x184D2A5x`) by their declared length, with
  per-frame state reset (recent offsets, Huffman/FSE repeat tables) and a zero-advance
  progress guard. New `zstd_content_size` reports the **whole-stream** size — sizing a
  multi-frame archive with the first frame's `zstd_frame_content_size` is what made
  `tar_open_auto` hand back a truncated cursor. Verified byte-identical against reference
  `zstd -dc` on single-frame, multi-frame and skippable+multi-frame inputs.
- **M-4 — a valid multi-member `.tar.gz` was rejected** — `_star_gzip_isize` reads only the
  *last* member's ISIZE, so the buffer under-sized and the gzip branch (unlike xz/bzip2)
  had no retry, returning 0. The gzip branch now shares the retry loop and treats ISIZE as
  a hint. A genuine 2-member archive that `gunzip`/`tar -tf` accept now opens (41 entries;
  it returned "cannot open" before).
- **L-2 — the concatenated-gzip ratio cap wrote one byte past its ceiling** — spent
  headroom was clamped up to 1, letting the next member emit a byte beyond the cap before
  tripping. The member is now *starved* (`member_cap = 0`) and the resulting
  `ERR_BUFFER_TOO_SMALL` reported as `ERR_RATIO_LIMIT`, which makes the ceiling exact while
  still accepting a legal `[member at ceiling][empty trailing member]` stream (the naive
  "reject on zero headroom" fix breaks that case). Verified: the byte at the ceiling is no
  longer written, and the legal empty-trailing stream still decodes.
- **L-3 — batch DEFLATE stored blocks ignored the 16 MB output ceiling** the streaming path
  enforces, so batch and streaming disagreed on the `types.cyr` invariant. Guard added at
  both the dict and non-dict sites.
- **L-4 — RFC 8878 errata 7297** — 4-stream literals with `Regenerated_Size < 6` underflow
  the fourth stream's size; reference `zstd -dc` rejects them, sankoch accepted them (the
  negative count short-circuited the loop, so this was a conformance gap, not a memory-safety
  one). Now rejected, plus a defensive negative-count guard in `_z_huff_decode_stream`.
- **R-1** — a non-octal tar mode field parsed to the `-1` sentinel and was stored verbatim,
  which a consumer could hand to `chmod` as `0o7777` (setuid+setgid+sticky). Falls back to
  `0644`.

### Fixed — OOM robustness (completes M-8 / M-11)

- **M-11 + the zstd half of M-8** — every remaining unchecked allocation on the zstd decode
  and encode paths is now null-checked and propagates a clean negative error. The
  encoder's three lazy-init groups use completion-flag guards (the 2.5.9 M-8 pattern) with
  a per-call `_ze_oom` flag. Verified: decoding a valid frame under a 300–600 MB
  address-space cap returned SIGSEGV before and now returns cleanly at every pressure level.

### Testing (closes L-5 / I-1)

- **zstd, tar and stream allocations now route through the `_sankoch_alloc` fault seam**
  (74 call sites). The audit judged this non-viable because it would break `[lib.zstd]`
  self-containment — but 2.5.9 added `runtime.cyr` to that profile for the M-12 mutex, so
  the blocker is gone. Their OOM paths were previously *structurally untestable*.
- **zstd added to the OOM fault sweep** (compress + partial-OOM-then-retry), and
  `_sankoch_reset_tables()` extended to clear the zstd lazy globals and 2.5.10 pools.
  **This immediately caught a real bug**: `_ze_oom` was sticky, so one OOM would have
  poisoned every subsequent `zstd_compress` in the process. Now per-call.
- **`fuzz_xz_truncate` + an exhaustive prefix sweep** — the xz harness previously mutated
  only random bytes, byte-flips and round-trips, never truncation: the one class that
  reaches the block check field where the 2.5.9 audit found an OOB read (M-5).
- Suite total **4,484,226 → 4,484,286 assertions**, 0 failures; fuzz 5/5; all encoder
  output and SIZE lines unchanged.

## [2.5.9] — 2026-07-19 — P(-1) hardening: security remediation (first audit of the 2.4.x/2.5.x surface)

The pre-2.6.0 P(-1) scaffold-hardening pass ran the **first security audit of everything
shipped since the 2026-06-16 pre-2.4.0 audit** — `xz.cyr`, `bzip2.cyr`, `tar.cyr`, and the
zstd *encoder*, none of which had ever been audited (see
[`docs/audit/2026-07-19-pre-2.6.0.md`](docs/audit/2026-07-19-pre-2.6.0.md)). It found
**1 HIGH + 13 MEDIUM + 5 LOW** (post adversarial verification; 11 further reports were
refuted or severity-rebased). Every finding was reproduced by execution and carries a
verified fix.

This release lands the **security-critical subset** — the HIGH plus the MEDIUMs reachable
from a public API on attacker-controlled input, plus the zstd concurrency fix. The
resource-leak, interop, and zstd decode-OOM findings are scheduled for **2.5.10** (they
cluster in `zstd.cyr`'s memory-lifetime work and land together).

### Security fixes

- **H-1 (HIGH) — tar symlink-chain path traversal** (`src/tar.cyr`) — a four-entry archive
  of purely *relative* entries (`d/`, `d/up -> ..`, `esc -> d/up/..`, then `esc/pwned.txt`)
  wrote a file **outside the extraction root**, silently, with `tar_next` returning success
  for every entry. The per-entry `_star_symlink_safe` check validated each symlink target in
  isolation and could not see that an *earlier* entry had planted a symlink in a later
  entry's path prefix. GNU tar 1.35 refuses the identical bytes. **Fix**: a cross-entry
  symlink ledger — every symlink path emitted so far is recorded (64-bit FNV-1a hash of the
  canonical path, open-addressed, grows by doubling → O(n) not O(n²)), and any later entry
  written *through* or *onto* one is rejected with `TAR_ERR_UNSAFE`. Tracking *every*
  symlink (not just those with `..`/absolute targets) is what makes it sound: a symlink can
  never be planted under another symlink, so each ledger path has only real-directory
  ancestors and its literal path equals its resolved path — no aliasing hole. Verified
  against a **5,000-archive randomized differential** (261 naive-escaping archives, all
  rejected, 0 unsound) and matched to GNU tar's contract (rejects the escape chain, accepts
  a benign in-root `lib -> usr/lib` symlink). Deliberately stricter than GNU tar for the
  write-*through*-an-in-root-symlink pattern, which real tar tools never produce. The module
  docstring's "traversal safety enforced HERE, consumers inherit it for free" overclaim was
  corrected to "defence in depth; consumers should still use `openat2(RESOLVE_BENEATH)` /
  `O_NOFOLLOW`". takumi/agnova notified.
- **M-3 (MEDIUM) — tar parse-path NULL-page write** (`src/tar.cyr`) — a GNU LongLink ('L')
  entry with a >2 GiB linkname (or a PAX `path=` record) drove `alloc()` past its 2 GiB
  `ALLOC_MAX`, returning 0, and the following `memcpy` faulted on the NULL page — reachable
  via `tar_open`/`tar_next` on a memory-mapped archive. **Fix**: null-check all five
  parse-path allocations; new `TAR_ERR_OOM = 7`; `tar_next` maps a failed allocation to
  `-TAR_ERR_OOM`. Verified: a 2 GiB archive that SIGSEGV'd (rc 139) pre-fix returns a clean
  `-7`.
- **M-5 (MEDIUM) — xz check-field out-of-bounds read** (`src/xz.cyr`) — `_xz_verify_check`
  read the 4-/8-byte CRC field *before* the length guard, so a stream truncated at a block's
  check field read up to 8 bytes past the input. **Fix**: bound-check each branch before
  reading. Verified against an exhaustive truncation sweep (no crash) with reference `xz`
  round-trips still byte-exact.
- **M-6 (MEDIUM) — xz Index-record DoS hang** (`src/xz.cyr`) — a crafted 9-byte
  Number-of-Records varint (~2⁶²) spun the index loop for years while holding `_sankoch_mtx`
  (a whole-library deadlock), because the loop incremented its counter even after
  `_xz_varint` no-op-faulted at EOF, and `_xz_err` was checked only after the loop. **Fix**:
  reject a record count exceeding half the remaining bytes up front (each record needs ≥2),
  and break the instant a varint faults. Verified: a 66-byte hostile stream that hung past a
  15 s timeout (rc 124) pre-fix now returns `ERR_CORRUPT_DATA` instantly.
- **M-7 (MEDIUM) — xz `--check=sha256` silent acceptance** (`src/xz.cyr`) — sankoch carries
  no SHA-256 primitive, so sha256-checked streams were accepted with the digest skipped
  entirely; a corrupted payload decoded to wrong plaintext returned as success. **Fix
  (fail-closed)**: a sha256-checked stream now returns `ERR_UNSUPPORTED_FORMAT` rather than
  trusting unverified data. **Behaviour change** for a valid-but-rare container (sankoch's
  own encoder emits CRC-64; CRC-32/CRC-64 streams are unaffected). Verified: reference
  `xz --check=sha256` output now rejected; crc streams still decode.
- **M-8 (MEDIUM) — partial-OOM lazy-init latch → NULL write on retry** (`src/lz77.cyr`,
  `src/bzip2.cyr`, `src/xz.cyr`; also **L-1**, the bzip2 decode-table twin) — a multi-alloc
  lazy init that failed part-way left a *guard pointer* set while a sibling stayed NULL, so
  the documented reaction to `-ERR_OOM` (retry) skipped the init and wrote through the NULL.
  This is the negative answer to the audit's charter question **INFO-E** (xz/bzip2 encoder
  OOM propagation was broken). **Fix**: guard each group on a dedicated completion flag set
  only after every allocation succeeds, so a retry re-enters cleanly. `lz77_init` unlatches
  its guard on the second-alloc failure. Verified via a new partial-OOM-then-retry fault
  sweep across deflate/xz/bzip2 that SIGSEGV'd (rc 139) pre-fix and passes post-fix.
  (zstd's encoder OOM half of M-8 clusters with M-9/M-10/M-11 and is scheduled for 2.5.10.)
- **M-12 (MEDIUM) — zstd unserialized global state** (`src/zstd.cyr`) — `zstd.cyr` took no
  lock while mutating ~49 per-call globals, so concurrent callers of the public
  `zstd_compress`/`zstd_decompress` raced (measured: 20/20 concurrent runs failed — wrong
  output or SIGSEGV via an OOB write past a stale `_z_outcap`). Every other codec already
  serialized on the API lock. **Fix**: `runtime.cyr` added to the `[lib.zstd]` distlib
  profile (stays stdlib-only), the four public entries wrapped in `_sankoch_lock`/`_unlock`
  over new `_zstd_*_inner` bodies, and the `lib.cyr` format dispatch repointed at the
  inners (no recursive lock). Output is **byte-identical** — the mutex changes no encoded
  bytes (verified against the 2.5.8 sizes and reference `zstd -d`).
- **M-13 (MEDIUM) — stream unchecked allocations → NULL write** (`src/stream.cyr`) —
  `_stream_grow` copied into and published a NULL buffer when `alloc` failed, and the three
  `stream_*_init` functions stored through a NULL ctx; reachable from the public
  `stream_write`/`stream_*_init` under real memory pressure or an absurd write length. **Fix**:
  `_stream_grow` returns `-ERR_OOM` and leaves the ctx untouched; the buffered write loop
  propagates it; the init functions check every allocation. Verified: `stream_write(ctx,
  data, 1<<40)` that SIGSEGV'd (rc 139) pre-fix returns `-ERR_OOM`.

### Testing

- **OOM fault-injection sweep extended to the never-audited codecs** (INFO-E / I-1) — the
  2.3.7 sweep covered only deflate/gzip/lz4; it now covers xz and bzip2 compress, plus a new
  **partial-OOM-then-retry** phase (deflate/xz/bzip2) that exercises the M-8 latch class.
  `_sankoch_reset_tables()` was extended to reset the xz/bzip2/crc64 lazy globals it had
  omitted (without which a warmed global masked the first-call OOM site).
- Randomized **tar traversal differential** against a naive-resolution oracle (5,000
  archives, 0 unsound) backing H-1.
- Suite total **4,484,022 → 4,484,226 assertions**, 0 failures; fuzz 5/5. All output-format
  SIZE lines unchanged (the fixes touch decode-safety / OOM / lock / tar paths, never
  encoder output).

### Deferred to 2.5.10 (from the audit)

M-1 (tar retry-ladder arena DoS), M-2 (multi-frame `.zst` truncation), M-4 (multi-member
`.tar.gz` rejection), M-9 (zstd decode per-call arena leak), M-10 (zstd encoder FSE-ctable
leak), M-11 (zstd decode OOM null-checks), and the zstd-encoder half of M-8 — all cluster
in `zstd.cyr` memory-lifetime work and `tar_open_auto` sizing, and land together. Plus the
LOW/INFO items (L-2..L-5, I-1 completion). See the audit record's remediation list.

## [2.5.8] — 2026-07-19 — zstd encoder: priced parse (the last parse-quality slot)

The 2.5.8 slot was scheduled as an optimal / 2-pass parse. Diagnosis found a cheaper
answer: the residue was not missing search depth, it was the parser comparing raw match
**lengths** where it should have compared encoded **cost**. Replacing the two hardcoded
length comparisons in `_ze_lz_parse` with one integer bit-price function — plus giving the
lookahead the same repcode candidates the current position already had — closes more of
the gap than a full dynamic-programming parse did in a measured side-by-side, at a
fraction of the cost (~100 lines and **zero new allocation**, against ~400 lines and
~224 KiB of DP arrays for 251,733 B vs this release's 251,333 B).

Corpus **278,970 → 251,333 B (−9.9 %)** across seven fixtures, and **every fixture in an
eleven-fixture corpus is at or below its 2.5.7 size — no regression anywhere**, including
incompressible and already-optimal inputs. Reference `zstd -d` v1.5.7 decodes every output
byte-identically (15/15 encode-smoke cases, 1,150 fuzz iterations).

sankoch's default level now **beats `zstd -3`, zstd's own default, on every fixture**.
At 2.5.7 it still lost to `-3` on JSON-shaped records (+12 %) and ascending-integer text
(+34 %); both are now −1.6 % and −45.9 %.

### Added
- **zstd encoder: priced match selection** (2.5.8) — new `_ze_mvalue(ml, ofv)` returns the
  approximate encoded *value* of a match in bits (bytes covered × 8, minus the offset cost:
  ~0 for a repeat code, `log2(ofv) + 4` for a literal offset). It replaces both hardcoded
  length comparisons: the lazy accept test (`_ze_bestlen > blen`) and the hand-tuned
  repcode slack (`_ze_replen + 2 >= blen`, now deleted — level 1 keeps its greedy 2.5.7
  rule). The literal-length and match-length code terms are deliberately omitted; they
  appear on both sides of every comparison and cancel exactly (adding them is
  byte-identical across the whole corpus).
- **zstd encoder: repcode candidates at the lookahead position** (2.5.8) — the one-step
  lookahead now runs `_ze_rep_search` at `pos+1` as well as `_ze_find`. Previously it could
  only ever propose a fresh literal offset, which made "spend one literal, then take a
  cheap repeat" unreachable — the exact move that pays on record-structured data. This is
  the single largest real-data contributor in the release (−690 B on a 300 KB binary).
- **zstd encoder: rep0−1 probe** (2.5.8) — `_ze_rep_search` now considers a fourth
  candidate. At `literals_length == 0` the decoder resolves Offset_Value 3 to `rep0 − 1`
  (RFC 8878 *Repeat_Offset*), so that offset is also reachable by a repeat code; the
  encoder was leaving it unused.
- **zstd encoder: Huffman tree description race** (2.5.8) — for `maxsym <= 128` both the
  direct-weight and FSE-compressed weight encodings are legal, so the encoder now emits
  both and keeps the shorter. Previously FSE weights were used only above 128, where the
  direct header byte would overflow.
- **`SIZE zstd6_rec_256K` bench line + `fill_records`** (2.5.8) — a parse-quality canary.
  The three existing `zstd6_text_*` lines use a periodic filler that is one long match at
  any level, so they did not move by a single byte across either the 2.5.7 or the 2.5.8
  parse rewrite. The new line uses records whose body recurs at an offset that *drifts* by
  one per record: 7,846 → 5,278 B (−32.7 %) across this release. Informational, like the
  other encoder ratio lines.
- **Two regression tests** in `tests/tcyr/zstd_compress.tcyr` (2.5.8) —
  `test_zc_lazy_beats_greedy` asserts the lazy levels never lose to greedy level 1 on
  ascending-integer text (2.5.7 fails it: level 2 was 35,710 B against level 1's 21,337 B),
  and `test_zc_record_parse` bounds the ratio on drifting-offset records. Two new
  reference-interop fixtures (`hjsonrec`, `hasc`) in `scripts/zstd-encode-smoke.sh`.

### Fixed
- **zstd encoder: the lazy parse could make output dramatically worse** (2.5.8) — on
  regular data such as ascending decimal integers, merely enabling the one-step lookahead
  (level 1 → level 2) inflated output by **67 %** (21,337 → 35,710 B), and the repeat-code
  share of the sequence stream collapsed from 90 % to 42 %. Cause: the accept test compared
  raw lengths, so a one-byte-longer match at a fresh 16-bit offset outranked a repeat code
  and broke the repcode run that let the offset stream encode as an RLE table. The level
  ladder was non-monotonic in several places as a result. Now level 2 is 13,896 B on the
  same input — 35 % *better* than level 1, as it should be.
- **zstd encoder: a repeat code could be traded for a drifting far offset** (2.5.8) — when
  a repcode won at the current position the lookahead was skipped entirely. It now still
  looks, but a candidate at `pos+1` may only displace the repcode if it is *also* a repeat
  code. Trading a repeat for a fresh far offset is what cost real data; repeat → better
  repeat is free.

### Measured
Frame bytes at the default level. Every output decoded byte-identically by reference
`zstd -d` v1.5.7.

| fixture | raw | 2.5.7 | 2.5.8 | delta | vs `zstd -1` | vs `zstd -3` |
|---------|----:|------:|------:|------:|-------------:|-------------:|
| json records | 214,550 | 15,620 | 13,691 | **−12.4 %** | +32.8 % | −1.6 % |
| csv rows | 231,570 | 25,200 | 23,110 | **−8.3 %** | +1.1 % | −9.5 % |
| ascending ints | 108,894 | 35,825 | 14,424 | **−59.7 %** | −68.8 % | −45.9 % |
| log lines | 592,070 | 29,424 | 28,232 | **−4.1 %** | −12.5 % | −36.7 % |
| tabular records | 116,000 | 4,592 | 4,585 | −0.2 % | −10.9 % | −11.0 % |
| `src/deflate.cyr` | 101,425 | 23,037 | 22,955 | −0.4 % | −16.4 % | −11.3 % |
| `src/zstd.cyr` | 85,289 | 22,787 | 22,692 | −0.4 % | −15.3 % | −10.0 % |
| `CHANGELOG.md` | 157,199 | 56,360 | 56,152 | −0.4 % | −9.8 % | −3.9 % |
| `/bin/bash` (300 K) | 300,000 | 145,272 | 144,336 | −0.6 % | −11.6 % | −4.8 % |
| repetitive | 50,040 | 62 | 62 | — | −6.0 % | −6.0 % |
| random | 40,000 | 40,010 | 40,010 | — | +0.0 % | +0.0 % |

Encode cost 1.1–1.7× (one extra `_ze_rep_search` per lookahead). No new allocation. The
wire-format SIZE gate is unmoved: all 46 pre-existing `SIZE` lines are byte-identical.

### Deferred
- **zstd optimal / 2-pass parse** — still the right move for real data specifically (a
  verified DP probe reached −3.6 % on source/binary against this release's −0.5 %), but it
  costs ~400 lines, ~224 KiB of DP arrays and 4–74× encode time, so it does not belong in a
  point release. Re-scoped on the roadmap as a standalone arc.
- Deeper levels remain slightly non-monotonic on some inputs (csv is best at level 6, not
  9; the spread is under 2 %). That is inherent to greedy+lazy parsing and needs the DP to
  fix properly; the gross 2.5.7 inversion is gone and now has a test.

## [2.5.7] — 2026-07-18 — zstd encoder: repcode matching + adaptive FSE sequence tables

Two parse-quality items close the remaining gap to `zstd -1`/`-3`. **Repcode-aware match
finding** biases the LZ77 matcher toward recent offsets (a repeat code costs ~0 offset
bits). **Adaptive FSE sequence tables** replace the always-Predefined LL/OF/ML tables with
per-block RLE / FSE_Compressed / Predefined selection fitted to the actual histogram — the
dominant win. Together the encoder now **beats `zstd -1` by 9–16 % and `zstd -3` (the
default level) by 3–11 %** on real code / text / binary, and collapses structured/tabular
data from **+106 % → −5 %** vs `zstd -1`. Reference `zstd -d` v1.5.7 decodes every output
byte-identically (108/108 files × sizes + a 13-case smoke, across RLE/FSE/Predefined mode
mixes). The niche csv/log gap (very regular records) remains for a future optimal parse.

### Added
- **zstd encoder: adaptive FSE sequence tables** (2.5.7) — the sequences section no
  longer always uses the Predefined LL/OF/ML FSE tables. Per block, each symbol stream
  is now planned independently: **RLE mode** when the stream is a single code (1-byte
  description, 0 bitstream cost), **FSE_Compressed mode** with a table built from the
  block's actual histogram (`_ze_fse_normalize` + `_ze_fse_write_ncount`, reusing the
  literal-weight machinery) when it beats Predefined *including* its table description
  (exact size weighed via `_ze_ncount_size`), else **Predefined**. The interleaved
  backward bitstream flushes each state with its table's own accuracy log. This is the
  dominant competitiveness win: on real code/text/binary the encoder now **beats
  `zstd -1` by 9–16 % and `zstd -3` (the default) by 3–11 %** — `src/deflate.cyr`
  26,839 → 23,037 B (−16 % vs -1), CHANGELOG.md 65,410 → 55,524 (−9 %), `/bin/bash`
  162,690 → 145,272 (−11 %); structured/tabular data collapses from **+106 % → −5 %**
  vs `zstd -1`. Reference `zstd -d` (v1.5.7) decodes every output byte-identically
  (108/108 files × sizes + the 13-case smoke, incl. RLE/FSE/Predefined mode mixes). New
  `test_zc_adaptive_fse` case + a `hstruct` reference-interop case in the encode smoke.
- **zstd encoder: repcode-aware match finding** (2.5.7) — the LZ77 match finder now
  keeps a parser-local copy of the three recent offsets (`_ze_pr0/1/2`, replayed in
  sequence order to mirror `_ze_offval` / the decoder's `_z_resolve_offset`) and, at
  each position, prefers a competitive match at a recent offset — a repeat code costs
  ~0 offset bits vs up to ~16 for a literal offset. The model only steers match
  *selection*; `_ze_encode_sequences` still derives every `Offset_Value` independently,
  so a divergence costs ratio, never correctness. Reference `zstd -d` decodes every
  output byte-identically. On repeat-offset-heavy data ~52 % of sequences now encode as
  repeats (up from opportunistic-only), shrinking e.g. the 16 KB repeat-offset fixture
  5,217 → 5,146 B; never enlarges a stream. (The larger remaining structured-data gap —
  csv/tabular still 2–3× `zstd -1` — is the *sequence FSE tables*, still Predefined; an
  adaptive/`FSE_Compressed` sequence-table encoder is the next 2.5.7 item.)

## [2.5.6] — 2026-07-18 — zstd encoder competitiveness + decoder hardening

Closes the encoder-competitiveness gap opened at 2.5.5 and hardens the decoder against
hostile input. The encoder now **beats `zstd -1`** on source, binary, repetitive, and
incompressible data (FSE-compressed literal weights + repeat-offset codes + one-step lazy
parse + a 1..9 compression-level knob), trailing only on UTF-8-heavy text (+7.5 %, down
from +17 %). The decoder — fuzzed for the first time — is closed against **36 verified
out-of-bounds / DoS paths**. Every encoder output decodes byte-identical by reference
`zstd -d` v1.5.7; a 1,148-input malformed corpus that crashed/hung the decoder 25 + 133
times now runs 0 / 0. Repcode-aware matching (the remaining UTF-8-text / tabular gap) is
deferred to 2.5.7.

### Security
- **zstd decoder hardening against malformed input** (2.5.6) — the RFC-8878 decoder
  (`zstd_decompress`, shipped 2.5.0) trusted attacker-controlled length/size fields on
  the decode path and could be driven to read out of bounds, write past `dst_cap`, or
  spin/allocate unboundedly on a hostile `.zst`. An adversarial audit of every decoder
  section (verified independently) found **36 reachable issues** — 24 crashes,
  10 memory-corruption writes, 2 DoS. Root causes and fixes:
  - **Missing frame `end` bound.** The frame-header advance, 3-byte block header, and
    each block's `bsize` are now checked against `end = src + src_len` (minus a trailing
    content-checksum), so a truncated or oversized block can't push reads past the buffer.
  - **No output-capacity check until after a block was written.** Raw/RLE block copies,
    the no-sequence literal dump, per-sequence literal+match copies, and trailing
    literals now pre-check `_z_outpos + n ≤ _z_outcap`.
  - **Scratch overflows.** Raw/RLE literal `regenerated_size` (up to 20 bits) is bounded
    to the 256 KiB `_z_lit`; Huffman `Max_Number_of_Bits` and per-weight values are
    capped at 11 so the 2048-entry decode table can't overflow on build or lookup.
  - **Unbounded FSE.** `readNCount` now takes a read `limit` (bits past it read as 0, per
    spec padding) and a per-table `Accuracy_Log` cap (weights ≤6, LL/ML ≤9, OF ≤8), and
    rejects a distribution that doesn't sum to exactly `1<<log`, a symbol overshoot, or a
    truncated table — killing the 24 MB-alloc / 1 M-iteration DoS and the state-index and
    infinite-loop paths.
  - **Sequence execution.** Offset codes, LL/ML/OF symbols, match offsets
    (`mbase ≥ 0`), and the literal cursor are all range-checked before use.
  - Also fixed the same class of OOB read in `zstd_frame_content_size` (reachable from
    `tar.cyr` on a hostile archive).

  A 1,148-input malformed corpus went from **25 SIGSEGV + 133 hangs → 0/0**; a second
  1,784-input corpus of *valid* streams with byte-flips into the Huffman/FSE/sequence
  decoders is also clean. Reference `zstd -19` output (incl. a 1.2 MB binary) still
  decodes byte-identically and every round-trip test is unchanged. New
  `fuzz/fuzz_zstd.fcyr` (decode-survival + round-trip across 5 distributions +
  corruption) and a `test_zc_malformed_survive` regression case pinning the exact
  34-byte crash repro.

### Added
- **zstd encoder: compression-level knob** (2.5.6) — `zstd_compress_level(src, src_len,
  dst, dst_cap, level)` exposes a 1..9 match-finder effort dial (`zstd_set_level` maps it
  to hash-chain search depth 8→512 and lazy on/off, mirroring the DEFLATE convention);
  `zstd_compress` is now level 6 (unchanged default), and the generic
  `compress_level(FORMAT_ZSTD, …, level)` path forwards the level instead of ignoring it.
  Output is a valid frame at every level (reference `zstd -d` decodes all); ratio is
  monotonic in the level (e.g. `src/zstd.cyr`: level 1 → 26,568 B, level 6 → 23,908 B,
  level 9 → 23,803 B), trading search depth for encode speed. New `test_zc_level_knob`
  (round-trips every level; asserts level 9 ≤ level 1) and zstd SIZE lines + an encode
  throughput block in `tests/bcyr/sankoch.bcyr`.
- **zstd encoder: lazy match parse** (2.5.6) — the LZ77 match finder now uses the
  classic one-step lazy heuristic: at each position it takes the longest match, but if
  the *next* position has a strictly longer one it defers, emitting the current byte as
  a literal and taking the better match. The search/insert loops are split into
  `_ze_find` / `_ze_insert` so the lookahead doesn't perturb the hash chain, and every
  consumed position is inserted exactly once; a "nice length" cutoff (128) skips the
  second search once a match is already long, keeping throughput up on long-match runs.
  Reference `zstd -d` decodes every output byte-identically. On source/binary this now
  **beats `zstd -1`** (`src/deflate.cyr` −2 %, `src/zstd.cyr` −1 %, `/bin/bash` ~tied),
  and narrows text (CHANGELOG.md +10 %→+7 %). Ratio-for-throughput: encode is ~2× the
  greedy cost on low-redundancy input (a compression-level knob to trade this is next on
  the 2.5.6 ladder).
- **zstd encoder: repeat-offset codes** (2.5.6) — the sequence encoder now maps a
  match offset that equals a recent offset to an `Offset_Value` of 1/2/3 (offset code
  0/1/1, zero-to-one extra bits) instead of a literal `offset + 3` (offset code up to
  ~17). A forward pass over the sequences (`_ze_offval`) mirrors the decoder's
  `_z_resolve_offset` recent-offset state machine — including the `literals_length == 0`
  index shift — so encode and decode stay in lockstep; the encoder's `_ze_ro1/2/3` reset
  to `{1,4,8}` per frame and are snapshotted/rolled back so only a *committed* sequence
  block advances them across a multi-block frame. Reference `zstd -d` (v1.5.7) decodes
  every output byte-identically. Never enlarges a stream (repeat codes cost ≤ literal
  offsets); on periodic/recurring-offset data it now **beats `zstd -1`** (e.g. a period-16
  pattern: 34 B vs zstd -1's 38 B). New `test_zc_repeat_offsets` regression case.
- **zstd encoder: FSE-compressed literal weights** (2.5.6) — the Huffman literals
  block now handles wide alphabets. When the max literal symbol value exceeds 128
  the direct weight table (header byte `127 + nw`, `nw ≤ 128`) can't represent the
  tree, so the weights are themselves FSE-coded (two interleaved states, backward
  bitstream) exactly as RFC 8878 §4.2.1.1 describes — the inverse of the decoder's
  `_z_huff_tree` FSE branch. Before this, wide-alphabet literals (UTF-8 text,
  binaries — any input reaching bytes ≥ 128) fell back to *raw* (uncompressed)
  literals; now they compress. Reference `zstd -d` (v1.5.7) decodes every output
  byte-identically. Measured on full 0–255-alphabet inputs: **+8–10 % vs `zstd -1`**
  (was effectively uncompressed literals); mixed UTF-8 text (CHANGELOG.md) closes to
  **+10 %**. New `test_zc_fse_weights` tcyr case (skewed full-range distribution,
  `maxsym > 128`) and a `hwide` reference-interop case in `zstd-encode-smoke.sh`.

### Changed
- **Toolchain pin 6.4.66 → 6.4.67** (part of the in-flight 2.5.6 work) — tracks the current Cyrius
  toolchain and clears the pin-vs-`cycc` drift warning. `cyrius deps` re-resolved the stdlib
  snapshot (no stdlib API changes surfaced); all gates green on 6.4.67 — lint / fmt / vet (25 deps,
  0 untrusted, 0 missing), full tcyr suite (4,483,964 assertions) + all fuzz harnesses, the 43-line
  SIZE wire-format gate, aarch64 cross-build, and the kernel-safe tripwire. **distlib output is
  byte-identical** across 6.4.66 → 6.4.67 (no source / API / wire-format change).

## [2.5.5] — 2026-07-18 — sovereign zstd encoder

Completes the Zstandard codec: `zstd_compress` — a sovereign RFC-8878 **encoder** to match the
decode-only `zstd.cyr` that shipped at 2.5.0. Produces valid frames that reference `zstd -d` v1.5.7
decodes **byte-identical** across hundreds of fuzz cases. Wired into `compress` / `compress_level`
as `FORMAT_ZSTD`, and unblocks the ZIP method-93 write path on the 2.6.x arc.

### Added
- **`zstd_compress(src, src_len, dst, dst_cap)`** — the full encode pipeline, built over the 2.5.5
  arc as verified bites:
  - **Frame + block framing** — single_segment frames, Raw / RLE / Compressed blocks, 128 KiB
    block chunking, frame-content-size flag arithmetic mirrored from the decoder.
  - **Huffman literals** — length-limited (≤ 11-bit) canonical codes whose assignment matches the
    decoder's `_z_huff_build`; direct weight table; single-stream (≤ 1023 B) and 4-stream (jump
    table) backward bitstreams; a size pre-estimate to skip non-beneficial blocks.
  - **LZ77 sequences** — a self-contained greedy hash-chain match finder (depth 128 + `best_len`
    quick-reject; `[lib.zstd]` can't pull in `lz77.cyr`) → LL/OF/ML sequences.
  - **FSE sequences** — FSE *encoding* tables (`FSE_buildCTable` shape, reusing the decoder's symbol
    spread) for LL/OF/ML in Predefined mode; the 3 interleaved states encoded **backward** (order
    derived by reversing the decoder's read order); Huffman-coded literals inside the sequences
    block. Lock-free + self-contained (no runtime/mutex dep), so the `[lib.zstd]` profile stays a
    closed closure.
- **Coverage**: `tests/tcyr/zstd_compress.tcyr` (16 round-trip tests, CI-gated — store / RLE /
  single- & 4-stream Huffman / length-limiter / LZ77+FSE sequences / wide-alphabet fallback) +
  `programs/zstd_encode_smoke.cyr` + `scripts/zstd-encode-smoke.sh` (reference `zstd -d` interop).

### Notes
- **Compression is within ~2–17 % of `zstd -1`** at this cut (within +2.4 % on ASCII source; it
  *beats* `zstd -1` on highly repetitive data and incompressible data). Ratios:
  [`docs/benchmarks/2026-07-18-2.5.5-zstd-encode.md`](docs/benchmarks/2026-07-18-2.5.5-zstd-encode.md).
  The remaining gap is FSE-compressed literal weights for wide/UTF-8/binary alphabets (which still
  store literals raw), repeat-offset codes, and a lazy parse — the **2.5.6** follow-on.
- Three spec bugs were caught **by reference `zstd -d`** during development — each a case where
  sankoch's own decoder was lenient enough to round-trip an invalid stream: a Huffman length-limiter
  overshoot (fixed with the exact zlib `gen_bitlen` repair), the direct-weight header-byte overflow
  for `maxsym > 128`, and a null-scratch SIGSEGV. Reference-CLI parity remains load-bearing (the
  1.6.1 xxHash32 lesson).

## [2.5.4] — 2026-07-18 — xz / bzip2 encoder throughput

Pure speed work on the two slow encoders — **output byte-identical**. Every codec's compressed
bytes are unchanged (xz stays within its ratio band; bzip2 stays byte-identical to `bzip2 -9`), so
the 43-line SIZE wire-format gate is untouched and no decode path is affected.

### Changed
- **xz optimal-parse encoder — ~5× faster on text, ~2.5× on repetitive input** (4 KB text
  119.4M → 24.0M ns/op; zeros 135.6M → 54.3M). The block-DP `_xze_dp_fill` did O(n × MATCH_MAX)
  work on inputs with long matches. Three output-preserving changes: (1) **hoisted the
  `_xze_price_dist` recompute** out of the normal-match length loop — the distance price depends on
  length only via `len_state = min(len-2, 3)`, so it has ≤ 3 distinct values per match but was
  recomputed once per length; (2) **inlined `_xze_relax`** at the two hot length loops with the
  loop-invariant state/rep-set/kind/dist args hoisted, so the common non-improving case is a
  load+compare not a 10-arg call; (3) a **match-finder `best` pre-check** in `_xze_get_matches`
  that skips the full byte-scan of candidates that cannot beat the current best. Random input is
  unaffected (its match loops rarely run).
- **bzip2 encoder — ~5% faster on random** (4 KB rand 3.65M → 3.45M ns/op). Two output-preserving
  changes: **`% n` → conditional subtraction** in the BWT prefix-doubling sort (`_bze_csort` +
  rank reassignment + last-column build), and a **scalarized 6-group cost accumulator** in
  `_bze_send_mtf` (the hot random-case Huffman-group loop). The random worst case is MTF/Huffman-
  bound, not BWT-bound, so the sort's modulo removal is the minor of the two.

### Notes
- Verified output-identical by a 40-input fingerprint battery (compressed length + CRC-32 unchanged
  across xz + bzip2 × 4 sizes × 5 input shapes), the full tcyr round-trip suite (4,483,866
  assertions), and the `fuzz_xz` / `fuzz_bzip2` encode→decode harnesses. Before/after numbers:
  [`docs/benchmarks/2026-07-18-2.5.4-encoder-throughput.md`](docs/benchmarks/2026-07-18-2.5.4-encoder-throughput.md).

## [2.5.3] — 2026-07-18 — xz / bzip2 ratio cap

Extends the DEFLATE-family decompression-bomb defense to the two remaining batch decoders, so a
consumer can inflate untrusted `.xz` / `.bz2` under the same relative-expansion bound the DEFLATE
family already enforces. No wire-format change — decode of legitimate streams is byte-identical
and unaffected (the 43-line SIZE gate is untouched).

### Added
- **`xz_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio)`** and
  **`bzip2_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio)`** — reject a stream
  whose output exceeds `max_ratio * src_len` with `ERR_RATIO_LIMIT`, checked **incrementally during
  decode** (xz at the `_xz_put` / `_xz_copy_match` output chokepoints; bzip2 at the RLE1 run-emit)
  before the bomb materialises. The 16 MB `DECOMPRESS_MAX_OUTPUT` ceiling and the caller's `dst_cap`
  remain the hard backstops; this adds a tunable *relative* bound. **Batch-only** — neither codec
  has a streaming decode path. The bzip2 cap is **cumulative across concatenated `.bz2` streams**
  (output position persists). `max_ratio < 1` (or negative `src_len` / `dst_cap`) →
  `ERR_INVALID_INPUT`.
- **Test + fuzz coverage**: 10 new `ratio_cap.tcyr` tests (bomb-rejected / generous-passes /
  boundary-crossover / uncapped-equivalence / arg-validation, × xz × bzip2) and a ratio-cap fuzz
  strategy in `fuzz_xz` / `fuzz_bzip2` (100 iterations each — a capped decode must return either
  `ERR_RATIO_LIMIT` or the *exact* uncapped output, never a partial or altered decode).

### Notes
- xz and bzip2 each carry a local `_xz_ratio_ceiling` / `_bz2_ratio_ceiling` (a copy of deflate's
  overflow-safe `min(src_len * max_ratio, 16 MB)` math) rather than calling deflate's, so the
  `[lib.xz]` / `[lib.bzip2]` distlib profiles stay self-contained closures — neither module may
  reference `deflate.cyr`.
- Closes the last open **INFO-F** item (the ratio cap previously covered the DEFLATE family only).

## [2.5.2] — 2026-07-18 — toolchain pin refresh (Cyrius 6.4.66)

Maintenance release: tracks the current Cyrius toolchain. **No source, API, or wire-format
changes** — every codec's output is byte-identical to 2.5.1, and the 43-line SIZE wire-format
gate is unchanged.

### Changed
- **Toolchain pin 6.4.43 → 6.4.66** (latest), so the bundle folds cleanly into the current
  Cyrius stdlib and clears the pin-vs-`cycc` drift warning. `cyrius deps` re-resolved the
  stdlib snapshot (`syscalls` / `string` / `alloc` / `fmt` / `vec` / `fnptr` / `thread` /
  `assert`) — no stdlib API changes surfaced. All gates green on 6.4.66: `lint` / `fmt` /
  `vet` (25 deps, 0 untrusted, 0 missing) clean; all tcyr suites (234 functions, 4,483,834
  assertions) and all fuzz harnesses (3,929 iterations) pass; the aarch64 cross-build and the
  kernel-safe tripwire (`programs/core_smoke.cyr`) hold.
- Regenerated the committed distlib bundles (`dist/sankoch.cyr`, `dist/sankoch-core.cyr`,
  `dist/sankoch-zlib.cyr`) — version-header line only; module content byte-identical.

## [2.5.1] — 2026-07-10 — per-codec distlib profiles

Organizes the distribution bundles by codec, so a consumer that needs only one archive envelope
pulls just that codec's closure instead of the whole compression library. No source/API changes.

### Added
- **Per-codec decode distlib profiles** in `cyrius.cyml` — `cyrius distlib <name>` →
  `dist/sankoch-<name>.cyr`:
  - **`[lib.zstd]`** — the RFC-8878 zstd decoder, fully self-contained (own bit reader / FSE /
    Huffman; no checksum/deflate/runtime). **782 lines vs the full bundle's ~11.4k** — the profile
    the installer path (agnova `base-system.tar.zst`) and takumi's zstd source tarballs want.
  - **`[lib.bzip2]`** (~2.0k), **`[lib.xz]`** (~2.7k), **`[lib.gzip]`** (~5.1k) — each codec's
    validated dependency closure.
  - **`[lib.tar]`** (~9.3k) — the sovereign tar cursor + every envelope its `tar_open_auto`
    dispatches to (gzip/xz/bzip2/zstd); the "extract any tarball" profile.
  Each closure was verified by compiling `<modules>` + the codec entry with no undefined sankoch
  symbols, and each generated bundle consumer-compiles against its `.deps` stdlib manifest.
- CI now regenerates + drift-checks **every** profile (previously only full + core); the release
  workflow ships each `dist/sankoch-<name>.cyr` as a tagged artifact.

## [2.5.0] — 2026-07-10 — sovereign zstd decode + a shared tar cursor

The compression library grows an **archive layer** (tar) and its last missing **codec** (zstd
decode), so the AGNOS ecosystem has one canonical, sovereign path for `.tar` / `.tar.gz` /
`.tar.xz` / `.tar.bz2` / `.tar.zst` — no `tar`/`gunzip`/`zstd` shell-outs anywhere.

### Added
- **`zstd.cyr` — sovereign Zstandard decoder** (RFC 8878, decode-only): `zstd_decompress(src,
  src_len, dst, dst_cap)` + `zstd_frame_content_size`. Frame/header parse, Raw/RLE/Compressed
  blocks, Raw/RLE/Compressed/Treeless literals (Huffman, 1- and 4-stream, FSE-compressed + direct
  weights), sequences (Predefined/RLE/FSE/Repeat for LL/OF/ML), the 3 recent (repeat) offsets, and
  overlap-safe match copy. No dictionary; content checksum parsed but not verified. Wired into
  `decompress` / `detect_format` as `FORMAT_ZSTD`. **Validated byte-identical against reference
  `zstd` v1.5.7** across text / random / repetitive / multi-block inputs × levels 1/3/9/19 ×
  checksum on/off — 40/40 (`programs/zstd_smoke.cyr`, `scripts/zstd-smoke.sh`). The predefined FSE
  tables + LL/ML/OF baseline tables were transcribed from the canonical format doc; the FSE
  distribution reader uses the canonical threshold-halving algorithm, and the FSE symbol count is
  bounded by exact stream exhaustion (the backward reader tracks consumed vs. useful bits).
- **`tar.cyr` — sovereign tar (POSIX ustar + pre-POSIX v7) reader** with a sink-agnostic pull
  cursor (`tar_open` / `tar_open_auto` / `tar_next` + `tar_kind`/`tar_path`/`tar_mode`/`tar_mtime`/
  `tar_size`/`tar_data`/`tar_link`). Lifted from takumi's proven `extract_archive` and made
  reusable so every consumer supplies its own write sink (takumi → filesystem, agnova → ext2).
  Handles header-checksum validation, PAX (`x`/`g`) + GNU (`L`/`K`) long names, the ustar prefix
  field, and path/symlink **traversal-safety** guards (enforced in-library — no `..`, no absolute
  paths, no control bytes; relative-symlink escape rejected). `tar_open_auto` sniffs the envelope
  and inflates in RAM via the gzip / xz / bzip2 / **zstd** decoders. Absolute-symlink policy is left
  to the consumer (source-tree extractors reject; rootfs writers keep). Validated across all five
  envelopes by `programs/tar_smoke.cyr` + `scripts/tar-smoke.sh` (byte-identical, symlinks preserved).

### Changed
- **Toolchain pin 6.3.18 → 6.4.43** (latest), so the bundle folds cleanly into the current Cyrius
  stdlib. All existing module tests remain green (millions of assertions).

## [2.4.9] — 2026-07-03

### Added
- **`[lib.zlib]` distlib profile → `dist/sankoch-zlib.cyr`** (`cyrius distlib zlib`). A DEFLATE/zlib-only
  bundle — just `zlib_compress` / `zlib_decompress` and their closure (types, checksum, bit I/O, huffman,
  lz77, deflate) — dropping the LZ4 / gzip / xz / bzip2 / streaming codecs. **53 initialised globals vs the
  full bundle's 175**, so a consumer that only inflates/deflates zlib streams (git objects: sit's read path,
  thoth's git producer) stays well under a downstream's `max 1024 initialised globals` compile budget while
  tracking the current sankoch, instead of pinning an old lean release. No new API — same `zlib_*` surface.

### Changed
- **Extracted the shared runtime seam into `src/runtime.cyr`** (`_sankoch_lock` / `_sankoch_unlock` /
  `_sankoch_alloc` + the fault-injection counter), out of `src/lib.cyr`. `lib.cyr` keeps the format-dispatch
  public API (`compress` / `decompress` / `detect_format`) and `_sankoch_reset_tables` (which references every
  codec's lazy globals, incl. `_lz4_htab` — hence not includable by a single-codec profile). This lets a lean
  profile pull the alloc/lock helpers its codec needs without dragging in the whole codec registry. Internal
  only — the full `[lib]` still includes both, so `dist/sankoch.cyr` is byte-equivalent in behavior. **No API
  change.**

### Notes
- 19/19 tcyr suites green (the runtime extraction is transparent to every codec). All three profiles
  (`[lib]` full / `[lib.zlib]` / `[lib.core]`) regenerated at 2.4.9; full bundle globals unchanged (175),
  new zlib profile 53. `[lib.core]` (pure LZ4 decode, kernel-safe) unaffected.

## [2.4.8] — 2026-07-01

### Fixed
- **Harness-wide undersized-array stack-smash sweep (SIGSEGV) under cyrius 6.3.13+ stack-allocated
  locals.** Eleven `var X[N]` array locals across the test **and fuzz** harnesses were the daimon
  footgun — declared as a **byte** count `[N]` but written as `N` i64 **slots** (`store64(&X + i*8)`),
  so each wrote `8×N` bytes into an `N`-byte (8-byte-rounded) slot. Benign while array locals lived in
  shared `.bss`; **frame-corrupting since cyrius 6.3.13** moved function-local arrays to the stack.
  `fuzz/fuzz_deflate.fcyr` was the one that actually SIGSEGV'd CI (`timeout … dumped core`); the others
  survived on frame-layout luck. All fixed to the element-typed slot spelling `var X: i64[N]`:
  - `fuzz/fuzz_deflate.fcyr` (7): `sizes[8]`, `stream_sizes[6]`, `levels[4]`, `sm_sizes[4]`,
    `sm_levels[3]`, `tree_entries[11]`, `skewed_sizes[5]`.
  - `fuzz/fuzz_lz4.fcyr` (1): `sizes[10]`.
  - `tests/tcyr/zlib_compress.tcyr` (1): `chunks[4]` (the 80 K streamed round-trip — first found).
  - `tests/tcyr/deflate_compress.tcyr` (2): `chunks[6]`, `levels[4]` (latent — passed by luck).
  - `tests/tcyr/git_object.tcyr` (1): `seeds[5]` (latent — passed by luck).
  The **library is unaffected** — a full compress-path array audit (zlib / deflate / huffman /
  bitwriter / lz77 / stream / checksum, adversarially verified) found every `var X[N]` correctly
  sized; every overrun was in a harness. **`cyrius test` (20/0) AND `cyrius fuzz` (4/0)** now pass on
  cycc 6.3.x (both were verified this time — the fuzz suite is the one that surfaced the CI crash).

### Changed
- **Pinned `cyrius = "6.3.18"`** (was 6.2.44) so CI validates against the current toolchain and the
  stack-locals drift cannot recur silently.

## [2.4.7] — 2026-06-30

### Fixed
- **bzip2 — two undersized array locals stack-smashed under cyrius 6.3.13+ stack-allocated locals.**
  `_bz_decode_block`'s MTF-undo `var pos[6]` (6 BYTES → one 8-byte slot) was written up to **48 bytes**
  (`store64(&pos + i*8)`, `i < n_groups ≤ 6`); `_bze_emit_block`'s symbol map `var present[16]` (16 bytes →
  two slots) was written **128 bytes** (`store64(&present + i*8)`, `i < 16`). Both were the daimon footgun
  (author meant i64 **slots**, declared **bytes**) — benign while array locals lived in shared `.bss`,
  **frame-corrupting since cyrius 6.3.13** moved function-local arrays to the stack. Sized to `[48]` / `[128]`.
  Surfaced by the AGNOS base-stack migration; caught by cyrius's v6.3.18 undersized-array audit. bzip2
  compress↔decompress roundtrips unchanged (all tests pass).

## [2.4.6] — 2026-06-25

**Streaming ratio cap (`*_dec_init_capped`).** Extends the 2.4.5 batch
zip-bomb defense to the incremental decode path, so a consumer that
stream-inflates untrusted objects (sit, on large wire objects) gets the
same ratio guarantee on `*_dec_init`/`write`/`finish` as on the one-shot
API.

### Added

- **`zlib_dec_init_capped(dst, dst_cap, expected_src_len, max_ratio)`**
  \+ `deflate_dec_init_capped` \+ `gzip_dec_init_capped`. The ceiling
  (`_deflate_ratio_ceiling(expected_src_len, max_ratio)`, shared with the
  batch path) is fixed at init and stored in the decoder ctx; the three
  streaming emit sites (stored / literal / match) reject with
  `ERR_RATIO_LIMIT` the moment cumulative output crosses it — checked
  incrementally across `dec_write` calls, so a bomb is poisoned
  mid-stream, not at the end. `expected_src_len` is the total compressed
  size the caller intends to feed (git object sizes are known up front).
  gzip enforces the cap **cumulatively across concatenated members** (dp
  and the ceiling both persist over `deflate_dec_reset`). The cap is a
  short-circuit compare gated on a `0` sentinel, so the uncapped
  streaming path is **byte-identical**. `max_ratio < 1` (or negative
  `expected_src_len`) → init returns `0`, no mutex taken. No preset-dict
  variant (capped streams are dict-less).

### Tests / fuzz

- [`tests/tcyr/ratio_cap.tcyr`](tests/tcyr/ratio_cap.tcyr): +6 streaming
  tests (30 assertions) — zlib bomb poisoned, generous round-trip,
  byte-at-a-time mid-stream rejection, raw-deflate cap, gzip cumulative
  across members, capped-init arg validation (incl. `expected_src_len == 0`
  rejection — a 0 would alias the uncapped sentinel). Suite now 16 tests /
  66 assertions.
- [`fuzz/fuzz_deflate.fcyr`](fuzz/fuzz_deflate.fcyr): +340 iterations
  (240 streaming generous-round-trip / tight-cap-trip + 100 streaming
  malformed-survival; `finish` always called so the mutex is released).

### Notes

- Decoder ctx grew one slot (`DDEC_CTX_SIZE` 176 → 184) for the cap
  ceiling; `deflate_dec_init` zeroes it so every existing init path stays
  uncapped (byte-identical). xz / bzip2 streaming decode remain uncapped
  (INFO-F).

## [2.4.5] — 2026-06-25

**Ratio-capped decompression (`*_with_ratio_cap`) + toolchain → 6.2.44.**
Defense-in-depth against decompression bombs for untrusted-input
consumers — sit inflates wire objects on fetch / clone / fsck. The
existing guards bound only *absolute* output (`DECOMPRESS_MAX_OUTPUT` =
16 MB plus the caller's `dst_cap`), so a crafted stream that stays under
16 MB but expands at a huge ratio (e.g. 4 KB → 15 MB, ~3800:1) slipped
through both. The new variants reject by *expansion ratio*, checked
incrementally during inflate. Closes the roadmap `sit` backlog item.

### Added

- **`zlib_decompress_with_ratio_cap(src, src_len, dst, dst_cap, max_ratio)`**
  \+ `deflate_decompress_with_ratio_cap` \+ `gzip_decompress_with_ratio_cap`.
  `max_ratio` is an integer output:input multiplier; the stream is
  rejected with the new **`ERR_RATIO_LIMIT` (11)** as soon as running
  output exceeds `max_ratio * src_len`, caught mid-inflate inside
  `_deflate_decode_block` (the expanding path) — and the stored-block
  arms test the same ceiling, so the cumulative output bound is **exact**
  (output never exceeds `max_ratio * src_len`, even for a mixed
  compressed+stored stream). Every check is gated on a `0` sentinel, so
  the uncapped path stays **byte-identical**. The 16 MB ceiling and
  `dst_cap` remain the hard backstops; this adds the tunable *relative*
  bound. gzip enforces the cap cumulatively across concatenated members.
  `max_ratio < 1` (or negative `src_len`) → `ERR_INVALID_INPUT`.

### Changed

- **Toolchain pin → `6.2.44`** (`cyrius.cyml [package].cyrius`, was
  6.2.15). `cyrius deps` re-resolved; build / full test suite / lint /
  fmt / vet all clean on the new toolchain; the wire-format SIZE gate is
  unchanged at 43 lines.

### Tests / fuzz / bench

- New suite [`tests/tcyr/ratio_cap.tcyr`](tests/tcyr/ratio_cap.tcyr)
  (10 tests, 36 assertions): bomb rejection (`ERR_RATIO_LIMIT`),
  generous-cap byte-exact round-trip, the exact crossover boundary
  derived from the measured compressed size, a hand-built stored-block
  stream through the stored arm, low-ratio data not false-tripped,
  capped/uncapped equivalence, the cumulative gzip-member cap, and
  argument validation.
- [`fuzz/fuzz_deflate.fcyr`](fuzz/fuzz_deflate.fcyr): +340 iterations
  (240 generous-cap round-trip / invalid-arg / run-bomb-rejection + 100
  malformed-survival across all three capped decoders).
- `bench`: an informational ratio-cap section (a 4 KB zeros bomb rejected
  at 2:1, accepted at 100000:1) — outside the SIZE gate.

### Notes

- Scope is the DEFLATE family (zlib / deflate / gzip) — the formats sit
  decompresses. xz / bzip2 decode funnel through analogous chokepoints
  (`_xz_put` / `_xz_copy_match`, the bzip2 RLE1 run-emit) and could take
  the same cap in a later cut; not wired this release.

## [2.4.4] — 2026-06-18

**AGNOS-compatible lock primitives.** `_sankoch_lock` / `_sankoch_unlock`
now no-op under `CYRIUS_TARGET_AGNOS`. AGNOS userland is single-threaded, so
the public-API mutex is unnecessary there; no-op'ing it means sankoch no longer
references `mutex_*` on agnos, so it builds `--agnos` with no thread/mutex
dependency even for a consumer that doesn't pull `thread.cyr`. (cyrius's
`thread.cyr` already self-guards agnos as of v6.2.3 — routing to
`thread_agnos.cyr`'s no-op mutexes — so this is the sankoch-layer counterpart
that makes sankoch self-sufficient, not a crash fix.) Host/Linux/macOS/Windows
behaviour is byte-identical — the lock is unchanged off agnos. Surfaced by kii
(PNG IDAT inflate), the first agnos consumer of sankoch. See the cyrius issue
`2026-06-12-sankoch-locks-not-agnos-compatible.md`.

## [2.4.3] — 2026-06-17

**bzip2 encode (`bzip2_compress` + `compress(FORMAT_BZIP2, …)`).** Closes
the bzip2 codec — sankoch now emits `.bz2` that `bzip2 -d` decodes and
our own `bzip2_decompress` round-trips. On the validation corpus the
output is **byte-identical to `bzip2 -9`**. Zero new dependencies.

### Added

- **`bzip2_compress(src, src_len, dst, dst_cap)`** (level 9) +
  `compress(FORMAT_BZIP2, …)` (the level 1–9 maps to the 100–900 KB block
  size). Encoder appended to [`src/bzip2.cyr`](src/bzip2.cyr) (~740
  lines): RLE1 → **forward BWT block-sort** (prefix-doubling suffix sort,
  counting-sort rounds, O(n log n)) → MTF + RLE2 → **multi-table Huffman**
  (libbzip2 `sendMTFValues`: 2–6 tables, 4 refinement passes, per-50-symbol
  group selectors, length-limited code construction capped at 20) →
  MSB-first bit packing → `.bz2` container (`BZh` header, per-block magic
  / CRC-32-BZIP2 / origPtr / symbol map, EOS magic + combined CRC).
  Multi-block by level.

### Tests / fuzz / bench

- New suite [`tests/tcyr/bzip2_compress.tcyr`](tests/tcyr/bzip2_compress.tcyr)
  (9 tests: empty / small / all-same / periodic / text / RLE-runs /
  pseudo-random / ~120 KB / public-API path) — our encode → our decode,
  byte-for-byte.
- [`fuzz/fuzz_bzip2.fcyr`](fuzz/fuzz_bzip2.fcyr): +300 encode→decode
  round-trip iterations (random / periodic / mostly-constant shapes).
- `bench`: a bzip2 compress/decompress section + a ratio line
  (informational — not in the SIZE gate).

### Conformance / ratio

- `bzip2 -d` decodes every fixture we emit; our own `bzip2_decompress`
  round-trips. Validated out-of-band across 0–1.2 MB (multi-block),
  random/zero/text/sequential/RLE-heavy content. **Byte-identical to
  `bzip2 -9`** on the corpus (faithful BWT + `sendMTFValues` port), so
  ratio is at parity.

### Notes

- The BWT block-sort dominates encode time (~0.7 ms/KB); fine for the
  archival/one-shot use this targets. The wire-format SIZE gate is
  unchanged at 43 lines (bzip2 encode is not gated).

**bzip2 decode (`bzip2_decompress` + `FORMAT_BZIP2`) — decode only.**
Rounds out the source-tarball codecs alongside the 2.4.0 xz decode path:
sankoch now extracts `.bz2` / `.tar.bz2`. From-scratch BWT-based decoder,
zero new dependencies.

### Added

- **`bzip2_decompress(src, src_len, dst, dst_cap)`** + `FORMAT_BZIP2`
  (= 7), wired into `decompress()` and `detect_format()` (magic `BZh` +
  level digit). New module [`src/bzip2.cyr`](src/bzip2.cyr) (~500 lines):
  MSB-first bit reader → Huffman decode (canonical, up to 6 tables, 50-
  symbol group selectors) → MTF + RLE2 inverse → **inverse BWT**
  (cumulative-count transform vector walked from the origin pointer) →
  RLE1 inverse, fused with the BWT walk. Per-block and combined-stream
  **CRC-32/BZIP2** validated. **Concatenated streams** (e.g. pbzip2
  output) decode; trailing data after a complete stream stops cleanly.
  Randomized blocks (extinct pre-0.9.5 feature) are rejected as
  unsupported.
- **CRC-32/BZIP2** (poly 0x04C11DB7, **non-reflected** — distinct from
  the reflected RFC-1952 CRC-32) in
  [`src/checksum.cyr`](src/checksum.cyr): `crc32_bzip2` + table init.
  Validated against the canonical `0xFC891918` check value for
  `"123456789"`.

### Tests / fuzz

- New suite [`tests/tcyr/bzip2_decompress.tcyr`](tests/tcyr/bzip2_decompress.tcyr)
  (8 tests: small/repetitive/text-multitable/empty/RLE1-runs/binary +
  corruption + public-API path) — real `bzip2` fixtures, decoded to the
  original byte-for-byte. CRC-32/BZIP2 test added to `checksum.tcyr`.
- New fuzz harness [`fuzz/fuzz_bzip2.fcyr`](fuzz/fuzz_bzip2.fcyr): 300
  random-input + 200 corruption iterations — never crash on hostile input.
- Out-of-band: 100+ `bzip2`-vs-sankoch round-trips across sizes 0–1.5 MB
  (multi-block), random/zero/text/sequential/RLE-heavy content, levels
  1–9; concatenated streams; a real multi-file `.tar.bz2`.

### Changed

- **Test suite split** (no source/behavior change; landed post-2.4.1).
  The monolithic `tests/tcyr/sankoch.tcyr` (~6,200 lines) was split by
  **codec × direction** into focused suites sharing
  `tests/tcyr/_harness.tcyr` (includes + 4 MB heap setup + cross-cutting
  helpers). The CI Test step auto-discovers every suite (skipping
  `_`-prefixed includes), so new suites (like `bzip2_decompress`) need no
  workflow edits. `git_object.tcyr` is unchanged.

## [2.4.1] — 2026-06-16

**xz / LZMA encode (`xz_compress` + `compress(FORMAT_XZ, …)`).** Closes
the xz codec — sankoch now emits valid `.xz` that `xz -d` decodes and our
own `xz_decompress` round-trips. From-scratch LZMA encoder with an
**optimal (price-table) parse**; zero new dependencies. Encode side lands
in [`src/xz.cyr`](src/xz.cyr) reusing the existing `lz77.cyr` match finder.

### Added

- **`xz_compress(src, src_len, dst, dst_cap)`** + `compress(FORMAT_XZ, …)`
  (the level argument is accepted but ignored — fixed lc=3/lp=0/pb=2 +
  optimal parse). Produces a complete `.xz` stream: header / single block
  (LZMA2 filter) / index / footer, all CRC-32 fields plus a **CRC-64**
  check over the uncompressed data (matching `xz`'s default).
- **LZMA range encoder** — carry-propagating `ShiftLow`, `encode_bit`
  (with the prob update), `encode_direct`, bit-tree / reverse-bit-tree
  encoders, 5-byte flush. Verified bit-exact against the 2.4.0 decoder.
- **Optimal parse** — a bounded forward DP (window `XZE_OPT_W`) minimizing
  the modeled bit-price of literal / normal-match / rep-match / short-rep
  moves, with rep-distance history tracked per path. Prices from a
  `ProbPrices` table (LzmaEnc-style) read against the live model; a
  per-window length-price cache keeps the hot loops O(1).
- **LZMA2 framing** — chunk control bytes with dict/state/props reset on
  the first chunk; up to ~2 MB uncompressed per chunk, cut early when the
  compressed size nears the 64 KB chunk limit (so incompressible input
  stays valid).

### Tests / fuzz / bench

- 8 new `.tcyr` encode tests (empty, small, all-same, periodic, text,
  pseudo-random, ~90 KB multi-window, and the public `compress` /
  `detect_format` / `decompress` path) — our encode → our decode,
  byte-for-byte.
- [`fuzz/fuzz_xz.fcyr`](fuzz/fuzz_xz.fcyr): +300 encode→decode round-trip
  iterations (random / periodic / mostly-constant shapes).
- `bench`: an `xz` compress/decompress section + a ratio line
  (informational — **not** in the wire-format SIZE gate, since the
  encoder will keep being tuned).

### Conformance / ratio

- `xz -d` decodes every fixture we emit; our own `xz_decompress`
  round-trips. Validated out-of-band across 1 B – 500 KB, random / zero /
  text / sequential content, plus a real `.tar.xz` extracted by `tar` +
  `xz`. **Numbers** (vs `xz -6`): within ~1–5 % on text/code (CHANGELOG
  39144 vs 37788; deflate.cyr 20192 vs 19304; lz4.cyr 8388 vs 8332),
  wider on pathological repetition (big.txt 308 vs 256). Not bit-identical
  to `xz` (different parse heuristics) — and not claimed to be.

### Notes

- **Decode-only formats unaffected.** The wire-format SIZE gate is
  unchanged at 43 lines (xz encode is not gated).
- Encoder throughput is modest (optimal-parse DP) — fine for the
  one-shot/archival use this targets; a throughput pass can follow.

## [2.4.0] — 2026-06-16

**xz / LZMA decode (`FORMAT_XZ`) — decode only.** Opens the 2.4.x
takumi-driven arc: adds a from-scratch `.xz` container parser + LZMA2
chunk framing + LZMA range/arithmetic decoder, unblocking takumi
`.tar.xz` source extraction. Zero new dependencies — pure Cyrius,
consistent with the rest of the library.

### Added

- **`xz_decompress(src, src_len, dst, dst_cap)`** + `FORMAT_XZ` (= 6)
  wired into `decompress()` and `detect_format()` (magic
  `FD 37 7A 58 5A 00`). New module [`src/xz.cyr`](src/xz.cyr) (~700
  lines): container parse → LZMA2 framing → LZMA core, all behind the
  existing `_sankoch_mtx` with a single lazily-allocated probability
  table (no per-call allocation on the decode path).
  - **Container**: stream header / block header(s) / index / stream
    footer, with the header CRC32, index CRC32, and footer CRC32 all
    validated; per-block **check field** verified for CRC-32 and
    CRC-64 (SHA-256 and "none" are parsed but not hashed — see
    [`roadmap.md`](docs/development/roadmap.md) § 2.4.0 scope).
  - **Concatenated streams** + 4-byte-aligned zero **Stream Padding**
    supported (matches `xz -dc`); **multi-block** and `xz -T` threaded
    streams decode.
  - **LZMA2**: uncompressed chunks, LZMA chunks, dict / state / props
    resets; **LZMA**: range decoder (normalize, bit / bit-tree /
    reverse-bit-tree / direct-bit), the full literal/match state
    machine with rep-distance history, and overlapping match copies.
- **CRC-64/XZ** (ECMA-182, reflected poly `0xC96C5795D7870F42`) in
  [`src/checksum.cyr`](src/checksum.cyr): `crc64` batch + `crc64_init`
  / `_update` / `_final` incremental, mirroring the CRC-32 APIs.
  Validated against the canonical `0x995DC9BBDF1939FA` check value for
  `"123456789"`.

### Tests

- 9 new `.tcyr` tests: 3 CRC-64 (empty / known-vector / incremental),
  6 xz decode (uncompressed-chunk, real-LZMA + CRC32, empty, check=none,
  binary-sequence + CRC64, multi-block) + a corruption-rejection test
  (flipped payload byte, bad magic, truncation, undersized dst).
  Fixtures are real `xz` output; the decoder must reproduce the original
  plaintext byte-for-byte.
- New fuzz harness [`fuzz/fuzz_xz.fcyr`](fuzz/fuzz_xz.fcyr): 300
  random-input + 200 corruption iterations — the parser must never
  crash, read out of bounds, or loop forever on hostile input.
- Out-of-band validation: 700+ `xz`-vs-sankoch round-trips across sizes
  1 B – 200 KB, random/zero/text/sequential content, all four check
  types, levels 0–9e; plus a real multi-file `.tar.xz`.

### Notes

- **Decode only** — no xz encoder (not required by takumi; stays in the
  full-codec Future bucket). The wire-format SIZE gate is unaffected
  (xz has no encode path, so no new SIZE lines).

## [2.3.8] — 2026-06-16

**P(-1) closeout for the 2.3.x line.** Process release — no source
changes. Verifies the 2.3.3–2.3.7 feature cuts before the 2.4.x
decode-only xz/bzip2 (takumi) arc opens.

### Audit

- **Security audit** [`docs/audit/2026-06-16-pre-2.4.0.md`](docs/audit/2026-06-16-pre-2.4.0.md):
  **zero HIGH / MEDIUM / LOW findings.** Re-checked the new `*_dec_*`
  state-machine source-bounds, the streaming-LZ4F block-buffer sizing
  under varied BD, the per-block checksum paths, the FDICT dict-scratch
  match-copy bounds, the bit-accumulator overpull rewind, and the
  alloc-fail propagation paths — all clean / in bounds. INFO-01 (FHCRC)
  and INFO-A (alloc-fail) confirmed CLOSED; INFO-B / INFO-C carried;
  one minor INFO-D noted (orphaned lazy-table memory on OOM-retry).
- **Benchmark baseline** [`docs/benchmarks/2026-06-16-pre-2.4.0.md`](docs/benchmarks/2026-06-16-pre-2.4.0.md):
  the 2.4.0 reference. All 43 SIZE wire-format lines byte-for-byte
  identical to the 2.3.4 baseline; no encode-hot-path throughput
  regression across the 2.3.5–2.3.7 decode/robustness work.
- **Gates:** clean rebuild 0 warnings, lint 0 warnings/file,
  `cyrfmt --check` clean, `vet` clean, both `.tcyr` suites + all fuzz
  harnesses + `core_smoke` + aarch64 cross-build all green.

## [2.3.7] — 2026-06-16

**Lazy-global alloc-failure propagation (INFO-A).** The ~33 lazy-global /
arena table allocations (Huffman tables, LZ77 hash, DEFLATE workspaces,
`_dyn_*` slabs, len/dist lookups, `crc32_table`, LZ4 hash, etc.) now
route through the fault-injectable `_sankoch_alloc` and propagate
allocation failure as a clean error instead of aborting on first-call
OOM. Closes the last item carried from the 2.2.1 / 2.2.3 audits.
Wire-format identical (all 43 SIZE lines unchanged).

### Added

- **`ERR_OOM` (code 10)** — a dedicated allocation-failure error code.
  Batch APIs return `0 - ERR_OOM`; streaming/ctx APIs return `0` (null
  ctx) with the mutex released, matching the 2.2.1 pattern.

### Changed

- **Lazy-init helpers return on OOM.** `crc32_init_table`,
  `_huff_alloc_tables`, `huff_build_fixed`, `_hcl_ws`, `lz77_init`,
  `_lz4_htab`, `_ddec_alloc_dyn_ws`, `_deflate_build_enc_fixed/_dist`,
  `_deflate_build_len/dist_lookup`, `_dh_ws`, `_deflate_alloc_dynamic_ws`,
  and `br_init` now check `_sankoch_alloc` and return a negative/null on
  failure. Public entry points (batch + streaming, encode + decode)
  check and propagate, releasing the mutex. Hot-path lazy-inits (the
  decode-loop Huffman builds, the encoder len/dist lookups + optimal-
  Huffman workspace) are pre-built at the public entry with a checked
  call, so the bit-by-bit state machines never allocate.
- `_deflate_alloc_dynamic_ws`'s 8-slab block is now retry-safe: a
  mid-block OOM zeroes the guard pointer so a later retry re-allocates
  the whole set instead of skipping it with null pointers.

### Fixed

- **Batch DEFLATE encoder segfault on bitwriter OOM.** `bw_init`'s
  allocation-failure return (`0`) was never checked on the batch
  compress path, so an OOM there dereferenced a null bitwriter. Now
  returns `0 - ERR_OOM`. (Pre-existing latent bug, surfaced by the new
  fault-injection sweep — exactly the kind of crash this work removes.)

### Added (tests)

- **OOM sweep fault-injection** (`test_oom_compress_sweep` /
  `test_oom_decompress_sweep`) + a test-only `_sankoch_reset_tables()`
  that zeroes the lazy globals so first-call OOM can be re-triggered.
  Each sweep injects a failure at every allocation offset along a public
  encode/decode path and asserts a clean result — completing the sweep
  proves both no-crash **and** no-deadlock (a path that OOMed without
  unlocking would hang the next iteration's lock). Suite: **3,862,492**
  assertions (sankoch) + 346,583 (git_object).

## [2.3.6] — 2026-06-16

**Streaming FDICT zlib.** The streaming zlib decoder can now decode
preset-dictionary (FDICT) streams when the caller supplies the matching
dictionary — previously rejected with `-ERR_UNSUPPORTED_FORMAT`. Closes
the last streaming/batch capability gap on the zlib path. Wire-format
identical (decode-only; all 43 SIZE lines unchanged).

### Added

- **`deflate_dec_init_dict(dst, dst_cap, dict, dict_len)`** — a
  streaming DEFLATE decoder pre-warmed with a preset dictionary. Unlike
  the batch path (which stages the dict at the front of `dst` and shifts
  the output afterward), the streaming variant keeps the dict in a
  separate scratch buffer beside the ctx; the match-copy reads it for
  back-references that reach before the stream's own output (negative
  logical offset). The decoded output therefore lands cleanly at `dst[0]`
  with no post-pass shift, and the layout survives chunk-boundary state
  saves. `dict_len == 0` is exactly `deflate_dec_init` and leaves the
  hot-path match-copy untouched (no common-path cost).
- **`zlib_dec_init_dict(dst, dst_cap, dict, dict_len)`** — streaming zlib
  decoder with a preset dictionary. On an FDICT stream it parses the
  4-byte big-endian DICTID (new `ZDEC_STATE_DICTID`) and validates it
  against `adler32(dict)` before decoding. `zlib_dec_init` now delegates
  to it with no dict; an FDICT stream fed to the no-dict path is still
  rejected (`-ERR_UNSUPPORTED_FORMAT` — nothing to satisfy it).
- New tests: streaming FDICT round-trip (whole + byte-at-a-time, with the
  input overlapping the dict so back-references reach into it) + wrong-
  dict (DICTID mismatch) and no-dict rejection. Suite: **3,862,327**
  assertions (sankoch) + 346,583 (git_object).

### Verified

- **Reference conformance.** sankoch's streaming decoder decodes a
  Python-`zlib`-produced FDICT stream (compressed with a preset
  dictionary) **byte-identical** to the reference output.

## [2.3.5] — 2026-06-16

**gzip streaming-decode hardening: FHCRC verify + concatenated members.**
Two decode-only correctness/capability additions to the streaming gzip
decoder (batch was already correct on both). Wire-format identical — all
43 SIZE lines unchanged.

### Added

- **gzip FHCRC verification** (closes INFO-01, carried from 2.1.3). Both
  the batch (`_gzip_decompress_member`) and streaming (`gzip_dec_write`)
  decoders now validate the optional 2-byte header CRC when FLG bit 1 is
  set, instead of skipping it. The streaming path folds header bytes into
  an incremental CRC-32 as they are parsed and checks the low 16 bits at
  the FHCRC field. **Spec correction:** RFC 1952 §2.3.1.2 defines FHCRC
  as the low 2 bytes of the **CRC-32** of the header — *not* CRC-16-IBM
  as the roadmap item supposed. Verified against reference `gunzip`
  (which reports "header checksum … != computed checksum" on a corrupted
  FHCRC). sankoch joins the enforce camp (zlib's gunzip 1.5+ behaviour).
- **Concatenated-member gzip streaming** (RFC 1952 §2.2). `gzip_dec_write`
  now decodes multiple gzip members in one stream — previously
  single-member only, while batch `gzip_decompress` already handled them.
  A new `GDEC_STATE_AFTER_TRAILER` probes for the next member's magic; on
  a match it resets the inner DEFLATE decoder (new `deflate_dec_reset` —
  keeps the output buffer + write offset so members append contiguously)
  and the per-member CRC / ISIZE bookkeeping. Each member's back-
  references can only reach its own emitted bytes, so the shared `dst` is
  safe. Output, trailer CRC, and ISIZE are validated per member.
- New tests: FHCRC round-trip (batch + streaming) + corruption rejection;
  concatenated 2-member round-trip (whole / byte-at-a-time / batch cross-
  check) + corrupt-2nd-member rejection. Suite: **3,862,108** assertions
  (sankoch) + 346,583 (git_object).

### Notes

- The other two 2.3.5-roadmap items were split into their own slots so
  each lands as a focused, well-tested release: **streaming FDICT zlib →
  2.3.6** (it modifies the DEFLATE match-copy hot path) and **lazy-global
  alloc-fail propagation → 2.3.7** (broad surface + large fault-injection
  matrix). P(-1) closeout moves to 2.3.8.

## [2.3.4] — 2026-06-16

**CRC-32 slice-by-8 (~2× throughput) + cyrius pin → 6.2.15.** Pure
performance + toolchain release — wire-format identical, no API change.
All 43 SIZE lines and every CRC-32 value are byte-for-byte unchanged
(gated by the gzip round-trip suites + fuzz).

### Changed

- **CRC-32 slice-by-8.** The batch `crc32` and incremental `crc32_update`
  paths now fold 8 bytes per iteration via one little-endian `load64` +
  eight parallel table lookups (Kadatch & Jenkins), replacing the serial
  byte-at-a-time table fold. The lookup table grew from one 256-entry
  slice to eight (16 KB). Both paths share a new `_crc32_fold` core.
  Pure integer, portable across x86_64 + aarch64. **~2.15×** on the
  reliable 1 KB / 256 KB benches (crc32 1 KB 2,951 → 1,370 ns/op);
  CRC-32 is now *faster* than Adler-32 at steady state, where it was
  ~1.5× slower before. See
  [`docs/benchmarks/2026-06-16-2.3.4-crc-sliceby8.md`](docs/benchmarks/2026-06-16-2.3.4-crc-sliceby8.md).
- **cyrius pin `6.2.14` → `6.2.15`** (folded into this release rather
  than a separate pin-bump patch). Clean rebuild + both `.tcyr` suites +
  fuzz + `core_smoke` green on 6.2.15; `dist/*` regenerated.

### Investigated, not adopted

- **`good_match` chain-walk early-exit** (the roadmap's other 2.3.4
  candidate). Implemented and measured: a no-op on every benchmarked
  text input (SIZE and throughput both unchanged), reproducing the prior
  revert. It's a speed/ratio tradeoff — wire-safe only where it gives no
  speedup, and faster only where it changes the selected matches and
  breaks the SIZE gate — so it cannot ship under the wire-identical
  mandate. Dropped (roadmap option c). PCLMULQDQ CRC-32 stays deferred
  (x86-only vs the aarch64 cross-build gate; the portable slice-by-8
  already lifts CRC-32 off the hot path).

### Added

- New benchmark: `crc32 256K text` / `adler32 256K text` — steady-state
  checksum throughput (the pre-2.3.4 benches were 4 KB / 1 KB only).

## [2.3.3] — 2026-06-16

**Configurable LZ4F block-max + per-block checksum.** The streaming
LZ4F encoder can now emit any of the four BD block-max sizes (64K /
256K / 1M / 4M) and optionally append a per-block xxHash32; both the
streaming and batch decoders parse the BD block-max ID and validate
per-block checksums. Additive API (new `lz4f_enc_init_ex`) → minor-
within-line bump. Default `lz4f_enc_init` output is byte-identical to
2.3.2 — all pre-existing SIZE lines unchanged.

### Added

- **`lz4f_enc_init_ex(dst, dst_cap, block_max_id, block_checksum)`** —
  configurable streaming encoder. `block_max_id` ∈ {4,5,6,7} selects
  64K/256K/1M/4M blocks (BD bits 4-6); `block_checksum != 0` sets FLG
  bit 4 and appends a 4-byte xxHash32 of each block's on-wire data.
  `lz4f_enc_init(dst, dst_cap)` is preserved as the default
  (id 4, no checksum) and delegates to the new entry point.
- **Streaming decoder: configurable block-max.** `lz4f_dec_write`
  parses BD bits 4-6, sizes its block buffer to the declared block-max
  (64K allocated at init; grown in the BD state only when the frame
  declares larger, so the common path never re-allocs), and rejects
  reserved IDs < 4. The old `block-max-ID != 4 → -ERR_UNSUPPORTED_FORMAT`
  reject is gone.
- **Per-block checksum validation** (both decoders). The streaming
  decoder adds `LDEC_STATE_BLOCK_CHECKSUM` between block data and the
  next block size, validating xxHash32 of the buffered block before
  emitting. Batch `lz4f_decompress` parses FLG bit 4 and validates the
  trailing 4-byte checksum after each block. The old FLG-bit-4 reject
  is gone.
- New tests: round-trips at 256K (single + multi-block), 1M, 4M through
  both decoders; per-block-checksum round-trips at 64K and 256K with
  corruption-rejection checks. Suite grows to **3,861,983** assertions
  (sankoch) + 346,583 (git_object).
- New benchmarks: LZ4F block-max sweep (256K text at each of the four
  block sizes) — throughput per size + four `SIZE lz4f_bm{4,5,6,7}`
  lines. Larger block-max compresses the 256K text input from 1279 →
  1102 bytes (cross-block match locality + fewer block headers).

### Verified

- **Reference-CLI conformance.** Frames at all four block sizes (single
  and multi-block) and with per-block checksums decode byte-for-byte via
  `lz4 -dc` (reference `lz4` v1.10.0).
- Built + tested green on the pinned toolchain (6.2.14): both `.tcyr`
  suites, all fuzz harnesses, `core_smoke`, `cyrfmt --check`,
  `cyrius vet`, `cyrius distlib` (full + core).

## [2.3.2] — 2026-06-16

**cyrius pin `6.2.1` → `6.2.14` (stdlib pin sweep).** No source changes —
sankoch's `[deps]` (syscalls/string/alloc/fmt/vec/fnptr/thread/assert)
contains no carved-out modules, so it builds clean against the 6.2.14 snapshot.

### Changed

- **cyrius pin → 6.2.14.** Verified green on 6.2.14: `cyrius deps` resolves
  cleanly, both `.tcyr` suites pass (1,361,935 + 346,583 assertions), bench
  2/2, `dist/sankoch.cyr` + `dist/sankoch-core.cyr` regenerated via
  `cyrius distlib` (version-line bump only — wire format unchanged).

## [2.3.1] — 2026-06-12

**cyrius pin `6.0.1` → `6.2.1` (ecosystem-wide stdlib pin sweep).** No source
changes — sankoch's `[deps]` (syscalls/string/alloc/fmt/vec/fnptr/thread/assert)
contains no carved-out modules, so it builds clean against the 6.2.1 snapshot.

### Changed

- **cyrius pin → 6.2.1.** Verified green on 6.2.1: `cyrius deps` resolves
  cleanly, full `.tcyr` suite passes (1,361,935 assertions), bench 2/2,
  `dist/sankoch.cyr` + `dist/sankoch-core.cyr` regenerated via `cyrius distlib`.

## [2.3.0] — 2026-05-23

**True incremental decompression — closes the streaming arc opened
by 1.7.0 on the encode side.** Adds `<fmt>_dec_init / write / finish`
for DEFLATE, zlib, gzip, and LZ4F; output bytes flow into the
caller's buffer as compressed input chunks arrive, instead of
buffering the whole stream and batch-decoding at finish.
`stream.cyr` grows an incremental-mode dispatch (`stream_decompress_init_inc`)
so the same format-agnostic shell wraps both modes. Minor bump
because the new APIs are additive; legacy `stream_decompress_*`
(buffered) and the batch `*_decompress` paths are untouched and
remain fully supported. Wire format identical across the entire
SIZE matrix — all 38 reference sizes byte-for-byte unchanged from
2.2.7.

Landed as 6 bites over 2026-05-23. See git history for the
incremental development log; the per-bite CHANGELOG entries
(2.3.0-bite-1 .. -bite-6) were collapsed into this release header.

### Added — streaming-decode public API (2026-05-23)

#### DEFLATE — `deflate_dec_init / dec_write / dec_finish`
- 160-byte ctx (20 i64 slots) with hold/bits accumulator
  (zlib / libdeflate / miniz pattern). Chunk-boundary suspension
  works via a single `_ddec_fill(ctx, chunk, cp, end, n)` primitive
  that pulls bytes one at a time until enough bits are available;
  state-machine arms check `bits >= n` after fill and return
  `cp` on insufficiency without losing input.
- **15-state machine** spans all three DEFLATE block types:
  - Stored (BTYPE=00): `STORED_LEN` → `STORED_NLEN` (XOR validate,
    preserves the HIGH-01 source-bound check from 2.1.3) →
    `STORED_DATA` (byte copy directly from chunk to dst).
  - Fixed Huffman (BTYPE=01): `DECODE_SYM` → `LEN_EXTRA` →
    `DECODE_DIST` → `DIST_EXTRA` → atomic match-copy → back to
    `DECODE_SYM`.
  - Dynamic Huffman (BTYPE=10): `DYN_HLIT` → `DYN_HDIST` →
    `DYN_HCLEN` → `DYN_CL_LENS` (loop reading hclen × 3-bit code
    lengths through the cl_order permutation) → `DYN_AL_SYM`
    (decode cl symbol, branch on literal/repeat-16/17/18) →
    `DYN_AL_EXTRA` (read 2/3/7 extra bits + emit repeat into the
    all_lens workspace, back to AL_SYM). MED-01 `hlit > 286`
    reject from 2.1.3 carried over verbatim.
- **`_ddec_decode_huff`** — Huffman-decode helper that drains
  `ctx.hold` into a 4-byte stack buffer, points a stack-allocated
  32-byte br struct at it, calls the existing battle-tested
  `_huff_decode`, then advances `ctx.hold/bits` by the consumed-bit
  count. No per-call alloc.
- **Phantom-decode guard** in `_ddec_decode_huff`: the bridge is
  byte-granular, so when `ctx.bits < 8` the high pad bits of the
  partial byte are zeros that the fast table or slow path can
  accidentally walk into and "decode" a code shorter than expected.
  The helper rejects any decode that consumed past `ctx.bits` and
  treats it as need-more (caller retries with more input). Without
  this guard, byte-at-a-time feeds produced spurious EOB hits at
  chunk boundaries.
- Lazy-global workspaces (`_ddec_cl_order`, `_ddec_cl_lens`,
  `_ddec_all_lens`) carry partial dynamic trees across chunk
  boundaries — same mutex-serialized lazy-alloc pattern as the
  encoder's `_dh_ws` / `_dyn_*` slabs.
- **Contract**: `deflate_dec_write` returns bytes consumed
  (0..in_len) on success; negative is error. This is the only
  visible API contract shift from 2.2.7 (the original bite-1
  shape returned 0 on success); the wrappers needed it to split
  each chunk between DEFLATE body and trailer.

#### zlib — `zlib_dec_init / dec_write / dec_finish`
- 72-byte ctx. 4-state machine: `HEADER` (2-byte CMF+FLG; FCHECK
  modulo-31 validate per RFC 1950 §2.2; LOW-01 CINFO > 7 reject
  preserved; FDICT reject — see deferred below) → `DEFLATE`
  (forward chunks to the inner DEFLATE decoder, update incremental
  Adler-32 on emitted bytes) → `TRAILER` (4-byte big-endian
  Adler-32, validate against incremental hash) → `DONE`.
- Mutex held init → finish via the inner `deflate_dec_init` /
  `deflate_dec_finish` (same pattern as encoder side).

#### gzip — `gzip_dec_init / dec_write / dec_finish`
- 80-byte ctx. **9-state machine** covers the full RFC 1952 §2
  surface: `HDR_FIXED` (10-byte magic+CM+FLG+MTIME+XFL+OS with
  magic+CM validation and LOW-02 reserved-FLG-bit reject preserved
  from 2.1.3) → `HDR_FEXTRA_LEN` (if FLG.FEXTRA) →
  `HDR_FEXTRA_DATA` → `HDR_FNAME` (NUL-terminated, if FLG.FNAME) →
  `HDR_FCOMMENT` (NUL-terminated, if FLG.FCOMMENT) → `HDR_FHCRC`
  (2 bytes; consumed but not validated, carrying INFO-01 from
  2.1.3) → `DEFLATE` → `TRAILER` (CRC-32 + ISIZE, both LE, both
  validated against the incremental hash and inner `dp`) → `DONE`.
- `_gdec_next_hdr_state(ctx, done_mask)` walks the on-wire
  FLG-bit chain at every header sub-state transition, so adding
  / skipping optional fields is a single shared code path.

#### LZ4F — `lz4f_dec_init / dec_write / dec_finish`
- 96-byte ctx. **10-state machine**: `MAGIC` (4 bytes LE) → `FLG`
  (version validate, bit-4 block-checksum reject, bit-1 reserved
  reject) → `BD` (block-max ID = 4 / 64KB only; larger sizes
  rejected — see deferred) → optional `CONTENT_SIZE` / `DICT_ID` →
  `HC` (consumed, not validated, mirroring batch) → `BLOCK_SIZE`
  (4 bytes LE; high bit = uncompressed flag; size 0 marks
  end-mark) → `BLOCK_DATA` (accumulate into the 64KB block buffer,
  then hand to `lz4_decompress` or memcpy if uncompressed; update
  incremental xxhash32) → `CONTENT_CHECKSUM` (4 bytes LE,
  validate) → `DONE`.

#### `stream.cyr` — incremental-mode dispatch
- **`stream_decompress_init_inc(format, dst, dst_cap)`** —
  new init function that takes the output buffer up-front and
  dispatches to the appropriate `*_dec_init`. Returns a ctx in
  the new `STREAM_DECOMPRESS_INC = 2` mode. `FORMAT_LZ4` (raw
  block, no streaming decoder) returns 0; the other four formats
  forward cleanly.
- **`stream_write` extended** with INC-mode dispatch routing to
  `*_dec_write`. Existing `STREAM_COMPRESS` and legacy
  `STREAM_DECOMPRESS` (buffered) dispatch paths unchanged.
- **`stream_decompress_finish_inc(ctx)`** — finish counterpart
  for INC-mode ctxs. Mirrors `*_dec_finish`'s return contract.

### Fixed — bit-accumulator overpull in zlib/gzip wrappers
- The streaming DEFLATE decoder's `_ddec_fill` pulls full bytes
  from input even when only a few bits are needed. When the inner
  transitioned to `DDEC_STATE_DONE` mid-byte, it could have a full
  unused byte still sitting in `ctx.hold` — one byte further than
  the deflate stream actually extends. Without correction, the
  zlib/gzip wrappers would see the trailer offset shifted by 1.
  Fix: both wrappers rewind `cp` by `(ctx.bits >> 3)` when the
  inner transitions to DONE. The encoder's `bw_align` reliably
  byte-pads at finish, so the trailer always starts at the byte
  boundary after the consumed bits — making the rewind safe.

### Deferred — scoped to follow-on 2.3.x patches
- **Streaming FDICT zlib** (`flg.bit5` = 1). The streaming decoder
  rejects FDICT-bearing zlib with `-ERR_UNSUPPORTED_FORMAT` for
  now. Full FDICT support needs a `deflate_dec_init_dict` analog
  plus the dictionary feed; planned for a 2.3.x patch alongside
  multi-member gzip.
- **Concatenated gzip members** (RFC 1952 §2.2). The streaming
  decoder handles a single member only; batch `gzip_decompress`
  still handles concatenated streams as before. Multi-member
  streaming needs a per-member inner-DEFLATE reset and a
  magic-or-EOF-after-trailer state.
- **LZ4F block-max ID > 4** (256K / 1M / 4M blocks). Bite-5 fixes
  the streaming block buffer at LZ4F_BLOCK_MAX = 64KB to match
  what sankoch's encoder emits. Lifting this is roadmap item
  **2.3.1** (configurable LZ4F block-max size); once the encoder
  learns to emit larger blocks, the streaming decoder will size
  its workspace based on the parsed BD byte.
- **LZ4F per-block checksum** (FLG bit 4). Not supported in
  bite-5; sankoch's encoder doesn't emit it. Streams that set it
  return `-ERR_UNSUPPORTED_FORMAT`.

### Tests — +332,597 assertions (2026-05-23)
sankoch.tcyr 1,029,338 → **1,361,935** (+332,597). git_object.tcyr
unchanged at 346,583. **Total: 1,708,518 assertions** across the
two suites. Most of the growth comes from per-byte content-loops
on the 64KB and 128KB LZ4F round-trips in bite-5. Bite-by-bite
test additions:
- Bite 1 (stored blocks): 13 hand-crafted tests, +57 assertions —
  empty stream, single block, byte-at-a-time, multi-block,
  NLEN-mismatch, unsupported BTYPE 01/10/11, incomplete-stream,
  buffer-too-small, post-DONE no-op, mutex-release proof, empty
  round-trip via `deflate_enc_*`.
- Bite 2 (fixed Huffman): 7 round-trips (level-1 fixed-path) at
  several payload shapes including distance=1 RLE and 1KB
  chunked-16, +1,105 assertions.
- Bite 3 (dynamic Huffman): 6 round-trips (level-6 dynamic-path)
  including a sweep across levels 4-9 plus a MED-01 streaming-path
  regression, +1,342 assertions.
- Bite 4 (zlib + gzip wrappers): 15 cases including round-trips
  at L1 and L6, byte-at-a-time chunked feeds, FDICT-rejected, bad
  Adler / bad magic / reserved-FLG / bad CRC / bad ISIZE, and a
  hand-crafted gzip FNAME-field stream, +2,233 assertions.
- Bite 5 (LZ4F): 9 cases including 64K single-block, 128K
  multi-block at 256-byte chunks, uncompressed-block path,
  bad-magic, bad-version, BD-too-large reject, and bad
  content-checksum, +327,774 assertions (dominated by 64K + 2×128K
  content-loops).
- Bite 6 (dispatch): 7 cases including a round-trip through each
  of the four format dispatch paths, byte-at-a-time gzip via the
  shell, FORMAT_LZ4 reject, and three mode-mismatch error checks,
  +86 assertions.

### Verified (2026-05-23)
- `cyrius build src/lib.cyr` — OK, 0 warnings on the library path.
- `cyrius test tests/tcyr/sankoch.tcyr` — **1,361,935 / 1,361,935**
  passed.
- `cyrius test tests/tcyr/git_object.tcyr` — 346,583 unchanged.
- `cyrius fuzz` — 1,649 iterations across 12 harness functions in
  2 files, all green.
- `cyrius vet src/lib.cyr` — clean (20 deps, 0 untrusted, 0
  missing).
- `cyrius lint` × all 20 source / program / test / fuzz files —
  0 warnings each.
- `cyrfmt --check` — clean across all touched files.
- Wire-format SIZE-line gate: all 38 entries byte-for-byte
  identical to the 2.2.7 baseline. The streaming-decode arc only
  added new public surface; encoder + batch decoder are untouched.
- `dist/sankoch.cyr` regenerated to 6326 lines (was 4871 at 2.2.7;
  +1455 source lines for the streaming decode surface).
  `dist/sankoch-core.cyr` unchanged at 315 lines (kernel-safe
  profile contains only LZ4 batch decompress, which gained nothing
  in this arc).

### Source — +1455 lines across 5 files
- `src/deflate.cyr` 1676 → 2276 (+600) — bites 1/2/3 add ~600
  lines for the state machine + hold/bits primitives + bridge
  Huffman helper.
- `src/lz4.cyr` 513 → 835 (+322) — bite 5 adds the LZ4F streaming
  decoder.
- `src/gzip.cyr` 270 → 531 (+261) — bite 4 streaming gzip wrapper.
- `src/zlib.cyr` 222 → 406 (+184) — bite 4 streaming zlib wrapper.
- `src/stream.cyr` 162 → 250 (+88) — bite 6 incremental dispatch.
- All other modules unchanged.

### `[lib.core]` — unchanged
The kernel-safe profile (`dist/sankoch-core.cyr`) is bite-by-bite
untouched. Streaming decode is alloc-using (ctx + workspaces +
incremental checksum state) and stays in the full `[lib]` profile.
The kernel-safe tripwire (`programs/core_smoke.cyr`) re-validates
clean; the AGNOS initrd LZ4-decompress contract is identical to
the 2.1.2 cut.

## [2.2.7] — 2026-05-23

**P(-1) closeout against Cyrius 6.0.1 — entry door to the 2.3.0
streaming-decompression arc.** Three patch-level toolchain-tracking
releases (2.2.4 / 2.2.5 / 2.2.6) collectively jumped the Cyrius pin
two minor lines plus one major (5.7.48 → 6.0.1). This pass re-runs
the full P(-1) scaffold-hardening checklist on the post-jump state
and captures a fresh throughput baseline 2.3.0 will be measured
against. **Zero HIGH/MEDIUM/LOW findings; three INFO observations
carried forward from 2026-05-01 unchanged.** No source changes,
no API changes, no test additions — pure process release.

### Verified — full P(-1) sweep against Cyrius 6.0.1 (2026-05-23)
- **Cleanliness gates**: `cyrius build src/lib.cyr` OK (0 warnings
  on library path); `cyrius lint` × 20 files all `0 warnings`;
  `cyrfmt --check` × 20 files all clean; `cyrius vet src/lib.cyr`
  reports 20 deps, 0 untrusted, 0 missing.
- **Test sweep**: `cyrius test tests/tcyr/sankoch.tcyr` →
  **1,029,338 / 1,029,338** assertions pass.
  `cyrius test tests/tcyr/git_object.tcyr` → **346,583 / 346,583**
  pass. Total **1,375,921 assertions** — identical to the 2.2.3
  closeout baseline (no test changes since).
- **Fuzz sweep**: `cyrius fuzz` exercises all 12 harness functions
  across `fuzz/fuzz_deflate.fcyr` + `fuzz/fuzz_lz4.fcyr`. **1,649
  iterations** pass; matches the documented headline.
- **Benchmark baseline**: full `cyrius bench tests/bcyr/sankoch.bcyr`
  archived as `docs/benchmarks/2026-05-23-pre-2.3.0.md`. SIZE-line
  wire-format gate: 38 entries, byte-for-byte identical to the
  2026-05-01 snapshot. Hot-path ns/op numbers sit within ±5%
  run-to-run noise vs the 2.2.3 reference — the toolchain churn
  did not perturb codegen meaningfully on the compression hot
  path. This is the reference 2.3.0's `*_dec_*` work will be
  measured against.
- **Security re-scan**: zero `sys_*` calls in `src/` (pure-compute
  confirmed); 17 stack `var buf[N]` sites, largest is the
  documented `all_lens[4672]` in deflate.cyr; the 11
  `_sankoch_alloc` defensive sites from 2.2.1 untouched; 37 raw
  `alloc()` lazy-global / arena sites unchanged (INFO-A —
  carried).
- **2.1.3 audit fixes re-verified**: HIGH-01 (DEFLATE stored-block
  OOB, `src/deflate.cyr:385`+`:467`), MED-01 (HLIT > 286 reject,
  `src/deflate.cyr:210`), LOW-01 (zlib CINFO > 7 reject,
  `src/zlib.cyr:53`), LOW-02 (gzip reserved FLG bits,
  `src/gzip.cyr:38`) — all intact post toolchain churn.
- **Cyrius 5.7 → 6.0 stdlib API drift**: every symbol sankoch
  consumes resolves clean. The 5.10.x REAL TYPE SYSTEM + 5.11.x
  annotation arc was the only material change visible from our
  side, and the 2.2.5 patch landed the response (`: i64` on every
  public fn in `src/*.cyr`). No new dependency on `sandhi` or
  other 5.7+-introduced stdlib modules.

### Documented — three INFO observations carried forward
- **INFO-A**: 35 lazy-global alloc sites (Huffman tables, LZ77
  hash, DEFLATE workspace, etc.) still abort on first-call OOM.
  Carried from 2.2.1 / 2.2.3. Deferred — failure here would need
  error propagation through many internal callers and the
  realistic OOM victim is the per-call ctx alloc, which 2.2.1
  hardened.
- **INFO-B**: `_deflate_decompress_dict` and `_zlib_decompress_dict`
  require `dst_cap >= dict_len`. Already enforced at runtime via
  the early `if (dict_len > dst_cap) return -ERR_BUFFER_TOO_SMALL`
  check. Carried as a docstring-polish item.
- **INFO-C**: aarch64 LZ77 8-byte word-compare in
  `_lz77_find_match` uses unaligned `load64`. ARMv6+ permits it
  but some implementations pay a cycle-count penalty. Flagged for
  future investigation if aarch64 perf benchmarks ever surface
  this section as hot. No consumer signal yet.

### Documentation — refreshed (2026-05-23)
- `docs/development/roadmap.md`: header bumped 2.2.3 → 2.2.6;
  last-updated date bumped to 2026-05-20; three new ✅ entries
  recording 2.2.4 / 2.2.5 / 2.2.6 as toolchain-tracking patches;
  new 🎯 2.2.7 entry describing this P(-1) closeout; File Summary
  table refreshed to current source line counts (4,844 total;
  was 4,635); dist bundle line count 4,662 → 4,871; cyrius
  stdlib min version 5.5.22 → 6.0.1.
- `docs/audit/2026-05-23-pre-2.3.0-redux.md`: full audit doc.
- `docs/benchmarks/2026-05-23-pre-2.3.0.md`: throughput baseline.

### Process — outputs
- **Test count**: unchanged at 1,375,921 assertions (no test
  additions).
- **Cleared to open 2.3.0** — true incremental decompression
  (the streaming-decomp arc). DEFLATE state-machine suspension
  lands first per the v2.x release ladder.
- `dist/sankoch.cyr` + `dist/sankoch-core.cyr` regenerated via
  `cyrius distlib` for the version stamp; body byte-identical
  otherwise.

## [2.2.6] — 2026-05-20

### Changed

- `cyrius` pin bumped 5.11.4 → 6.0.1. Build, both tcyr suites
  (1,029,338 + 346,583 = 1,375,921 assertions), `cyrius lint`,
  `cyrius vet`, and the CI fmt sweep all clean against 6.0.1 —
  pin-drift warning gone. Stale `5.7.48` references in `README.md`,
  `docs/development/cyrius-usage.md`, and `CLAUDE.md` (carried since
  the 2.2.4 / 2.2.5 bumps) refreshed at the same time.
- **CI/release `cc5_aarch64` → `cycc_aarch64`**: Cyrius 6.0 renamed
  the cross-compiler binary; the existing aarch64 gate in
  `.github/workflows/{ci,release}.yml` was looking for the old name
  and erroring out (`cc5_aarch64 missing from Cyrius`). Local
  `cyrius build --aarch64 src/lib.cyr` confirmed clean against the
  renamed binary (`ARM aarch64` ELF emitted).
- `dist/sankoch.cyr` regenerated via `cyrius distlib` at v2.2.6.

## [2.2.5] — 2026-05-11

### Changed

- **Stdlib annotation pass**: every public fn in `src/*.cyr`
  carries a `: i64` return-type annotation. Mechanical pass
  matching cyrius's v5.11.x annotation arc; parse-only, zero
  runtime / codegen change.
- `cyrius` pin bumped 5.8.64 → 5.11.4 — required for `: i64`
  return-type syntax (v5.10.x REAL TYPE SYSTEM).
- `dist/sankoch.cyr` regenerated via `cyrius distlib` at v2.2.5
  (4824 lines). Ready for next cyrius-side fold-in slot.

## [2.2.4] — 2026-05-05

### Changed

- `cyrius` pin bumped 5.7.48 → 5.8.64 ahead of the cyrius v5.8.65
  stdlib foldin. Sankoch is on the foldin manifest; this patch is
  the prerequisite for cyrius's `[deps].sankoch.tag` to point at
  2.2.4 in the foldin slot.
- `cyrius fmt` pass applied across `src/`, `programs/`, `tests/`,
  `fuzz/` to clear pre-existing fmt drift carried since the prior
  cyrius-fmt-update.

### Verified

- `cyrius test`: **1,029,338 / 1,029,338** asserts pass against
  cyrius 5.8.64 (full deflate/gzip fixture suite).
- `cyrius fmt --check`: clean across all 20 files.
- `dist/sankoch.cyr` rebuilt: 167,378 bytes (4824 lines).

## [2.2.3] — 2026-05-01

**P(-1) closeout for the 2.2.x line.** Audit pass over the surface
touched since 2.1.3 (the previous P(-1)): dict-init paths from
2.2.0, defensive-alloc wrapping from 2.2.1, aarch64 cross-build
gate from 2.2.2. **Zero HIGH/MEDIUM/LOW findings**; three INFO
observations documented; five test-coverage gaps closed. Full
audit at `docs/audit/2026-05-01-pre-2.3.0.md`.

### Tests — +57 assertions (2026-05-01)
- `test_alloc_fail_lz4f_xxh32` — fault-inject at offset 2 (the
  xxhash32_init alloc inside `lz4f_enc_init`, after ctx +
  block_buf). Closes a coverage gap from 2.2.1 — the third
  per-call helper alloc in lz4f's path was the only one without
  an explicit fault-injection test.
- `test_alloc_fail_gzip_crc32` — fault-inject at offset 4 (the
  crc32_init alloc inside `gzip_enc_init_dict`, after deflate's
  three allocs + gzip's own ctx). Same 2.2.1 coverage gap on the
  gzip side.
- `test_enc_dict_max_len_32768` — round-trip with the largest
  legal dict (= `DEFLATE_WINDOW_SIZE`); hash-seed loop runs
  32,766 iterations. The audit-driven write of this test
  surfaced INFO-B (see audit doc): `deflate_decompress_dict`
  requires `dst_cap >= dict_len` because the decoder stages the
  dict prefix into dst before decoding payload — the original
  test had `dst_cap=64` and was misreading the
  ERR_BUFFER_TOO_SMALL return as a round-trip correctness
  failure. Production code was always correct; test fixed to
  use `alloc(65536)` and the constraint documented.
- `test_enc_dict_min_match_len_3` — round-trip at exactly
  `LZ77_MIN_MATCH`; hash-seed loop runs once (j=0).
- `test_enc_dict_below_min_match_len_2` — round-trip at
  `dict_len=2` (below min match); hash-seed loop never enters,
  but dict bytes still copy to the window and round-trip works
  via byte-level transfers.

### Documented (INFO, not blocking)
- **INFO-A**: lazy-global allocs (35 sites — Huffman tables,
  LZ77 hash, DEFLATE workspace, etc.) still abort on first-call
  OOM. Carried forward from 2.2.1; deferred because failure here
  would need error propagation through many internal callers
  and the lazy globals are init-once-per-process. Realistic OOM
  victim is the per-call ctx alloc, which 2.2.1 hardened.
- **INFO-B**: `_deflate_decompress_dict` and
  `_zlib_decompress_dict` require `dst_cap >= dict_len`. Already
  enforced at runtime via the early
  `if (dict_len > dst_cap) return -ERR_BUFFER_TOO_SMALL` check
  — surfaced as an audit observation that the constraint could
  be more prominent in docstrings. Future docs-polish item.
- **INFO-C**: aarch64 LZ77 8-byte word-compare in
  `_lz77_find_match` uses unaligned `load64`. ARMv6+ permits
  unaligned 8-byte access but some implementations take a
  cycle-count penalty vs aligned. Flagged for future
  investigation if aarch64 perf benchmarks surface this section
  as hot. No consumer signal yet.

### Process — P(-1) outputs
- **Audit document**: `docs/audit/2026-05-01-pre-2.3.0.md`
  (full finding writeups, INFO observations, decision log,
  closeout checklist).
- **Test count**: sankoch.tcyr 1,029,281 → 1,029,338 (+57).
  git_object.tcyr unchanged at 346,583. **Total: 1,375,921
  assertions across the two suites.**
- **Benchmarks**: baseline captured at audit start; no source
  changes mean post-audit numbers are identical. Hot-path code
  unchanged from 2.2.2.
- **Cleared to open 2.3.0** — true incremental decompression
  (the streaming-decomp arc).

## [2.2.2] — 2026-05-01

**aarch64 cross-build now a hard CI/release gate.** Pulled forward
from the originally-planned 2.3.3 slot to set the portability floor
before the 2.3.x streaming-decomp arc opens — every `*_dec_*`
function added in 2.3.0+ will be aarch64-clean from day one rather
than retroactively. Pure CI/release YAML work; zero source changes.

### Added — aarch64 cross-build gate (2026-05-01)
- **`.github/workflows/ci.yml`** gains a "Cross-build aarch64"
  step after the kernel-safe tripwire. Builds `src/lib.cyr`,
  `programs/core_smoke.cyr`, and every `fuzz/*.fcyr` harness with
  `cyrius build --aarch64`, then verifies each output is an
  `ARM aarch64` ELF via `file`. Hard-fails if `cc5_aarch64` is
  missing from the toolchain or if any output is not an aarch64
  ELF. Stdlib syscall-arity warnings (`warning:N: syscall arity
  mismatch`) are cosmetic at this stage — they come from
  `lib/syscalls.cyr`'s arch-divergent paths and don't fail the
  build; sankoch's own `src/` is syscall-free pure-compute, so
  the warnings never originate from this tree.
- **`.github/workflows/release.yml`** gains the same cross-build
  step and ships the resulting binary as
  `sankoch-<tag>-aarch64-linux` alongside the existing
  `sankoch-<tag>-x86_64-linux` artifact in the release archive.
  SHA256SUMS now covers `sankoch-*-linux` ELFs in addition to the
  source tarball and the two distlib bundles.
- **cc5_aarch64 packaging workaround** in both workflows' install
  step: pre-5.7.48 tarballs ship `cc5_aarch64` under `bin/` (the
  existing `bin/*` copy already picks it up), 5.7.48+ moved it to
  the tarball top-level. The new defensive `[ -f "$CYRIUS_DIR/cc5_aarch64" ] && cp ...`
  step covers both layouts (same workaround yukti and sakshi
  carry).

### Verified — local cross-build pass
- `src/lib.cyr` → `build/sankoch-aarch64` (~180 KB, ARM aarch64 ELF)
- `programs/core_smoke.cyr` → `build/core_smoke-aarch64` (~64 KB)
- `fuzz/fuzz_deflate.fcyr` → ~226 KB ELF
- `fuzz/fuzz_lz4.fcyr` → ~204 KB ELF
- All four pass `file` ELF-magic verification. Cross-build runs in
  the same time order as x86 (no significant overhead).

### Roadmap cascade
- **2.2.2** = aarch64 cross-build (was 2.3.3) — keeps the 2.3.x
  line a clean streaming-decomp arc.
- 2.3.0 = true incremental decompression (unchanged headline).
- 2.3.1 = configurable LZ4F block-max size (unchanged).
- 2.3.2 = DEFLATE throughput round 2 (unchanged).
- No 2.3.3 — aarch64 absorbed into 2.2.2.

### `[lib.core]` — unchanged
- Zero source changes. `dist/sankoch.cyr` and
  `dist/sankoch-core.cyr` re-generated only to bump the embedded
  version stamp (`v2.2.1` → `v2.2.2`). Body byte-for-byte
  identical otherwise.

**Total assertions: 1,375,864** (sankoch.tcyr + git_object.tcyr,
unchanged from 2.2.1 — no test changes needed; the cross-build
binaries are gated by ELF-magic verification, not assertion
counts).

## [2.2.1] — 2026-05-01

**Defensive `alloc()` failure handling at the streaming-encoder
entry points (INFO-01 closeout).** Pure internal hardening; no
public API change. Promoted ahead of true-incremental-decompression
(now 2.3.0) because it ships in one session and unblocks the
`*_dec_init` work to follow the same defensive pattern.

### Changed — `*_enc_init` paths now release the mutex on alloc failure (2026-05-01)
- **Every alloc inside the four streaming-encoder entry points
  is now checked and unlocked-on-failure.** Pre-2.2.1 a failed
  alloc would either null-deref on the next field store
  (`store64(0, ...)`) or silently return a corrupt ctx, in either
  case with `_sankoch_mtx` still held — wedging the entire library
  for the calling thread. Affected functions:
  `deflate_enc_init_dict`, `zlib_enc_init_dict`,
  `gzip_enc_init_dict`, `lz4f_enc_init`, plus the per-call
  helpers they invoke (`bw_init`, `adler32_init`, `crc32_init`,
  `xxhash32_init`).
- The patched pattern is uniform — `if (x == 0) { _sankoch_unlock(); return 0; }`
  immediately after each `_sankoch_alloc(...)` site that runs
  while the mutex is held. Per-call helpers (`bw_init` and the
  three checksum-state constructors) propagate alloc failure as
  a 0 return; entry points check + unlock + return 0. Callers
  treat `ctx == 0` the same as before — that's the existing
  contract — but the lock is no longer leaked.
- For `zlib_enc_init_dict` and `gzip_enc_init_dict`, the lock is
  taken inside the inner `deflate_enc_init_dict` call. If the
  outer wrapper's own alloc (zlib/gzip ctx, or the
  adler32/crc32 state) fails AFTER the inner deflate has
  succeeded and is holding the lock, the outer wrapper releases
  it before returning. This is the new path tested by
  `test_alloc_fail_zlib_ctx` / `test_alloc_fail_zlib_adler` /
  `test_alloc_fail_gzip_ctx`.

### Added — `_sankoch_alloc` wrapper + fault-injection counter (2026-05-01)
- **`_sankoch_alloc(size)`** in `src/lib.cyr` is the seam every
  alloc-bearing constructor in the patched paths funnels through.
  In production it forwards straight to the stdlib `alloc(size)`
  call; the wrapper exists so the test suite can simulate OOM
  deterministically.
- **`_sankoch_alloc_set_fail_at(n)`** sets a one-shot counter:
  the Nth subsequent `_sankoch_alloc` call (0-indexed) returns 0
  once, then the counter resets to -1 (production / never fail).
  Tests warm up the lazy globals first, then inject failure at a
  known offset and verify the entry point returns 0 + the lock
  was released (proven by a second public-API call succeeding).

### Tests — +16 assertions (2026-05-01)
- `test_alloc_fail_deflate_ctx` / `_deflate_window` /
  `_deflate_bw` — fault inject at each of deflate's three allocs
  (DENC_CTX_SIZE, DENC_WINDOW_CAP, bw_init's 40-byte ctx).
- `test_alloc_fail_zlib_ctx` / `_zlib_adler` — zlib's own ctx
  alloc (offset 3) and adler32_init alloc (offset 4) — the new
  paths where a failure happens with the lock already held by
  the inner deflate.
- `test_alloc_fail_gzip_ctx` — same pattern as zlib for gzip.
- `test_alloc_fail_lz4f_ctx` / `_lz4f_block_buf` — lz4f's ctx
  and 64KB block buffer.
- Each test asserts (a) ctx == 0 after the targeted failure and
  (b) a second call succeeds, proving the mutex was released.

### Out of scope (deferred follow-up)
- **Lazy-global init helpers** (`_huff_alloc_tables`,
  `lz77_init`, `_lz4_htab` init, `_deflate_*_lookup`, `_dh_ws`,
  `_dyn_*` workspace, `crc32_table`) still abort on OOM rather
  than propagating an error. The same defensive pattern applies
  in principle, but failure here would need error propagation
  through many internal callers — a bigger surface than INFO-01
  asked for. The 41 alloc sites in `src/` break down as: 6
  patched in 2.2.1 (the entry-point + per-call constructors
  documented above) + 35 lazy-global / arena allocs left as-is.
  In practice the lazy globals allocate exactly once per process
  and are effectively never the OOM victim — the realistic
  failure mode is the per-call ctx alloc, which is now safe.
  Tracked as a future hardening item if a consumer surfaces a
  case.

### `[lib.core]` — unchanged
- `_sankoch_alloc` lives in `src/lib.cyr` (full profile only).
  `src/types.cyr`, `src/xxhash32.cyr`, `src/lz4_decode.cyr`
  (the kernel-safe profile) are unmodified at this release.
  `dist/sankoch-core.cyr` re-validated alloc/sys/mutex-free;
  `programs/core_smoke.cyr` tripwire green.

**Total assertions: 1,375,848 → 1,375,864** (sankoch.tcyr +16,
git_object.tcyr unchanged).

## [2.2.0] — 2026-05-01

**Preset dictionary in streaming encoders.** Three new public API
entry points — `deflate_enc_init_dict`, `zlib_enc_init_dict`,
`gzip_enc_init_dict` — mirror the existing `*_decompress_dict` paths
on the encode side. Minor bump (additive surface).

### Added — preset dictionary streaming-encoder APIs (2026-05-01)
- **`deflate_enc_init_dict(level, dst, dst_cap, dict, dict_len)`** —
  starts a streaming DEFLATE encoder with `dict[0..dict_len)`
  preloaded into the LZ77 sliding window. Hash chains are seeded for
  every 3-byte position in the dictionary, so back-references inside
  subsequent input can reach into dictionary territory. The
  dictionary itself is never emitted in the stream — caller's input
  is the only thing that produces output. Decoder must invoke
  `deflate_decompress_dict` with the same dictionary to recover the
  original bytes. Constraints: `dict_len ∈ [0, 32768]`, `dict != 0`
  if `dict_len > 0`. dict_len == 0 is equivalent to `deflate_enc_init`
  (no preload). Returns ctx pointer or 0 on error.
- **`zlib_enc_init_dict(level, dst, dst_cap, dict, dict_len)`** —
  same as zlib_enc_init but emits an FDICT-bearing zlib header
  (CMF=0x78, FLG=0x20 — FCHECK=0 satisfies `(0x78*256 + 0x20) % 31 == 0`)
  followed by a 4-byte big-endian DICTID = Adler-32(dict). Decoder
  validates DICTID against the dict it's been handed, returning
  `-ERR_CHECKSUM_MISMATCH` on mismatch (covered by
  `test_zlib_enc_dict_wrong_dict_rejected`). The encoder ctx layout
  grew from 24 to 32 bytes — `+24` now stores the header length
  (2 without FDICT, 6 with) so `zlib_enc_finish` puts the trailer
  at the right offset.
- **`gzip_enc_init_dict(level, dst, dst_cap, dict, dict_len)`** —
  preloads the inner DEFLATE encoder with the dict. **CAVEAT**:
  RFC 1952 has no FDICT equivalent, so the on-wire gzip header is
  byte-identical to the non-dict variant. Standard `gunzip` cannot
  decode the resulting stream — the consumer pair must agree on
  the dictionary out-of-band. Interoperates with zlib's
  `deflateInit2(..., 31, ...) + deflateSetDictionary` gzip-mode
  streams; testable in-tree by stripping the 10-byte gzip header
  and 8-byte trailer and feeding the inner DEFLATE to
  `deflate_decompress_dict` (see `test_gzip_enc_dict_roundtrip`).
  CRC-32 / ISIZE in the trailer cover only caller input bytes
  (the dict is not part of decompressed output).

### Changed — internal refactor (2026-05-01)
- **`deflate_enc_init` is now a thin shim over
  `deflate_enc_init_dict(level, dst, dst_cap, 0, 0)`.** Same for
  `zlib_enc_init` (calls `zlib_enc_init_dict(..., 0, 0)`) and
  `gzip_enc_init` (calls `gzip_enc_init_dict(..., 0, 0)`). The
  no-dict path is byte-identical to pre-2.2.0 — every existing
  assertion passes byte-for-byte (1,028,629 → 1,029,265 only from
  the new dict-path tests).
- Dict-validation errors return `0` (no ctx) **before** taking
  `_sankoch_mtx` — so a caller that passes a bogus `dict_len` no
  longer leaks the lock. The 2.2.2-scheduled defensive alloc-failure
  handling (INFO-01 from the 2026-04-19-pre-2.0.0 audit) still
  applies to the post-lock alloc path; this is a partial early
  improvement, not a substitute.

### Tests — +636 assertions (2026-05-01)
- `test_deflate_enc_dict_roundtrip` — round-trip via
  `deflate_decompress_dict`, byte-equal output.
- `test_deflate_enc_dict_levels` — same round-trip across levels
  1, 3, 6, 9 (covers fixed/dynamic and shallow/deep chain paths).
- `test_zlib_enc_dict_roundtrip` — verifies CMF/FLG/DICTID bytes
  in the on-wire header, then full round-trip via
  `zlib_decompress_dict`.
- `test_zlib_enc_dict_wrong_dict_rejected` — DICTID mismatch
  returns negative error.
- `test_gzip_enc_dict_roundtrip` — gzip header byte-identical to
  non-dict; inner DEFLATE round-trips via `deflate_decompress_dict`.
- `test_enc_dict_invalid_args` — `dict_len > 32768`, negative
  `dict_len`, null dict + non-zero len all return 0 across all
  three encoder families.
- `test_enc_dict_zero_len_equals_no_dict` — `dict_len == 0`
  produces a stream that round-trips via the non-dict
  `deflate_decompress`.

**Total assertions: 1,375,212 → 1,375,848** (sankoch.tcyr +636,
git_object.tcyr unchanged).

### `[lib.core]` — unchanged
- The kernel-safe profile bundle (`dist/sankoch-core.cyr`) is
  untouched at this release: dict-init code lives in
  `src/deflate.cyr` / `src/zlib.cyr` / `src/gzip.cyr`, none of
  which are part of `[lib.core]`. The kernel-safe tripwire
  (`programs/core_smoke.cyr`) re-validated clean.

## [2.1.3] — 2026-05-01

**P(-1) scaffold-hardening pass — closeout for the 2.1.x line, entry
door to the 2.2.x feature ladder.** Four parser-side findings fixed
(one HIGH, one MEDIUM, two LOW), four targeted regression tests
added, full audit at `docs/audit/2026-05-01-pre-2.2.0.md`. No public
API change; wire-format identical (every existing assertion passes
byte-for-byte). The `[lib.core]` kernel-safe profile re-validated
clean (zero alloc / sys / mutex references).

### Security — HIGH-01 fixed (2026-05-01)
- **DEFLATE stored-block raw-byte copy now bounds-checks against
  the bitreader's source length** before walking. Pre-2.1.3, a
  malformed input with `BFINAL=1`, `BTYPE=00`, valid `LEN^NLEN`
  one's-complement, and `LEN > (dlen - bpos)` would copy up to
  65,535 bytes past the source buffer. The direct-load path
  (`var data = load64(br); var bpos = load64(br + 8); … load8(data + bpos)`)
  bypassed `br_read`'s `bpos < dlen` check, so the existing valid-
  input bound (`dp + len > dst_cap`) only protected the destination.
  Adjacent process memory could leak through the decompressed
  output, or the load could fault if the source buffer ended at
  a page boundary. Reachable from `deflate_decompress`,
  `zlib_decompress`, `gzip_decompress`, and the streaming
  decompress wrapper. Fix: re-assert
  `bpos + len <= load64(br + 24)` immediately before the copy in
  both `_deflate_decompress_inner` and
  `_deflate_decompress_dict_inner`. Regression test:
  `test_err_deflate_stored_oob` — 5-byte stream, LEN=100, valid
  NLEN, expects negative error.

### Security — MEDIUM-01 fixed (2026-05-01)
- **DEFLATE dynamic-block parser caps HLIT at 286** per RFC 1951
  §3.2.7. The 5-bit HLIT field encodes 0..31 → count 257..288;
  the spec marks 287 and 288 as invalid. No exploit
  (the `all_lens[4672]` workspace has slack to absorb 320 entries),
  but the spec-invalid stream slipping through is the kind of
  thing that promotes a future correctness bug into a security one.
  Fix: `if (hlit > 286) return -ERR_CORRUPT_DATA;` immediately
  after the `+ 257` adjustment. HDIST and HCLEN don't share this
  problem — both have full-range encodings — and the patched code
  comments call this out so a mirror check doesn't get added by
  mistake. Regression test: `test_err_deflate_hlit_overflow`.

### Security — LOW fixes (2026-05-01)
- **LOW-01: zlib CINFO ≤ 7 enforced.** RFC 1950 §2.2 forbids
  CINFO > 7 (window > 32K). Pre-2.1.3 the parser checked CM but not
  CINFO; sankoch's 32K-fixed DEFLATE silently ignored oversized
  window claims. Fix: `if (((cmf >> 4) & 15) > 7) return -ERR_UNSUPPORTED_FORMAT;`
  in `_zlib_decompress_dict_inner`. Regression test:
  `test_err_zlib_cinfo_overflow`.
- **LOW-02: gzip reserved FLG bits 5-7 rejected.** RFC 1952 §2.3.1.2:
  "If any reserved bit is non-zero, a compliant decompressor must
  give an error." Fix: `if ((flg & 224) != 0) return -ERR_CORRUPT_DATA;`
  in `_gzip_decompress_member`. Regression test:
  `test_err_gzip_reserved_flg`.

### Backlogged — INFO-01
- **gzip FHCRC value not verified** when FHCRC bit is set. RFC 1952
  marks verification as a SHOULD; reference gunzip didn't enforce
  until 1.5+ and several modern impls (libdeflate, miniz, Go's
  `compress/gzip`) skip the CRC16 entirely. Implementing CRC16-IBM
  (polynomial 0xA001) is ~30 LoC; defer until a consumer actually
  generates FHCRC-bearing streams that mutate in transit.

### Process — P(-1) outputs
- **Audit document**: `docs/audit/2026-05-01-pre-2.2.0.md` (full
  finding writeups, fix rationale, test coverage, decision log).
- **Test count**: 1,028,625 → 1,028,629 (+4 audit-regression
  tests). git_object suite unchanged at 346,583. **Total: 1,375,212
  assertions across the two suites.**
- **Benchmarks**: pre/post comparison shows every patched check
  sits on a cold or error branch — hot-path deltas across the 25
  timed cases land within ±5% run-to-run noise. No regression.
- **`[lib.core]` re-validated**: `dist/sankoch-core.cyr` stays
  alloc/sys/mutex-free; kernel-safe tripwire
  (`programs/core_smoke.cyr`) green.

## [2.1.2] — 2026-05-01

**Multi-profile distlib — kernel-safe LZ4 decompress.** New
`[lib.core]` profile produces `dist/sankoch-core.cyr` (~300 lines,
10 KB) for AGNOS initrd consumption. Pure-compute LZ4 block + frame
decompress with zero alloc, zero syscalls, zero mutex. No public
API change in the full-`[lib]` profile; the extraction is file-level
only and source behavior is identical (1,375,208 assertions byte-
for-byte unchanged across the regression sweep).

### Added — kernel-safe distlib profile (2026-05-01)
- **`[lib.core]` profile in `cyrius.cyml`** lists three modules:
  `src/types.cyr`, `src/xxhash32.cyr`, `src/lz4_decode.cyr`.
  Mirrors yukti's `[lib.core]` pattern. Bundle ships as
  `dist/sankoch-core.cyr` (300 lines vs the full bundle's 4,615)
  and contains zero `alloc()`, `_sankoch_lock/unlock`, or `sys_*`
  references — verified by `grep -nE 'alloc\(|sys_|_sankoch_lock|mutex_'`
  on the bundle.
- **`src/xxhash32.cyr`** (new file, ~95 lines) — extracted batch
  xxHash32 (`xxhash32`, `_xxh32_round`, `_xxh32_rotl`, `XXH32`
  enum) from `src/checksum.cyr`. Alloc-using incremental state
  APIs (`xxhash32_init`/`_update`/`_final`) stay in checksum.cyr.
- **`src/lz4_decode.cyr`** (new file, ~165 lines) — extracted
  `lz4_decompress` and `lz4f_decompress` from `src/lz4.cyr`. The
  `LZ4F` enum (LZ4F_MAGIC, LZ4F_VERSION, LZ4F_BLOCK_MAX) moved
  here too so both halves see the constants through the include
  chain ordering.
- **`programs/core_smoke.cyr`** (new file, ~110 lines) — link-only
  invariant check. Includes ONLY the three kernel-safe modules,
  exercises `xxhash32` on three known vectors and `lz4_decompress`
  on a hand-crafted "Hello" fixture. Builds + runs in CI as the
  "Kernel-safe tripwire" gate; non-zero exit = something
  alloc/syscall-using leaked into the core subset.

### Changed — CI/release gates
- **`.github/workflows/ci.yml`** regenerates both bundles
  (`cyrius distlib && cyrius distlib core`) and fails on drift
  for either. Lint + `fmt --check` sweeps now include
  `programs/*.cyr`. New "Kernel-safe tripwire" step builds and
  runs `programs/core_smoke.cyr` after the main build.
- **`.github/workflows/release.yml`** regenerates both bundles,
  runs the kernel-safe tripwire, and ships
  `sankoch-<tag>-core.cyr` alongside `sankoch-<tag>.cyr` in the
  release archive (the existing `sankoch-*.cyr` upload glob
  matches both).

### Deferred — kernel-safe LZ4 *compress*
- The encoder's match-finder hash table is heap-allocated
  (`_lz4_htab = alloc(32768)`) and would need a caller-provided
  workspace refactor to be kernel-safe. AGNOS initrd is built
  userland-side (the kernel only decompresses), so the heap-using
  encoder stays in the full-`[lib]` profile. Revisit when a
  kernel-side compressor consumer appears — see the v2.x ladder
  in `docs/development/roadmap.md`.

## [2.1.1] — 2026-05-01

**Toolchain bump to Cyrius 5.7.48 (was 5.6.42).** Patch release —
zero source changes, wire-format identical, public API unchanged.

### Changed — toolchain pin to Cyrius 5.7.48 (2026-05-01)
- **`cyrius.cyml` pin updated to `cyrius = "5.7.48"`** (was 5.6.42).
  Skips the 5.7.0 stdlib refresh that introduced `sandhi` (HTTP /
  service-boundary stdlib) — sankoch's stdlib surface (`syscalls`,
  `string`, `alloc`, `fmt`, `vec`, `fnptr`, `thread`, `assert`) is
  unchanged across the jump and the modules involved did not gain
  any breaking API in the 5.6.x → 5.7.x transition. Full regression
  sweep on 5.7.48 is green: 1,028,625 + 346,583 = 1,375,208
  assertions; 1,649 fuzz iterations across 6 harnesses; lint clean;
  `cyrius fmt --check` clean across `src/`, `tests/tcyr/`,
  `tests/bcyr/`, `fuzz/`; distlib in sync (4574 lines, header
  bumped to v2.1.1). CI reads the toolchain pin from the manifest,
  so no workflow-yaml edits beyond the comment refresh.
- **Toolchain version sweep**: `CLAUDE.md`, `README.md`,
  `docs/development/cyrius-usage.md`, `docs/development/roadmap.md`,
  and `.github/workflows/ci.yml` reference 5.7.48. Historical entries
  in CHANGELOG and archived issue notes left as-is — they describe
  toolchain state at the time of those releases.

### Notes — yukti / sakshi CI parity
- The 5.7.x line shipped a packaging change at 5.7.48 that moved
  `cc5_aarch64` from `bin/` to the tarball top-level. Yukti's and
  sakshi's CI workflows added a defensive `[ -f "$CYRIUS_DIR/cc5_aarch64" ]`
  copy step to cover both layouts. Sankoch CI does **not** invoke
  `cc5_aarch64` — the library is built x86_64-only in CI and is
  arch-portable by virtue of being pure compression with no syscalls
  in `src/` (the security scan asserts this). No CI change required;
  if a future release adds an aarch64 cross-build lane, port the
  yukti pattern verbatim.
- Release tag policy unchanged: bare semver only (`2.1.1`, not
  `v2.1.1`). Yukti/vidya accept both shapes; sankoch does not — see
  CLAUDE.md "Do not add `v` prefix to version tags".

## [2.1.0] — 2026-04-25

**Toolchain refresh + DEFLATE compress perf — three stacked wins on
the throughput investigation surfaced by sit v0.6.4: pre-reversed
dynamic Huffman codes, 8-byte word-compare match extension, and
ring-buffer (absolute-position) match-finder. Plus a doc staleness
sweep aligning all live docs to current source/test/fuzz/distlib
counts. No public API change; wire-format identical (all SIZE lines
byte-for-byte unchanged across the bench matrix).**

### Optimized — ring-buffer match-finder, O(1) slide (2026-04-25)
- **`lz77_rebase` no longer walks the 65,536-entry hash table on every
  window slide.** The streaming encoder used to subtract `delta` from
  each entry in `_lz77_head` and `_lz77_prev` after sliding the window
  buffer — ~22% of streaming compress time on 128K text.

  Fix: hash table now stores ABSOLUTE stream-byte positions instead of
  window-relative ones. `_lz77_window_base` tracks the absolute byte
  offset of `window[0]`, advanced by O(1) on each slide. Stale entries
  (from before the most recent slide) are rejected lazily inside
  `_lz77_find_match` via a single extra `chain < base` check per chain
  iteration — no batch walk. Boundary safety: the new check guarantees
  `chain - base >= 0` before any byte access via the chain offset.

  Batch compress paths (`deflate_compress_*` etc.) never advance
  `_lz77_window_base` — `lz77_init` resets it to 0 — so abs_pos == win_pos
  in batch mode and behavior is unchanged. SIZE lines byte-for-byte
  identical to the previous baseline across the full bench matrix
  (1K/4K/16K/64K/128K/256K text + zeros + rand, DEFLATE/zlib/gzip,
  levels 1/3/6/9, batch + streaming).

### Metrics — streaming compress (50 iters/op, best of 3 stable runs)
- `stream deflate L1 text 128K`: 2,670,557 → 2,372,713 ns/op (**−11.2%**)
- `stream deflate L6 text 128K`: 2,724,857 → 2,385,036 ns/op (**−12.5%**)
- `stream zlib L6 text 128K`:    2,914,542 → 2,615,973 ns/op (**−10.2%**)
- `stream gzip L6 text 128K`:    3,087,046 → 2,756,579 ns/op (**−10.7%**)
- `deflate L6 text 4K` (batch):  157,672 → 155,884 ns/op (flat — batch
  path keeps window_base=0, no behavior change)

### Combined (all three Unreleased perf wins) vs pre-Unreleased baseline
- `stream zlib L6 text 128K` end-to-end ~−17-20% (bit-reverse + 8-byte
  match + ring-buffer stack)
- `deflate c rand 4K`: −16.2% (entirely from bit-reverse — random has
  no long matches and no window slides)
- `deflate L6 text 4K`: −9.7% (bit-reverse + 8-byte match — batch
  doesn't slide so ring-buffer doesn't apply)

### Roadmap
- Closes the **ring-buffer LZ77 match-finder** v2.x candidate. The
  rebase-walk-on-slide cost is now O(1) instead of O(HASH_SIZE).

**Prior wins on the same throughput investigation, still in this
Unreleased section:** pre-reversed dynamic Huffman codes (lower in this
section), 8-byte word-compare match extension (lower in this section).

### Changed — toolchain bump to Cyrius 5.6.42 (2026-04-25)
- **`cyrius.cyml` pin updated to `cyrius = "5.6.42"`** (was 5.6.34).
  No source changes required — sankoch's stdlib surface (`syscalls`,
  `string`, `alloc`, `fmt`, `vec`, `fnptr`, `thread`, `assert`) has the
  same public API across the jump. Full regression sweep on 5.6.42 is
  green: 1,028,625 + 346,583 = 1,375,208 assertions; 1,649 fuzz
  iterations across 6 harnesses; lint clean; `cyrius fmt --check`
  clean across `src/`, `tests/tcyr/`, `tests/bcyr/`, `fuzz/`; distlib
  in sync. CI reads the toolchain pin from the manifest, so no
  workflow-yaml edits beyond the comment refresh.
- **Toolchain version sweep**: `CLAUDE.md`, `README.md`,
  `docs/development/cyrius-usage.md`, and `.github/workflows/ci.yml`
  reference 5.6.42. Historical entries in CHANGELOG and archived issue
  notes left as-is — they describe toolchain state at the time of
  those releases.

### Docs — stale-data sweep (2026-04-25)
- **Source / test / fuzz / distlib counts updated to current truth**
  in `CLAUDE.md` (Current State block + bench-command comments),
  `README.md` (Architecture table + summary line + bench-command
  comments), `docs/development/roadmap.md` (File Summary table re-headed
  "current — 2.1.0", with current line
  counts and assertion totals), and `docs/development/cyrius-usage.md`
  (test command comment for `git_object.tcyr`). Previous figures still
  pointed at the v2.0.0 cut: 4,369 source lines, 1,028,759 assertions,
  1,564 fuzz iterations, 4,351 distlib lines. Current truth post-2.0.3
  + Unreleased perf wins: **4,574** source lines across 12 modules,
  **1,375,208** assertions (the git_object suite grew 134 → 13,929 →
  346,583 across the 2.0.2 / 2.0.3 cl-tree depth-cap regression
  fixtures), **1,649** fuzz iterations across 6 harnesses,
  **4,597**-line distlib bundle.
- **Status / distribution lines refreshed** in `CLAUDE.md`:
  "Status: 2.0.0 — shipping" → "Status: 2.0.3 (stable)";
  "Distribution: 2.0.0 lands in the next Cyrius lang release" →
  notes that 2.0.2 landed in cyrius 5.6.34, 2.0.3 in 5.6.35, and
  the current 5.6.42 toolchain ships 2.0.3 as `lib/sankoch.cyr`.
- **Roadmap header**: "Status: Stable (v2.0.0)" → "Status: Stable
  (v2.0.3)" (already done in the perf-fix commit).
- Historical CHANGELOG entries, audit reports, and archived issue
  docs intentionally left unchanged — they describe state at the
  time of writing and shouldn't be retconned.

### Optimized — 8-byte match extension in `_lz77_find_match` (2026-04-25)
- **Inner match-extend loop now compares 8 bytes per iteration via
  `load64` + word XOR, falling back to byte-at-a-time for the last
  partial chunk.** Previously every match-extension step was four ops
  per byte (two `load8`, compare, increment); now full 8-byte chunks
  cost the same four ops. ~8× speedup on the all-matching path; tail
  identical to the old code so wire-format and match length are
  unchanged. Boundary safety: the 8-byte loop only fires while
  `mlen + 8 <= max_len`, and `max_len = min(LZ77_MAX_MATCH, src_len -
  pos)` with `chain < pos`, so both `src + chain + mlen + 7` and
  `src + pos + mlen + 7` stay strictly inside the input buffer.

  Stacks cleanly on top of the bit-reversal fix below (independent
  hot-path component — Huffman emit vs LZ77 match-finder).

### Optimized — dynamic Huffman codes pre-reversed at build (2026-04-25)
- **Pre-reverse dynamic Huffman codes once at build time, not on every
  emit.** `_deflate_write_syms_dynamic` and `_deflate_write_dynamic_header`
  previously ran a per-bit reversal loop inside the per-symbol emit
  loop — every literal paid one, every match paid two (length code +
  distance code), every cl-stream symbol in the header paid one. The
  fixed-Huffman encoder already pre-reversed at build (`_deflate_build_enc_fixed`,
  matching `_deflate_build_enc_dist`); the dynamic path inherited
  unreversed canonical codes from `_huff_build` (which the decoder
  slow-path comparison still needs) and reversed on the fly.

  Fix: new `huff_build_enc_codes(lengths, num_symbols, out_codes_rev)`
  in `src/huffman.cyr` produces canonical codes pre-reversed for
  LSB-first emission. Three call sites in `src/deflate.cyr`
  (`_deflate_write_dynamic_header` cl-codes build, `_dyn_flush_subblock`
  litlen + dist code build) switch from `_huff_build` to the new
  helper. The three per-symbol reverse loops in
  `_deflate_write_syms_dynamic` and the cl-emit loop in
  `_deflate_write_dynamic_header` are gone — emit is one `bw_write` per
  code with a single load.

  Decoder paths untouched (still call `_huff_build`, `out_codes` stays
  unreversed for the slow-path acc-vs-code comparison in `_huff_decode`).

  Wire-format identical: all SIZE lines byte-for-byte unchanged across
  the bench matrix (1K/4K/16K/64K/128K/256K text + zeros + rand,
  DEFLATE/zlib/gzip/LZ4/LZ4F, levels 1/3/6/9, batch + streaming).
  Full regression suite (1,028,625 + 346,583 = 1,375,208 assertions),
  fuzz harnesses (1,564 round-trips across both files), and reference-CLI
  byte-equality tests stay green.

### Combined metrics vs pre-Unreleased baseline (50 iters/op)
- `deflate c rand 4K`: 511,901 → 428,786 ns/op (**−16.2%** — almost
  entirely from the bit-reverse fix; random has near-zero long matches)
- `deflate L6 text 4K`: 172,649 → 157,672 ns/op (**−8.7%** — both
  fixes contribute roughly evenly)
- `zlib c text 4K`: 179,226 → 165,366 ns/op (−7.7%)
- `deflate c text 4K`: 170,824 → 159,415 ns/op (−6.7%)
- `stream zlib L6 text 128K`: ~3.14 ms → ~2.91 ms (−7.1% — closest
  bench in the matrix to sit's 1MB workload shape)
- `stream gzip L6 text 128K`: ~3.31 ms → ~3.09 ms (−6.7%)
- `deflate L3 text 4K`: 162,330 → 156,273 ns/op (−3.7% — fixed-Huffman
  path benefits from the 8-byte match extend; bit-reverse fix doesn't
  apply to fixed path which was already pre-reversed)
- Decoder path: noise (untouched by both fixes)
- LZ4 / LZ4F: untouched (separate match-finder); within bench noise

### Roadmap
- Two foundational items on the **DEFLATE compress/decompress
  throughput investigation** (sit v0.6.4 perf review). Lower constant
  factor, no algorithm-shape change, wire-format identical.
- Still ahead, in roughly the order they're worth doing: `good_length`
  early-exit in the level-6+ chain walk (zlib's strategy: stop chasing
  the chain once the current best is already long enough); ring-buffer
  match-finder (drops `lz77_rebase` cost in streaming); PCLMULQDQ
  CRC-32 (already deferred separately).


### Optimized
- **Pre-reverse dynamic Huffman codes once at build time, not on every
  emit.** `_deflate_write_syms_dynamic` and `_deflate_write_dynamic_header`
  previously ran a per-bit reversal loop inside the per-symbol emit
  loop — every literal paid one, every match paid two (length code +
  distance code), every cl-stream symbol in the header paid one. The
  fixed-Huffman encoder already pre-reversed at build (`_deflate_build_enc_fixed`,
  matching `_deflate_build_enc_dist`); the dynamic path inherited
  unreversed canonical codes from `_huff_build` (which the decoder
  slow-path comparison still needs) and reversed on the fly.

  Fix: new `huff_build_enc_codes(lengths, num_symbols, out_codes_rev)`
  in `src/huffman.cyr` produces canonical codes pre-reversed for
  LSB-first emission. Three call sites in `src/deflate.cyr`
  (`_deflate_write_dynamic_header` cl-codes build, `_dyn_flush_subblock`
  litlen + dist code build) switch from `_huff_build` to the new
  helper. The three per-symbol reverse loops in
  `_deflate_write_syms_dynamic` and the cl-emit loop in
  `_deflate_write_dynamic_header` are gone — emit is one `bw_write` per
  code with a single load.

  Decoder paths untouched (still call `_huff_build`, `out_codes` stays
  unreversed for the slow-path acc-vs-code comparison in `_huff_decode`).

  Wire-format identical: all SIZE lines byte-for-byte unchanged across
  the bench matrix (1K/4K/16K/64K/128K/256K text + zeros + rand,
  DEFLATE/zlib/gzip/LZ4/LZ4F, levels 1/3/6/9, batch + streaming).
  Full regression suite (1,028,625 + 346,583 = 1,375,208 assertions),
  fuzz harnesses (1,564 round-trips across both files), and reference-CLI
  byte-equality tests stay green.

### Metrics (50 iters/op, 4KB text where not noted)
- `deflate c rand 4K`: 511,901 → 414,962 ns/op (**−19.0%** —
  literal-heavy input, no LZ77 matches eating the budget, so the
  reverse-loop savings dominate)
- `zlib c text 4K`: 179,226 → 167,443 ns/op (−6.6%)
- `zlib L9 text 4K`: 176,564 → 165,386 ns/op (−6.3%)
- `deflate L6 text 4K`: 172,649 → 166,064 ns/op (−3.8%)
- `gzip c text 4K`: 185,897 → 180,954 ns/op (−2.7%)
- `deflate L1 text 4K`: 152,265 → 152,011 ns/op (noise — fixed-Huffman
  path was already pre-reversed)
- Decoder path: untouched, throughput within noise (`deflate d text 4K`
  15,760 → 16,113 — change is decoder-side noise, not a regression)

### Roadmap
- Down-payment on the **DEFLATE compress/decompress throughput
  investigation** roadmap item (surfaced by sit v0.6.4 perf review).
  Foundational: lower constant factor without changing algorithm shape.
  The bigger structural wins still ahead — 8-byte match extension in
  `_lz77_find_match`, `good_length` chain early-exit at level ≥ 6,
  ring-buffer match-finder — each lands in its own change.

## [2.0.3] — 2026-04-24

**Critical fix to the 2.0.2 fix: code-length redistribution loop now
terminates on Kraft-sum, not on overflow-leaf-count.**

### Fixed
- **`zlib_compress` (and `deflate_compress` / `gzip_compress` at level
  ≥ 4) still produced non-decodable output for inputs whose cl-tree
  natural Huffman depth landed at `max_bits+2` or deeper.**
  Filed in `docs/development/issues/archived/2026-04-24-zlib-compress-2.0.2-partial-fix-2-remaining-inputs.md`.
  The 2.0.2 fix landed `_huff_redistribute` to cap code lengths at
  `max_bits` while preserving the Kraft inequality, but used zlib's
  `gen_bitlen` shortcut: `overflow -= 2` per iteration, looping until
  overflow == 0. That count-based termination is correct only when
  every overflow leaf came from depth `max_bits+1`. When the natural
  Huffman tree had any leaf at depth `max_bits+2` or deeper (e.g. on
  inputs with very skewed cl symbol frequencies — typical of larger
  sit tree objects with many singleton repeat-codes interleaved with
  one or two super-common code lengths), the loop ended one or more
  iterations short and left the cl tree silently over-subscribed. For
  the 1504-byte repro, post-redistribution Kraft was 33024 vs target
  32768 — off by exactly `2^(15-7) = 256`, one missed iteration. The
  encoder built a malformed code table from those lengths; the
  resulting bit-stream couldn't be decoded by either sankoch's own
  decoder (`-ERR_INVALID_HUFFMAN`) or reference Python `zlib.decompress`
  (`Error -3 invalid code lengths set`). 51/53 sit tree objects from
  the 100-commit fixture round-tripped on 2.0.2; 2 still failed.

  Fix: `_huff_redistribute` now loops on the Kraft sum directly,
  exiting when `kraft == 2^15`. Each iteration removes a known fixed
  amount (`2^(15-max_bits)`), and starting from a complete natural
  Huffman tree the post-clip Kraft is always a multiple of that
  amount, so the loop terminates with Kraft exactly at the target —
  unconditionally, regardless of how deep the over-long leaves were.
  The redistribution comment block now flags zlib's `overflow -= 2`
  shortcut as the trap and documents why Kraft-sum termination is
  correct.

  Wire-format identical for inputs that already round-tripped on
  2.0.2 (the post-clip Kraft already hit target, redistribution loop
  ran zero times). The 751-byte parent-issue input still produces a
  660-byte zlib stream byte-identically; the 1504/2021-byte
  partial-fix-issue inputs go from non-decodable to decodable at
  1243/1634 bytes (one extra byte each vs the broken 2.0.2 output —
  the cost of a correct cl tree).

### Added
- `tests/tcyr/git_object.tcyr`: four new regressions targeting the
  bug class. `test_tree_1504_byte_regression` /
  `test_tree_2021_byte_regression` use the synthetic `_build_tree`
  helper (now upgraded with a seed parameter and a stronger LCG hash
  generator) to cover the 32-entry / 43-entry shapes through every
  dynamic level. `test_real_sit_tree_1504_byte_roundtrip` /
  `test_real_sit_tree_2021_byte_roundtrip` are the load-bearing
  tests: they read the actual sit tree-object bytes from the
  archived issue repros via a small `_read_repro` syscall helper
  (SYS_OPEN + SYS_READ + SYS_CLOSE) and verify roundtrip across all
  six dynamic levels. The synthetic `_build_tree` does NOT trigger
  the natural-depth-≥-max_bits+2 case across any seed sweep we
  tried — only real SHA-hash-derived byte distributions push the
  cl tree past the count-based redistribution's blind spot, so the
  file-read tests are the regression that would actually fail on
  pre-2.0.3 code (verified by stashing the fix and re-running:
  every byte-match assertion in those two tests fires). Suite now
  reports 346,583 assertions (was 13,929 on 2.0.2).
- `tests/tcyr/git_object.tcyr` `test_tree_shape_sweep_roundtrip`
  extended from 1..20 entries with one seed to 1..50 entries with
  five seeds — broad coverage even though the synthetic builder
  doesn't reach the deep-natural-depth case in the file-read tests.
- `fuzz/fuzz_deflate.fcyr` `tree_entries` table now includes 32 and
  43 (the 1504/2021-byte points), 75, and continues to 120 — 55
  outer iterations × 9 levels = 495 sub-runs of the tree-shape
  round-trip harness per fuzz invocation.

### Downstream
- **cyrius v5.6.35** can now bump its `cyrius.cyml` `[release]` pin
  from sankoch 2.0.1 to 2.0.3 and flip
  `tests/regression-sit-status.sh`'s `CYRIUS_V5635_SHIPPED` guard.
- **sit**: post-commit `read_object` verify in `cmd_commit` is now
  safe to revert; `fl_alloc` swap stays as the cyrius v5.6.34
  alloc-grow mitigation.

## [2.0.2] — 2026-04-24

**Critical fix: dynamic-block code-length-tree depth limit.**

### Fixed
- **`zlib_compress` (and `deflate_compress` / `gzip_compress` at level
  ≥ 4) produced non-decodable output for inputs whose code-length
  alphabet's natural Huffman depth exceeded 7 bits.**
  Reported in `docs/development/issues/2026-04-24-zlib-compress-non-roundtrip-on-tree-shaped-input.md`,
  discovered during cyrius v5.6.35 triage of sit's "symptom 2 of 2"
  memory anomaly at scale. Affected any input whose dynamic block
  produced a cl-symbol frequency distribution skewed enough that the
  natural Huffman tree on the 19-symbol code-length alphabet pushed
  past 7 bits (e.g. one super-common literal-length plus rare
  repeat-codes). Tree-shaped inputs from sit's git tree objects hit
  this regularly: 50/300 tree objects in sit's 100-commit fixture
  failed standalone roundtrip; the smallest minimal repro was a
  484-byte truncation of one such tree. RFC 1951 §3.2.7 caps the
  code-length alphabet at 7 bits, and sankoch wrote each cl_len in a
  3-bit header field — so any cl length above 7 aliased on the
  decoder side, leaving the cl tree malformed and the lit/dist
  length stream unreadable. Reference Python `zlib.decompress`
  rejected the same byte streams with `Error -3 invalid code lengths
  set`, matching sankoch's own decoder return of `-ERR_INVALID_HUFFMAN`.

  The root cause was `huff_compute_lengths` having no notion of an
  alphabet-specific max code length: it clamped each individual leaf
  at `HUFF_MAX_BITS=15`, but that clamp (a) could not enforce the
  cl alphabet's 7-bit ceiling, and (b) when it did fire on the lit/
  dist alphabets at depth > 15, broke the Kraft inequality by
  shortening individual codes without redistributing the saved code
  space.

  Fix: `huff_compute_lengths` gains a fifth `max_bits` parameter, the
  buggy individual-leaf clamp is removed, and a new helper
  `_huff_redistribute` runs after the natural-Huffman DFS. It applies
  zlib's iterative `gen_bitlen` algorithm (zlib `trees.c`): every
  leaf at depth > max_bits is moved down to max_bits, then pairs of
  overflow leaves are paid for by extending one shorter leaf by one
  bit (its slot splits into two at length+1) — keeping
  Σ 2^(-len_i) = 1 exactly. Lengths are then reassigned to symbols
  in descending-frequency order so optimality up to the cap is
  preserved. Three call sites updated: cl tree at max_bits=7,
  litlen and dist trees at max_bits=15.

  Wire-format identical for inputs that already roundtripped on
  2.0.1 (the natural-depth tree was already ≤ max_bits, so the
  redistribution short-circuits). Compression ratio unchanged: the
  751-byte issue input still produces a 660-byte zlib stream at
  level 6, byte-identical to what 2.0.1 emitted — but now decodable.

### Added
- `tests/tcyr/git_object.tcyr`: three regressions covering the bug
  class — `test_tree_shape_sweep_roundtrip` sweeps 1..20 entries
  through the failing band; `test_tree_751_byte_regression` pins the
  exact 16-entry tree from the issue (asserts `n == 751`);
  `test_tree_513_byte_regression` cycles every level on an 11-entry
  tree from inside the 507-520 failing band. The `_build_tree`
  helper produces deterministic tree objects mimicking real git
  format. Suite now reports 13929 assertions (was 134).
- `fuzz/fuzz_deflate.fcyr`: two new harnesses targeting the bug
  class. `fuzz_tree_shape_roundtrip` (5 seeds × 8 entry counts × 9
  levels) generates random-but-tree-shaped inputs straddling the
  484/507/520/740/751 failing bands. `fuzz_skewed_freq_roundtrip` (6
  seeds × 5 sizes × 6 levels) emits Fibonacci-ish literal frequency
  distributions to drive `_huff_redistribute` past its short-circuit.
  Adds 70 outer iterations on top of the existing 1564 — but exposes
  the bug class that uniform-random fuzz inputs cannot reach.

### Changed
- **Toolchain pin**: `cyrius.cyml` updated to `cyrius = "5.6.34"`.
  This is the toolchain release that bundles sankoch 2.0.2 into the
  Cyrius stdlib as `lib/sankoch.cyr`, and the version the in-flight
  cyrius v5.6.35 picks up to retire sit's post-commit `read_object`
  verify mitigation.
- Docs sweep: README, CLAUDE.md, `docs/development/cyrius-usage.md`,
  and `.github/workflows/ci.yml` reference 5.6.34. Roadmap and
  CHANGELOG history references to 5.5.22 are left as-is — they
  describe the toolchain at the time of those releases.

### Downstream
- **cyrius v5.6.35** (in-flight): pins this sankoch tag in
  `cyrius.cyml`, and adds a `tests/regression-sit-status.sh` gate
  that runs sit's 100-commit fixture and asserts `sit fsck`
  reports 0 bad.
- **sit**: the post-commit `read_object` verify added as a
  mitigation for this bug can be reverted once cyrius v5.6.35 ships
  with sankoch 2.0.2.

## [2.0.1] — 2026-04-21

**Toolchain refresh + Adler-32 streaming perf. No API or wire-format
change.**

### Changed
- **Toolchain**: Cyrius 5.4.7 → **5.5.22**. No source changes required
  — the stdlib modules sankoch consumes (`syscalls`, `string`, `alloc`,
  `fmt`, `vec`, `fnptr`, `thread`, `assert`) keep the same public API
  across the jump. Notable 5.5.x stdlib evolution, none of which
  affects sankoch's Linux x86_64 path: `syscalls` split into
  arch-dispatched files (x86_64 / aarch64 / windows); `alloc` added
  per-OS dispatch (Windows `VirtualAlloc` at 5.5.0; macOS mmap at
  5.5.16 — Darwin has no brk); `thread` moved the clone trampoline
  into inline asm (fixes the `majra-cbarrier` crash at 5.5.10);
  `fnptr` raised the fncallN ceiling from 6 to 8 and gained a Win64
  shadow-space shim at 5.5.7. Two late scaffold wins: 5.5.21 fixed
  the SSE m128 / inline-asm 16-byte-alignment codegen bug, and
  5.5.22 landed `cyrfmt --write` / `-w` (closes the "cyrius fmt
  in-place mode" scaffold follow-up on sankoch's roadmap).
- **`cyrius.cyml` pin** updated to `cyrius = "5.5.22"`. CI extracts
  the toolchain version from this line, so no workflow-yaml edits
  beyond a comment refresh.
- **Docs sweep**: CLAUDE.md, README.md, roadmap, cyrius-usage doc
  refreshed to reference 5.5.22. Roadmap's `cyrius fmt` scaffold
  entry moved from "blocked" to closed; the `cyrfmt` workflow in
  `docs/development/cyrius-usage.md` now uses `cyrfmt --write`.
  Deferred `PCLMULQDQ` CRC-32 item is no longer gated on asm
  support — Cyrius 5.5.x exposes raw `asm { byte; … }` blocks
  (`lib/thread.cyr:_thread_spawn` uses them). Item stays deferred on
  priority grounds (table-driven CRC-32 is fast enough for today's
  consumers), not capability.

### Optimized
- **Adler-32 streaming path now matches batch throughput**
  (closes INFO-02 from `docs/audit/2026-04-19-pre-2.0.0.md`).
  `adler32_update` gained the same 16-byte unrolled closed-form inner
  loop as batch `adler32`. Safe within the NMAX window — the block
  bound ensures s1/s2 cannot overflow i64 between modulo reductions.
  Wire-format identical; 128 KB streaming zlib is ~6 % faster end-to-
  end, and the checksum path itself roughly doubles in throughput
  (~300 MB/s → ~620 MB/s on 4 KB chunks). Fuzz (196 streaming
  round-trips) and the incremental known-vector test remain green.

## [2.0.0] — 2026-04-19

**Stable cut. Closes the v2.0.0 track.**

The four v2.0.0-track feature areas — 1.5.0 adaptive DEFLATE block
splitting, 1.6.0 LZ4 multi-block frames, 1.6.1 xxHash32 spec
compliance, 1.7.0 true incremental streaming across all four formats
(DEFLATE / zlib / gzip / LZ4F) — are all shipped and production-
settled. 2.0.0 declares the API stable and closes out the P(-1)
audit findings. No new features; no API changes from 1.7.0.

See `docs/audit/2026-04-19-pre-2.0.0.md` for the pre-release audit.

### Fixed (from the pre-2.0.0 audit)
- **LOW-01: `stream_compress_finish` / `stream_decompress_finish`
  now validate mode.** Previously, calling the wrong finish on a
  mismatched-mode ctx would dispatch `deflate_enc_finish` against a
  buffer pointer (or vice versa) and crash or emit garbage. Both
  functions now return `-ERR_INVALID_INPUT` up front if the ctx's
  mode doesn't match. Test: `test_stream_mode_mismatch`.
- **LOW-02: dead encoder-accessor helpers removed.**
  `_denc_load_level` and `_denc_state` in `src/deflate.cyr` were
  prospective getters that never got used. `_denc_err` stays.

### Known limitations (not blocking 2.0.0)
- **INFO-01**: `*_enc_init` functions don't check `alloc()` return
  for OOM — inherited project-wide pattern, rarely triggered by the
  auto-growing bump allocator. Backlogged for a v2.x hardening pass.
- **INFO-02**: `adler32_update` is byte-at-a-time; batch `adler32`
  uses a 16-byte unroll. `crc32_update` already has the matching
  unroll. Backlogged as a v2.x perf item.

### No public-API breaks vs 1.7.0
Anything compiling against 1.7.0 compiles + runs against 2.0.0
unchanged. Same function signatures, same return semantics, same
wire-format output byte-for-byte.

### Metrics
- **Source**: 4369 lines across 12 modules.
- **Tests**: 1028625 + 134 = 1028759 assertions; 0 failures.
- **Fuzz**: 1564 iterations across both harnesses; 0 failures.
- **Cleanliness**: `cyrius build` 0 warnings, `cyrius lint` 0,
  `cyrius fmt --check` clean.
- **SIZE md5** (batch + streaming lines):
  `83a039b0bbaa40dbbaca4f7fd4961197` — unchanged from 1.7.0.
- **End-to-end reference compatibility** still holds:
  `zlib.decompress`, `gunzip`, `lz4 -dc` each accept our streamed
  output byte-for-byte.

### Roadmap
- v2.0.0 → **shipped**.
- v2.x candidates (post-2.0.0, no commitment): true incremental
  decompression; ring-buffer LZ77 match-finder (replaces the
  slide-rebase scheme); `<fmt>_enc_init_dict` with preset dictionary;
  configurable LZ4F block-max size; Adler-32 16-byte unroll in the
  incremental path; defensive `alloc()` failure handling.
- Long-term (separate major version or separate crate): Zstandard,
  LZMA, Brotli, GPU texture codecs.

## [1.7.0] — 2026-04-19

**True incremental streaming across all four formats + MED-01 closed.
Third of four v2.0.0-track features.**

Before 1.7.0, `stream_compress_finish` accumulated the caller's full
input in a growing buffer and then called the batch compressor once.
Useless for inputs larger than memory. 1.7.0 replaces that with
per-format `*_enc_init/write/finish` triplets that emit compressed
output as each chunk arrives; `stream.cyr` dispatches to them. All
four formats stream now: DEFLATE (foundation), zlib and gzip (thin
wrappers over `deflate_enc_*` with incremental Adler-32 / CRC-32
trailers), and LZ4F (multi-block frame with per-64KB-block emit and
incremental xxHash32 content checksum).

The 1.6.1 audit's MED-01 — direct-entry batch APIs bypassing
`_sankoch_mtx` — is closed. Every public function that touches shared
mutable state now takes the mutex and delegates to an unlocked
`_*_inner` variant; internal callers use the inner variants to avoid
self-deadlock.

### Added
- **`deflate_enc_init(level, dst, dst_cap)` / `_write(ctx, chunk, len)`
  / `_finish(ctx)`** (`src/deflate.cyr`). 64 KB sliding window,
  slides every 32 KB with `lz77_rebase(delta)` keeping the hash
  tables consistent. LOOKAHEAD = 258 bytes held back during `_write`
  so matches can extend across chunks; `_finish` processes the full
  window. Dynamic path reuses 1.5.0 adaptive block splitting via
  three new primitives refactored out of the batch path —
  `_dyn_reset` / `_dyn_collect_at` / `_dyn_flush_subblock` — so
  batch and streaming share sub-block emit code. Fixed path
  (levels 1-3) emits one continuous BFINAL=0 block then a 5-byte
  BFINAL=1 stored-LEN=0 trailer; lazy matching disabled in the
  streaming fixed path (greedy only).
- **`zlib_enc_init/write/finish`** (`src/zlib.cyr`) wrapping
  `deflate_enc_*` with CMF/FLG header and a big-endian Adler-32
  trailer. Incremental Adler-32 in `src/checksum.cyr`:
  `adler32_init/update/final`.
- **`gzip_enc_init/write/finish`** (`src/gzip.cyr`) wrapping
  `deflate_enc_*` with a 10-byte gzip header and a little-endian
  CRC-32 + ISIZE trailer. Incremental CRC-32:
  `crc32_init/update/final`.
- **`lz4f_enc_init/write/finish`** (`src/lz4.cyr`). Accumulates up
  to `LZ4F_BLOCK_MAX = 65536` bytes, emits one LZ4 block per full
  buffer (B.Indep=1 makes each block independent), incremental
  xxHash32 across the frame. New checksum API: `xxhash32_init`
  (seed=0, stripe accumulators initialized), `xxhash32_update`
  (partial-stripe buffer + full-stripe direct processing),
  `xxhash32_final` (short vs long path by `total_len >= 16`).
- **`FORMAT_LZ4F = 5`** in `src/types.cyr`. Batch
  `compress(FORMAT_LZ4F, …)` and `decompress(FORMAT_LZ4F, …)` now
  dispatch through `_compress_inner` / `_decompress_inner`.
- **Rewritten `src/stream.cyr`**: `stream_compress_init(format,
  level, dst, dst_cap)` dispatches to the right `*_enc_init`;
  `stream_write` dispatches to the right `*_enc_write`;
  `stream_compress_finish(ctx)` dispatches to `*_enc_finish` and
  returns total bytes written. Decompression side unchanged
  (still buffers then batch-decompresses — true incremental
  decompression is future work). `FORMAT_LZ4` (raw block format)
  returns 0 from `stream_compress_init` — use `FORMAT_LZ4F` for
  streaming LZ4.

### Changed (MED-01 closed)
- Every batch public compression / DEFLATE-decompression entry
  takes `_sankoch_mtx` and delegates to a new internal
  `_*_inner(...)` function:
  - `lz4_compress`, `lz4f_compress`
  - `deflate_compress`, `deflate_compress_level`,
    `deflate_decompress`, `deflate_decompress_dict`
  - `zlib_compress`, `zlib_compress_level`, `zlib_decompress`,
    `zlib_decompress_dict`
  - `gzip_compress`, `gzip_compress_level`, `gzip_decompress`
- `lib.cyr`'s `_compress_inner` / `_decompress_inner` call the
  `_*_inner` variants directly (avoids double-lock via `compress()`
  wrapper).
- `lz4_decompress` / `lz4f_decompress` stay lock-free — they touch
  no shared mutable state.
- **Contract**: a live streaming encoder holds `_sankoch_mtx` from
  `enc_init` through `enc_finish`. On the same thread, `compress()`
  / `decompress()` calls in between deadlock (non-recursive mutex).
  Document this as a single-threaded invariant; concurrent
  encoders across threads serialize naturally.
- `_deflate_build_len_lookup` / `_dist_lookup` switched to forward
  iteration — audit INFO-01 from 2026-04-19.md. ~285 comparisons
  instead of ~7.4K at startup.

### Tests (selected — 1028623 total assertions, 0 failures)
- `test_deflate_enc_smoke/chunked/empty/fixed/slide/levels/window_boundary/varied_chunks`
  — cross-level, boundary, byte-at-a-time, 100 KB slide + rebase
- `test_zlib_enc_roundtrip/empty`, `test_gzip_enc_roundtrip/empty`,
  `test_lz4f_enc_roundtrip/multiblock/empty`
- `test_adler32_incremental`, `test_crc32_incremental`,
  `test_xxhash32_incremental` — each checks byte-at-a-time and
  varied-chunk updates against the batch function
- `test_stream_format_dispatch` — DEFLATE/ZLIB/GZIP/LZ4F through
  `stream_compress_*`; verifies `FORMAT_LZ4` raw-block is rejected
- `test_compress_dispatch_lz4f` — batch `compress(FORMAT_LZ4F, ...)`
- `test_enc_error_paths` — dst-overflow poisons ctx, sticky error,
  mutex released on error, subsequent compress works
- `test_enc_zero_write` — `enc_write(ctx, _, 0)` is a no-op

### Fuzz (new — 204 streaming iterations, 0 failures)
- `fuzz_deflate_stream` — 120 iters: 5 seeds × 6 sizes
  (0 / 1 KB / 64 KB / 65536 / 100 KB / 200 KB) × 4 levels
- `fuzz_zlib_stream` — 36 iters: 3 seeds × 4 sizes × 3 levels
- `fuzz_gzip_stream` — 36 iters: 3 seeds × 4 sizes × 3 levels
- `fuzz_lz4f_stream` — 12 iters: 3 seeds × 4 sizes, random chunks
  up to 16 KB (crosses the 64 KB LZ4 block boundary)

### End-to-end reference-CLI validation
- `zlib_enc_*` output on 100 KB decoded by Python `zlib.decompress`,
  md5 matches expected input.
- `gzip_enc_*` output on 100 KB decoded by `gunzip`, md5 matches.
- `lz4f_enc_*` output on 150 KB decoded by `lz4 -dc`, md5 matches.

### Metrics
- **Source**: ~3770 lines across 12 domain modules.
- **Tests**: 1028623 assertions (many from large per-byte round-trip
  checks in streaming tests), 0 failures.
- **git_object suite**: 134 assertions, 0 failures.
- **Fuzz**: 1564 iterations across both harnesses, 0 failures.
- **Cleanliness**: `cyrius build` 0 warnings, `cyrius lint` 0,
  `cyrius fmt --check` clean, `cyrius vet` 18/0/0.
- **Streaming throughput** (128 KB input, 4 KB chunks, 50 iters):
  - `stream deflate L1 text`: 3.25 ms/op (~40 MB/s)
  - `stream deflate L6 text`: 3.27 ms/op
  - `stream zlib L6 text`: 3.59 ms/op
  - `stream gzip L6 text`: 3.75 ms/op
  - `stream lz4f text`: 1.25 ms/op (~105 MB/s)
- **Streaming output sizes** vs batch (128 KB text, level 6):
  - `stream_deflate6_text_128K = 440` (batch: ~440 interpolated)
  - `stream_zlib6_text_128K = 446`
  - `stream_gzip6_text_128K = 458`
  - `stream_lz4f_text_128K = 647` (byte-identical to batch `lz4f_text_128K`)
- **Batch SIZE lines** unchanged from 1.6.1 baseline (md5
  `085f17f1227b863a21597969dea9a74a` on the original 35 entries).

### Breaking changes
- `stream_compress_init` signature: `(format, level)` →
  `(format, level, dst, dst_cap)`. Output dst is now provided at
  init, not finish.
- `stream_compress_finish` signature: `(ctx, dst, dst_cap)` →
  `(ctx)`. Returns total bytes written to the dst passed at init.
- `FORMAT_LZ4` is no longer accepted by `stream_compress_init` —
  use `FORMAT_LZ4F` for streaming LZ4.

No downstream consumer has shipped against these stream APIs
(CLAUDE.md lists all consumers as planned). The break was taken
deliberately to match the incremental shape for 1.7.0+.

### Roadmap
- v1.7.0 "True incremental streaming + MED-01" → **shipped**
  (third of four v2.0.0-track features).
- Next: **v2.0.0** — cut once the feature stack is stable. Any
  remaining scaffolding / polish work lives in 1.7.x point releases.
- Follow-up candidates for 1.7.x (not blocking v2.0.0): true
  incremental decompression; ring-buffer match-finder (replaces
  the slide-rebase scheme); zlib/gzip `_enc_*_dict` with preset
  dictionary; LZ4F with configurable block-max size.

## [1.6.1] — 2026-04-19

**xxHash32 spec-compliance fix + P(-1) scaffold hardening.**

During the P(-1) pass before v1.7.0, a deep audit of `src/checksum.cyr`
turned up that our `xxhash32` was the short-length variant only and
additionally used the wrong prime (`PRIME2` instead of `PRIME4`) in
the 4-byte tail. Our LZ4F encoder and decoder were self-consistent —
round-trip through sankoch worked — but the reference `lz4` CLI
rejected every one of our frames with a checksum error. That
contradicts the v1.6.0 "byte-identical to `lz4` CLI on inputs >64KB"
claim.

1.6.1 fixes the hash to match the [xxHash32 reference
spec](https://github.com/Cyan4973/xxHash/blob/dev/doc/xxhash_spec.md):
adds the 4-parallel-stripe accumulator path for `len ≥ 16`, corrects
the 4-byte tail multiplier, and pins the behavior with 9 known-vector
tests generated from `xxh32sum`.

**Wire-format break**: LZ4 frames written by sankoch 1.4.0–1.6.0
carry the divergent content checksum and will fail verification under
1.6.1's decoder. No shipping downstream consumer existed against the
LZ4F path — all consumers listed in CLAUDE.md are planned, not yet
shipped — so the break was taken deliberately. If you have stored
lz4f frames produced by sankoch ≤1.6.0, regenerate them with 1.6.1+.

### Fixed
- **`xxhash32` now matches reference xxHash32.** End-to-end validated:
  compressed 150KB of text via `lz4f_compress` (724-byte frame, 3
  blocks), decoded byte-identically via `lz4 -dc`, MD5 matches input.
  Pre-1.6.1, the same round-trip failed at the reference decoder's
  checksum step.

### Added
- `XXH32_PRIME4 = 0x27D4EB2F` constant + `_xxh32_round` helper.
- Full stripe-accumulator path in `xxhash32` for `len ≥ 16`.
- `test_xxhash32_known_vectors` with 9 reference vectors covering
  both short and long paths (`""`, `"a"`, `"abc"`, `"abcd"`,
  `"abcdefg"`, `"abcdef…mno"`, 16×0x00, `"Nobody inspects the spammish
  repetition"`, 64×0x00).
- `docs/audit/2026-04-19.md` — full P(-1) audit report covering HIGH
  (xxhash32), MEDIUM (direct-entry mutex gap; tracked for v1.7.0),
  LOW/cosmetics (all fixed), INFO (backlogged).

### Changed
- `src/checksum.cyr` header rewritten — removed the false "SIMD
  (SSE2)" claim; the unrolled loops are scalar. Real SIMD deferred to
  when Cyrius ships inline-asm.
- `src/stream.cyr` usage doc — function is `stream_write`, not the
  previously-shown `stream_compress_write` / `stream_decompress_write`.
- `src/deflate.cyr` — condensed the adaptive-block-splitting comment
  from 10 lines to 6; version-evolution history lives in this
  CHANGELOG.
- Cosmetic: `src/types.cyr:35` trailing `;`; `src/checksum.cyr` spacing
  on CRC-32 table references.

### Known limitations (tracked for v1.7.0)
- **Direct-entry APIs bypass `_sankoch_mtx`** (MED-01 in audit):
  `lz4f_compress/decompress`, `zlib_*`, `gzip_*`, `deflate_*`,
  `stream_*` are all publicly exported but only the
  `compress()`/`decompress()` wrappers take the mutex. Concurrent
  direct calls race on shared state (LZ4 hash table, DEFLATE tables,
  lazy-init flags). Fix deferred to v1.7.0 — a proper two-tier public/
  internal API split aligns with the streaming refactor that release
  needs anyway.

### Metrics
- **Test suite**: 286988 assertions (5897 + 281082 multi-block +
  9 xxhash32 vectors), 0 failures.
- **git_object suite**: 134 assertions, 0 failures.
- **Fuzz**: 1360 iterations across both harnesses, 0 failures.
- **Cleanliness**: `cyrius build` 0 warnings, `cyrius lint` 0
  warnings, `cyrius fmt --check` diff-clean, `cyrius vet` 18/0/0.
- **`dist/sankoch.cyr`** regenerated: 3410 lines (was 3370 in 1.6.0).
- **Throughput tradeoff** (correctness tax): `lz4f c text 128K`
  762199 → 819233 ns/op (+7.5%); `lz4f c rand 128K` 1180045 →
  1279163 ns/op (+8.4%). The extra cost is the proper stripe-path
  xxHash32 over the full input — the broken short-path version was
  cheaper but wrong. Compressed-size benchmarks are unchanged (SIZE
  lines byte-identical; the 4-byte checksum value differs but the
  frame length does not).

### Roadmap
- v1.6.1 "xxHash32 compliance + P(-1) closeout" → **shipped**.
- Next: **v1.7.0 — true incremental DEFLATE streaming** (third of
  four v2.0.0-track features). Will also land the public/internal API
  split that fixes MED-01.

## [1.6.0] — 2026-04-19

**LZ4 multi-block frames. Second bite on the v2.0.0 track.**

Pre-1.6.0 `lz4f_compress` emitted a single data block per frame
regardless of input size — even though the frame header (BD byte =
0x40) advertises a 64KB block max. On inputs over 64KB this violated
the LZ4 Frame spec and the reference `lz4` CLI would reject the
output.

1.6.0 chunks the input into ≤64KB blocks and emits one data block per
chunk. Each chunk is compressed independently (B.Indep=1 in FLG,
matching our existing header), and falls back to an uncompressed block
per-chunk when that chunk doesn't shrink. The content checksum still
covers the whole uncompressed input. The decompressor (`lz4f_decompress`)
was already multi-block-capable — its block-size loop handles the new
output without change.

### Fixed
- **LZ4 frames over 64KB are now spec-compliant.** Inputs up to any
  size are chunked into 64KB blocks per the BD byte; reference `lz4`
  CLI will accept the output.

### Changed
- **`lz4f_compress`** (`src/lz4.cyr:303`) — single-block body replaced
  with a chunking loop over `LZ4F_BLOCK_MAX = 65536`. Uncompressed
  fallback now applies per-chunk rather than to the whole frame. Empty
  input and content-checksum behavior unchanged.

### Added
- `enum LZ4F { LZ4F_BLOCK_MAX = 65536 }` — names the chunk size that
  matches our BD byte.
- `tests/tcyr/sankoch.tcyr` — two new tests:
  - `test_lz4f_multiblock_roundtrip` — 150KB input, verifies 3 blocks
    and byte-for-byte round-trip (≈150K per-byte assertions).
  - `test_lz4f_boundary` — exactly 65536 bytes → 1 block; 65537 bytes
    → 2 blocks; both round-trip.
  - Adds a small `_count_lz4f_blocks` helper that walks the frame and
    returns the block count (excluding the end mark).
- `tests/bcyr/sankoch.bcyr` — new throughput benches `lz4f c text 128K`
  and `lz4f c rand 128K`, plus SIZE lines `lz4f_text_64K/128K/256K`
  and `lz4f_rand_128K`.

### Metrics
- **Sizes** (text = compressible, rand = incompressible):
  - `lz4f_text_64K` (1 block): 331 bytes
  - `lz4f_text_128K` (2 blocks): 647 bytes
  - `lz4f_text_256K` (4 blocks): 1279 bytes
  - `lz4f_rand_128K` (2 uncompressed blocks): 131095 bytes
    (= 131072 payload + 8 block headers + 7 frame header + 4 end mark
    + 4 content checksum — validates the uncompressed-block path
    across chunk boundaries)
- **Test suite**: 286979 assertions (5897 prior + 281082 new per-byte
  checks from the multi-block round-trips), 0 failures
- **git_object suite**: 134 assertions, 0 failures
- **No regression** on any existing SIZE line
- **`dist/sankoch.cyr`** regenerated: 3370 lines (was 3356 in 1.5.0)

### Roadmap
- v1.6.0 "LZ4 multi-block frames" → **shipped** (second of four
  v2.0.0-track features).
- Next: **v1.7.0 — true incremental DEFLATE streaming**
  (re-architect `stream.cyr` + expose a "consume up to N bytes, emit
  what's ready" API in `deflate.cyr`).
- Then: v2.0.0 cut.

## [1.5.0] — 2026-04-19

**Adaptive DEFLATE block splitting. First bite on the v2.0.0 track.**

When the dynamic-Huffman symbol buffer (`DYN_SYM_MAX = 16384`) fills,
1.4.0- would abort the dynamic block entirely and re-encode the whole
range with the universal fixed-Huffman tree. On large low-locality
inputs (random-ish, >16K symbols), this collapsed compression quality
to fixed-tree baseline and — for inputs over ~256K — could even
overflow the output buffer because fixed-Huffman on uniform bytes is
~8.44 bits/literal, exceeding the caller-provided capacity.

1.5.0 replaces the fallback with proper adaptive sub-block emission:
each sub-block flushes when the buffer is near full, writes its own
BFINAL=0 dynamic header with a Huffman tree tuned to *its own* symbol
frequencies, and the next sub-block starts fresh. The last sub-block
in the caller's range carries the caller's BFINAL flag.

### Fixed
- **256K random no longer returns `-ERR_BUFFER_TOO_SMALL`.** Pre-1.5.0
  the fallback-to-fixed path produced 276KB+ of output for 256K random
  input, overflowing a typical caller buffer. 1.5.0 compresses it to
  262858 bytes via multiple adaptive dynamic sub-blocks — comfortably
  within a standard output buffer sized at `src_len + small margin`.

### Changed
- **`_deflate_compress_dynamic_block`** refactored into a multi-sub-block
  emitter. Same signature; same invocation surface for callers; new
  internal flush loop. All 5897 DEFLATE assertions + 134 git-object
  assertions + 1360 fuzz iterations still green.
- **Comment on `DEFLATE_BLOCK_SIZE`** updated — it's now the outer
  chunker step, not the sole determinant of block count. The dynamic
  path subdivides further based on symbol-buffer fill.

### Added
- `tests/bcyr/sankoch.bcyr` — two new benchmarks exercising the
  previously-broken overflow path:
  - `deflate6_rand_64K`: 65719 bytes (was 69056 — **−3337, −4.8%**)
  - `deflate6_rand_256K`: 262858 bytes (was `-2` error — **works**)

### Metrics
- **Size wins** (random / low-locality data):
  - 64K random: 69056 → 65719 (−3337 bytes, −4.8%)
  - 256K random: error → 262858 (correctness fix)
- **No regression** on high-locality text inputs — 26/26 existing bench
  sizes byte-identical to 1.4.0.
- **Test suite**: 5897 + 134 = 6031 assertions, 0 failures
- **Fuzz**: 1360 iterations, 0 failures
- **`dist/sankoch.cyr`** regenerated: 3356 lines (was 3316 in 1.4.0)

### Roadmap
- v1.5.0 "Adaptive DEFLATE block splitting" → **shipped** (first of
  four v2.0.0-track features).
- Next: **v1.6.0 — LZ4 multi-block frames** (wrapper-level work in
  `lz4.cyr`, chunks >64KB inputs into multiple 64KB frame blocks to
  match the reference `lz4` CLI).
- Then: v1.7.0 incremental streaming; v2.0.0 cut.

## [1.4.0] — 2026-04-19

**Fuzz harnesses fixed and wired into CI. Roadmap 1.4.0 scaffold
follow-up, shipped.**

### Fixed
- **`fuzz/fuzz_lz4.fcyr` / `fuzz/fuzz_deflate.fcyr`** — every
  stack-array call site was passing the bare name (`src`, `compressed`,
  `decompressed`) to `lz4_compress` / `deflate_decompress` / etc.,
  which loaded the first 8 bytes of the array instead of its address
  (per `memory/reference_stack_array_addr.md`). Every non-pointer
  call rewritten to `&buf`. Root cause for the silent segfault /
  early-exit under every prior toolchain; the harnesses have almost
  certainly been broken since 1.0.0.
- **`fuzz/fuzz_deflate.fcyr`** — missing `alloc_init()` at main entry,
  added.

### Added
- **Fuzz gate in CI + release workflows**. Each `.fcyr` harness is
  built with DCE and run under a 60-second timeout; any non-zero exit
  fails the pipeline. Current coverage: 500 LZ4 round-trips + 200
  LZ4 malformed + 240 DEFLATE round-trips + 100 DEFLATE malformed +
  160 zlib round-trips + 160 gzip round-trips = **1360 fuzz
  iterations per run**, all green.
- **Stack-array pointer note** at the top of each `.fcyr` file —
  documents the `&buf` discipline for future editors.

### Metrics
- **Fuzz coverage**: 1360 iterations/run, 0 failures
- **Test suite** (unchanged from 1.3.0): 5897 + 134 = 6031 assertions
- **`dist/sankoch.cyr`**: 3316 lines (no source changes; bundle
  regenerated to pick up the new VERSION header)

### Roadmap
- v1.4.0 "Wire fuzz harnesses into CI" → **shipped**.
- `cyrius fmt --write` still not available in 5.4.7 — the `--check`
  stdout-diff gate stays as-is. Deferred to the next Cyrius bump.

## [1.3.0] — 2026-04-19

**Toolchain bump to Cyrius 5.4.7. Scaffold hardening — full migration to
first-party AGNOS conventions (yukti 1.3.0 layout).**

### Changed
- **Toolchain**: Cyrius 4.10.0 → **5.4.7**. Pinned in
  `cyrius.cyml` via `cyrius = "5.4.7"`; CI reads the version from the
  manifest rather than a hardcoded env var.
- **Manifest**: `cyrius.toml` + `.cyrius-toolchain` → **`cyrius.cyml`**.
  Version pulled from `VERSION` via `${file:VERSION}` interpolation —
  single source of truth, no duplicated number to drift. `[lib]
  modules = [...]` declares the distlib include order.
- **Build system**: `scripts/bundle.sh` → **`cyrius distlib`**. The
  compiler's native bundler replaces the ad-hoc shell concatenator;
  CI regenerates `dist/sankoch.cyr` and asserts it matches the
  committed file (no stale bundles slipping through review).
- **Dependency resolution**: vendored `lib/*.cyr` removed from the
  tree. `cyrius deps` resolves stdlib into `lib/` on demand from
  `[deps.stdlib]` in the manifest; `lib/` is gitignored.
- **Layout**: tests → `tests/tcyr/`, benches → `tests/bcyr/`. Matches
  yukti / first-party AGNOS convention; lets downstream crates read
  this repo without re-learning where things live.
- **Tag style**: release workflow accepts bare semver tags only
  (`1.3.0`, not `v1.3.0`). Matches the pre-existing convention.
- **CI rebuilt**: separate `Build & Test`, `Security Scan`, and
  `Documentation` jobs. Adds `cyrius lint`, `cyrius fmt --check`,
  `cyrius vet`, and a distlib-in-sync gate. No `cyrius.lock` / deps
  verify gate — sankoch is stdlib-only, pinned implicitly by the
  toolchain version.
- **`src/lib.cyr`** now owns the full include chain (stdlib + domain
  modules). Individual `src/*.cyr` modules declare zero `include`
  statements — flat namespace, distlib-clean.

### Added
- `scripts/version-bump.sh` — one-shot VERSION updater with next-step
  reminders.
- `docs/development/cyrius-usage.md` — toolchain command reference:
  build, test, bench, distlib, deps, fmt, lint, vet, release.
- `src/*.cyr` fmt-pass — `cyrius fmt --check` now diff-clean across
  all domain modules (6 files re-aligned: `checksum`, `deflate`,
  `gzip`, `huffman`, `lz4`, `zlib`).

### Removed
- `cyrius.toml` (replaced by `cyrius.cyml`).
- `.cyrius-toolchain` (toolchain pin moved into `cyrius.cyml`).
- `scripts/bundle.sh` (replaced by `cyrius distlib`).
- Vendored `lib/*.cyr` (resolved by `cyrius deps` on demand).
- `tests/investigate_stack_array.tcyr` (investigation-only, never in
  CI — the `&buf` lesson lives in auto-memory now).
- Stubbed/unused CI steps (`cc3` bundle-compile path — the new build
  uses `cyrius build` end-to-end).

### Fixed
- `tests/tcyr/sankoch.tcyr` lint clean (`multiple consecutive blank
  lines` at line 376 removed).
- `fuzz/*.fcyr` updated to include `src/lib.cyr` + `lib/assert.cyr`
  and call `alloc_init()` at main entry — wires them into the new
  build system. (Runtime behavior of the fuzz harnesses themselves
  unchanged from 1.2.0; they remain out-of-CI pending a dedicated
  follow-up pass.)

### Metrics
- **Test suite**: 5897 + 134 = 6031 assertions, 0 failures
- **`dist/sankoch.cyr`**: 3316 lines (regenerated by `cyrius distlib`)
- **Toolchain**: Cyrius 5.4.7 (was 4.10.0)
- **External deps**: 0 (unchanged — still zero-dep)

### Consumer guidance

Downstream projects including `lib/sankoch.cyr` from the Cyrius stdlib
get 1.3.0 automatically once the toolchain ships it. Direct consumers
of this repo's `dist/sankoch.cyr`: no API changes — drop-in
replacement for 1.2.0.

## [1.2.0] — 2026-04-15

**Feature release: LZ4 frame format, concatenated gzip, zlib dictionary support, multi-block DEFLATE.**

### Added
- **LZ4 frame format** (`lz4f_compress`, `lz4f_decompress`) — full LZ4F
  frame wrapper with magic bytes, frame descriptor, header checksum,
  content checksum (xxHash32), and uncompressed block fallback.
  Byte-identical output to `lz4` CLI v1.10.0 on tested inputs.
- **xxHash32** (`xxhash32()`) — fast 32-bit hash in `checksum.cyr`,
  used by LZ4 frame format for header and content checksums.
- **Concatenated gzip decompression** — `gzip_decompress` now loops
  over multiple back-to-back gzip members per RFC 1952 Section 2.2.
- **zlib preset dictionary** (`zlib_decompress_dict`) — handles FDICT
  flag in zlib streams. Verifies dictionary Adler-32, pre-fills the
  DEFLATE sliding window, and decompresses with back-references into
  the dictionary. Also adds `deflate_decompress_dict` for raw DEFLATE
  with a preset dictionary.
- **Multi-block DEFLATE infrastructure** — `deflate_compress_level`
  now uses block-based functions (`_deflate_compress_fixed_block`,
  `_deflate_compress_dynamic_block`) that accept a shared bitwriter
  and BFINAL flag. Currently uses 1MB block size (single block for
  most inputs). Enables future adaptive block splitting.
- 9 new tests: `test_lz4f_roundtrip`, `test_lz4f_empty`,
  `test_lz4f_checksum`, `test_gzip_concat`, `test_zlib_fdict`.
  Total: 5897 assertions, 0 failures.

## [1.1.0] — 2026-04-15

**Huffman table bug fix. All 15 disabled tests now passing.**

### Fixed
- **Huffman table heap overflow** — `_huff_alloc_tables()` allocated
  2288 bytes for litlen lens/codes (286 entries) but needed 2304
  (288 entries), and 240 bytes for dist lens/codes (30 entries) but
  needed 256 (32 entries). The 16-byte overflow from `litlen_codes`
  into `dist_fast` corrupted canonical code assignment for the entire
  distance Huffman table, causing DEFLATE decompression to produce
  wrong output whenever back-references were present. This was the
  root cause behind round-trip content mismatches, zlib/gzip wrapper
  failures, and the dynamic Huffman "stack corruption" symptoms
  reported in v1.0.0.
- **Stale `_huff_fixed_built` flag** — after dynamic Huffman tables
  overwrite the shared decoder tables (during zlib/gzip decompress of
  dynamic blocks), `huff_build_fixed()` returned early because the
  cache flag was still set. Fixed by resetting `_huff_fixed_built = 0`
  in `huff_build_litlen` so the next fixed-block decompress rebuilds
  the tables correctly.
- **`test_stream_decompress` pointer bug** — used `&c + half` (address
  of stack variable) instead of `c + half` (heap data offset).

### Added
- **15 tests uncommented** — `test_deflate_dec_backref`,
  `test_deflate_rt_repetitive`, `test_deflate_rt_all_bytes`,
  `test_deflate_rt_2kb`, `test_zlib_rt_hello`, `test_zlib_rt_via_api`,
  `test_zlib_corrupt_checksum`, `test_gzip_rt_hello`,
  `test_gzip_rt_via_api`, `test_gzip_corrupt_crc`,
  `test_gzip_truncated`, `test_format_detect_roundtrip`,
  `test_levels_deflate`, `test_levels_zlib`, `test_dynamic_huffman_rt`,
  `test_dynamic_vs_fixed`, `test_stream_compress`,
  `test_stream_decompress`, `test_stream_reset`. Total: 5762
  assertions, 0 failures.
- **Benchmark size comparison** — `benches/bench_sankoch.bcyr` now
  emits machine-readable `SIZE` lines for 1K, 4K, 16K, 64K, 256K
  inputs across all formats and levels.
- **`scripts/compare-sizes.sh`** — runnable pre-release script that
  compares sankoch compressed output sizes against C zlib (via Python
  bindings) and the `lz4` CLI. Prints a side-by-side delta table.
  Dynamic Huffman (L6) matches or beats C zlib at every size tested
  (1K–256K). LZ4 block output is byte-identical to the reference.

## [1.0.0] — 2026-04-15

**First stable release. Full lossless compression suite.**

### Added
- **LZ4 block compression** — hash-table match-finder (4096 entries,
  Knuth multiplicative hash), greedy matching. Compress + decompress.
- **DEFLATE** (RFC 1951) — all three block types (uncompressed, fixed
  Huffman, dynamic Huffman). Compression with LZ77 sliding window
  (32KB, 3-byte hash, configurable chain depth). 9 compression levels.
- **zlib wrapper** (RFC 1950) — CMF/FLG header, Adler-32 checksum.
- **gzip wrapper** (RFC 1952) — full header parsing (FEXTRA, FNAME,
  FCOMMENT, FHCRC), CRC-32 + ISIZE verification.
- **Checksums** — Adler-32 and CRC-32, inline implementations.
- **Format auto-detection** — `detect_format()` identifies gzip/zlib.
- **Streaming API** — `stream_compress_init/write/finish`,
  `stream_decompress_init/write/finish`, `stream_reset`.
- **Compression levels** — `compress_level()` and per-format level
  variants. Level 1-3: fixed Huffman (fast). Level 4-9: dynamic
  Huffman (better ratio).
- **Public API** — `compress()`, `decompress()`, `detect_format()`,
  `compress_level()` supporting FORMAT_LZ4, FORMAT_DEFLATE,
  FORMAT_ZLIB, FORMAT_GZIP.
- **Bundle script** — `scripts/bundle.sh` generates `dist/sankoch.cyr`
  for use as a Cyrius stdlib dep.
- **Test suite** — 1993 assertions (sankoch.tcyr) + 134 assertions
  (git_object.tcyr) covering all algorithms, round-trips, compression
  levels, dynamic Huffman, streaming, error paths, and git object
  format compatibility.

### Fixed
- **Dynamic Huffman repeat-call crash** — `_deflate_write_dynamic_header`
  passed `&_huff_cl_fast` (8-byte global address) instead of
  `_huff_cl_fast` (4096-byte heap buffer). Wrote 4096 bytes to an
  8-byte location, corrupting the data segment. Silent on first call,
  segfault on second. Fixed by passing the heap pointer and adding
  `_huff_alloc_tables()` guard.
- **Duplicate variable declarations** — `var rep`/`var j` in
  `deflate.cyr` elif branches, `var found` in `gzip.cyr` if blocks.
  Hoisted to function scope.
- **Reserved word as variable** — `var match` in deflate compress path
  renamed to `var mresult`.
- **Large static arrays** — `_lz77_head` (256KB), `_lz77_prev` (256KB),
  `_lz4_htab` (32KB) moved from static data to heap-allocated via
  `alloc()`. Eliminates output buffer overflow for bundled builds.
- **Stack arrays in dynamic header** — `cl_freqs`, `cl_lens_opt`,
  `cl_codes_opt`, `cl_order` migrated to heap workspace.

### Changed
- `cyrius.toml` — `[project]` → `[package]`, toolchain min 4.9.3.
- Test files — added missing stdlib includes, `assert_summary()` exit
  pattern for CI compatibility.
