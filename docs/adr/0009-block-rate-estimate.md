# 0009 — A block's rate estimate: a context per stream, a provisional tail, zstd and DEFLATE models

- **Status**: Accepted
- **Date**: 2026-12-07
- **Deciders**: the user (sankoch / mabda maintainer)

## Context

ADR 0004 put GPU texture compression in mabda and promised a primitive from sankoch "on request": a
cost model for a rate-distortion-optimized (RDO) block encoder, "how many bits would this block cost
after LZ + entropy coding, given the bytes before it". An RDO encoder chooses, among near-equal
encodings of a block, the one minimizing `distortion + lambda * bits`, and KTX2 then supercompresses
each mip level with Zstandard (scheme 2) or ZLIB (scheme 3), both sankoch codecs.

What was true on 2026-12-07:

- mabda had not filed the shape (its `docs/development/issues/2026-10-13-gpu-texture-compression-encoder.md`
  still asks for one). The maintainer opened sankoch's 2.9.10 slot on its own call, so the shape was
  derived from mabda's encoders as they stand (v4.5.2, read, not changed): BC1 / BC3 / BC4 / BC5 /
  BC7, 8- or 16-byte blocks, each fitted deterministically and written in raster order by one image
  loop (`_bc_encode_image`). An RDO pass there costs a few candidates per block, keeps one, and moves on.
- sankoch's encoders keep their match finders and price tables in module globals behind the library
  lock, and a candidate must be costed without changing anything (the next candidate, and the one
  finally chosen, are costed against the same history).
- Costing a block alone (its own optimal parse after the history) was measured first: summed over
  16-byte blocks it came to 1.24-1.46x of what `zstd -9` writes on source, an ELF and BC1-like data,
  against 1.0-1.06x when the same model parsed 4 KiB at a time. The boundary is the caller's, not the
  coder's: a coder parsing the stream would revise the last bytes once it saw the next ones.

## Decision

**sankoch provides `sankoch_cost_*`: a context per stream that prices a candidate block in Q16 bits
by an optimal parse of the last 16 bytes of history and the block together, under an adaptive
zstd or DEFLATE price model, leaving no trace; a commit appends the chosen block.**

```
ctx  = sankoch_cost_init(format, wlog)         FORMAT_ZSTD (wlog 10..22, 0 = 19) or
ctx  = sankoch_cost_init_via(a, format, wlog)  FORMAT_DEFLATE / _ZLIB / _GZIP (8..15, 0 = 15); 0 on error
bits = sankoch_cost_block(ctx, src, n)         n <= SANKOCH_COST_MAX_BLOCK (4,096); Q16 bits, >= 0
bits = sankoch_cost_commit(ctx, src, n)        any n; returns what the block call returned
       sankoch_cost_reset(ctx)                 a new stream (a mip level) in the same memory
```

