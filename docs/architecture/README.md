# Architecture Notes — sankoch

> Invariants, constraints, and quirks that a reader **cannot derive from the code alone**. These are *how the world is*, not *what we chose* (which lives in [`../adr/`](../adr/)).
>
> Conventions mirrored from [first-party-documentation § Architecture Notes](https://github.com/MacCracken/agnosticos/blob/main/docs/development/first-party/first-party-documentation.md#architecture-notes). Reference implementation: [sit's architecture notes](https://github.com/MacCracken/sit/tree/main/docs/architecture).

## Conventions

- **Filename**: `NNN-kebab-case-title.md`, zero-padded to three digits. **Never renumber.**
- Numbered chronologically in order of discovery.
- Not a decision (that's an ADR), not a how-to (that's a guide). An architecture note documents reality.

## What belongs here

- Stdlib quirks the project relies on.
- Cross-module invariants enforced by convention, not by the compiler.
- Ordering requirements, lifetime assumptions, memory-layout assumptions.
- "Don't touch X without reading Y first" warnings.

## What does NOT belong here

- Bug reports — use [`../development/issues/`](../development/issues/).
- TODOs — use code comments or the [roadmap](../development/roadmap.md).
- Narrative prose — sankoch doesn't carry articles.
- Decisions — those live in [`../adr/`](../adr/).

## Index

- [`010-deflate-stored-blocks-and-the-bound.md`](010-deflate-stored-blocks-and-the-bound.md) (2.9.19): every DEFLATE block is priced against stored blocks of its bytes; a block of 31,740 bytes or more always codes smaller than stored; the streaming window keeps a pending block's bytes while it spans 32,510 or fewer (`ctx + 80`, moved by a slide); how many blocks there are, which with the first three gives `deflate_compress_bound`. Read before changing `DYN_SYM_MAX`, the window or how a block is priced.
- [`009-cost-estimate-provisional-parse.md`](009-cost-estimate-provisional-parse.md) (2.9.10): the rate estimate's block call leaves no trace (journaled chain inserts, what only a commit changes); a provisional position parses alike with or without a block (the tail's window bound, no long-match jump from it), which makes the cached tail parse exact; why every cost is non-negative (open prices); the repeat-offset pointer and the code clamps. Amended 2.9.21: at most 16 bytes are provisional after a commit, the stash's bound.
- [`008-streaming-context-swap.md`](008-streaming-context-swap.md) (2.9.5; amended 2.9.16 and 2.9.19): a streaming DEFLATE call runs on its context's state through the module globals: the decoder's and encoder's enter / leave swaps under the lock, the one exit path that restores them, which globals join the swap (any that keeps streaming state between calls), the block pool's reset generation, the fast phase's read-ahead and the bytes a stop gives back (a drain-mode stop on a full ring, 2.9.16; the stream's end, `_ddec_done`, 2.9.19, so a raw caller finds the end and the wrappers rewind nothing), and a gzip member's history floor (2.9.19). Read before adding a global the streaming paths touch.
- [`007-hot-loops-and-cyrius-registers.md`](007-hot-loops-and-cyrius-registers.md) (2.9.0): cyrius keeps at most five locals per function in registers (a linear scan over code ranges; parameters never), so the per-byte loops (`_inflate_fast`, `_inflate_copy`, `_adler32_chunk128`, `_lz77_insert_run`) have exactly five hot locals, take everything colder as parameters, and declare nothing after the loop; how to see the picker's choices (`CYRIUS_REGALLOC_DUMP=1`).
- [`006-crc32-pclmul-asm.md`](006-crc32-pclmul-asm.md) (2.8.5; every routine since 2.9.4; the aarch64 NEON Adler-32 and three-chain CRC32X since 2.9.12): sankoch's machine code (the PCLMULQDQ fold, the SSSE3 Adler-32 kernel, CRC32X on aarch64, the CPUID / ID-register reads): each whole asm block comes from a source under `docs/sources/` via `scripts/simd-asm.sh` (never edited by hand); the registers each may touch; the callers' contracts and the probes; `SANKOCH_NO_SIMD`; how each layer checks it, including the block's place in a built binary.
- [`005-brotli-encoder-invariants.md`](005-brotli-encoder-invariants.md) (2.8.4; §5-8 2.9.6-2.9.15): a Brotli meta-block is written compressed only when no larger than storing it (what makes `brotli_compress_bound` hold); the encoder's distance ring mirrors the decoder's push rule and is restored with a stored block; matches never reach past the window (a farther distance is a dictionary reference); literal contexts and bit order come from the decoder's tables; the optimal parse only chooses commands (2.9.6); block splitting only when it saves exact bits (2.9.7); a dictionary reference writes exactly the decoder's expansion (2.9.8); one tree builder for counting and writing, and the trial parses' journaled state (2.9.15); memory by quality.
- [`004-string-literal-nul-rule.md`](004-string-literal-nul-rule.md): **retired at 2.8.3** (the pin is past cyrius 6.6.15's interning fix; the dictionary is now an `[embed]`). Kept as the record of the cycc 6.6.4 interning hazard and the gate that enforced it from 2.8.0 to 2.8.2.
- [`003-per-profile-reset-dispatch.md`](003-per-profile-reset-dispatch.md): `_sankoch_reset_tables` is defined once per bundle (`lib.cyr` or `src/reset_<profile>.cyr`); the four-place registration rule for a lazy global; one sankoch bundle per program; why not `#ifdef` markers.
- [`002-lazy-globals-and-alloc-reset.md`](002-lazy-globals-and-alloc-reset.md) — every lazy global here is a raw arena pointer memoized behind `if (ptr == 0)`, `alloc_reset()` invalidates all of them silently. Why the canary detection is exact rather than heuristic, and where the guard runs (under the lock only, since 2.9.16; the checksum entries' read-only fast path; the stranded canary).
- [`001-zstd-optimal-chain-cutoff.md`](001-zstd-optimal-chain-cutoff.md) — the L9 optimal parser's hash-chain saturation cutoff (`_zo_chain_gate` / `_zo_chain_cut`): why the *length* gate is load-bearing and how to retune the speed/ratio trade-off without regressing diverse data.

Further invariants are documented inline in `CLAUDE.md § Key Constraints` and in code comments at the relevant sites:

- **Include order matters** — `src/lib.cyr` is the only file that imports stdlib; domain modules carry zero transitive includes. This makes `cyrius distlib` (strip-include concatenation) produce a compile-clean bundle.
- **`[lib.core]` profile is alloc/syscall/mutex-free** — verified by the CI source gate (`scripts/core-gate.sh`, 2.9.19: the modules call only each other and builtins); the tripwire (`programs/core_smoke.cyr`) shows they link alone and decode right, but cannot see an alloc or syscall, since the build prepends the stdlib. Any new code added to a `[core]` module must hold to this contract.
- **All public-API mutable state behind one mutex** — `_sankoch_mtx`, held for one call. Since 2.9.5 streaming contexts own their state and take the lock per call (ADR 0008; the swap is architecture 008); through 2.9.4 a context held it from init to finish.
- **Stack array sizing**: `var buf[N]` declares N **bytes**, not N entries. Use `&buf` for `load*`/`store*` addresses. This trips up new contributors every time.
- **Bit accumulator overpull** — the streaming DEFLATE decoder's `_ddec_fill` pulls full bytes from input even when only a few bits are needed, and since 2.9.5 its fast phase reads up to 7 bytes ahead (architecture 008). Since 2.9.19 the write that reaches the stream's end gives back `bits >> 3` bytes itself (`_ddec_done`), so its count ends at the stream's last byte; through 2.9.18 the zlib / gzip wrappers rewound `cp` by that much. The encoder's `bw_align` byte-pads at finish.

Any of these would be a good first architecture note when a future contributor stumbles into it. Convention: when an invariant burns more than ~30 minutes of debugging, promote it from inline comment / CLAUDE.md to a numbered architecture note.

---

*See also: [`../adr/`](../adr/) for the *why*; [`../guides/`](../guides/) for the *how*; [`../sources/compression.md`](../sources/compression.md) for algorithm citations.*
