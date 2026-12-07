---
name: Sankoch Documentation Health
description: Living state of doc currency in the sankoch repo — fresh / stale / archived / open-question. Refreshed in place when docs are touched.
type: state
---

# Documentation Health — sankoch

> **Last refresh**: 2026-12-07 (**the 2.9.6 cut — the Brotli encoder's optimal parse**: CHANGELOG `[2.9.6]`; state (v2.9.6, source 23,509, the 2.9.6 row and paragraph, ▶ Next 2.9.7, the 2.9.x cap in the ladder); roadmap (the 2.9.6 section removed, ▶ Next 2.9.7 with 2.9.6's measured gaps, 2.9.9 notes the parse's speed, **2.9.15 rescoped as the 2.9.x cap: a deep P(-1) audit / refactor / hardening / optimization / security / gap sweep and its repairs**, *Known limitations* for Brotli encode); README (qualities 10–11, memory); CLAUDE.md (the encoder's tree line and its invariant line); architecture 005 (rule 5, memory); benchmark **NEW** `2026-12-07-2.9.6.md`. Previous: 2026-12-07, **the 2.9.5 cut — streaming contexts own their state**: CHANGELOG `[2.9.5]`; state (v2.9.5, source 22,870, 36 suites, the 2.9.5 row and paragraph, C-11 and INFO-D's streaming half closed, mela's second ask shipped, ▶ Next 2.9.6); roadmap (the 2.9.5 section removed, ▶ Next 2.9.6, new slots 2.9.11–2.9.14 for limitations that can be lifted, the closeout at 2.9.15, *Known limitations* for streaming and aarch64 checksums); README (drain mode, the lock and memory, RFC 7692 both directions); CLAUDE.md (the per-call lock and the swap, `deflate_stream`, the portable harness); ADR **NEW** 0008; architecture **NEW** 008; benchmark **NEW** `2026-12-07-2.9.5.md`. Previous: 2026-12-07, **the 2.9.4 cut — checksum dispatch**: CHANGELOG `[2.9.4]`; state (v2.9.4, source 22,176, the 2.9.4 row and paragraph, C-40 / C-41 / C-42 and INFO-C closed, ▶ Next 2.9.5); roadmap (the 2.9.4 section removed, ▶ Next 2.9.5, the closeout scope names the checksum dispatch, *Known limitations* for aarch64 checksums); README (the SSSE3 / CRC32X paths, `SANKOCH_NO_SIMD`); CLAUDE.md (the asm rule for every marker, `simd-asm.sh`, the CI steps); ADR **NEW** 0006, 0007; architecture 006 rewritten for every routine; `cyrius-usage.md` (`simd-asm.sh`); sources **NEW** `adler32-simd/`, `crc32-arm/`, `cpu/`; benchmark **NEW** `2026-12-07-2.9.4.md`. Previous: 2026-12-07, **the 2.9.3 cut — LZ4F frame streams and decoder placement**: CHANGELOG `[2.9.3]`; state (v2.9.3, source 21,874, 35 suites / 4,501,867 incl. `decoder_placement`, fuzz 21,622 with every decoder placed, the 2.9.3 row and paragraph, C-43 closed, ▶ Next 2.9.4); roadmap (the 2.9.3 section removed, ▶ Next 2.9.4, *Known limitations* for LZ4F); README (LZ4F frame streams and the recorded differences); CLAUDE.md (`lz4f-smoke.sh`, `decoder_placement`, the LZ4F rule's ADR); ADR **NEW** 0005; `cyrius-usage.md` (`lz4f-smoke.sh`); benchmark **NEW** `2026-12-07-2.9.3.md`. Previous: 2026-12-07, **the 2.9.2 cut — bounded work per input byte**: CHANGELOG `[2.9.2]`; state (v2.9.2, source 21,773, 34 suites / 4,501,483, the 2.9.2 row and paragraph, C-29 / C-30 / C-37 closed, ▶ Next 2.9.3); roadmap (the 2.9.2 section removed, ▶ Next 2.9.3, 2.9.9 gains the four oversized DEFLATE tables, the closeout scope names 2.9.2's memos); CLAUDE.md (top-level array sizing); benchmark **NEW** `2026-12-07-2.9.2.md`. Previous: 2026-12-07, **the 2.9.1 cut — DEFLATE compression throughput**: CHANGELOG `[2.9.1]`; state (v2.9.1, source 21,602, 33 suites / 4,501,460, the 2.9.1 row and paragraph, ▶ Next 2.9.2); roadmap (the 2.9.1 section removed, ▶ Next 2.9.2, 2.9.9 gains what 2.9.1 left, File Summary re-counted); SECURITY (the exact-capacity truncation advisory); architecture 007 (2.9.1's functions, CPU-time measuring); benchmark **NEW** `2026-12-07-2.9.1.md`. Previous: 2026-12-07, **the 2.9.0 cut — cyrius 6.7.18, the three filings, the public names**: CHANGELOG `[2.9.0]`; state (v2.9.0, pin 6.7.18, stdlib fold 2.8.9, source 21,493, 33 suites / 4,501,447, the 2.9.0 row, C-28 / C-36 closed, ▶ Next 2.9.1); roadmap (▶ Next 2.9.1, the SIMD Adler-32 in 2.9.4, mela + the streaming decoder in 2.9.5, *Toolchain notes* for 6.7.18 and the name census, File Summary re-counted); README (§ *Error codes*, the gzip capped pair, the CRC entries self-initialise); CLAUDE.md (the namespace and five-register rules, the census); architecture **NEW** 007; benchmark **NEW** `2026-12-07-2.9.0.md`; three issues archived with resolutions; `cyrius-usage.md` (the census). Previous: 2026-10-22, **the 2.8.9 cut — repairs**: CHANGELOG `[2.8.9]`; state (v2.8.9, source 20,854, 32 suites / 4,501,380, the 2.8.9 row, INFO-B closed, INFO-D's batch half closed); roadmap (the shipped 2.8.9 section removed, ▶ Next 2.9.0, File Summary / tests / distlib re-counted). Previous: 2026-10-22, **the 2.8.8 cut — cyrius pin 6.7.16 + the roadmap's repairs review**: benchmark **NEW** `2026-10-22-2.8.8-toolchain-6.7.16.md`; roadmap (▶ Next 2.8.9 repairs, INFO-C → 2.9.4, per-context memory → 2.9.5, closeout 2.9.11, *Toolchain notes* for 6.7.16); state (v2.8.8, pin 6.7.16, stdlib fold 2.8.7, the 2.8.7 / 2.8.8 rows, INFO-B / C / D pinned, INFO-D corrected); CHANGELOG `[2.8.8]` (incl. the SIZE count correction, 49 → 47); this ledger's `VERSION` row (read 2.8.5). Previous: 2026-10-13, **the 2.8.6 cut — the 2.8.x-closeout P(-1) pass**: audit **NEW** `2026-10-13-2.8.x-closeout.md`; benchmark **NEW** `2026-10-13-2.8.6-closeout.md`; roadmap (status v2.8.6, ▶ Next 2.9.0, the Backlog retired into a pinned 2.9.1–2.9.11 ladder, File Summary re-counted); state (v2.8.6, stdlib fold still 2.8.3, 31 suites / 4,500,978, the in-flight ladder, the 2.8.6 row); CHANGELOG `[2.8.6]` (the `[Unreleased]` mabda entry folded in); README (stream lock lifetime, RFC 7692 limits, LZ4F / xz / zstd changes); SECURITY (audit history, upgrade advisory); CLAUDE.md (BSS lock, `_inner` builders, finish-once, LZ4F / xz reference rule); architecture 002 and 006, ADR 0003, the fold's `.S` header. Previous: 2026-10-13, GPU texture compression moved to mabda.)
>
> **Scope**: this repo only (`sankoch`) — the entire `docs/` tree plus root-level files (README, CHANGELOG, CLAUDE.md, CONTRIBUTING, SECURITY, CODE_OF_CONDUCT, LICENSE, VERSION, cyrius.cyml, .gitignore). Per-stdlib-dep docs live in their own repos.
>
> **Convention** (adopted from agnosticos / cyrius 2026-05-23): pattern from `cyrius/docs/doc-health.md`, scoped to sankoch's smaller doc tree (~21 markdown files vs cyrius's ~105). Tier structure is lighter here; principle is the same.

