# Cyrius Usage (sankoch)

Single source of truth for toolchain commands in this repo. Every command
below is invoked via the `cyrius` frontend — never shell out to `cycc`
(or its predecessor names) directly.

## Prerequisites

Toolchain pinned in `cyrius.cyml`:

```toml
[package]
cyrius = "X.Y.Z"   # the pin; see cyrius.cyml for the current value
```

CI reads the pin from the manifest; locally you can install that version
with `cyriusly install X.Y.Z` (`cyriusly use X.Y.Z --global` makes it the active one) or from a GitHub
release tarball.

## Commands

### Build

```bash
cyrius deps                              # resolve stdlib → lib/
cyrius build src/lib.cyr build/sankoch   # compile-check the library
CYRIUS_DCE=0 cyrius build src/lib.cyr build/sankoch   # keep dead code: the build to judge warnings on
```

`sankoch` is a pure library — the produced `build/sankoch` binary has no
entry point and is essentially empty. The build step exists to catch
compile errors across the full include chain before running tests. It must print no
`warning` (CI fails on one since 2.10.0): cyrius warns past 128 KiB of static data, so a codec's
kilobytes of working tables go in its lazily allocated arena block, not in top-level arrays. Judge that on
a build with `CYRIUS_DCE=0`. Without dead code cyrius drops the globals nothing reaches (since 6.7.21), which in a
library is all of them, and never warns; from 6.8.6 on that is what a build does unless told not to.

**The optimized build.** From cyrius 6.8.8 `cyrius build --release` (or `CYRIUS_RELEASE=1`, which every verb reads) makes
one on x86_64 Linux, Intel macOS and AGNOS; every other target takes the switch and gives the plain build. sankoch is
compiled into the program, so it is the program's switch. This repo's manifest does not set it: the suites, the
harnesses and the bench run plain, and the gate below runs them optimized.

```bash
bash scripts/optimized-gate.sh           # CI too: the same bytes in both builds, every suite, every harness
bash scripts/optimized-gate.sh --digest  # the bytes alone (a few seconds)
CYRIUS_RELEASE=1 cyrius bench tests/bcyr/sankoch.bcyr   # the bench, optimized
```

### Test

```bash
cyrius test                              # all tcyr suites (auto-discovered)
cyrius test tests/tcyr/xz_compress.tcyr  # a single split suite
cyrius test tests/tcyr/git_object.tcyr   # git-object regressions (grew with 2.0.2 / 2.0.3 cl-tree fixtures)
```

The suite is split by **codec × direction** (since 2.4.1): one `.tcyr`
file per codec and direction under `tests/tcyr/` (e.g.
`deflate_compress.tcyr`, `xz_decompress.tcyr`), the containers (`zip`, `tar`), and the cross-cutting
suites (`checksum`, `detect_error`, `ratio_cap`, `output_cap`, `stream`, `git_object`, `arena_reset`, `alloc_scope`, `concurrent_codecs`,
`oom_matrix`, `heap_growth`, `deep_huffman`, `deflate_block_boundary`, `deflate_sync_flush`,
`deflate_paths`, `deflate_stream`, `bounded_work`, `decoder_placement`, `cost`), and the two
`*_raw_include` suites (current file / function / assertion counts live in state.md). Each suite but
four `include "tests/tcyr/_harness.tcyr"` —
the shared harness owns the `src/lib.cyr` (full chain) + `lib/assert.cyr`
includes, the 4 MB heap setup (`_test_init`), and the cross-cutting
helpers; it has no `main()`, so it is never run directly (the CI Test
loop skips `_`-prefixed files). The four: `git_object.tcyr` and `concurrent_codecs.tcyr` (which builds for
AGNOS too) include `src/lib.cyr` and `lib/assert.cyr` themselves, and the two `*_raw_include` suites include a `dist/` bundle and
`lib/assert.cyr` and nothing else, by design (CI builds them `--no-deps`: the bundle must compile with
no manifest prepend). Bare `cyrius test` auto-discovers and runs every suite.

Current test-function and assertion totals live in
[`../development/state.md`](../development/state.md) — refreshed every
release. The headline numbers below explain what the assertion count
*means*, not what it currently *is*.

#### What "assertions" means here (and why the number is so large)

