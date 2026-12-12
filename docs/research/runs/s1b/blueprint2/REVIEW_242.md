# Review of #242: design B's interfaces, stubs, golden fixtures and gated contracts

Independent review of PR #242 (branch `claude/bp2-interfaces`, head 041cf2e), judged from the
code and the repo's documents only: `INTERFACES.md` on that branch, `DESIGN.md` and
`sizes/` on PR #241 (branch `claude/s1b-blueprint2-design`), `CLAUDE.md`, `ROADMAP.md`
section 13, `phase8b/s1a/NO_WORSE.md`, and the crates the PR touches. Nothing was run on
the cloud and nothing was spent.

## Verdict

The structure is sound: frozen part 0 types, a refusal guard in play until part 5, golden
fixtures that really were recorded on main (checked below), one gated contract per part, and a
merge order with no file overlap. Two contracts are too weak to catch the failures they exist
to catch (findings 1 and 2), and rule 3 of `INTERFACES.md` forbids the parts from strengthening
their own assertions, so these should be fixed in #242 (or a follow-up to it) before any part
starts. Findings 3 to 7 are gaps between parts or against the storage rule that will cost
rework or a silent quality loss if left as written. The rest are smaller.

Severity used here:
- **High**: a part can turn its contract green and still break play or a storage-rule
  measurement, and the contract is the only check planned before that code is used.
- **Medium**: a gap between parts, or against the storage rule or the safeguards, that a later
  step would probably catch, but only after rework or a run.
- **Low**: an inaccuracy, a cost the document understates, or a cheap hardening.

## Checks run ($0, this container)

