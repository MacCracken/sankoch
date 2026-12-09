# 0015 — gzip after the last member: `gzip -d`'s rule, RFC 1952's members only

- **Status**: Accepted
- **Date**: 2026-12-09
- **Deciders**: sankoch maintainers

## Context

RFC 1952 says a gzip file is a series of members and says nothing about bytes after the last one.
The readers disagree on them. Python's `gzip.decompress` refuses any. GNU gzip 1.15 reads them with
`get_method`: a zero byte ends the input quietly (a run of zeros, padding from tape and block devices,
exit 0); a non-zero byte needs a second, and with none it reports "unexpected end of file" (exit 1);
two bytes that are not a member's magic are "trailing garbage ignored" (exit 2, the data written).
And `get_method` takes more magics than RFC 1952's `1f 8b`: `1f 9e` (gzip 0.5's, the same layout),
`1f 1e` (pack) and `1f 9d` (compress), decoding each such member after the first.

2.9.19 (audit A1-8) took `gzip -d`'s rule as "another member starts only at `1f 8b`; a lone `1f` at the
end is a member cut short". 2.10.0's P(-1) (D-1) measured gzip 1.15 on each tail and found that any
lone non-zero byte is "unexpected end of file", not only `1f`, and that `1f 9e` members decode.

## Decision

After a member, sankoch reads the next bytes as gzip 1.15's `get_method` does, and reads RFC 1952
members only.

- **In scope**, batch and streaming alike:
  - a zero byte ends the stream; it and everything after it are ignored;
  - a non-zero byte with no byte after it is `SANKOCH_ERR_CORRUPT_DATA` ("unexpected end of file");
  - `1f 8b` starts a member, and a later member too short for a header and trailer is corrupt;
  - any other pair ends the stream, ignored ("trailing garbage ignored": the data is good).
- **The recorded difference**: `1f 9e`, `1f 1e` and `1f 9d` after a member are trailing bytes here,
  where `gzip -d` decodes them as members. They are not RFC 1952 members; Python's `gzip` and
  libarchive refuse them as a first member and stop at them after one, and no encoder in use writes
  them (gzip 0.5 is from 1992; pack and compress are other formats).
- **Streaming**: a write that ends on a non-zero byte after a member takes it, since it may start the
  next member, and the context holds it (`AFTER_1F` for `1f`, `AFTER_HELD` otherwise); a finish there is
  corrupt. When the stream then ends, the writes' counts include that one byte, so a caller that finds
  what follows a gzip stream by its consumed count is one byte past it. Not consuming the byte would make
  the verdict at finish depend on whether the caller offers it again.
- **Out of scope**: a first member. Its magic is checked as before (`1f 8b`, else not gzip).

## Consequences

- **Positive**: every tail gzip 1.15 judges — `00`, `00 00`, `1f`, `41`, `ff`, `1f 8b`, `1f 00`,
  `41 42`, `00 41` — gets its verdict here, pinned by `tests/tcyr/gzip_decompress.tcyr`
  (`test_p1_gzip_tails`) in batch and at every streaming split.
- **Negative**: a lone non-zero byte after a member, which 2.9.19 to 2.9.22 ignored (but for `1f`), is
  now refused; a file with such a byte that those versions read fails. gzip has refused it all along.
- **Neutral**: the held byte's count, above, is documented rather than removed.

## Alternatives considered

- **Decode `1f 9e` members** as gzip does. Rejected: it is a pre-RFC format no reader but the gzip CLI
  takes, and adopting it would make sankoch read a member Python and libarchive stop at, the disagreement
  this rule exists to settle.
- **Refuse every trailing byte**, as Python does. Rejected: zero padding is common and `gzip -d` reads it.
- **Keep 2.9.19's rule** (only `1f` held). Rejected: it was meant to be gzip's and is not.

## References

- GNU gzip 1.15 `gzip.c` `get_method`; RFC 1952 §2.2.
- `src/gzip.cyr` (`_gzip_decompress_inner`, the `GDEC_STATE_AFTER_*` states);
  `docs/audit/2026-12-09-2.10.0-p1.md` (D-1, D-2); CHANGELOG 2.9.19 (audit A1-8).