**Assertions ≠ test cases.** The suites contain a small number of
distinct test functions — the kind of unit you'd usually count as
"tests." Those functions emit a much larger number of individual
`assert(...)` calls when run, and the second number is what
`cyrius test` reports as the "passed" count.

The headline number is dominated by **per-byte round-trip
verification**. A streaming round-trip test on a 200 KB input contains
a `while (i < 200000) { assert(load8(dst+i) == load8(src+i), …); i++ }`
loop — one test function, 200,000 assertions. The streaming suite
covers 64 K / 100 K / 150 K / 200 K inputs across DEFLATE / zlib /
gzip / LZ4F at multiple levels, plus the 2.0.2 / 2.0.3 cl-tree
regression fixtures in `git_object.tcyr` that walk every byte of
synthetic worst-case inputs (134 → 13,929 → 346,583 across the two
patches). The assertion count climbs proportionally with test input
size, not with "number of distinct test functions" — that's by
design.

Why this design (per `CLAUDE.md` "Key Principles"): wrong compression
silently corrupts data, and the only way to catch a single-byte
divergence in a 200 KB DEFLATE round-trip is to assert each byte
individually. A pass/fail at "buffers are equal" hides which byte
differed; per-byte assertions point straight at the corruption site.

Read the headline as **"millions of byte-level proofs of correctness
across a few hundred logically distinct scenarios"** — it's a
coverage-density number, not a coverage-breadth number (the live totals
are in state.md).

### Benchmark

```bash
cyrius bench tests/bcyr/sankoch.bcyr
```

Emits machine-readable `SIZE` lines (compressed size per input) and
timing totals. Throughput numbers archived in `docs/benchmarks/`.

### Bundle (distlib)

```bash
cyrius distlib                           # → dist/sankoch.cyr (full)
cyrius distlib core                      # → dist/sankoch-core.cyr (kernel-safe)
cyrius distlib brotli                    # → dist/sankoch-brotli.cyr (Brotli decode only; encode is full-bundle only)
cyrius distlib woff                      # → dist/sankoch-woff.cyr (zlib closure + Brotli, web fonts)
bash scripts/profile-link-gate.sh --list-profiles   # every profile cyrius.cyml defines
```

12 bundles as of 2.8.0: full, core, zlib, gzip, xz, bzip2, zstd, tar, zip, zipall, brotli, woff.
The list lives only in `cyrius.cyml`. CI and release loop over `--list-profiles`, and a new
`[lib.<name>]` needs a `probe_body_<name>` in the link gate.

**One sankoch bundle per program.** Profiles are closures, not layers. Two in one program collide on
`runtime.cyr`'s globals (see `docs/architecture/003-per-profile-reset-dispatch.md`), so pick the
smallest single profile that carries every codec you need.

`cyrius distlib` reads `[lib].modules` from `cyrius.cyml`, strips
`include` lines, and concatenates the listed files into a single
`dist/sankoch.cyr`. Downstream consumers (and the Cyrius stdlib under
`lib/sankoch.cyr`) use this bundle.

`cyrius distlib core` reads `[lib.core].modules` and produces
`dist/sankoch-core.cyr` — the kernel-safe LZ4 decompress profile
(types + xxhash32 + lz4_decode; no alloc, no syscalls, no mutex)
consumed by the AGNOS initrd loader, which vendors it into its own tree (a direct dependency; it is
not folded into the Cyrius stdlib).

CI regenerates every bundle and asserts each matches the committed, tracked file.
Bundles are tracked artifacts, not generated ephemerals. A new bundle needs its
`!dist/` re-include in `.gitignore`.

**Link gate** (2.8.0): `bash scripts/profile-link-gate.sh` proves each committed bundle links and runs.
It checks reset registration, builds a reachable-call probe, decodes reference-CLI vectors before
and after `alloc_reset()`, and requires the reset and the mutex (2.10.4) to stay reachable from
`_sankoch_lock` under `--agnos`. Use `--bundle-dir DIR` to test other bundles (the directory must be inside the repo).

### Quality gates