| Check | Result |
| --- | --- |
| `cargo test --release --locked -p blueprint -p search --test bp2_golden --test bp2_p0_groups -- --include-ignored` on the PR head | pass (blueprint golden 3, p0 6, search golden 1) |
| The two golden files copied onto main at 3ce8f58 (the search golden without the two new `Header` fields, which main lacks) | pass (3 and 1): the golden values are main's, not the PR's |
| `git merge-tree origin/main 041cf2e` | merges cleanly; main has moved since 3ce8f58 (#228, #232, #243 touch `search/six.rs`, `seat6.rs`, `subgame/cfr.rs`, the arena bindings) |
| Full `cargo test --release --locked` in `engine/` (what `rust.yml` runs) on main (2396d01) merged with the PR head | pass: 843 passed, 0 failed, 33 ignored (the slow `#[ignore]` ones), exit 0 |
| Em dashes in the PR's diff | none |

Not run: the gated contract files under `--features bp2-contracts` (the PR says they fail at the
stubs; that is their intended state and nothing below depends on it).

## Findings

### 1. High: part 5's contract does not exercise four of the six methods that read storage by node id

- **Where**: `engine/crates/blueprint/tests/bp2_p5_play.rs:74-117` calls only
  `TableBlueprint::strategy` and `Strategy::action_probs` (through `probs_of`). The guard it
  lifts is `engine/crates/blueprint/src/table_play.rs:218` (`SHARED_LOOKUP`). Six methods read
  `self.layout.actions(at)` with a node id on their own, outside `with_stored` (845):
  `strategy` (285) and `probs_of` (927), which the contract reaches, and `strategy_into`
  (295), `menu_at` (335), `mapped_action_prob_for_range` (804) and `action_prob_for_range`
  (969), which it does not.
- **Why it matters**: the range methods are what LBR6 and the search agents use to update
  ranges (`lbr6/src/player.rs` 238 and 412, `lbr6/src/a6.rs` 202; `search/src/agent.rs` 491,
  686, 1017; `search/src/six.rs` 1228, 1351, 1372). LBR6-wide-T is one of the two measures
  the storage rule requires, and L1 reads it against the shared arm.
- **Failure scenario**: part 5 moves `with_stored`, `strategy`, `strategy_into` and
  `probs_of` to `node_start`/`node_actions`, misses line 969, sets `SHARED_LOOKUP = true`.
  `bp2_p5_play.rs` is green. On a shared file, `Layout::actions(node)` indexes the per-group
  array with a node id (`file.rs:410`): for node ids at or above the group count it panics,
  for lower ids it silently returns another group's action count, and the range update weighs
  the wrong slots. L1's LBR6-wide-T against the shared arm then either crashes or reports a
  number that measures the bug, not the cost of sharing.
- **Fix**: in `bp2_p5_play.rs`, for a permuted identity and the coarse map, compare plain
  against shared for every public method that reads storage at a node: `strategy`,
  `strategy_into`, `menu_at`, `mapped_action_prob_for_range`, `Strategy::action_prob_for_range`,
  `action_probs`, over every decision point reached by `played()` and several buckets (the
  coarse test at 102-117 reads bucket 0 only). Add one LBR6 value on the permuted identity equal
  to the plain one. A cheaper structural guard as well: see finding 8.

### 2. High: part 2's oracle reuses the function under test, and its six-seat counts are one-sided

- **Where**: `engine/crates/abstract_game/tests/bp2_p2_groups.rs:78` builds every key with the
  same `action_labels` that part 2 implements, and checks only that a raise's mask is nonzero
  and that a node's labels are distinct (86, 93). `check_rule` (134-176) then checks a
  bijection between those keys and the groups, which is strong only if the labels are right.
  The scale tests assert `decisions[street] >= estimate` (234, 261) and pin only preflop and
  the class count. The `>=` is deliberate: the counter counts each class's largest member, so
  the strict count can only be larger (`INTERFACES.md` part 2, DESIGN.md 3.3), and part 2's PR
  reports the exact counts, with more than 10% over 15.9M for B going to Kevin.
- **Why it matters**: the labels decide what is shared. Labels that mean the wrong thing
  either share decision points the design keeps apart (a strategy trained on one action
  applied to another) or split groups the design merges (more memory, less sharing, and L1
  measures a different rule from the one B is built on).
- **Failure scenarios**:
  - Over-splitting: part 2 labels raises by chip amount (or any key finer than the menu
    size). Every check passes: keys and groups still agree, masks are
    nonzero and distinct, and the counts only grow, which `>=` accepts. The 10% report to Kevin
    catches only a large excess, and only for B, whose test runs only with `BP2_FULL_B=1`
    (about 6 GB). Below that, B's memory budget and leaf-table count (19,694) are quietly
    larger, and L1 measures a finer sharing than the design's.
  - Wrong meaning: bit `i` taken from the sorted, deduplicated offer list rather than the
    `i`-th size of `TableMenus::actions` (`share.rs:109-113`). At a member where a size is
    clamped away or merged, the same bit means a different size; the oracle agrees with
    whatever the function says.
- **Fix**: an independent check of `action_labels` that does not call it: at hand-built
  states, the expected masks written out from `TableMenus::sizes` and `menu::offer`'s clamping
  (for example a pot-sized bet that is all in for the stacks gives one raise with both bits,
  `Raise(0b...11)` in the list's numbering; a min raise clamped onto another size merges its
  bit). Once part 2 has produced six-lean's exact spr13 counts and reported why each street
  exceeds the estimate, pin them (and the map's `fingerprint`) in the test, so a later change to
  the labels cannot pass unnoticed. And one direct check that two concrete preflop lines of the
  same class (same players in, same last raiser, same band, different sizes) land their flop
  roots in one group, and that a different band does not.

### 3. Medium: tripwire tests in part 0's file will fail when parts 1, 2 and 5 land, and only one edit is assigned

- **Where**: `engine/crates/blueprint/tests/bp2_p0_groups.rs:155-158`
  (`a_menu_by_text_waits_for_part_1`, asserts `table_menus("spec:...").is_err()`), 98-108
  (`building_by_band_waits_for_part_2`, asserts `NotBuilt`), and 90-95 (play refuses a shared
  file). `INTERFACES.md` part 5 says it replaces the last one; nothing says who edits the
  first two.
- **Failure scenario**: part 1 makes `spec:` menus parse; `a_menu_by_text_waits_for_part_1`
  fails. Rule 1 forbids loosening an existing test, rule 2 limits the part to its own files,
  and `bp2_p0_groups.rs` belongs to part 0. Parts 1, 2 and 5 then each either edit a file they
  do not own (three parallel PRs touching one file) or stop.
- **Fix**: state in `INTERFACES.md` that each tripwire is removed by the named part (1, 2, 5)
  as the one allowed edit, replaced by its contract; or move each tripwire into that part's
  gated file now, inverted (`#[cfg(not(feature = "bp2-contracts"))]`).

### 4. Medium: preflop leaf tables (`.pfleaf`, flop starts) have no plan, contract or representative for shared files

- **Where**: part 6 (`INTERFACES.md` 220-257) defines `leaf_plan` for "the groups of the
  two-seat turn starts" only; `Representative::MedianSpr` is documented "at the turn start"
  (`search/src/leaf.rs:256`); every test in `search/tests/bp2_p6_leaf.rs` uses `Start::Turn`.
  Part 7 (266-268) moves the preflop solve's lookup (`solve.rs:1212-1227`,
  `leaf_nodes_mapped` then `lt.node(d)`) to `lt.node(bp.leaf_key(d))`.
- **Failure scenario**: with design B, flop starts of one class share a group. After part 7,
  the preflop solve looks up `.pfleaf` tables by group id, but no part builds group-keyed
  `.pfleaf` tables, so lookups either miss (the preflop solve drops the miss at `solve.rs:1214`
  and values that leaf by equity, 1239-1242, counted but not refused) or hit the table of
  whichever node happens to have that id.
- **Fix**: part 6 states `leaf_plan(Start::Flop)` for shared files (keys, representative
  rule at the flop start, header), and its contract covers `Start::Flop` with the permuted
  identity; part 7's preflop equivalence test (already promised at 277) then has tables to
  read. If flop-start tables are out of scope for B, say so and make the preflop solve refuse
  a shared blueprint's `.pfleaf` rather than miss.

### 5. Medium: the leaf-table and blueprint sharing check runs one way only, and misses fall back silently

- **Where**: `INTERFACES.md` 368-374: a table set with `groups` is read only with a blueprint
  whose map has that fingerprint. The converse (a shared blueprint refuses tables without
  `groups`) is not stated. `search/src/agent.rs:327` checks only `strategy_hash`. The leaf
  `Header` (`search/src/leaf.rs:186`) has no `deny_unknown_fields`. A missed lookup becomes
  `Leaf::Equity` in the flop solve (`solve.rs:987-1002`) and in the preflop solve
  (1214, 1239-1242), counted but not refused. `bp2_p7_read.rs:86` asserts only `table_leaves > 0`.
- **Failure scenario**: between parts 5 and 6, a shared blueprint plays and someone builds
  leaf tables with today's `leaf_nodes` (node-keyed, no `groups`, the same `strategy_hash`).
  After part 7 they are read by group id: most turn leaves miss and fall back to equity, the
  rest read another node's values, and nothing refuses.
- **Fix**: part 7 refuses a shared blueprint with tables lacking `groups`, and tables with
  `groups` for an unshared blueprint (both directions, by fingerprint); add both refusals and
  `equity_leaves == 0` on the full table set to `bp2_p7_read.rs`; test `check_cells` through
  the agent's loading path, not only directly (141-143). As hardening, `deny_unknown_fields`
  on the leaf `Header` (or a format number) would make a reader that predates `groups` refuse a
  group-keyed set instead of reading its group ids as node ids; today only the strategy file's
  slot-count check stands in the way.

### 6. Medium: the strategy-equivalence tests do not use the cloud trainer's settings, as ROADMAP 13(1)(a) asks

- **Where**: `engine/crates/blueprint/tests/common/bp2.rs:57` (`trained`) uses
  `MccfrConfig::new(Sampling::External, seed)` with defaults; so do
  `bp2_p3_dense.rs:48-58` (permuted identity, dense) and 61-79 (shared index equals shared
  dense). Only the resume test (93-97) sets `compact`, `regret_floor`, `linear` and `pruning`.
  `common/mod.rs:104` builds games without limps.
- **Why it matters**: ROADMAP section 13, item 1(a), and item 3 (the storage rule) ask for
  equivalence "on representative configurations: two, three and six players, the cloud
  trainer's settings (integer regrets, the floor, linear weighting, pruning), with and without
  limps". Pruning and integer regrets take code paths (skipped actions, rounding at the floor)
  that a default run never reaches; a group whose members disagree on what is pruned is
  exactly where sharing could diverge from the index.
- **Failure scenario**: part 3's dense pruning path indexes a group's regrets with the
  member's node-local skip mask; default-config tests pass, the cloud run diverges from the
  index layout, and 10b's "permuted identity tests of parts 3 to 7 (exact)" cites tests that
  never ran the cloud's settings.
- **Fix**: run the permuted-identity and dense-against-index tests both with defaults and with
  the cloud settings used in the resume test, and with a limp option where the menu allows it.

### 7. Medium: the representative's error is measured by a proxy, at turn starts only

- **Where**: `INTERFACES.md` 432 and part 6: the representative error is "measured, reported to
  Kevin" in part 6's report. I agree it goes to Kevin (safeguard 1, an unknown cost counts as
  over the line). The measurement named is a difference between tables, not bb/100.
