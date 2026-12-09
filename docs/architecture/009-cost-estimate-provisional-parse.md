# 009 — The rate estimate: a block call leaves no trace, and the provisional tail parses alike with or without a block

`src/cost.cyr` (2.9.10, [ADR 0009](../adr/0009-block-rate-estimate.md)) prices a candidate block by an
optimal parse of the history's last 16 bytes (the provisional tail) and the block, against a context
that must come out of the call exactly as it went in. Two properties carry the module, and neither
is visible from any one function. Read this before changing the parse, the match finder, the node
arrays or the order things are relaxed in.

## 1. A block call leaves no trace

`tests/tcyr/cost.tcyr` T4 and `fuzz/fuzz_cost.fcyr` hold it: a context that costs candidates between
its commits returns, commit for commit, what a shadow that never costs one returns.

- **The hash chain** is the only shared structure a block call writes. Every insert it makes (the
  history's last positions, whose third byte only the block supplies, and the block's own) is
  journaled (`_cst_ins` with `jr`: the head and chain slots it overwrote) and undone newest first
  (`_cst_undo`). A commit makes the same inserts without the journal.
- **Scratch, never read across calls**: the buffer past the tail (the next placement overwrites it),
  the node arrays, the match list. A commit's settle reads the node arrays of its own parse.
- **Changed only by a commit or a reset**: the settled state, the model's counts, the code-price
  tables (`_cst_tables`, rebuilt whenever counts change: a new place that counts must rebuild them),
  the base price, the stash and the reach list (`_cst_base`).
- Moving the window to the buffer's front (`_cst_place`) is the one write a block call makes outside
  that list; positions are absolute, so it changes no table and no result.

## 2. A provisional position parses alike with or without a block

The base parse (n = 0, after every commit and reset) parses the tail alone, stashes its nodes
(`_cst_stash`) and records every match from a tail node that reaches the tail (`_cst_reach_add`:
repeat offsets, chain candidates within the depth, the settled match's continuation). A block call
restores those nodes and extends only the recorded matches into the block (`_cst_reach`), in the order
a full parse would relax them; it parses in full only the tail's last two positions (their 3-byte hash
takes the block's first bytes) and the block. That replay is exact (2.9.10 checked a fingerprint of
every result over mixed data, both formats and sliding windows: identical with and without it) only
because nothing a tail position does depends on the block:

- **Its window bound is the tail's**, `tail - W`, not `pos - W`. A chain slot is shared by positions
  W apart, and a tail position's later neighbours are in the chain already; bounded by its own
  position, a candidate's slot could hold the link of the position W after it, and the walk followed
  it forward, even to the position itself, a free "match" (2.9.10's first cut, found with 256-byte
  and 1 KiB windows: T7's path check and the fuzzer's both fail it). The buffer's start bounds it too.
- **No long-match jump starts from it.** A match of 64 or more is taken without parsing the positions
  it covers (`_CST_SUFF`); from a tail position that would skip nodes the stash holds.
- **The pending inserts are passed over.** A block call inserts the tail's last positions before the
  parse; they follow every tail position the cache covers, so the walk's first loop skips them without
  spending depth.
- **The base walk does not stop at the first reaching candidate**: it records every candidate within
  the depth that reaches the tail, because in a block call the first may reach less far than a later one.

## 3. Costs are never negative, and sum to the stream's price

A block's cost is the price of the tail and the block parsed together less the tail's own. Whatever a
later block may still change is priced at a floor it can only rise from, so the difference cannot go
below zero (the clamp at zero is a guard, and it lost real refunds before these: 8-byte commits of
record data summed to 2.0x their unclamped total):

- an **open match or zstd literal run** (one that reaches the end of the parse) takes the cheapest code
  it can still end on, a suffix minimum over its own code and every longer one (`_CST_TOML` /
  `_CST_TOLL`); a match that closes pays its exact code (`_CST_TML` / `_CST_TLL`), and zstd's closing
  of a run adds the difference (`_cst_close`);
- the **last one or two bytes** of a parse, too short to start a match, are priced as the start of a
  minimal open repeat match where they fit one (`_cst_open`); such a step is never settled;
- the **settled match continued** (`_cst_cont`, node 0 only, marked by code 0) pays the growth of its
  length's extra bits alone, which never falls (DEFLATE's 258 counts as 257).

## 4. Smaller invariants

- **A node's repeat offsets live at the node its last match reached** (`_CST_DPRI` points there; a
  literal keeps its predecessor's pointer). A node is never relaxed after it is expanded, so a pointer
  to it stays valid; `_cst_setm` reads the source node's offsets before it points the target at itself.
- **zstd's literal-length and match-length codes are clamped** to the last code past 131,071 and
  131,074: a run of literals can span any number of commits, and its code indexes a 36-entry table.
- **The chain is never cleared**: an entry older than the window or the last reset is out of range by
  its absolute position; a reset only moves the start.
- **At most `_CST_PROV` bytes are provisional** after a commit (2.9.21, audit A10-10): `_cst_settle`
  settles every step that starts more than `_CST_PROV` bytes before the end, so TAIL - SETTLE <= 16,
  and the stash keeps `_CST_PROV + 1` nodes an array. A change to the settle rule (a long match taken
  from a provisional node, say, which §2 forbids for its own reason) must keep this, or grow the
  stash's slots with it: the stash and restore stop at the slot rather than write into the next one,
  and `cost.tcyr` T11 measures the bound over four kinds of data in both formats.

## Testing a change here

Output-identity is the check for any restructuring: `cost.tcyr` T4 / T5 / T7 hold the properties
above, and a fingerprint of every block and commit result over text, an ELF, BC1-like and zero data
in both formats and windows down to 256 bytes (the 2.9.10 work kept one in `build/probe/`) must not
move unless the model is meant to.