This is a **ledger**, not a one-time audit. Rewrite-in-place as docs change.

---

## At a glance — 2026-05-23 inventory (post-2.3.0 + standards sweep)

**21 markdown files** across the repo. Bucket counts:

| Bucket | Count | What it means |
|---|---|---|
| ✅ **Fresh / touched in current cycle** | 16 | Every root file refreshed at 2.3.0 cut; new state.md / doc-health.md / adr/ / architecture/ / guides/getting-started.md scaffolded this sweep; roadmap.md trimmed to forward-only; CHANGELOG cut for 2.3.0; existing audit + bench files all dated artifacts touched at release. |
| 🟡 **Stale — refresh in place** | 0 | None flagged. |
| 🟠 **Read-through outstanding** | 0 | None. |
| 🔵 **Probably evergreen** | 3 | LICENSE, CODE_OF_CONDUCT.md, docs/sources/compression.md (RFC + spec citations — change only when a referenced spec moves). |
| 📦 **Archive — frozen by design** | 2 | `docs/development/issues/archived/` (2 — both 2.0.2/2.0.3 zlib cl-tree regression fixtures, resolved). |
| ❓ **Open strategic question** | 0 | None. |

Numbers exact at this snapshot.

**Why now**: doc-health convention adopted from cyrius/agnosticos at the 2.3.0 cut, alongside a first-party-standards conformance sweep. Sankoch's doc tree was active but lacked the meta-surface — the audit history, the benchmark series, the roadmap have all been maintained, but the *aggregate* currency had no surface. This file is that surface.

**2026-05-23 sweep notes**: full standards conformance sweep. Findings:

1. **CLAUDE.md inlined volatile state** — version, source line counts, test/assertion counts, distribution history all in `CLAUDE.md`'s "Current State" block. Per the first-party-documentation.md mandate (CLAUDE.md = durable, state.md = volatile), this rots within a minor. Fixed: extracted to `docs/development/state.md`; CLAUDE.md now carries a pointer block.
2. **Broken standards link** — `applications/first-party-standards.md` (since renamed to `first-party/`) referenced in CLAUDE.md and CONTRIBUTING.md. Fixed.
3. **Stale `cc5` references** — Cyrius's bootstrap binary was renamed `cc5 → cycc` at v5.0.0 and `cycc → cyc` at v6.0.0. CLAUDE.md still said "compiled by cc5" + "NEVER use raw `cat file | cc5`". Updated to reference toolchain via `cyrius.cyml` pin + `cycc` shorthand.
4. **Missing doc-tree scaffolds** — `docs/adr/` (decisions), `docs/architecture/` (invariants), `docs/guides/` (how-tos) were absent per the standard's minimum layout. Scaffolded with READMEs + a template under adr/ and getting-started.md under guides/. `docs/development/cyrius-usage.md` moved to `docs/guides/cyrius-usage.md` (it's a how-to, not a development artifact).
5. **Stale architecture table in README** — line counts at 4,675 total (current: 6,299); missing `xxhash32.cyr` and `lz4_decode.cyr` rows entirely (added in 2.1.2); assertion total at 1,375,921 (current: 1,708,518); distlib at 4,824 (current: 6,326); plus the "landing in next Cyrius lang release" line was outdated (sankoch has shipped through 2.3.0 in stdlib via 6.0.x). Refreshed.
6. **Stale SECURITY.md** — Supported Versions table only listed 2.0.x. Updated to 2.3.x; audit list extended through the 2026-05-23 redux.
7. **.gitignore drift from standard** — missing `/dist/`, `*.tar.gz`, `cyrius-*.tar.gz`, `SHA256SUMS`, `!lib/k*.cyr` exception, secrets glob. Updated to the standard's posture.

Also created: this file (`docs/doc-health.md`).

---

## Tier 1 — Root files