- **Suggestion**: at k10 the per-member tables are small enough to build both ways: 45,999
  two-player turn starts (DESIGN.md 3.3, six-lean) times 10 squared cells times 16 lanes times
  4 bytes is about 0.3 GB. A paired search match, per-member tables against representative
  tables on the same blueprint, gives the cost in bb/100 directly, which is the unit safeguard
  1 asks for. It should include flop starts if finding 4 brings them in.

### 8. Medium to low: the `Layout` API keeps the old names for block ids, so the compiler flags none of the existing callers

- **Where**: `engine/crates/blueprint/src/file.rs:404-487`: `start`, `actions`, `buckets_at`
  and `street` now take block ids; `node_start`, `node_actions`, `node_buckets` take node ids.
  Every existing call site (about 40, `table_play.rs`, `play.rs`, `respond.rs`, `post.rs`,
  `bin/blueprint.rs`, examples) compiles unchanged whatever it passes.
- **Failure scenario**: finding 1, and the same in any file a part forgets (part 5's list
  covers `table_play.rs`, `seat.rs`, `table_match.rs` and the consumers; part 4's covers
  `respond.rs` and `post.rs`). Separately, between parts 2 and 4, BR6 (`blueprint respond`)
  runs on a shared file without refusing (`SHARED_LOOKUP` guards `TableBlueprint` only), with
  the responder keyed by the game's shared `info_key` (`respond.rs:178`) until part 4 makes it
  exact: the responder is weaker than it should be, so BR6 understates the file's
  exploitability.
