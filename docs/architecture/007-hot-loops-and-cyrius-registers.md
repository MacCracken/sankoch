# 007 — Hot loops are shaped around cyrius's five registers

In a plain build cyrius (read at the 6.8.8 pin; its registers for float locals serve nothing here, which has none)
works an expression out in `rax` and `rcx`, and keeps at most **five locals per function** in callee-saved
registers (`rbx`, `r12`..`r15`). The optimized build is another matter: its section is below.
Everything else, **parameters included**, is a memory slot, so every use is a load and every assignment
a store. In a loop that runs once per byte that difference is most of the cost: 2.9.0's inflate and
Adler-32 work measured 20–25 % from register placement alone, on top of the algorithmic changes. Read
this before changing `_inflate_fast`, `_inflate_copy`, `_deflate_copy_fwd`, `_adler32_chunk128`,
`_lz77_insert_run` (2.9.0), or `_lz77_walk`, `_lz77_find_insert`, `_dyn_collect_run`,
`_deflate_emit_run` and `_deflate_read_cl` (2.9.1); each is written to this note. In 2.9.1 the chain
walk's rewrite (five locals, one bounds test, a two-byte prefilter) took a 1 MiB level-6 text compress
from about 0.8× to about 0.57× of 2.9.0's time; the register layout and the fewer tests were not
measured apart.

## How cyrius picks the five

The picker (`_fn_ra_pick`, `src/frontend/parse/fn/def.cyr` in cyrius) is a Poletto–Sarkar linear scan
over each local's **code range** (first to last reference in the emitted bytes), not over loop depth or
use counts:

- intervals are taken in order of first reference; a local takes a free register;
- when all five are taken, the active interval that ends **furthest** is evicted if it ends after the
  newcomer — and an evicted local is a memory slot for its whole range, loop included;
- parameters (`idx < pc`) are never picked; a local whose address is taken (`&x`) or that is touched by
  a non-8-byte move is barred.

`CYRIUS_REGALLOC_DUMP=1 cyrius build …` prints each function's intervals (`ra: fi=… pc=<params>` then
one `lidx=… count=…` line per local). A function with exactly five locals has all five in registers.

## The rules sankoch's hot loops follow

1. **Five locals, the ones the loop touches every iteration.** `_inflate_fast` has `bitbuf`,
   `bitcnt`, `e`, `o` and `lfast` and nothing else; everything colder is a **parameter**, scratch
   included (`length`, `distance` are passed as 0). `_adler32_chunk128` is unrolled so its five
   (`w`, `ae`, `ao`, `ce`, `co`) are all it needs. `_lz77_walk` keeps the candidate, the depth
   left, the best length, the byte at that length and the candidate's address; the window bounds,
   the current position and the prev table are parameters.
2. **No sixth local after the loop.** A temporary declared below the loop has a short range that ends
   before the hot locals' ranges do, so it evicts one of them — for the whole function. Write the tail
   as expressions into memory (`_adler32_chunk128`'s fold stores straight into `acc`) or reuse a hot
   local (`_inflate_fast` reuses `e`).
3. **Copy parameters into locals before a loop.** `_inflate_copy(o, oend, distance)` walks `p`, `pe`
   and `d`; `_deflate_copy_fwd` walks `d`, `s` and `e`. Assigning a parameter in the loop keeps it in
   memory.
4. **Constants as literals, not variables.** `0x00FF00FF00FF00FF` and `511` written inline are
   immediates; a `var m = …` is a sixth local or a load.
5. **A call costs about as much as a short body.** Split a function only where rule 1 needs it (the
   fast phase is its own function so it can have its own five); keep per-symbol calls off the hot path
   (`_inflate_long` runs only for codes over nine bits).

## The optimized build (cyrius 6.8.8)

`cyrius build --release` (or `CYRIUS_RELEASE=1`) writes each function a second time, as a whole, with its
values in registers, parameters too. A loop with seven locals and four parameters, looked at in its machine
code, has all eleven in registers; the plain build keeps two of the locals and the parameters in memory. So
rules 1 to 3 do not matter there. They stay for the plain build, which is every build that is not asked for and
every build for aarch64, riscv64 and Windows: the optimized one exists on x86_64 Linux, Intel macOS and AGNOS.

The loops that follow the rules gain in the optimized build as well. Instructions of one decode of 1.3 MB of
source, plain and optimized (`docs/benchmarks/2027-01-01-2.10.8.md`): gzip 39.6 and 28.8 million, xz 273 and
166, zstd 156 and 106. Whether a loop written plainly would do as well there was not measured.

A function with an `asm` block keeps its plain code. Those are the seven checksum routines of architecture 006,
whose work is inside the block.

## What this is not

Not a reason to restructure code that does not run per byte: block headers, table builds and the
careful (end-of-input) inflate phase are written for clarity. And not permanent: if cyrius's picker
changes (more registers, loop-aware weights), re-measure before relying on these shapes. Count
instructions in both builds (`perf stat -e instructions:u`). The before/after
numbers are in `CHANGELOG.md` [2.9.0] / [2.9.1] and `docs/benchmarks/2026-12-07-2.9.0.md` /
`2026-12-07-2.9.1.md`. Measure with per-thread CPU time (`clock_gettime(CLOCK_THREAD_CPUTIME_ID)`)
interleaved on one pinned core: the machine these were measured on often runs other jobs, and
wall-clock A/B under that load swung 2× between identical runs.