```bash
cyrius lint src/*.cyr programs/*.cyr tests/tcyr/*.tcyr tests/bcyr/*.bcyr fuzz/*.fcyr
for f in src/*.cyr programs/*.cyr tests/tcyr/*.tcyr tests/bcyr/*.bcyr fuzz/*.fcyr; do
  cyrius fmt --check "$f" > /dev/null 2>&1 || echo "needs fmt: $f"   # ONE file per call
done
cyrius vet  src/lib.cyr         # audit include dependencies
bash scripts/brotli-smoke.sh          # local only: differential vs brotli -d 1.2.0 (needs the CLI)
bash scripts/brotli-encode-smoke.sh   # local only: every encoder quality decoded by brotli -d (--sizes vs -q N)
bash scripts/lz4f-smoke.sh            # local only: LZ4F decode (batch + streaming) vs lz4 -d (needs lz4, python3; 2.9.3; legacy frames 2.9.14); encode: both encoders' frames through lz4 -dc (2.9.19)
bash scripts/core-gate.sh --self-test # CI and release: [lib.core] calls only itself and builtins, no alloc / syscall / mutex (2.9.19)
bash scripts/xz-smoke.sh              # local only: .xz / .lzma decode vs xz -dc and liblzma's .lzma decoder (needs xz, python3; 2.9.14); edits behind recomputed CRCs (2.9.20)
bash scripts/bzip2-smoke.sh           # local only: bzip2 decode vs bzip2 -dc 1.0.8 (reference, crafted, mutated) and the encoder's output through it (needs bzip2, python3; 2.9.20)
bash scripts/zstd-smoke.sh            # local only: verdict differential vs `zstd -d` 1.6.0+ (crafted, reference, mutated frames; needs zstd, python3; ZSTD_SMOKE_SEED=N for another corpus)
bash scripts/zstd-encode-smoke.sh     # local only: reference zstd -d decodes sankoch's encoder output (needs zstd)
bash scripts/deflate-flush-smoke.sh   # local only: RFC 7692 sync-flush frames both ways against Python zlib (2.7.9)
bash scripts/zip-smoke.sh             # local only: unzip / bsdtar / Python zipfile against sankoch's reader and writer (prefixed, trailing and overlapped archives, 2.9.18; UTF-8 names, the end record and the directory, 2.10.3; needs unzip, python3)
bash scripts/tar-smoke.sh             # local only: the tar cursors against GNU tar's archives in every envelope (pzstd and lz4 since 2.9.18; needs tar, gzip, xz, bzip2, zstd, pzstd, lz4)
bash scripts/compare-sizes.sh         # local only: SIZE rows beside Python zlib's and lz4's sizes (informational)
bash scripts/size-gate.sh             # CI too: every SIZE row against tests/bcyr/size-baseline.txt (2.9.16; --update)
bash scripts/optimized-gate.sh        # CI too: cyrius's optimized build gives the plain one's bytes, and passes every suite and harness (2.10.8)
bash scripts/simd-asm.sh --check      # local only: every asm block == its source, in a built binary, math (2.9.4); aarch64 under qemu (2.9.21)
CYRIUS_POISON=1 cyrius test tests/tcyr/arena_reset.tcyr   # CI too: the arena guard in cyrius's poison mode (2.10.6)
bash scripts/simd-asm.sh --no-simd    # CI too: no vector routine in a -D SANKOCH_NO_SIMD image, x86_64 or aarch64 (C-40)
python3 scripts/crc32-arm3-k.py       # local only: the PMULL merge constants of crc32_arm3.S, checked against zlib (2.9.12)
bash scripts/name-census.sh           # local only: no top-level name shared with another stdlib leaf (2.9.0)
```

Sankoch is stdlib-only, so there is no `cyrius.lock` and no
`cyrius deps --verify` gate — the stdlib snapshot is implicitly pinned
by the toolchain version (the `cyrius = "X.Y.Z"` pin in `cyrius.cyml`). Add
`cyrius.lock` / `cyrius deps --verify` only if a git-sourced dep is
ever added under `[deps.*]`.

