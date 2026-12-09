# 0016 — The symlink ledgers compare names exactly; folding case is the caller's choice

- **Status**: Accepted
- **Date**: 2026-12-09
- **Deciders**: sankoch maintainers

## Context

The tar cursor and the ZIP reader keep a ledger of every symlink an archive declares and refuse a
member written through one (a directory prefix) or onto one (the leaf): the extraction escape no
per-entry name check can see. 2.9.18 (audit A7-11) folded ASCII case in both ledgers, because on a
case-insensitive filesystem (APFS's default, NTFS) `ESC/pwned` writes through a planted `esc`.

On a case-sensitive filesystem a symlink and a file whose names differ only in case are two files, and
real packages ship that: linux-firmware-radeon's `TAHITI_mc.bin.zst -> PITCAIRN_mc.bin.zst` beside a
real `tahiti_mc.bin.zst`, openssl's `OSSL_TRACE_ENABLED.3ssl.gz` man-page link beside
`OSSL_trace_enabled.3ssl.gz`, Hyprland's `/usr/bin/Hyprland` beside its `hyprland` link. 2.10.0's P(-1)
(T-1) found 11 such pairs on one Linux box; from 2.9.18 the tar cursor refused those packages and the
ZIP reader refused the file whatever order it was extracted in. GNU tar, bsdtar and unzip extract them.

Whether case folds is a property of the filesystem an extractor writes to, which the archive cannot
tell the reader. And the fold was partial in any case: ASCII only, so `É` / `é` and `Σ` / `σ` still
escaped on APFS and NTFS (T-6), and macOS's NFD normalization never folded.

## Decision

The ledgers compare names exactly by default; a consumer that extracts onto a case-insensitive
filesystem asks for ASCII case folding.

- `tar_set_casefold(cur, on)`: 0 or 1, before the walk records a symlink (the ledger keeps only hashes,
  so it cannot be rehashed); `SANKOCH_ERR_INVALID_INPUT` after one, or for another value.
- `zip_set_casefold(z, on)`: 0 or 1, any time; the archive-wide ledger is refilled under the new rule.
- Folding is ASCII only, as before. A consumer writing to a folding or normalizing filesystem still opens
  each path component with `O_NOFOLLOW`, which the tar cursor's header has asked of every consumer since
  the ledger's first release; the ledger is the second line, not the only one.

## Consequences

- **Positive**: Linux packages with case-variant symlinks extract again, through both readers; a
  consumer on macOS or Windows keeps 2.9.18's protection by one call.
- **Negative**: a consumer that extracts onto a case-insensitive filesystem and does not call the setter,
  and does not open with `O_NOFOLLOW`, is exposed to the case-variant escape as it was before 2.9.18.
- **Neutral**: two public names (`tar_set_casefold`, `zip_set_casefold`).

## Alternatives considered

- **Keep folding always** (2.9.18). Rejected: it refuses real packages on the filesystems AGNOS and its
  build hosts use.
- **Fold only directory prefixes, compare leaves exactly.** Rejected: on a case-insensitive filesystem
  writing `tahiti_mc.bin.zst` onto the `TAHITI_mc.bin.zst` link writes through it, so the leaf check is
  the half that matters there; and it still refused real archives whose case variants are directories.
- **Detect the destination filesystem.** Rejected: the readers work on archives in memory and never see
  a destination; an extractor knows it, so the choice is the extractor's.
- **Fold Unicode case.** Not taken now: the tables would carry a Unicode case map for a partial answer
  (normalization would still not fold). `O_NOFOLLOW` covers all of it.

## References

- `src/tar.cyr` (`_star_ledger_prefix_unsafe`, `tar_set_casefold`), `src/zip.cyr` (`_zip_path_hash`,
  `_zip_led_fill`, `zip_set_casefold`); `tests/tcyr/tar.tcyr` T14, `tests/tcyr/zip.tcyr` z18.
- `docs/audit/2026-12-09-2.10.0-p1.md` (T-1, T-6); CHANGELOG 2.9.18 (audit A7-11).