- **In scope**:
  - Two models: zstd (literals; literal-length, match-length and offset codes; the three repeat
    offsets exactly as RFC 8878 §3.1.2.5 shifts them) and DEFLATE (one literal / length alphabet and
    a distance alphabet). Per alphabet, a symbol costs log2(total / count) of what was settled,
    clamped to what a Huffman or FSE code of that alphabet can spend; extra bits are exact. That is
    zstd's own optimal parser's model, and sankoch's levels 7-9.
  - The provisional tail: the steps of the parse that start in the last 16 bytes stay open; a
    block's cost is the price of the tail and the block parsed together less the tail's own. A
    commit settles the rest into the model.
  - Costs never negative and summing to what the stream costs: what a later block may still change
    is priced at a floor it can only rise from (an open match or literal run at the cheapest code it
    can still end on; the last one or two bytes as the start of a repeat match where they fit one; a
    continued match by its extra bits).
  - The context owns all its memory, one allocation (1.3 MB for DEFLATE's 32 KiB window, 6.2 MB for
    zstd's 512 KiB): no lock, no lazy global, no reset registration. `_via` takes a caller allocator;
    there is no free (ADR 0008's rule), and `sankoch_cost_reset` reuses a context.
  - In `[lib]` only (the full bundle, which the stdlib folds and mabda links). The name carries the
    library's prefix, as the error codes do: the API spans formats, so no codec prefix fits.
- **Out of scope**:
  - The exact compressed size: no block headers or table descriptions (a marginal estimate amortizes
    them), and the coders' own parses differ from the model's (see Consequences).
  - Models for xz, bzip2, Brotli and LZ4: KTX2 supercompresses with neither, and no consumer asked.
  - An encoder decision: which candidates to try, and lambda, are mabda's.

## Consequences

- **Positive**
  - Measured on 16-byte commits, the summed costs are 0.94-1.07x of `zstd -9`'s output on text, BC1
    blocks (smooth and noisy) and binaries, and 1.00x on random bytes; against `zlib -9` 0.88-0.97x
    (an optimal parse beats zlib's lazy one). A repeat is priced far under fresh bytes, a block that
    continues the previous block's match costs under two bits, and a block that reuses its
    neighbour's offset is priced as zstd's repeat code. Those are the decisions an RDO encoder makes.
  - Candidates can be costed in any order and any number of times; a commit returns what its block
    call returned, so a caller can keep a running total.
- **Negative**
  - About 4.7 µs a 16-byte candidate under the zstd model and 3.2 µs under DEFLATE (x86_64, one
    core), about 11 and 8 µs a commit: an RDO pass of 8 candidates over a 1024x1024 texture is a
    few seconds. Repetitive data is slower (every length of every long match is priced: 9.8 µs).
  - A known miss: record data (a decimal counter in a fixed body) settled 16 bytes at a time learns
    the counter's digits as cheap literals early and keeps coding a two-digit change as a repeat plus
    literals, where the coders take a farther match: 1.56x `zstd -9`. A long run under DEFLATE
    (zeros) pays each new 258-byte match's first, short length: 3.3x, a few hundred bytes a 64 KiB.
  - The shape is sankoch's reading of mabda's encoders, not mabda's filing; mabda may ask for changes.
- **Neutral**
  - The model adapts as zstd's per-block tables do (counts halve past a total), so an estimate for
    a block depends on everything settled before it, not only the window.

## Alternatives considered

- **Each block parsed on its own** (the first cut, with a lookback into the pending literals and a
  continuation of the last match): 1.09-1.28x of `zstd -9` on source, the ELF and smooth BC1. The
  provisional tail took the same data to 1.02-1.07x.
- **Signed costs** (a block that lets the coder re-code the previous bytes more cheaply would cost
  less than nothing): the library returns errors as negatives, and a clamp at zero lost the refunds
  (8-byte commits of record data summed to 6,352 bytes where the unclamped costs summed to 3,126:
  3,866 costs had been negative). The open prices make every cost non-negative by construction; the
  clamp stays as a guard.
- **The library encoders' match finders** (`lz77.cyr`, zstd's chain): globals under the lock, no way
  to take back a candidate's inserts, and DEFLATE's fixed window. The context's own hash chain
  journals a candidate's inserts and undoes them, as 2.9.9's zstd head table does.
- **Compressing history + candidate with the real encoder**: milliseconds a candidate, and byte
  granularity is coarse for an 8-byte block.
- **A longer or shorter tail**: 32 or 64 bytes gained at most 1 % (on the ELF) at 2-4x the time;
  8 bytes cost records 1.31x more. **A shallower chain** (16): 7-9 % faster, 2 points worse.
- **Per-format names** (`zstd_cost_*`, `zlib_cost_*`): one implementation behind two prefixes; a
  format argument matches `compress(format, ...)` and `stream_*`.

## References

- `src/cost.cyr`; `tests/tcyr/cost.tcyr` (T1-T9, T8 the accuracy cells); `fuzz/fuzz_cost.fcyr`.
- Architecture note [009](../architecture/009-cost-estimate-provisional-parse.md): what makes a block
  call leave no trace and the cached tail parse exact.
- ADR [0004](0004-gpu-texture-compression-in-mabda.md); ADR [0008](0008-per-context-streaming-state.md)
  (memory from a caller allocator, no free).
- RFC 8878 §3.1.1.3 (sequence codes, predefined distributions), §3.1.2.5 (repeat offsets); RFC 1951
  §3.2.5-3.2.6 (length and distance codes, the fixed code).
