# 0014 — tar PAX global records: a global path, linkpath or size refuses the next entry

- **Status**: Accepted
- **Date**: 2026-12-08
- **Deciders**: sankoch maintainers

## Context

A PAX archive can carry a global extended header (typeflag `g`) whose records apply to every entry
after it, until another global header replaces them. POSIX lets a global header set any key a
per-entry (`x`) header can, `path`, `linkpath` and `size` among them, and says a record with an empty
value deletes the key.

Through 2.9.17 the tar cursor applied a global `path`, `linkpath` and `size` to every later entry that
had no `x` override of its own, as GNU tar does. Two findings of the 2.9.16 audit made that a
decision rather than a detail:

- **The work.** A global `path` became the path of every later entry, and each entry then ran
  `strlen`, `_star_path_safe` and both passes of the symlink ledger's prefix check over it (audit
  A7-2). The 1 MiB record cap bounds bytes per entry, not how many entries reuse them: a 3,844-byte
  `.tar.gz` with one 1 MiB global path and 400 empty headers took 4.3 s (10.9 ms a 512-byte header),
  about 3 h of CPU at the default `max_total`.
- **The ecosystem split.** libarchive 3.8.10 (PR #3273, resolving #3141, a pax / ustar parser
  differential) now refuses an archive whose global header carries a key it does not apply. Measured
  with the installed bsdtar 3.8.11 and GNU tar 1.35:

  | global record | bsdtar 3.8.11 | GNU tar 1.35 |
  |---|---|---|
  | `comment=…` (what `git archive` writes) | lists the entry | lists the entry |
  | `path=evil.txt` | "Unsupported pax global extended header attribute 'path'" | lists `evil.txt` |
  | `linkpath=x` | refuses | applies it |
  | `size=3` (before a 5-byte file) | refuses | lists the file as 3 bytes |
  | `mtime=12345` | refuses | applies it |
  | `path=` (empty) | refuses | lists the header's name |

  A global `size` moves every later entry's boundary. One archive then splits into different entries
  for a tool that applies it and a tool that ignores it: a scanner and an extractor can see different
  files in the same bytes. That is the differential libarchive closed.

## Decision

**A global `path`, `linkpath` or `size` with a value refuses the next entry with
`SANKOCH_ERR_TAR_UNSUPPORTED`; any other global key is read past.**

- **In scope**:
  - The refusal comes at the next entry, not at the global header: a global header with no entry
    after it refuses nothing (the walk ends cleanly), as bsdtar refuses "a header followed by a
    member".
  - An `x` header does not make a global `path` acceptable: the global is in effect, so the entry is
    refused whatever overrides it.
  - An empty value deletes the key (POSIX), so `path=` after a global `path=evil.txt` makes later
    entries acceptable again. In an `x` header an empty value is no override: the header's name (or a
    GNU long name) and size stand, as GNU tar reads them (audit A7-9).
  - Every other global key (`comment`, `mtime`, `uid`, the charset keys) is read past, as the cursor
    has always read past those keys in an `x` header. This keeps `git archive`'s tarballs (a global
    `comment` holding the commit id) reading.
  - A global value is never copied: the global record keeps only "set" marks, so a stream of global
    headers costs no memory on the gzip cursor (tar.tcyr T7).
- **Out of scope**: what the cursor does with `x` keys other than `path`, `linkpath` and `size`
  (read past, as before), and refusing a global `mtime` as bsdtar does (the cursor never applied it,
  so there is nothing for two readings to disagree on).

## Consequences

- **Positive** — the A7-2 cost is gone by construction: the check is three loads per entry, and the
  1 MiB global path before 400 entries is refused at the first (tar.tcyr T10). An archive cannot be
  read as one set of entries by sankoch and another by bsdtar through a global header.
- **Negative** — an archive GNU tar reads, with a global `path`, `linkpath` or `size`, is refused.
  None is known in the wild: a global `path` names every later entry alike, which only an attack or a
  test writes.
- **Neutral** — a refusal, never a different reading: where sankoch and GNU tar now part, sankoch
  answers an error. The ledger and path guards never see a global value.

## Alternatives considered

- **Keep applying the global values, checked once.** Validate and hash a global path when its record
  is parsed and reuse the result per entry. It fixes A7-2's cost, but keeps the parser differential
  libarchive closed: a global `size` still splits the archive differently for sankoch and bsdtar.
- **Bound the global value** (refuse one longer than `PATH_MAX`). A 4 KiB global path still costs
  every later entry a 4 KiB scan, and the differential stays.
- **Refuse every non-empty global header, as the research note first read bsdtar.** Measured, bsdtar
  accepts a global `comment`; refusing it would refuse `git archive`'s tarballs, the commonest global
  header there is.
- **Refuse at the global header itself.** It refuses an archive whose last header is a global one,
  which affects no entry; bsdtar refuses only when a member follows.

## References

- Audit: [`docs/audit/2026-12-08-2.9.x-closeout.md`](../audit/2026-12-08-2.9.x-closeout.md) A7-2, A7-9;
  the research note on libarchive 3.8.10.
- libarchive 3.8.10, PR #3273 "tar: reject unsupported pax global headers" (issue #3141).
- POSIX.1-2017 `pax`, "pax Extended Header": global headers, and a zero-length value deleting a key.
- Code: `src/tar.cyr` `_star_entry` (the refusal), `_star_pax_set` (the "set" marks); tests:
  `tests/tcyr/tar.tcyr` T3 (read past, deleted), T7 (memory), T10 (refusals, the A7-2 shape).
- ADR [0011](0011-tar-cursor-over-a-gzip-stream.md) (the gzip cursor whose memory a global record no
  longer touches).