All of these except the `*-smoke.sh` differentials, `compare-sizes.sh`, `simd-asm.sh --check`, `crc32-arm3-k.py` and `name-census.sh` run in CI (the differentials need the reference CLIs; they are the 2.9.16 cap's standing tools, run at every closeout)
(the census reads the installed toolchain's `lib/`; run it at every pin move and before adding a public name). `cyrius fmt --check <file>` reports drift **only through
its exit code** (Cyrius 6.5.35+), and it exits 0 on drift when given more than one file, so check one
file per call and read `$?`. Bare `cyrius fmt <file>` rewrites the file in place.

### Fuzz

```bash
cyrius fuzz                          # auto-discovers fuzz/*.fcyr
# or run one harness at a time:
cyrius build fuzz/fuzz_lz4.fcyr     build/fuzz_lz4     && ./build/fuzz_lz4
cyrius build fuzz/fuzz_deflate.fcyr build/fuzz_deflate && ./build/fuzz_deflate
cyrius build fuzz/fuzz_xz.fcyr      build/fuzz_xz      && ./build/fuzz_xz
cyrius build fuzz/fuzz_bzip2.fcyr   build/fuzz_bzip2   && ./build/fuzz_bzip2
cyrius build fuzz/fuzz_zstd.fcyr    build/fuzz_zstd    && ./build/fuzz_zstd
```

Round-trip fuzzing at varying sizes + malformed-input survival. Twelve
auto-discovered harnesses — `fuzz_lz4`, `fuzz_deflate`, `fuzz_xz`, `fuzz_bzip2`, `fuzz_zstd`,
`fuzz_zip`, `fuzz_tar`, `fuzz_brotli`, `fuzz_brotli_enc`, `fuzz_crc32`, `fuzz_adler32`, `fuzz_cost` —
cover round-trip and malformed/corruption input across every codec and container plus the streaming,
ratio-cap and checksum paths, most with guard-paged buffers. All run in CI per
`.github/workflows/ci.yml`, each under `timeout 60` — a non-zero exit (assert fires, crash or the
timeout) fails the build. Current per-harness iteration counts live in
[`../development/state.md`](../development/state.md#fuzz-totals).

## Release flow

```bash
./scripts/version-bump.sh X.Y.Z          # updates VERSION
# edit CHANGELOG.md — add [X.Y.Z] section with release date
# regenerate every bundle (each carries the version header; CI's dist gate fails on a stale one)
for p in $(bash scripts/profile-link-gate.sh --list-profiles); do
    if [ "$p" = full ]; then cyrius distlib; else cyrius distlib "$p"; fi
done
git commit -am "release X.Y.Z"
git tag X.Y.Z                            # bare semver, no v prefix
git push --tags                          # triggers .github/workflows/release.yml
```

Update [`docs/development/state.md`](../development/state.md) in the
same commit — it's the live snapshot CI/consumers read.

The release workflow (`.github/workflows/release.yml`): verifies `VERSION == tag` → installs the
pinned toolchain → resolves deps → builds with `CYRIUS_DCE=0` and with `CYRIUS_DCE=1` (failing on any `warning`, since 2.10.0; the build with dead code since 2.10.3) → verifies the ELF → cross-builds
aarch64 → tests → the raw-include `--no-deps` gate → fuzz → regenerates every bundle (the list from
`cyrius.cyml` via `profile-link-gate.sh --list-profiles`) → the profile link gate → the kernel-safe
tripwire and source gate → the no-SIMD build → archives the src tarball, every bundle, the x86_64 and
aarch64 ELFs and SHA256SUMS → creates a GitHub Release with the CHANGELOG section. No `cyrius.lock` is
shipped — sankoch is stdlib-only (zero git deps), so the `cyrius = "X.Y.Z"` pin in `cyrius.cyml` is
the lockfile.

## Gotchas

- **Inside a function `var buf[N]` is N bytes, not N×8.** Use `&buf` when passing to
  `load*` / `store*`. At top level a bare `var a[N]` is N 8-byte slots; write tables there as
  `var a: i64[N]` / `var a: u8[N]` so the size says what it means.
- **No closures over locals.** All state through globals or struct-like
  heap blobs (see `src/bitreader.cyr` layout comment).
- **`break` and `continue`** work in `while` and in `loop { }` (since cyrius 6.7.5); an early
  toolchain made `break` unreliable in `var`-heavy loops, which is why some older loops here test a
  sentinel in their condition instead.
- **`sys_write` / `sys_open` are banned** in `src/` — compression is a
  pure in-memory operation. CI security scan fails on any occurrence.