| File | Last touched | Status | Notes |
|---|---|---|---|
| `README.md` | 2026-12-07 | ✅ Fresh | **2.9.6**: Brotli qualities 10–11 (the optimal parse, sizes against the reference, speed, 46 MiB). **2.9.5**: drain mode; contexts, the per-call lock and memory (`_via`, the block pool); RFC 7692 both directions; the streaming decoder's speed. **2.9.4**: the SSSE3 Adler-32 and aarch64 CRC32X paths, `SANKOCH_NO_SIMD`; the checksum row. **2.9.3**: LZ4F decode reads frame streams (concatenated and skippable frames, trailing bytes refused) and names its recorded differences from `lz4 -d` (ADR 0005); the legacy frame is not decoded. **2.9.0**: § *Error codes* (the `SANKOCH_ERR_*` table and the migration `sed`); the gzip capped pair; the CRC read entries build their own table; huffman / lz77 rows say private. **2.8.6**: a streaming context holds the lock init → finish and finishes once; the RFC 7692 one-direction / one-connection limits (pinned 2.9.5); LZ4F decode as `lz4 -d` + linked blocks; xz decode as liblzma; zstd frames past the window declare it; the runtime row says the lock is BSS. **2.8.5**: checksum row + a paragraph on the PCLMULQDQ CRC-32 fold. **2.8.4**: Brotli is a full codec (format row, paragraph with the measured ratio against `brotli -q N`, encode API + bound + memory, `brotli_enc.cyr` row, encode full-bundle only). **2.8.3**: the `brotli_dict.cyr` row says the bytes are an `[embed]`. **2.8.0**: Brotli decode row + API section, the 12-profile list, one bundle per program. |
| `CHANGELOG.md` | 2026-12-07 | ✅ Fresh | **Source of truth per CLAUDE.md.** Through `[2.9.6] — 2026-12-07` (the Brotli encoder's optimal parse at qualities 10–11; the 2.9.x cap scheduled). Before: `[2.9.5] — 2026-12-07` (streaming contexts own their state: per-call lock, drain, `_via`, the block pool, the streaming decoder on `_inflate_fast`; hardware verification on a Pi 4 and an M5 Pro). Before: `[2.9.4] — 2026-12-07` (checksum dispatch: SSSE3 Adler-32, CRC32X, `SANKOCH_NO_SIMD`, C-40 to C-42, INFO-C; CI actions on current majors). |
| `CLAUDE.md` | 2026-12-07 | ✅ Fresh | **2.9.6**: the Brotli encoder's line names the optimal parse; its invariant line says the parse only chooses commands and restores state between candidates. **2.9.5**: the one-mutex invariant restated for the per-call lock and the context swap (architecture 008); `deflate_stream` and the portable harness in the tree map. **2.9.4**: the hand-edit rule covers every `BEGIN` / `END <name>.S` marker and the `SANKOCH_NO_SIMD` guard; `simd-asm.sh` replaces `crc32-clmul-asm.sh` in Quick Start and the tree; `fuzz_adler32`; the qemu and no-SIMD CI steps. **2.9.3**: `lz4f-smoke.sh` in Quick Start and the tree, `decoder_placement` among the cross-cutting suites, the LZ4F reference rule points at ADR 0005's allowed differences. **2.9.2**: the array-sizing rule says a top-level bare `var a[N]` is N slots and asks for the explicit form. **2.9.0**: two Key Constraints (every public name carries its namespace, with the census; per-byte loops are shaped around cyrius's five registers, architecture 007); `name-census.sh` in Quick Start and the tree; module notes (SWAR Adler-32, private huffman / lz77, the inflate phases, the gzip pair). **2.8.6**: the lock is a BSS cell; public table-touching entries lock around `_inner` bodies; a streaming context finishes once; the reset rule's unlocked-entry clause; the LZ4F / xz decoders must agree with `lz4 -d` / `xz -d`, and a decoder enforces what its encoder declares. **ADR 0004**: lossy codecs (GPU texture) are mabda's; sankoch supplies lossless primitives. **2.8.5**: the fold in the architecture tree, its check script in quick start, the rule against hand-editing its bytes. **2.8.4**: Brotli de/compression in the goal; `brotli_enc.cyr`, its smoke driver / script and fuzz harness in the tree; every encoder quality must decode via `brotli -d`; the encoder's bound + ring constraint (architecture 005). **2.8.3**: `brotli_dict.cyr` is geometry + check (the bytes are `[embed]`); the generator / NUL-gate scripts, their rules and CI bullets replaced by the `[embed]` constraint and "No Python in CI". **2.8.0**: Goal + Brotli decode; reset registration; one bundle per program. |
| `CONTRIBUTING.md` | 2026-05-23 | ✅ Fresh | Standards link fixed (same path correction). |
| `SECURITY.md` | 2026-12-07 | ✅ Fresh | **2.9.1**: an advisory for the exact-capacity truncation (batch DEFLATE / zlib / gzip, streaming levels 4–9). **2.9.0**: supported versions 2.9.x (2.8.x security fixes only, the rename noted); a C-28 advisory for checksumming after `alloc_reset()`. **2.8.9**: an upgrade advisory for long-lived batch DEFLATE / zlib / gzip callers (per-call memory); the 2.8.6 advisory's stdlib line corrected (cyrius 6.7.11 folds 2.8.7). **2.8.6**: the closeout dossier in the audit history; an upgrade advisory (multi-member zip streaming, threads, untrusted DEFLATE / LZ4F / xz); next audit = the 2.9.x closeout. **2026-10-13**: the next audit (the closeout, 2.8.6) no longer lists a GPU texture encoder (moved to mabda). **2.8.0**: 2.8.x supported; 2026-09-16 review added to audit history. |
| `CODE_OF_CONDUCT.md` | 2026-05-01 | 🔵 Evergreen | Standard text; touch only when the project's CoC policy changes. |
| `LICENSE` | 2026-05-01 | 🔵 Evergreen | GPL-3.0-only. |
| `VERSION` | 2026-12-07 | ✅ Fresh | `2.9.6`. Single source of truth per the standards. (This row read `2.8.9` through 2.9.2 and `2.8.5` through 2.8.7; corrected at 2.9.3 and 2.8.8.) |
| `cyrius.cyml` | 2026-12-07 | ✅ Fresh | Toolchain pin `6.7.18` (2.9.0; this row read `6.7.16` through 2.9.2); `6.7.16` (2.8.8–2.8.9; `6.7.10` 2.8.4–2.8.7); `[lib]` lists `src/brotli_enc.cyr` (no profile does); `[embed] _brotli_dict_bin` + `embed` on `[lib]` / `[lib.brotli]` / `[lib.woff]`; every alloc-bearing profile ends `runtime.cyr, reset_<name>.cyr`. |
| `.gitignore` | 2026-09-16 | ✅ Fresh | `/dist/` contents ignored with all 12 committed bundles re-included (+ brotli, woff). |

---

## Tier 2 — Operational / Development (`docs/development/`)

| File | Last touched | Status | Notes |
|---|---|---|---|
| `roadmap.md` | 2026-12-07 | ✅ Fresh | **2.9.6 cut**: status v2.9.6; the 2.9.6 section removed; ▶ Next 2.9.7 with 2.9.6's measured gaps; 2.9.9 notes the optimal parse's speed; 2.9.15 rescoped as the 2.9.x cap (deep P(-1) sweep + repairs, 2.9.16+ if needed, nothing carried into the next minor); *Known limitations*: Brotli encode; File Summary / distlib re-counted. **2.9.5 cut**: status v2.9.5; the 2.9.5 section removed; ▶ Next 2.9.6; new slots 2.9.11 (streaming encoder memory), 2.9.12 (aarch64 checksums), 2.9.13 (tar `_via` + drain-fed cursor), 2.9.14 (LZ4 legacy frame, xz SHA-256, `.lzma`); the closeout at 2.9.15; *Known limitations*: streaming, aarch64 measured; File Summary / distlib re-counted. **2.9.4 cut**: status v2.9.4; the 2.9.4 section removed; ▶ Next 2.9.5; the closeout scope names the checksum dispatch; *Known limitations*: aarch64 checksums; File Summary / tests / fuzz / distlib re-counted. **2.9.3 cut**: status v2.9.3; the 2.9.3 section removed; ▶ Next 2.9.4; *Known limitations* for LZ4F (the recorded differences, the legacy frame); File Summary / tests / fuzz / distlib re-counted. **2.9.2 cut**: status v2.9.2; the 2.9.2 section removed; ▶ Next 2.9.3; 2.9.9 gains the oversized DEFLATE tables. **2.9.1 cut**: status v2.9.1; the 2.9.1 section removed; ▶ Next 2.9.2; 2.9.9 gains the tiny-input per-block cost and long-match inserts; File Summary re-counted. **2.9.0 cut**: status v2.9.0 on 6.7.18, open filings 0; the shipped 2.9.0 section removed; ▶ Next 2.9.1 with what 2.9.0 took from the match finder; 2.9.3's guard-page item partly done; 2.9.4 gains the SIMD Adler-32; 2.9.5 counts mela and takes the streaming decoder's speed; *Toolchain notes* for 6.7.18 and the name census; File Summary / tests / distlib re-counted. **2.8.9 cut**: status v2.8.9, open filings 0; the shipped 2.8.9 section removed; ▶ Next 2.9.0; File Summary / tests / distlib re-counted. **2.8.8 review**: status v2.8.8 on cyrius 6.7.16; ▶ Next **2.8.9, repairs**, ahead of 2.9.0 with the reason written down: sit's `br_init` filing (was 2.9.11) widened to `bw_init` and measured; INFO-B, the `core_smoke` NUL, a stale zstd comment, the lint deferral list. INFO-C pinned to 2.9.4; per-context memory to 2.9.5; the closeout back to 2.9.11; the 2.9.0 `const` collision census run against 6.7.16; *Toolchain notes* for the 6.7.16 move; the bzip2 bundle's line count corrected (2,535 → 2,548). **2.8.6 cut**: status v2.8.6; ▶ Next 2.9.0 (with the closeout's API items); **the Backlog retired**: every item and every deferred finding pinned (2.9.1 DEFLATE match-finder · 2.9.2 bounded work per byte · 2.9.3 LZ4F frames · 2.9.4 CRC dispatch · 2.9.5 RFC 7692 duplex · 2.9.6–2.9.8 Brotli encoder · 2.9.9 encoder polish · 2.9.10 mabda primitives · 2.9.11 closeout); a "how the ladder is kept" rule; File Summary / tests / distlib re-counted. **GPU texture → mabda** (ADR 0004): 2.8.6 is the closeout; *Primitives for mabda's texture work* in the Backlog. **2.8.5 cut**: status v2.8.5; Next = 2.8.6; the 2.8.5 section removed; the fold's review points in the closeout scope; a faster aarch64 CRC-32 in the Backlog; File Summary / tests / fuzz / distlib re-counted. **2.8.4 cut**: status v2.8.4; Next = 2.8.5 (SIMD CRC-32); the shipped 2.8.4 section removed; the Brotli encoder's ratio steps (priced/optimal parse, block splitting, static dictionary) in the Backlog with measured evidence; its surface in the closeout scope; the raw-include header item removed (fixed); *Toolchain notes* rewritten (blocker fixed in cyrius 6.7.6; the pin-move recipe); File Summary / tests / fuzz / distlib re-counted. **2.8.3 cut**: status v2.8.3; ladder renumbered (2.8.4 Brotli encoder → 2.8.5 SIMD CRC-32 → 2.8.6 GPU texture → P(-1) closeout); 2.8.3 findings (fuzz exit codes, backtrack coverage, `while (1)` sweep, stray test headers) in the closeout scope; new *Next minor (2.9.0)*; *Toolchain notes for the next pin move* (the `[embed]` owner-check blocker) replace the 6.6.6 / 6.6.19 sections; File Summary / distlib re-counted. |
| `state.md` | 2026-12-07 | ✅ Fresh | **Current at v2.9.6** (source 23,509; the 2.9.6 row and paragraph; ▶ Next 2.9.7; the 2.9.x cap in the ladder). Before: **v2.9.5** (source 22,870; 36 suites; the 2.9.5 row and paragraph; C-11 and INFO-D's streaming half closed; ▶ Next 2.9.6). Before: **v2.9.4** (source 22,176; the 2.9.4 row and paragraph; C-40 / C-41 / C-42 and INFO-C closed; ▶ Next 2.9.5). Before: **v2.9.3** (source 21,874; 35 suites / 4,501,867 incl. `decoder_placement`; fuzz 21,622 with every decoder placed and the deflate line's missing 120 restored; the 2.9.3 row and paragraph; C-43 closed; ▶ Next 2.9.4). Before: **v2.9.2** (source 21,773; 34 suites / 4,501,483 incl. `bounded_work`; the 2.9.2 row and paragraph; C-29 / C-30 / C-37 closed; ▶ Next 2.9.3). Before: **v2.9.1** (source 21,602; 33 suites / 4,501,460; the 2.9.1 row and in-flight paragraph; ▶ Next 2.9.2). Before: **v2.9.0** (pin 6.7.18; stdlib fold 2.8.9 with a refold warning for the renames; source 21,493; 33 suites / 4,501,447 incl. `deflate_paths`; 12 bundles re-counted; the 2.9.0 row and in-flight paragraph; C-28 / C-36 closed; ▶ Next 2.9.1). Before: **v2.8.9** (source 20,854; 32 suites / 4,501,380 incl. `heap_growth`; the 2.8.9 row; INFO-B closed; INFO-D's batch half closed; ▶ Next 2.9.0). Before: **v2.8.8** (pin 6.7.16; the 2.8.7 and 2.8.8 recent-releases rows (2.8.7's was missing); ▶ Next 2.8.9 repairs; INFO-B / C / D each pinned, and INFO-D's "no per-call growth" claim corrected). Before: **v2.8.6** (pin 6.7.10; the stdlib fold still 2.8.3; source 20,832 / 34 files, 12 bundles (full 20,723), 31 suites / 4,500,978, fuzz 20,722 across 9 files; the in-flight ladder; the 2.8.6 recent-releases row; no backlog). |
| `issues/archived/2026-10-28-gzip-has-no-output-override-and-no-bounded-memory-inflate.md` | 2026-12-07 | 📦 Archive | Resolved by 2.9.0 (Ask 1: `gzip_decompress_capped` / `gzip_dec_init_output_capped`, cumulative over members; Ask 2: mela counted in roadmap 2.9.5). |
| `issues/archived/2026-11-14-every-compress-call-pays-110-us-to-reset-the-lz77-tables.md` | 2026-12-07 | 📦 Archive | Resolved by 2.9.0 (epoch tables, run inserts; 64 B 104 → 13.5 µs; output identical); the per-byte remainder is roadmap 2.9.1. |
| `issues/archived/2026-11-14-inflate-is-most-of-a-png-decode.md` | 2026-12-07 | 📦 Archive | Resolved by 2.9.0 (the two-phase inflate loop, SWAR Adler-32; photo 3.7× fdeflate, screenshot 7.6×); the SIMD Adler-32 is roadmap 2.9.4, the streaming decoder 2.9.5. Records the fast-phase overread the review caught. |
| `issues/archived/2026-08-23-bote-rfc7692-needs-public-sync-flush.md` | 2026-08-23 | 📦 Archive | Resolved by 2.7.9 (`deflate_enc_flush` + `deflate_enc_reset_context` + `deflate_dec_produced`). The resolution log records the ratio finding the fix surfaced — always-dynamic blocks made the newly-exposed flush +64 % over reference zlib until the chooser landed — and repeats the filer's own caveat that cyrius's `ws_server` handshake gap still blocks bote. |
| `issues/archived/2026-09-15-profile-bundles-call-sankoch-reset-tables-outside-their-closure.md` | 2026-09-16 | 📦 Archive | Resolved by 2.8.0 (per-profile reset dispatch + link gate); Resolution section records what the filing missed. |
| `proposals/archived/2026-09-15-brotli-decoder-for-woff2.md` | 2026-09-16 | 📦 Archive | Shipped in 2.8.0; What-shipped section maps needs 1–5 + deviations (`[lib.woff]`, full-bundle placement, trailing policy; encode → 2.8.1). |
| `issues/archived/2026-04-24-zlib-compress-2.0.2-partial-fix-2-remaining-inputs.md` | 2026-04-24 | 📦 Archive | Resolved by 2.0.3 cl-tree depth-cap fix. |
| `issues/archived/2026-04-24-zlib-compress-non-roundtrip-on-tree-shaped-input.md` | 2026-04-24 | 📦 Archive | Resolved by 2.0.2 + 2.0.3 cl-tree depth-cap fixes. |

---

## Tier 3 — Guides (`docs/guides/`)

| File | Last touched | Status | Notes |
|---|---|---|---|
| `getting-started.md` | 2026-10-08 | ✅ Fresh | **2.8.3**: the platform line says what CI covers (Linux x86_64 + aarch64 cross-build) and that the library compiles for PE / Mach-O; it had said macOS / Windows were not supported. NEW 2026-05-23. |
| `cyrius-usage.md` | 2026-12-07 | ✅ Fresh | **2.9.4**: `simd-asm.sh --check` / `--no-simd` replace `crc32-clmul-asm.sh` in *Quality gates*. **2.9.3**: `lz4f-smoke.sh` in *Quality gates* (local only). **2.9.0**: `name-census.sh` in *Quality gates* (local only). **2.8.5**: `crc32-clmul-asm.sh --check` in *Quality gates* (local only). **2.8.4**: `brotli-encode-smoke.sh` in *Quality gates* (local only); the brotli profile line says encode is full-bundle only. **2.8.3**: the two Python gate commands removed from *Quality gates*. **2.8.0**: brotli/woff profiles, `--list-profiles`, one bundle per program, link / NUL / dictionary gates; stale 6.4.68 pin and pre-6.5.35 fmt semantics replaced (per-file `--check`, exit code only). |

---

## Tier 4 — ADRs (`docs/adr/`)

| File | Last touched | Status | Notes |
|---|---|---|---|
| `README.md` | 2026-12-07 | ✅ Fresh | **2.9.5**: indexes 0008; the bit-accumulator candidate notes the fast phase. **2.9.4**: indexes 0006, 0007. **2.9.3**: indexes 0005. Indexes 0004 (2026-10-13). **2.8.5**: indexes 0003. **2.8.4**: indexes 0002. **NEW 2026-05-23.** Conventions + index + candidate-ADR list (inline-checksum decision, streaming-decoder bridge decision) for future writes. |
| `template.md` | 2026-05-23 | ✅ Fresh | **NEW 2026-05-23.** Standard 5-section ADR template. |
| `0006-aarch64-crc32-instructions.md` | 2026-12-07 | ✅ Fresh | **NEW 2.9.4.** CRC32X on aarch64; the CPU asked through ID_AA64ISAR0_EL1 where Linux 4.11+ emulates the read (uname(2), no file), assumed on macOS; AT_HWCAP, a caller flag and PMULL considered. |
| `0008-per-context-streaming-state.md` | 2026-12-07 | ✅ Fresh | **NEW 2.9.5.** Contexts own their state and take the lock per call; `_via` for every streaming family; the block pool for the plain inits; drain mode over a 96 KiB ring; the streaming decoder on `_inflate_fast` with resumable limit compares (the per-refill soft limit measured at +1.7 % and rejected). |
| `0007-ssse3-adler32-kernel.md` | 2026-12-07 | ✅ Fresh | **NEW 2.9.4.** The SSSE3 Adler-32 kernel (measured 12× SWAR on 1 MiB); AVX2 measured and not taken. |
| `0005-lz4-block-end-conditions.md` | 2026-12-07 | ✅ Fresh | **NEW 2.9.3.** The LZ4 decoder rejects a block that ends on a match and a match at offset 0, and accepts the format's other end-condition breaches: the format allows but does not require rejecting them, and `lz4 -d`'s verdict there depends on which of its decode loops reaches the end (probes recorded); the differential's three allowed classes. |
| `0004-gpu-texture-compression-in-mabda.md` | 2026-10-13 | ✅ Fresh | **NEW 2026-10-13.** The 2.8.6 home decision: GPU texture compression is mabda's; sankoch stays lossless and supplies primitives (KTX2 Zstandard / ZLIB supercompression today, an RDO cost estimate on request); filed in mabda. |
| `0003-crc32-pclmulqdq-fold.md` | 2026-10-13 | ✅ Fresh | **2.8.6**: rdi / rsi pushed around the block. **NEW 2.8.5.** CRC-32 folds with PCLMULQDQ on x86_64 only (aarch64 keeps slice-by-8: no file-free feature check), finishes on the table instead of a Barrett reduction, CPUID + known-answer gate, bytes from GNU as; the measured threshold. |
| `0002-brotli-encoder-placement-and-quality.md` | 2026-10-13 | ✅ Fresh | **NEW 2.8.4.** The encoder as `src/brotli_enc.cyr` in `[lib]` only (the decode profiles stay decode-only), sharing the decoder's tables; quality 0..11 on the `brotli -q` scale, default 6; context modeling chosen by exact cost (the measured overfit it avoids; BrotliPopulationCost measured and not adopted). |
| `0001-brotli-decoder-placement.md` | 2026-10-08 | ✅ Fresh | **Amended 2.8.3**: the dictionary is an `[embed]` (accessor `_brotli_dict_bin`). **NEW 2.8.0 — the first ADR.** Brotli decode in `[lib]` + `[lib.brotli]` + `[lib.woff]`, dictionary as a generated literal, trailing bytes rejected, measured DCE cost. |

Seven filed ADRs (`0001`, 2.8.0; `0002`, 2.8.4; `0003`, 2.8.5; `0004`, 2026-10-13; `0005`, 2.9.3; `0006` and `0007`, 2.9.4). Older load-bearing decisions stay codified in `CLAUDE.md` and the audit history.

---

## Tier 5 — Architecture (`docs/architecture/`)

| File | Last touched | Status | Notes |
|---|---|---|---|
| `README.md` | 2026-12-07 | ✅ Fresh | **2.9.5**: the one-mutex and overpull invariants restated for 2.9.5. **2.9.4**: 006's entry covers every routine. **2.9.0**: indexes 007. **2.8.5**: indexes 006. **2.8.4**: indexes 005. **NEW 2026-05-23.** Conventions + a list of candidate invariants for future notes (include-order, `[lib.core]` profile contract, mutex contract, `var buf[N]` byte sizing, bit-accumulator overpull). **2026-07-21**: now indexes the first filed note (001). |
| `001-zstd-optimal-chain-cutoff.md` | 2026-10-08 | 🔵 Dated artifact | **2.8.3**: the two knobs are `const`. **NEW 2026-07-21 (2.7.5) — the first filed architecture note.** Why the L9 DP optimal parser's hash-chain walk (`_zo_getmatches`) needs a saturation cutoff: bail after `_zo_chain_cut` (128) consecutive non-improving candidates, but only once `best >= _zo_chain_gate` (32) — the length gate separates saturated duplicates (records) from useful depth (text / object code, which a gate-less cutoff regresses 4.5 %/10–30×). |
| `002-lazy-globals-and-alloc-reset.md` | 2026-10-13 | ✅ Fresh | **2.8.6**: the mutex is a BSS cell and the guard runs under it; the builders lock around `_inner` bodies. 2.7.10 note; **2.8.0** updated where the guard lives (every target, unlocked builders, stranded canary, failed arm) and points the registration rule at 003. |
| `003-per-profile-reset-dispatch.md` | 2026-09-16 | ✅ Fresh | **NEW 2.8.0.** Per-bundle `_sankoch_reset_tables`, the four-place registration rule, one bundle per program, why not `#ifdef`. |
| `008-streaming-context-swap.md` | 2026-12-07 | ✅ Fresh | **NEW 2.9.5.** How a streaming call reaches its context's state through the module globals (`_ddec_enter` / `_denc_enter`), and the five rules: a global that keeps streaming state joins the swap; no return between enter and leave; batch never enters; the fast phase's read-ahead; bump-arena contexts pool their large blocks (with the reset generation). |
| `007-hot-loops-and-cyrius-registers.md` | 2026-12-07 | ✅ Fresh | **2.9.1**: the encoder functions shaped to it (`_lz77_walk`, `_dyn_collect_run`, `_deflate_emit_run`, ...); measure in CPU time, interleaved. **NEW 2.9.0.** cyrius keeps five locals per function in registers (a linear scan over code ranges; parameters never); the rules the per-byte loops follow; `CYRIUS_REGALLOC_DUMP=1`. |
| `006-crc32-pclmul-asm.md` | 2026-12-07 | ✅ Fresh | **2.9.4**: rewritten for every machine-code routine (the five sources, registers per arch, the callers' contracts and probes, `SANKOCH_NO_SIMD`, the check layers incl. the binary check); the file name stays. **2.8.6**: Win64 keeps rdi / rsi callee-saved; both asm blocks save them outside the markers. **NEW 2.8.5.** The PCLMULQDQ fold is machine code: bytes only from `crc32_fold.S` via the script, the registers it may touch, the `len >= 64` guard and finish-from-0 contract, constants from `crc32_init_table`, the four check layers. |
| `005-brotli-encoder-invariants.md` | 2026-12-07 | ✅ Fresh | **2.9.6**: rule 5 (the optimal parse only chooses commands: forward distance codes, the writer / ring / hash restored between candidates, copies inside the block and window, two paths per position, the 150-byte cap) and its 35.9 MiB workspace. **NEW 2.8.4.** The Brotli encoder's four invariants: compressed only when no larger than stored (the bound), the ring mirrored and restored with a stored block (with its mutation-verified test), the window limit (a farther distance is a dictionary reference), the decoder's tables; memory by quality. |
| `004-string-literal-nul-rule.md` | 2026-10-08 | 📦 Retired | **Retired 2.8.3** (pin past cyrius 6.6.15's interning fix; gate script and CI step deleted; the dictionary is an `[embed]`). Kept as the record; never renumber. NEW 2.8.0. |

Four filed notes (`001`–`004`). Convention: promote an invariant from inline comment / CLAUDE.md to a numbered architecture note when it burns more than ~30 minutes of debugging time for a contributor.

---

## Tier 6 — Audits (`docs/audit/`)

Periodic audit reports; per-audit timestamped (don't refresh in place — supersede with a new audit doc).

| File | Last touched | Status |
|---|---|---|
| `2026-04-15.md` | 2026-04-15 | 🔵 Dated artifact (initial audit — CRIT-01/02/03 fixed) |
| `2026-04-19.md` | 2026-04-19 | 🔵 Dated artifact (P(-1) before v1.7.0 — HIGH-01 xxHash32 fix shipped 1.6.1) |
| `2026-04-19-pre-2.0.0.md` | 2026-04-19 | 🔵 Dated artifact (P(-1) before v2.0.0 cut) |
| `2026-05-01-pre-2.2.0.md` | 2026-05-01 | 🔵 Dated artifact (P(-1) — HIGH-01 stored-block OOB + MED-01 HLIT cap + 2 LOWs fixed) |
| `2026-05-01-pre-2.3.0.md` | 2026-05-01 | 🔵 Dated artifact (P(-1) closeout for the 2.2.x line) |
| `2026-05-23-pre-2.3.0-redux.md` | 2026-05-23 | 🔵 Dated artifact (P(-1) closeout at 2.2.7 — pre-2.3.0 streaming-decomp arc) |
| `2026-06-16-pre-2.4.0.md` | 2026-06-16 | 🔵 Dated artifact (2.3.8 P(-1) closeout — zero findings; re-checked the 2.3.3–2.3.7 paths) |
| `2026-07-18-zstd-decoder-hardening.md` | 2026-07-18 | 🔵 Dated artifact (2.5.6 — 36 zstd-decoder OOB/DoS findings fixed; malformed corpus 25 SIGSEGV + 133 hang → 0/0) |
| `2026-07-19-pre-2.6.0.md` | 2026-07-19 | 🔵 Dated artifact (P(-1) — **first audit of the never-audited 2.4.x/2.5.x surface**; 1 HIGH + 13 MEDIUM + 5 LOW. **Fully remediated across 2.5.9 + 2.5.10**; INFO-E resolved negative, INFO-I1 closed. Carries a post-audit remediation-status section, updated at the 2.5.10 cut) |
| `2026-07-20-zip-container.md` | 2026-07-20 | 🔵 Dated artifact (2.6.4 P(-1) — **first audit of the never-audited 2.6.x ZIP surface**; 0 HIGH + 3 MEDIUM + 1 LOW confirmed, all fixed in 2.6.4 [i64 Zip64-bounds overflow ×4, streaming-abandon lock leak, mid-stream-add overlap, name-length truncation]. One HIGH symlink claim rebased LOW — ZIP is memory-only. `fuzz_zip.fcyr` delivered) |
| `2026-09-16-2.8.0-brotli-and-reset.md` | 2026-09-16 | 🔵 Dated artifact (2.8.0 pre-release review of the Brotli decoder + reset seam; 0 H · 4 M · 15 L · 4 I, all fixed but the upstream-doc R-22; the libbrotlidec mutation differential it did not run was run at 2.8.6) |
| `2026-10-13-2.8.x-closeout.md` | 2026-10-13 | 🔵 Dated artifact (**NEW 2.8.6** — the 2.8.x-closeout P(-1): six adversarial reviews + LZ4F / xz / DEFLATE / Brotli / zstd reference differentials; 2 H · 10 M · 19 L · 12 I; both HIGHs + 9 MEDIUMs fixed, the rest pinned to 2.9.x; coverage reviewed as a matrix) |

Next periodic audit: **the 2.8.x-closeout P(-1) pass** — scheduled at the **end of the 2.8.x
line** (before the next minor opens), per the 2026-07-21 roadmap decision. 2.8.x opens straight
into the feature (no P(-1) lead), so the **un-audited 2.7.x encoder surface** — BT4 `son[]`, the
4 MiB frame-global hash chain, the DP-optimal arrays, and the window / saturation-cutoff math —
plus the 2.8.x additions (the Brotli decoder + encoder, the runtime reset seam, the hand-assembled
`PCLMULQDQ` fold, the GPU block encoder) are audited together there. It ships as its own release, as 2.6.4 did. Last audit: **2.8.0 pre-release review** ([`2026-09-16-2.8.0-brotli-and-reset.md`](audit/2026-09-16-2.8.0-brotli-and-reset.md)); last full P(-1): **2.6.4** (ZIP
surface, [`2026-07-20-zip-container.md`](audit/2026-07-20-zip-container.md)).

---

## Tier 7 — Benchmarks (`docs/benchmarks/`)

| File | Last touched | Status |
|---|---|---|
| `2026-04-15-first-run.md` | 2026-04-15 | 🔵 Dated artifact (v1.0.0 baseline) |
| `2026-04-15-size-comparison.md` | 2026-04-15 | 🔵 Dated artifact (size baseline) |
| `2026-05-23-pre-2.3.0.md` | 2026-05-23 | 🔵 Dated artifact (pre-2.3.0 throughput baseline; SIZE-line gate reference) |
| `2026-06-16-2.3.4-crc-sliceby8.md` | 2026-06-16 | 🔵 Dated artifact (CRC-32 slice-by-8 before/after; ~2× throughput, wire-identical) |
| `2026-06-16-pre-2.4.0.md` | 2026-06-16 | 🔵 Dated artifact (2.3.8 P(-1) baseline; 43-line SIZE wire-format gate reference for 2.4.0+) |
| `2026-07-18-2.5.4-encoder-throughput.md` | 2026-07-18 | 🔵 Dated artifact (2.5.4 xz/bzip2 encoder before/after; xz ~5× on text, output-byte-identical) |
| `2026-07-18-2.5.5-zstd-encode.md` | 2026-07-18 | 🔵 Dated artifact (2.5.5 zstd encoder compression ratios vs reference `zstd -1/-3`; within +2.4% on ASCII, beats -1 on repetitive) |
| `2026-07-18-2.5.6-zstd-competitiveness.md` | 2026-07-18 | 🔵 Dated artifact (2.5.6 zstd ratios + level knob; now *beats* `zstd -1` on source/binary/repetitive, +7.5% on UTF-8 text) |
| `2026-07-18-2.5.7-parse-quality.md` | 2026-07-18 | 🔵 Dated artifact (2.5.7 repcode + adaptive FSE sequence tables; now *beats* `zstd -3` — the default — by 4–11% on real code/text/binary) |
| `2026-08-23-2.7.9-sync-flush.md` | 2026-08-23 | 🔵 Dated artifact (2.7.9 — RFC 7692 sync-flush framing vs reference zlib at three message sizes, before/after the fixed-vs-dynamic chooser: +64 % → +0.1 %; the 43-line batch SIZE control [3 improved, 40 unchanged] and the ~3 % small-block throughput cost accepted to buy it) |
| `2026-10-13-2.8.6-closeout.md` | 2026-10-13 | 🔵 Dated artifact (2.8.6 — baseline vs post-review: 68 rows within noise, 49 SIZE lines identical; the DEFLATE long-code case 3.42 → 0.155 s). ⚠ "49" counts the two SIZE marker lines; the bench has 47 rows (2.8.8 CHANGELOG). |
| `2026-12-07-2.9.6.md` | 2026-12-07 | 🔵 Dated artifact (2.9.6 — Brotli q10 / q11 against `brotli -q N` 1.2.1 per fixture, 2.9.5 → 2.9.6 (q11: ELF +13.2 → +3.0 %, source +8.0 → +4.2 %, JSON +16.2 → -4.7 %); the design variants measured; the DCE ELF fixture that holds the RFC 7932 dictionary; speed against the reference; the 150-byte cap's worst cases; memory) |
| `2026-12-07-2.9.5.md` | 2026-12-07 | 🔵 Dated artifact (2.9.5 — streaming decode of alice29 6.1–6.6× fewer instructions, 73.0 → 8.8 ms on a Pi 4, 6.18 → 1.38 ms on an M5 Pro; batch and the streaming encoders unchanged; the rejected per-refill soft limit (+1.7 %); the A72's ±5 % code-placement swing; context memory and plain-cycle growth (240 B vs 65,728); 2.9.4's checksum claims on hardware) |
| `2026-12-07-2.9.4.md` | 2026-12-07 | 🔵 Dated artifact (2.9.4 — Adler-32 SWAR vs SSSE3 in one binary: 1 MiB 1,031 → 85 µs, 12×; `zlib_decompress` of a screenshot stream 2.2×; the bench's Adler-32 rows 2.9.3 vs 2.9.4; 47 SIZE rows identical; aarch64 unmeasured on hardware; INFO-C under qemu) |
| `2026-12-07-2.9.3.md` | 2026-12-07 | 🔵 Dated artifact (2.9.3 — decoders only: 47 SIZE rows identical against 2.9.2's tagged bundle; instruction counts on every LZ4 / LZ4F decode path identical; wall-clock rows unusable under load 22–41; the test and fuzz cost of the placement coverage) |
| `2026-12-07-2.9.2.md` | 2026-12-07 | 🔵 Dated artifact (2.9.2 — the closeout's adversarial inputs before / after: xz near-uniform 9x → 2.0–2.8x text, Brotli IMTF 4.6x, encoders stop soon after a full dst (xz at 64 B: 2.1 s → 10 ms); xz instruction counts on the corpus, every input at or below 2.9.1; 47 SIZE rows identical; wall-clock rows unusable under load, same-round CPU-time pairs instead) |
| `2026-12-07-2.9.1.md` | 2026-12-07 | 🔵 Dated artifact (2.9.1 — 2.9.0 vs 2.9.1 on cyrius 6.7.18: 47 SIZE rows identical, a 328-output identity gate, the filed shapes 1.6–2.0× in CPU time, bench geomean 0.947) |
| `2026-12-07-2.9.0.md` | 2026-12-07 | 🔵 Dated artifact (2.9.0 — 2.8.9 vs 2.9.0 on cyrius 6.7.18: 47 SIZE rows identical, 68 timing rows geomean 0.614, the filings' measurements against fdeflate 0.3.7, the DCE binary 186,232 → 218,768 B) |
| `2026-10-22-2.8.8-toolchain-6.7.16.md` | 2026-10-22 | 🔵 Dated artifact (2.8.8 — the same tree on cyrius 6.7.10 and 6.7.16: 47 SIZE rows identical, 68 timing rows geomean 1.004, the DCE binary 190,328 → 186,232 B) |
| `2026-10-13-2.8.5-crc32-pclmul.md` | 2026-10-13 | 🔵 Dated artifact (2.8.5 — CRC-32 slice-by-8 vs the PCLMULQDQ fold on one machine, back to back: 15.7–21.5× on the CRC rows, the 64..4,096-byte crossover that set the threshold, gzip decode 1.12×; SIZE unchanged; aarch64 under qemu) |
| `2026-10-13-2.8.4-brotli-encoder.md` | 2026-10-13 | 🔵 Dated artifact (2.8.4 — the Brotli encoder's first baseline: bench rows, ratio vs `brotli -q N -w 24` on eight fixtures at six qualities, the q0–q9 ladder, and the measurements behind the lazy step, the four-entry cache floor, exact-cost context modeling and ShouldCompress; the 47 SIZE lines unchanged across the 6.7.10 pin move) |
| `2026-07-19-2.5.8-priced-parse.md` | 2026-07-19 | 🔵 Dated artifact (2.5.8 priced parse; corpus −9.9%, no regression on any of 11 fixtures, beats `zstd -3` on *every* fixture; includes the measured side-by-side that deferred the optimal-parse DP) |
| `2026-07-19-2.5.9-p1-baseline.md` | 2026-07-19 | 🔵 Dated artifact (2.5.9 P(-1) benchmark baseline; all gates green; documents the ~900× xz-encode-throughput gap vs reference `xz -6`) |
| `2026-07-20-2.7.0-baseline.md` | 2026-07-20 | 🔵 Dated artifact (2.7.0 xz-encode baseline + profiling attribution [repetitive = DP-bound, real-source = HC3-bound] + 2.7.0 results [`nice_len` greedy shortcut → text/zeros ~290–473× faster] + **2.7.1 results** [BT4 binary-tree finder → real-source corpus +21 % and better ratio, 7.1× → 5.8× vs `xz -6`, repetitive neutral; the HC4 detour recorded] + **2.7.2 results** [window 32 KB → 256 KB → corpus ratio gap to `xz -6` +7 % → +0.2 %; full window sweep 64K–1M vs ratio/memory]) |
| `2026-07-21-2.7.3-zstd-optimal.md` | 2026-07-21 | 🔵 Dated artifact (2.7.3 zstd DP optimal parse at levels 7–9; per-block best-of → real-source L9 −4.9 %, records best-of-neutral; correctness detail — 40 adversarial files + 800 round-trips vs reference `zstd -d`, +500 fuzz + L9 smoke) |
| `2026-07-21-2.7.4-zstd-window.md` | 2026-07-21 | 🔵 Dated artifact (2.7.4 zstd cross-block match window; the block/parse restructure explained + a `_ze_maxwin` sweep 256 KiB–4 MiB on records/bigrec/src → 512 KiB default (4 MiB `_ze_prev`); sankoch L9 beats `zstd -19` on record data (record −44.7 %) and on a 4.3 MB record fixture; single-block byte-identical) |
| `2026-09-16-2.8.0-brotli.md` | 2026-09-16 | 🔵 Dated artifact (2.8.0 Brotli decode throughput baseline; 47 SIZE rows unchanged) |

Pattern: every P(-1) closeout captures a new bench reference. The wire-format gate (43 SIZE lines) must remain byte-for-byte stable across patch / minor releases.

---

## Tier 8 — Sources (`docs/sources/`)

| File | Last touched | Status | Notes |
|---|---|---|---|
| `compression.md` | 2026-12-07 | 🔵 Evergreen | RFC + spec citations; **2.9.4**: the Adler-32 row cites zlib-ng's SSSE3 method and `adler32-simd/`, the CRC-32 row FEAT_CRC32 / the arm64 EL0 ID-register emulation and `crc32-arm/`. **2.8.5**: the CRC-32 row cites Gopal et al. (Intel, 2009) and points at `sources/crc32-pclmul/`. **2.8.0** + RFC 7932, google/brotli v1.2.0, zlib `enough.c`. Brotli source data (dictionary, tables, extractor) lives in `sources/brotli/`. |
| `crc32-pclmul/` (README, `crc32_fold.S`, `check.c`) | 2026-12-07 | ✅ Fresh | **2.9.4**: the `.S` holds the whole block (pushes, pops, `#@ param_load` lines); transcribed by `scripts/simd-asm.sh`. **NEW 2.8.5.** The assembler source of the PCLMULQDQ fold's bytes and its native proof; the constants' provenance (Linux `crc32-pclmul_asm.S`). |
| `adler32-simd/` (`adler32_ssse3.S`, `check.c`) | 2026-12-07 | ✅ Fresh | **NEW 2.9.4.** The SSSE3 Adler-32 kernel and its native proof (20,000 cases against a bytewise Adler-32). |
| `crc32-arm/` (`crc32_arm.S`) | 2026-12-07 | ✅ Fresh | **NEW 2.9.4.** The aarch64 CRC32X loop; its math is checked under `qemu-aarch64` (the checksum suite and `fuzz_crc32`). |
| `cpu/` (`checksum_cpuid.S`, `checksum_isar0.S`) | 2026-12-07 | ✅ Fresh | **NEW 2.9.4.** CPUID (x86_64) and the ID_AA64ISAR0_EL1 read (aarch64) for the probes. |

---

## Refresh procedure

When docs are touched:

1. Find the affected row in the relevant tier table.
2. Update **Last touched** to the new date.
3. Update **Status** if the bucket changed.
4. Update **Notes** if the next step changed.
5. If a doc moved or was archived, update its row.
6. Re-anchor "Last refresh" date in the header.

When the bucket counts at the top drift by more than ~2 in any cell, refresh the at-a-glance table.

This file's refresh cadence is **opportunistic** (touched when other docs are touched), not periodic.

---

## What this file is NOT

- Not a substitute for [`development/state.md`](development/state.md) (which holds live version / size / test totals).
- Not a CHANGELOG (which records what shipped, not what's stale).
- Not a TODO list (open work for the project lives in [`development/roadmap.md`](development/roadmap.md)).
- Not a per-doc review log (this is the ledger of where each doc stands, not the per-doc reasoning).

---

*Initial scaffold: 2026-05-23 (v2.3.0 cut — first-party-standards conformance sweep). Refresh in place when docs are touched.*