- **Fix**: a `Block(u32)` newtype for the block-taking methods, or rename them `block_start`,
  `block_actions` and so on, so each call site has to be looked at once. Make `respond` refuse
  a shared file until part 4 lands.

### 9. Low: checkpoints do not record the group map's fingerprint

- **Where**: the trainer compares the saved spec (which includes `share`) on resume
  (`blueprint/src/train.rs:273`, `open_with`), so a different rule name is refused. The index
  checkpoint records no game fingerprint; the dense one records `DenseLayout`'s fingerprint,
  which covers group shapes, not which node is in which group (`cfr/src/checkpoint.rs:566`).
- **Failure scenario**: L1 reads at 64M and then 256M, one continued run. If part 2's rule is
  corrected in between (same spec text, `spr13`), the resumed index run silently maps old
  regrets onto new groups; a dense run is caught only if a group's shape changes.
- **Fix**: store `GroupMap::fingerprint` in both checkpoints and refuse a resume when it
  differs.

### 10. Low: 10b's representative-scale test is closer to 15-16 GB than 9 GB

- **Where**: `INTERFACES.md` 332-334: design B's game built and a k10 training of 1M
  iterations "fits the 15 GB container: about 9 GB". `INTERFACES.md` section 11, item 6, puts
  B's full tree at about 5.7 GB in play, and `bp2_p2_groups.rs` (the `BP2_FULL_B` test) says
  about 6 GB with its group map.
- **Failure scenario**: DESIGN.md 7.1's 9 GB is "0.75B slots (9 GB dense)", the dense store
  alone. The tree and the map (about 5.7 GB together, item 6) come on top, so the run needs
  about 15 GB before the process and the threads' buffers, and is likely OOM-killed in the
  15 GB container.
- **Fix**: state the full sum (dense k10, tree, group map, process) and measure peak memory
  before relying on it; drop to fewer threads or a smaller check if it does not fit.

### 11. Low: part 9's byte-for-byte contract forces two passes over the solver

- **Where**: part 9's streamed export must equal `from_table_solver` byte for byte. The header
  holds `visited`, computed in the same pass as the probabilities (`file.rs:632-686`, in
  `from_file_game`), and the header is written before the probabilities and inside the xxh64
  checksum.
- **Point**: a streamed writer cannot write the header first without a counting pass (or
  seeking back and checksumming afterwards). Say which, so part 9 does not discover it late and
  propose loosening the byte-for-byte check.

### 12. Low: part 1's "give design C a count only" is not feasible in that test

- **Where**: `INTERFACES.md` 113-115 asks the named-menu sizes test
  (`abstract_game/src/table.rs:860`, which counts with `count_table`) to give design C "a count
  only, as six-rich". The counter's README on #241 (`sizes/README.md`, under the commands)
  says C needed `skip=1` because "the library's count of its 1.17B-decision tree ran out of
  memory".
- **Fix**: exclude C from that loop, or count it with the counter's own walk (no
  `count_table`), behind an environment variable like `BP2_FULL_B`.

### 13. Low: play holds the node-to-group map twice

- **Where**: `Layout::of_table` (`file.rs:381-399`) copies `map.assignment()` into a new
  `Arc<[u32]>` while `TableGame` keeps the `GroupMap` too. At B's 149.6M decision points that is
  another 0.6 GB on top of section 11 item 6's 5.7 GB, which counts the 4-byte group per node
  once.
- **Fix**: share the map's `Arc` instead of copying, or count it in the play memory figure.
  `TableGame::with_group_map` checks only the node count; `GroupMap::from_assignment` checks
  shapes against the tree it is given, so a map is safe only on that same tree. Say that
  `with_group_map` relies on it, or have it re-check shapes (cheap next to building the map).

### 14. Low: all-in is labelled only through an `a` size in the list

- **Where**: `ActionLabel::Raise(mask)` (`share.rs:109-120`) has bits for the list's sizes
  only. Six-lean's and B's postflop lists all include `a` (or are empty); six-test's do not (for
  example the heads-up turn `[Pot(1.0)]`).
- **Point**: DESIGN.md's rule that "all in for some members keeps its own group" then holds
  for B, but not for any list without `a`, where an all-in reached by clamping a pot bet gets
  the same label as the pot bet. A dedicated all-in bit makes the rule hold for every menu.

### 15. Low: L1's LBR condition should be read against the spread of two exact runs

- **Where**: `INTERFACES.md` 449-451: LBR6-fcpa6 and LBR6-wide-T "not winning more against the
  shared arm (paired by deal)". 10b reads the same measures against two exact reference runs;
  L1 does not.
- **Why**: `phase8b/s1a/NO_WORSE.md` (lines 29, 98) found two index runs of one spec
  +28.4 ± 10.8 apart on LBR6-wide-T (z +2.62). A single paired comparison can fail or pass on
  training noise. Pre-register the L1 LBR reading against two exact runs, as 10b does.

## Notes (no change needed, or minor)

- Agree with section 11's raised-once items 1 (cells from a separate k200 flop table, since
  `Deal::cell` indexes turn tables by flop bucket), 3 (exact BR6 responder), 4 (`Merged`
  refused) and 7.
- The search golden builds its `Header` by hand (`groups: None, cells: None`) and uses
  `build_reference`, not the written file, so it does not pin the `.leaf` header bytes or the
  `build`/parts path. Adding a golden of a written file's header would catch part 6 changing
  the existing format by accident.
- No contract has different flop and turn bucket counts under groups; design B uses 1000 flop
  and 200 turn (part 8's mixed tables). A shared test with unequal counts would catch a
  `node_buckets` that reads the wrong street.
- Part 0 writes `format: 1` with a `groups` record (`file.rs:679`); readers ignore unknown
  `GameInfo` fields and check slot counts. Part 4 should refuse format 1 with `groups`, so no
  half-made file survives.
- Lost updates under relaxed atomics (`cfr/src/store.rs`) are more frequent when many members
  write one group at 64 threads. That is a speed and convergence question the calibration
  measures, not an equivalence one; worth a line in part 3's report.
