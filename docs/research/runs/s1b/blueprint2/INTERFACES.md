# S1b second blueprint, design B: the interfaces the ten parts build against (11 Dec 2026)

For the ten workers Kevin approved on 11 Dec 2026 (design B at $0, `DESIGN.md` on PR #241, the
plan on PR #237), and for the independent review before they start. **Nothing here trains or
spends anything.** This file fixes, for each part, the Rust types and signatures it codes
against, the file formats, which files it owns, the switches, the tests it must turn green and
what it depends on, so the parts can be built in parallel without conflicts.

This PR is part 0: the shared types and stubs below are in the code and compile, every
unshared result is unchanged (checked against golden fixtures recorded on `main`), and each
part's contract tests are written and gated behind the cargo feature `bp2-contracts`.

Revised on 12 Dec 2026 for the independent review (`REVIEW_242.md`, PR #245): every finding is
answered in section 12, and the changes are in the sections below.

## 0. In one page

- **The idea** (DESIGN.md 3.3, E4a): the training tree stays the full tree (every line keeps its
  real chips and payoffs); only where a decision point's regrets, averages and strategy are
  *stored* is shared. Each decision point belongs to one **storage group**; an information set
  key is `bucket x groups + group`. Without a group map every decision point is its own group
  and the group id is the node id, so keys, layouts, files, leaf tables and play are today's,
  bit for bit.
- **The central test** (the "permuted identity"): `GroupMap::from_assignment` with every
  decision point its own group but numbered backwards. The game is then mathematically the
  unshared game, so every part's results must equal the unshared results number for number,
  and any code that reads a node id where it means a group id (or the reverse) fails. Parts 3 to
  7 use it, with a "coarse" sharing (postflop grouped by seat, street and number of actions) for
  real sharing, so none of them waits for part 2's rule. The training tests run it at two,
  three and six seats, with the small blind's limp and with every seat's, under the default
  settings and the cloud trainer's (integer regrets, the floor, linear weighting, pruning), as
  ROADMAP 13 (1)(a) asks.
- **The golden fixtures** (part 10a, done here): hashes of strategy files (index and dense, two,
  three and six seats, limps on and off), export weights and counters, real-game play, a BR6
  response value, six-lean's tree, a table's turn leaf tables and a flop solve from them,
  recorded on `main` at 3ce8f58, and a written `.leaf` file byte for byte, recorded on `main`
  at 2396d01. Every part keeps them.
- **Merge order**: this PR, then parts 1, 2, 3, 4, 5 and 8 in parallel; 9 after 3; 6 after 5;
  7 after 6; L1 as soon as 2, 3, 4 and 5 are in (or 2, 4 and 5 with the index layout); the
  storage-rule checks (part 10b) last. Section 9.
- **Raised once** (section 11): the turn leaf tables are indexed by the blueprint's *flop*
  buckets, so with a flop of 1,000 they would be 1.26 TB, not 50 GB: the interface takes the
  cells from a separate 200-bucket flop table (`search::cells`), which keeps 50 GB and today's
  search; a shared group's leaf table is solved at one representative member, an unknown-cost
  trade-off that goes to Kevin with part 6's measurement in bb/100 (a paired search match
  against tables at every member); BR6 against a shared file trains the responder on exact
  decision points; design B's full tree costs about 5.7 GB in play.

## 1. Rules for every part

1. **Unshared is unchanged.** No part changes a result of a game without a group map, cells or
   a menu by text. `blueprint/tests/bp2_golden.rs` and `search/tests/bp2_golden.rs` stay green
   untouched; so does every existing test. Never loosen, skip or delete a test to pass
   (CLAUDE.md). A part that finds a golden must change stops and reports.
2. **Own your files.** Each part edits only the files section 3 gives it, plus its own new
   files and its gated test file. A change needed elsewhere goes in that file's owner's part,
   or, when small and mechanical (an import, a new field initialised to `None`), is listed in
   the PR description so the reviewer of the other part sees it. Part 0's types are frozen:
   changing a signature here needs this document changed first, in its own PR.
   **Tripwires**: `blueprint/tests/bp2_wait_p1.rs`, `bp2_wait_p2.rs`, `bp2_wait_p4.rs` and
   `bp2_wait_p5.rs` each assert that one part's feature is not there yet (a menu by text is
   refused; `GroupMap::build` is not built; BR6 refuses a shared file; play refuses a shared
   file). The part in the file's name deletes that file in its PR, the one edit allowed to it,
   and its contract takes over. No other part touches them.
3. **Turn your contract green.** Each part removes `#![cfg(feature = "bp2-contracts")]` from its
   own test file (section 3) and makes every test there pass without editing its assertions.
   It may add tests. If a contract test is wrong (it asserts something false about the design),
   say so in the PR with the evidence and fix it there; that is the one allowed edit, reviewed.
   The other allowed edit: part 2 fills in the pinned counts and fingerprints in its file
   (section 3, part 2).
4. **Checks to run** before pushing (the container has 4 cores and 15 GB):
   `cargo fmt --check`, `cargo test --release --locked` in `engine/` (what `rust.yml` runs), and
   the part's own `--ignored` tests that fit. `cargo test --release --locked --features
   bp2-contracts -p <crate> --test <file>` runs a gated file.
5. **No training runs, no spending.** Tests train toy games for seconds. Lab runs (L1, part
   10) run in a container at $0 under the lab's procedure, logged in `experiments.md`.
6. **Effort**: xhigh for engine code (CLAUDE.md); Opus 5.5 sessions.
7. **Writing**: no em dashes in docs or PR text for Kevin.

## 2. Part 0: what is in place (this PR)

| Crate, file | What | State |
| --- | --- | --- |
| `abstract_game/src/share.rs` | `ShareSpec` (bands, `band(&State)`), `ShareClass`, `ActionLabel` (with `ActionLabel::ALL_IN`, bit 63), `GroupShape`, `ShareError`, `GroupMap` (`build`, `identity`, `from_assignment`, `check`, accessors, `assignment_shared`, `fingerprint`, `size`), `NO_RAISER` | `from_assignment`, `identity`, `check`, `band` done; `build` refuses merged trees then returns `NotBuilt`; `action_labels` is `todo!` (part 2) |
| `abstract_game/src/menu_spec.rs` | `parse_table_menus`, `write_table_menus`, `BP2_MENU_NAMES`, `BP2_A`, `BP2_B`, `BP2_C` | parse returns `Err`, write is `todo!` (part 1) |
| `abstract_game/src/table_game.rs` | `TableGame::{shared, with_group_map, group_map, groups, group_of, group_shape, stored_size}`; `info_key` = `bucket x groups + group`; `info_sets` over groups; `with_group_map` checks the map against its own tree (`GroupMap::check`: length, and every member of its group's shape) | done |
| `blueprint/src/spec.rs` | `ShareRule` (`spr13`, `spr6`, `bands:H1+H2+...`), `TableSpec.share`, `TableSpec::share_spec`, `table_menus("spec:...")` | done (the text itself waits for part 1) |
| `blueprint/src/train.rs` | `build_table_game` applies `share` | done |
| `blueprint/src/file.rs` | `GroupsInfo`, `GameInfo.groups`, `FORMAT_VERSION_SHARED = 2`; `Layout` by block: `block_start`, `block_actions`, `block_buckets`, `block_street` take block ids, `node_start`, `node_actions`, `node_buckets`, `node_street` take decision point ids, with `is_shared`, `block_of`, `nodes`, `place`, `with_blocks`; `Layout::of_table` by group, sharing the map's `Arc` (no second copy). The old names (`start`, `actions`, `buckets_at`, `street`) are gone, so every call site was renamed to the id it passes: node ids in `table_play.rs`, `play.rs` and their tests, block ids in `file.rs`, `post.rs`, `respond.rs`, the binary and the examples | done; writing format 2 and reading it is part 4 |
| `blueprint/src/dense.rs` | `table_dense_layout` | unshared done; shared is `todo!` (part 3) |
| `blueprint/src/table_play.rs` | `TableBlueprint::group_of`; a shared file is refused (`SHARED_LOOKUP = false`) | part 5 lifts it |
| `blueprint/src/respond.rs` | `ResponseGame::new` and `response_value` refuse a shared file (`EXACT_RESPONDER = false`), so BR6 never runs with a responder keyed by the shared `info_key` | part 4 lifts it |
| `blueprint/src/stream.rs` | `export_streamed`, `StreamedExport` | returns `Unsupported` (part 9) |
| `search/src/cells.rs` | `CellsInfo`, `Cells` (`load`, `new`, `count`, `cell`, `info`, `check_chain`), `WithCells`, `check_cells` | done |
| `search/src/leaf.rs` | `Header.groups: Option<LeafGroups>`, `Header.cells: Option<CellsInfo>`, `LeafGroups` (`keyed_by_group`), `Representative` (`MedianSpr`, `EveryMember`), `LeafPlan`, `LeafGame::{leaf_plan, leaf_cells_info}` (defaults: today's); `check_groups(header, map)`, both ways; the magic `PSLEAF2\n` for a header with `groups` or `cells` (`PSLEAF1\n` otherwise, byte for byte), the reader refusing a magic that disagrees with its header | types, check and magic done; `build` still uses `leaf_nodes` (part 6) |
| `search/src/solve.rs` | `LeafBlueprint::leaf_key` (default identity; `TableBlueprint`: `group_of`) | hook done; the three lookups move to it in part 7 |
| `search/src/table_leaf.rs` | `TableLeaves::with_cells`, `TableLeaves::every_member` | `todo!` (part 6) |
| tests | `blueprint/tests/bp2_golden.rs`, `search/tests/bp2_golden.rs` (recorded on main), `blueprint/tests/bp2_p0_groups.rs` and `search/tests/bp2_p0_leaf.rs` (pass), the tripwires `blueprint/tests/bp2_wait_p{1,2,4,5}.rs` (pass until their part deletes them), helpers `blueprint/tests/common/bp2.rs` (with `Settings::{Plain, Cloud}`, `trained_with`, `table_limps`) and `search/tests/bp2/mod.rs`, and one gated contract file per part | golden, part 0 and tripwires pass; gated files fail at the stubs, as intended |
| Cargo | `[features] bp2-contracts = []` in `abstract_game`, `blueprint`, `search` | removed by part 10b (15 Dec 2026), every gated file being un-gated |

## 3. The parts

Each part: what it delivers, the files it owns, the interface (fixed), the contract and what
it depends on. "Gated file" is the part's contract test file.

### Part 1: E1, named menus

- **Delivers**: the menu text grammar (read and write) and design B's named menus.
- **Owns**: `abstract_game/src/menu_spec.rs`, `abstract_game/src/table.rs` (`TABLE_MENU_NAMES`,
  `TableMenus::by_name` only), `blueprint/src/spec.rs` (`table_menus` only, already routed).
- **Interface**:
  ```rust
  pub const TABLE_MENU_NAMES: [&str; 9]; // today's six, then "six-bp2-a", "six-bp2-b", "six-bp2-c"
  pub fn parse_table_menus(text: &str) -> Result<TableMenus, String>;
  pub fn write_table_menus(menus: &TableMenus) -> String; // every key, the doc's order
  // TableMenus::by_name("six-bp2-b") == parse_table_menus(BP2_B), likewise A and C
  ```
- **Grammar** (the counter's, DESIGN.md 3.4): `KEY=VALUE` separated by spaces. Keys `pre_hu`,
  `pre_mw`, `flop_hu`, `flop_mw`, `turn_hu`, `turn_mw`, `river_hu`, `river_mw` (the value is a
  list of levels split by `/`, each a list of sizes split by `,`: `2.5x` is `Size::Times(2.5)`,
  `0.75` is `Size::Pot(0.75)`, `a` all in, `m` the min raise, `-` an empty level; `~` an empty
  list of levels), `open_N` for seat N (button 0; `open_sb` is `open_1`), `limp` (`none`, `sb`,
  `all`, `merged`, `limited:SEATS:MOST` as `LimpRule` writes it). Keys not given are
  six-lean's; a key given twice, an unknown key, an empty value or a bad size is an error.
  Numbers are written with Rust's shortest round-trip form, so `parse(write(m)) == m` exactly.
- **Gated file**: `abstract_game/tests/bp2_p1_menus.rs` (names and text agree, every named menu
  survives its text, bad text refused, A and B have the counter's counts: A [153,340,
  1,753,792, 7,201,054, 15,063,314], B [1,119,024, 10,269,272, 40,441,972, 97,728,032]).
  Also: `abstract_game/src/table.rs`'s `the_named_menus_have_the_sizes_the_plan_quotes` loops
  over `TABLE_MENU_NAMES` except `six-bp2-c`: neither design C's tree (1.17 billion decision
  points) nor `count_table`'s count of it fits (the counter's README on #241 needed `skip=1`
  for C), so C's counts stay the counter's (DESIGN.md 3.4) and that loop skips it by name.
  Part 1 deletes `blueprint/tests/bp2_wait_p1.rs`.
- **Depends on**: part 0.

### Part 2: E4a, group ids for shared postflop

- **Delivers**: `action_labels` and `GroupMap::build`, by the rule below.
- **Owns**: `abstract_game/src/share.rs` (bodies of `action_labels` and `build`, private
  helpers), `abstract_game/src/menu.rs` (a labelled form of `offer`, which must agree with it
  action for action; `offer` itself must give the same actions as today: the six-lean tree
  golden checks it).
- **The rule** (fixed; DESIGN.md 3.3 made exact):
  1. Preflop decision points are groups of one.
  2. A line's first decision point after the preflop betting closes has class
     `ShareClass { in_hand, last_raiser, band }`: the seats not folded (a bit per seat, button
     0), the seat of the last `RaiseTo` before the flop (`NO_RAISER` when none: the small blind
     completed and the big blind checked) and `ShareSpec::band` at that state. Its key is
     (class, its seat, its street, its labels).
  3. Every later decision point's key is (its parent's group, the label of the action taken at
     the parent, its seat, its street, its labels). The parent is the previous decision point on
     the line, whatever the street.
  4. Labels (`ActionLabel`): `Fold`, `Check`, `Call`, or `Raise(mask)` where bit `i` is set when
     the `i`-th size of the list in force there lands on the raise's amount after `offer`'s
     rounding and clamping, and bit 63 (`ActionLabel::ALL_IN`) is set when that amount puts
     the actor all in, whether or not the list has `a` (so an all-in reached by clamping a pot
     bet never shares a label with the same bet that leaves chips behind). The list in force:
     the seat's opens when the menu has them and nobody has raised preflop, otherwise
     `TableMenus::sizes` for the street, the raises so far and the players in. Bits follow the
     list's own order, not the order of the amounts; a size that offers nothing there (a
     multiple with no bet to multiply) sets no bit; sizes that land on one amount make one
     label with all of their bits.
  5. Equal keys are one group, different keys different groups (strict: a member whose labels
     differ keeps its own group). Groups are numbered in the order of their first member's node
     id. `classes()` counts the distinct classes met.
  6. `Limp::Merged` is refused (`ShareError::Merged`): its tree is a graph.
- **Gated file**: `abstract_game/tests/bp2_p2_groups.rs`.
  - Labels, checked without calling `action_labels` or `menu::offer`: at nine hand-built
    states against masks written out by hand (bits in the list's order, a size below the min
    raise merged onto it, a pot bet that is all in merged with `a`, the all-in bit with and
    without `a`, a seat's opens), and at every decision point of six-lean (three seats at 20
    and 100 bb, six at 20) and of design B once part 1 parses it, against an oracle that works
    out from the state alone where each size of the list in force lands.
  - The rule: it walks the tree with the real state, computes every key itself and checks the
    map is exactly the rule (a bijection between keys and groups, numbering, classes, members
    of preflop groups), at three and six seats, 13 and 6 bands; two concrete preflop lines of
    one class (three seats, 100 bb, opens of 2x and 2.2x, the same band) land their flop roots
    and the decision points after them in one group, and a 3x open, in another band, does not;
    `TableGame::shared` gives the full tree with its groups.
  - Sizes: six-lean spr13 at 100 bb has 38,836 preflop groups, 574 classes and at least the
    counter's estimate after the flop ([118,392, 599,820, 1,682,026]); design B (env
    `BP2_FULL_B=1`, about 6 GB) has 1,119,024 preflop groups, 1,673 classes and at least
    [381,048, 3,281,696, 11,138,870]. The estimate counts each class's largest member
    (DESIGN.md 3.3), so the strict count can only be larger.
  - **Pins**: constants `Pinned { groups by street, classes, fingerprint }` for six-lean at
    three seats and 20 bb (13 and 6 bands), six-lean spr13 at six seats and 100 bb, and design
    B spr13, all `None` here and `expect`ed by the tests, so part 2 cannot turn the file green
    without them. Part 2 fills them from its build (its other allowed edit, rule 3) and gives
    in its PR the reason each street exceeds the estimate; from then on a change to the labels
    or the rule that moves one group fails a test.
  - **Part 2's PR reports the exact counts; if design B's total is more than 10% over 15.9M,
    that goes to Kevin** (training memory and cost scale with it).
- Part 2 deletes `blueprint/tests/bp2_wait_p2.rs`.
- **Depends on**: part 0 (the design B size test also needs part 1's name; it is env-gated).

### Part 3: the dense training layout indexed by group

- **Delivers**: `blueprint::dense::table_dense_layout` for shared games: one `DenseGroup` per
  storage group, in group order, `sets` the group street's buckets, `actions` and `player` from
  `group_shape`, `average: true`. Memory and size reports (`blueprint` binary's `size`,
  `memory`, `regret_summary`, the trainer's log) count groups, not decision points, for a
  shared game.
- **Owns**: `blueprint/src/dense.rs`, `blueprint/src/bin/blueprint.rs` (reporting only),
  `blueprint/src/train.rs` (reporting, the checkpoint's spec check and `groups.json` only).
- **Contract**: `blueprint/tests/bp2_p3_dense.rs`: the layout's groups; a permuted identity
  trains dense as the unshared game, number for number, and a coarse shared game trains dense
  as on the index, bit for bit, file byte for byte (ROADMAP 13 (1)(a)), both over two, three
  and six seats and three and six with every seat limping, each under the default settings and
  the cloud trainer's (`Settings::{Plain, Cloud}` in `tests/common/bp2.rs`: integer regrets
  (`compact(100.0)`), the floor, linear weighting, pruning; the tests check pruning did skip
  actions); stopped and resumed twice it is the run in one session, checkpoint byte for byte (13 (d)); the
  unshared layout refuses a shared checkpoint. Also: `Trainer` refuses to resume a run whose
  spec's `share` differs (the spec is written next to every checkpoint; extend its check).
- **Checkpoints record the groups** (review finding 9): a shared run's directory holds
  `groups.json` beside `spec.json` and `checkpoint.ckpt`, the run's `GroupsInfo` (`count`,
  `share`, `fingerprint`, as in a strategy file's `game.groups`), written with the first
  checkpoint. A resume rebuilds the game and refuses when its `GroupsInfo` differs, when a
  shared game finds no `groups.json` beside an existing checkpoint, or when an unshared game
  finds one; index and dense alike, so a corrected rule under the same spec text cannot map old
  regrets onto new groups. The checkpoint file is unchanged (`cfr` stays frozen). Part 3 adds
  the test (a map changed between stop and resume is refused) in its own test file.
- **Report**: lost updates under relaxed atomics (`cfr/src/store.rs`) grow when many members
  write one group at 64 threads; part 3's PR says so in a line (a speed and convergence
  question for the calibration, not equivalence).
- **Depends on**: part 0. Independent of part 2 (the tests use `coarse` and `reversed`).

### Part 4: strategy file save and load by group

- **Delivers**: format 2 for shared files, readers of both, and every file consumer in
  `blueprint` keyed correctly for shared files, BR6 included.
- **Owns**: `blueprint/src/file.rs`, `blueprint/src/respond.rs`, `blueprint/src/post.rs`,
  `blueprint/src/probs.rs`, `blueprint/src/route.rs`, `blueprint/examples/*`.
- **File format** (`.bps`): unchanged for unshared games (format 1, byte for byte). A shared
  game's file has `"format": 2` and `game.groups = {"count", "share", "fingerprint"}`
  (`GroupsInfo`; `share` left out for an assignment). Blocks are groups in group order: the
  probability layout is `Layout::of_table` (part 0). Readers accept 1 and 2; a format 2 file
  opens only against a game with the same `GameInfo` (groups included) and the same layout
  slots. The checksum and everything else are as format 1. A format 1 file with a `groups`
  record (part 0 writes one until part 4 lands) is refused by every reader, so no half-made
  file survives; part 4 adds that test.
- **Guards it lifts**: `EXACT_RESPONDER` in `respond.rs` (BR6 refuses a shared file until the
  exact responder below is in); it deletes `blueprint/tests/bp2_wait_p4.rs`.
- **BR6** (decided here, section 11): `ResponseGame` over a shared file trains the responding
  seat with exact keys (`bucket x decision points + node`: the abstract tree with perfect
  recall) and reads the fixed seats from the shared file by `node_start`. Its file is a file of
  the exact game (no `groups`, format 1). `response_value(game, response, file, ..)` checks
  `file` against the shared game and `response` against its exact version. So BR6 measures what
  forgetting costs against a responder who does not forget.
- **Post-processing** (`blueprint post-process`): works on blocks; a block of a shared file is
  rounded once for all its members.
- **Contract**: `blueprint/tests/bp2_p4_file.rs`: format 1 and no `groups` for unshared files,
  format 2 with groups for shared ones, save and load byte for byte, refused against another
  game or other groups; a permuted identity's file holds the unshared probabilities and weights
  through `node_start`; BR6 against a permuted identity is BR6 against the unshared file, the
  response file byte for byte and the value equal, the responder's keys exact. Part 4 adds a
  post-process equivalence test (permuted identity) in its own test file.
- **Depends on**: part 0.

### Part 5: play and search lookup of a node's group

- **Delivers**: every read of a stored strategy by node id goes through `Layout::node_start`,
  `node_actions`, `node_buckets` and `node_street`. Part 0 renamed the call sites mechanically
  (the block-id methods are now `block_*`, so nothing compiles by accident, review finding 8);
  part 5 checks each read is right for a shared file (`with_stored`, `strategy`,
  `strategy_into`, `menu_at`, `probs_of`, `mapped_action_prob_for_range`,
  `action_prob_for_range` and the rest), sets `SHARED_LOOKUP = true` and deletes
  `blueprint/tests/bp2_wait_p5.rs`.
- **Owns**: `blueprint/src/table_play.rs`, `blueprint/src/play.rs`, `blueprint/src/seat.rs`,
  `blueprint/src/table_match.rs`, a new `lbr6/tests/bp2_p5_lbr6.rs`, and the consumers'
  audit: `lbr6`, `oppmodel`, `bank`, `arena`, `py` (read only, fix where a node id meets a layout; the audit found none outside
  `blueprint` today: `oppmodel/src/observe.rs`, `search/src/leaf.rs` and
  `search/src/table_leaf.rs` call `TableBlueprint::strategy_into(node, ..)`, whose node-id
  signature stays).
- **Interface**: `TableBlueprint`'s public methods keep taking decision point ids
  (`strategy(node, bucket)`, `strategy_into`, `decision_point`, `decision_points_mapped`,
  `menu_at`, `fallback_point`); `group_of(node)` gives the group.
- **Contract**: `blueprint/tests/bp2_p5_play.rs` compares every public method that reads
  stored numbers at a decision point: `strategy`, `strategy_into`, `menu_at`,
  `Strategy::action_probs`, `action_probs_uncounted`, `Strategy::action_prob_for_range`,
  `mapped_action_prob_for_range`, with `decision_point`, `fallback_point`,
  `decision_points_mapped` and `reading` beside them. A permuted identity's blueprint answers
  as the unshared one, bit for bit: at every decision point and bucket, and at every decision
  of real hands from every button (actions drawn three times in four from the strategy and
  otherwise any legal action, so off-menu raises; fold, check, call, the min, the max and a
  middle raise asked about; stacks of 800, 1,000 and 1,300 chips), on two, three and six seats,
  under the default and the cloud settings, with the read rules `last-node` and
  `never-all-in+last-node+near-all-in`, with the small blind's limp and with every seat's.
  Members of a coarse group answer with one strategy at every bucket through every method.
  Part 5 adds one LBR6 value on a permuted identity equal to the plain one
  (`lbr6/tests/bp2_p5_lbr6.rs`): LBR6-wide-T reads `action_probs` and `action_prob_for_range`,
  and it is one of the storage rule's two measures.
- **Depends on**: part 0. (No file overlap with part 4; its tests do not save files.)

### Part 6: E5, leaf tables per shared two-player turn and flop start

- **Delivers**: the leaf build follows `LeafGame::leaf_plan`; `TableLeaves` keys a shared
  blueprint's tables by group, each solved at its representative, for turn starts (`.leaf`)
  and flop starts (`.pfleaf`, the preflop solve's tables; review finding 4); tables at every
  member for the measurement below; cells.
- **Owns**: `search/src/leaf.rs` (build and header writing), `search/src/table_leaf.rs`,
  `search/src/leaf_job.rs` (the cloud job's parts over the plan), `search/src/bin/search.rs`
  (`search leaf --cells DIR` only), `search/examples/leaf_*.rs`.
- **Interface**:
  ```rust
  // LeafGame (part 0 defaults: today's)
  fn leaf_plan(&self, start: Start) -> LeafPlan;      // TableLeaves overrides for shared files
  fn leaf_cells_info(&self) -> Option<CellsInfo>;     // TableLeaves with cells
  pub struct LeafPlan { pub keys: Vec<u32>, pub solve_at: Vec<u32>, pub groups: Option<LeafGroups> }
  pub struct LeafGroups { pub fingerprint: u64, pub representative: Representative, pub representatives: Vec<u32> }
  pub enum Representative { MedianSpr, EveryMember }  // LeafGroups::keyed_by_group(): not EveryMember
  impl TableLeaves {
      pub fn with_cells(self, cells: Cells) -> Self;
      pub fn every_member(self) -> Self;           // one table per member, keyed by decision point
  }
  ```
  For a shared blueprint and either start (`Start::Turn`, `Start::Flop`): `keys` are the groups
  of the two-seat starts, increasing; `solve_at[i]` is group `keys[i]`'s representative: among
  its members that are two-seat starts, the one with the median stack-to-pot ratio (behind over
  pot at that start, behind the smaller stack behind of the two seats, pot every chip in),
  sorted by (ratio, node id), index `(len - 1) / 2`; `representative` is `MedianSpr`. With
  `every_member()`: `keys` and `solve_at` are the starts' node ids (today's plan),
  `representative` is `EveryMember` and `representatives` equals `keys`. The header's `nodes`
  is `keys`, `groups` is the plan's, `cells` is `leaf_cells_info()`; the file's magic is
  `PSLEAF2\n` whenever `groups` or `cells` is set (part 0's `write_header`). A table's values
  are shares of the pot (as today), so every member reads its group's table at its own pot.
- **Cells**: with cells, a deal's flop cell is `cells.cell(hand, board)`, its turn and river
  buckets the blueprint's; `leaf_cells(Turn)` is `cells.count()`.
- **Measurement for Kevin** (safeguard 1, review finding 7): the representative's error in
  bb/100. Part 6 adds a report (CLI or example) and runs it at lab scale (six-lean spr13,
  k10) on one shared blueprint: a paired search match between the same search agent with
  representative tables (`MedianSpr`) and with tables at every member (`every_member()`), turn
  and flop starts both, paired by deal, the edge with its SE; beside it, per street band, the
  mean and largest difference between a member's own table and its representative's, in pot
  shares. At k10 tables at every member are small: six-lean's 45,999 two-seat turn starts x
  10^2 cells x 16 lanes x 4 bytes is about 0.3 GB, and flop starts are fewer. The match's
  deals, seeds and length go in the PR before it runs. DESIGN.md 7.2 said "none expected";
  members differ in stacks behind within a band, so their all-in lines differ, and the size is
  unknown until measured. The result goes to Kevin before design B's tables are built at full
  scale.
- **Contract**: `search/tests/bp2_p6_leaf.rs`: the unshared plan is today's; a permuted
  identity's tables are the unshared tables keyed by group, bit for bit, with the header's
  groups, for turn and flop starts; a coarse group is solved at its median member, turn and
  flop; tables at every member of a permuted identity are the unshared tables, keyed by
  decision point, `representatives == nodes`; the blueprint's own flop buckets as cells give
  today's tables bit for bit with `cells` in the header; other cells give their count. The
  golden leaf test stays green.
- **Depends on**: part 5 (a shared `TableBlueprint` must load), part 0's `Cells`.

### Part 7: search using pot-unit leaf values

- **Delivers**: every leaf table lookup goes through `bp.leaf_key(node)` (by node id instead
  when the tables' `groups` say `EveryMember`, `!keyed_by_group()`); every reader of leaf
  tables for a table blueprint calls `check_groups(header, bp.game().group_map())` before its
  first lookup and refuses a mismatch, both ways (review finding 5): `Search6::new` (it panics,
  as it does today for tables of the wrong lanes or rake), `TablePreflop::new` (an `Err`), the agents' loaders in
  `agent.rs` and `seat6.rs`, and the value data. Tables with cells are read through `WithCells`
  and checked with `check_cells`; agents load cells.
- **Owns**: `search/src/solve.rs`, `search/src/flop.rs`, `search/src/six.rs`,
  `search/src/table_preflop.rs`, `search/src/valuedata.rs`, `search/src/agent.rs`,
  `search/src/seat6.rs`, `search/src/multi/*` (lookups only), `search/src/bin/search.rs`
  (agent flags only).
- **The three lookups today by node**: `solve.rs` the flop solve (`bp.leaf_node(&public)` then
  `leaf_table(lt, d, ..)`), the preflop solve (`leaf_nodes_mapped` then `lt.node(d)`), and
  `valuedata.rs` (`lt.node(p.node as u32)`). Each becomes `lt.node(bp.leaf_key(d))` (and its
  equivalents). The pot conversion stays the member's own (the flop solve's leaf pot, the
  preflop solve's committed and dead chips), which is what makes one table serve every member.
  A miss still falls back to equity as today, but with matching storage checked first it can
  only mean a leaf the plan left out, and the contract asserts there is none.
- **Agent flags**: `--leaf-cells DIR` (and the plan files' equivalent) loads `Cells::load(DIR)`,
  checks `cells.check_chain(blueprint tables)` and `check_cells(header, Some(&cells))`, and
  wraps the blueprint in `WithCells` for the solves. Tables without cells refuse cells.
- **Contract**: `search/tests/bp2_p7_read.rs`: a flop solve and a preflop solve on a permuted
  identity with group-keyed tables are the unshared solves with node-keyed tables, bit for bit,
  with `equity_leaves == 0` (no leaf valued by equity for want of a table); node-keyed tables
  are refused for a shared blueprint and group-keyed ones for an unshared blueprint, by
  `check_groups` and through `Search6::new` and `TablePreflop::new`; tables with cells read
  through `WithCells` with the blueprint's own buckets as cells give today's solve; wrong or
  missing cells are refused. Part 7 adds the value data's equivalence test (modelled on
  `tests/valuedata.rs`) and a test that the agents' `--leaf-cells` path refuses wrong or
  missing cells.
- **Depends on**: part 6.

### Part 8: E6, mixed bucket counts (flop 1,000)

- **Delivers**: building and loading a table directory whose flop has 1,000 buckets over the
  k200 turn and river tables, and an audit of every place that assumes one bucket count for
  every street after the flop.
- **Owns**: `abstraction/*` (the builder: `abstraction-build --flop 1000 --streets flop
  --over DIR`, building `flop.abs` whose header's `built_from` is `DIR/turn.abs`'s checksum, two
  bytes a hand above 256 buckets), `blueprint/src/buckets.rs`, the scripts that build tables
  (`tools/cloud/*` table steps), `search/src/cells.rs` tests.
- **Formats**: a mixed directory is `flop.abs` (1,000, built over the turn table), `turn.abs`
  and `river.abs` (k200's, byte for byte). `TablesInfo.buckets` gives each street's count
  (`[169, 1000, 200, 200]`); the checksums chain through `built_from`. The cells directory is
  k200's own.
- **Contract**: `search/tests/bp2_p8_tables.rs` (env `BP2_MIXED_TABLES`, `BP2_CELL_TABLES`;
  nothing to check without them, as `blueprint/tests/tables.rs`): the mixed tables load with
  their counts, share k200's turn and river, and the cells chain to them. Part 8 adds a test
  that runs everywhere on the abstraction crate's 20-card fixtures: a flop table of more than
  256 buckets over a smaller turn table loads with its own count and chains. The audit's list
  goes in the PR (every `num_buckets(Street::...)` and per-street bucket product).
- **Depends on**: part 0.

### Part 9: E3, streamed export

- **Delivers**: `export_streamed` and `blueprint train --streamed-export` (and `export`'s): the
  file written block by block from a dense solver, the change from the previous stage's file
  worked out on the way with the earlier file mapped.
- **Owns**: `blueprint/src/stream.rs`, `cfr/src/mccfr.rs` and `cfr/src/dense.rs` (one new read
  API only: visiting the dense sets of a range of groups in layout order, e.g.
  `Mccfr::for_each_dense_set(groups: Range<usize>, f: impl FnMut(InfoKey, &[f64], &[f64]))`),
  `blueprint/src/bin/blueprint.rs` (the flag only).
- **Contract**: `blueprint/tests/bp2_p9_stream.rs`: the streamed file is the in-memory
  export's byte for byte with the same header and counters, on one thread and four, unshared and
  shared; its change equals `change_from` within 1e-12 relative; an index solver is refused.
  Peak memory beyond the solver: a block's probabilities and one chunk of weights, reported in
  the PR on a lab-size run.
- **Two passes** (review finding 11): the header holds `visited`, worked out from the same sums
  as the probabilities, and is written before them inside the xxh64 checksum. So the streamed
  writer makes a counting pass over the solver first (`visited` and any other header count),
  then writes the header and the blocks in a second pass. Seeking back to patch the header is
  not used (the checksum covers it), and the byte-for-byte check stands.
- **Depends on**: part 3 (the shared case of its test).

### Part 10: the test harness and the lab check

- **10a, golden fixtures**: done in this PR (`blueprint/tests/bp2_golden.rs`,
  `search/tests/bp2_golden.rs`, recorded on `main` at 3ce8f58 and checked again on this
  branch).
- **10b, the storage rule's checks** (Kevin, 2 Dec 2026; ROADMAP 13): for design B's shared
  storage, at lab scale (six-lean, k10, the lab's 1/16 schedule):
  - strategy equivalence: the permuted identity tests of parts 3 to 7 (exact);
  - checkpoint recovery: part 3's test, and a lab run stopped and resumed (exact);
  - BR6 (`blueprint respond`, 256M iterations, valued on 1M hands, as `NO_WORSE.md`) and
    LBR6-wide-T (3,000 deals, paired by deal) on the shared file and on the exact file, each
    read against the spread of two exact reference runs (I and A, as `NO_WORSE.md` and
    `full_average/RESULT.md`); the tolerance is written in the pre-registration before the runs;
  - the ordinary matches: L1's;
  - representative scale: design B's game built (`BP2_FULL_B=1`, part 2), its dense layout's
    size and a k10 training of 1M iterations on 4 threads with its memory and speed reported.
    Memory (review finding 10): the dense store alone is about 9 GB (DESIGN.md 7.1, 0.75B
    slots), and the tree and the group map add about 5.7 GB (section 11, item 6), so about
    15 GB before the process and the threads' buffers: at or over the 15 GB container. 10b
    first measures peak memory with the game and the layout built, before training; if the
    sum does not fit, it trains on fewer threads, and if that does not fit either it reports
    the measured figures to Kevin rather than shrinking the test (a smaller test is a
    trade-off under safeguard 1).
  Part 10b also removes the `bp2-contracts` feature once every gated file is un-gated.
- **10c, L1** (section 8).
- **Owns**: `blueprint/tests/bp2_golden.rs`, `search/tests/bp2_golden.rs`,
  `docs/research/runs/s1b/blueprint2/l1/*` (scripts, specs, pre-registration, results),
  `docs/research/experiments.md` (its entries).
- **Depends on**: L1 on parts 2, 4, 5 (and 3 for the dense layout); 10b on all.

## 4. Formats

### Table spec (`TableSpec` JSON, written beside every checkpoint and in every header)

```json
{
  "players": 6,
  "stack_bb": 100,
  "menu": "six-bp2-b",
  "abstraction": "/tables/bp2-mixed",
  "training": { "...": "as today" },
  "share": "spr13"
}
```

- `share`: `"spr13"`, `"spr6"` or `"bands:H1+H2+..."` (band edges in half pot units, strictly
  increasing, 1 to 254 of them). Left out when not set: every existing spec and file is
  unchanged. A spec with `share` trains `TableGame::shared` (part 0 wires it; part 2 builds it).
- `menu`: a name, or `"spec:"` and menu text (part 1's grammar).

### Strategy file (`.bps`)

As today, with: `format` 2 when `game.groups` is present (part 4), `game.groups` =
`{"count": u64, "share": "spr13" (optional), "fingerprint": u64}`. Unshared: format 1, no
`groups`, byte for byte (golden).

### Leaf tables (`.leaf`, `.pfleaf`)

As today, with two optional header fields, left out when unset so every existing file reads
and writes the same:
- `groups`: `{"fingerprint": u64, "representative": "median_spr" or "every_member",
  "representatives": [node, ...]}`; with `median_spr`, `nodes` holds group ids (increasing);
  with `every_member`, decision point ids, as today, and `representatives` equals `nodes`.
- Storage must agree both ways (`check_groups`, part 0; every reader calls it, part 7): tables
  with `groups` are read only with a blueprint whose group map has that fingerprint, and a
  blueprint with shared storage (any map but the identity, a permuted identity included) reads
  only tables with its fingerprint. The strategy hash still ties a set to its file.
- `cells`: `{"buckets": 200, "flop_checksum": "...", "turn_checksum": "..."}`; `buckets` (the
  table's cells a side) is then the cells' count.
- Magic: a file whose header has `groups` or `cells` starts `PSLEAF2\n`, every other file
  `PSLEAF1\n` as today (byte for byte). The reader accepts both and refuses a magic that
  disagrees with its header, so a reader that predates `groups` refuses a group-keyed set
  instead of reading group ids as decision points (review finding 5).

### Bucket tables

A mixed directory (part 8) as above. `flop.abs`'s `built_from` is the turn table's checksum in
both the mixed and the cells directory, so a cells directory goes with a blueprint exactly when
`cells.turn_checksum == blueprint.tables.checksums[1]` (`Cells::check_chain`).

### Checkpoints

Unchanged format. The spec beside it carries `share`, and a shared run's `groups.json` its
`GroupsInfo` (part 3); the trainer refuses a resume whose spec or groups differ, and the dense
layout's fingerprint differs between unshared and shared layouts.

## 5. Switches

| Switch | Where | Default | Set by |
| --- | --- | --- | --- |
| `share` in a table spec | `blueprint::TableSpec` | unset: unshared | part 0 (field), part 2 (rule) |
| `"menu": "spec:..."` and the `six-bp2-*` names | `blueprint::table_menus`, `TableMenus::by_name` | not used by existing specs | part 1 |
| mixed bucket counts | the tables directory | k200 everywhere | part 8 |
| leaf cells | `search leaf --cells DIR`, agent `--leaf-cells DIR` | none: the blueprint's flop buckets | parts 6 and 7 |
| streamed export | `blueprint train --streamed-export`, `blueprint export --streamed` | off: in-memory export | part 9 |
| `bp2-contracts` (cargo feature) | `abstract_game`, `blueprint`, `search` | removed (part 10b, 15 Dec 2026) | part 0; removed by 10b |
| `SHARED_LOOKUP` (const) | `blueprint/src/table_play.rs` | `false`: shared files refused in play | part 5 sets it |
| `EXACT_RESPONDER` (const) | `blueprint/src/respond.rs` | `false`: BR6 refuses shared files | part 4 sets it |

Everything is off by default; an unshared spec never reaches the new code paths except through
`group_of`, which is the identity.

## 6. Crate boundaries

- `abstract_game` owns the game: trees, menus (and their text), group maps, keys. It knows
  nothing of files.
- `cfr` is frozen except part 9's read API.
- `blueprint` owns training, files, layouts, play and BR6. It reads groups only through
  `TableGame` (`group_map`, `groups`, `group_of`, `group_shape`) and `Layout`.
- `search` owns leaf tables, cells and the solves. It reads groups only through
  `TableBlueprint::group_of` (via `LeafBlueprint::leaf_key`) and `TableBlueprint::game()`
  (for `check_groups`). `Cells` wraps a `Bucketer` (no new crate dependency).
- No new crate, no new external dependency, `Cargo.lock` unchanged.

## 7. Test contracts, in one table

| Contract | Exact or stochastic | Where | Part |
| --- | --- | --- | --- |
| Unshared results unchanged (golden: files, weights, play, BR6 value, tree, leaf tables, a written `.leaf` file, flop solve) | exact | `*/tests/bp2_golden.rs` | all |
| Part 0 plumbing: identity map, permuted identity on the index (two, three, six seats, limps, default and cloud settings), coarse keys and file record, a map checked against its tree, share rule JSON | exact | `blueprint/tests/bp2_p0_groups.rs` | 0 |
| Leaf files: their own magic for groups or cells, storage agreed both ways | exact | `search/tests/bp2_p0_leaf.rs` | 0 |
| Tripwires: menu text, `build`, BR6 and play refuse until their part | exact | `blueprint/tests/bp2_wait_p{1,2,4,5}.rs` | deleted by 1, 2, 4, 5 |
| Menu text and names, counter counts | exact | `abstract_game/tests/bp2_p1_menus.rs` | 1 |
| Labels against hand-written masks and an independent oracle; the group rule, determinism, numbering; one class's lines share their flop; six-lean and B counts; pinned counts and fingerprints | exact | `abstract_game/tests/bp2_p2_groups.rs` | 2 |
| Dense by group: permuted identity and dense = index on shared, over seats, limps and the cloud settings; resume; groups recorded beside the checkpoint (part 3 adds) | exact | `blueprint/tests/bp2_p3_dense.rs` | 3 |
| Format 2, load checks, permuted file, BR6 exact responder; format 1 with groups refused (part 4 adds) | exact | `blueprint/tests/bp2_p4_file.rs` | 4 |
| Every storage-reading method of play, permuted identity and coarse groups; one LBR6 value (part 5 adds) | exact | `blueprint/tests/bp2_p5_play.rs`, `lbr6/tests/bp2_p5_lbr6.rs` | 5 |
| Leaf plan, permuted tables, median member, turn and flop starts, tables at every member, cells | exact | `search/tests/bp2_p6_leaf.rs` | 6 |
| Flop and preflop solves read by group with no equity leaf; storage agreed both ways where the agents load tables; cells read and checked | exact | `search/tests/bp2_p7_read.rs` | 7 |
| Mixed tables and cells chain | exact | `search/tests/bp2_p8_tables.rs` (+ fixture test) | 8 |
| Streamed file byte for byte, change within 1e-12 | exact | `blueprint/tests/bp2_p9_stream.rs` | 9 |
| Representative error, in bb/100 (paired search match against tables at every member) | measured, reported to Kevin | part 6's report | 6 |
| BR6, LBR6-wide-T against two exact references | stochastic, tolerance pre-registered | `l1/` | 10b |
| L1 no-worse (LBR read against two exact runs' spread) | stochastic, pre-registered | `l1/` | 10c |

State on this branch: the golden, part 0 and tripwire files pass; each gated file fails on
the stubs or the guards (the run is in the PR description), except tests whose assertions
the stubs already meet (`bad_text_is_refused`; part 2's hand-built states and its oracle
against today's trees; part 4's permuted file through `node_start`).

## 8. Lab check L1 (part 10c): the cost of forgetting

DESIGN.md 7.1, under Kevin's no-worse rule for a change that only saves memory (CLAUDE.md,
29 Nov 2026), as early as possible:

- **Arms**: six-lean exact against six-lean with `"share": "spr13"`, the same menu, k10 tables,
  the lab's spec (`phase8b/s1a/lab_dense_spec.json`, the cloud schedule scaled by 1/16), equal
  iterations, read at 64M and 256M. Both arms on the same layout: dense when part 3 is in,
  otherwise both on the index (the run must not wait for part 3 if 2, 4 and 5 are in).
- **Rule**: x - 2.5 SE > -2.0 bb/100 at the seven tuning tables (60,000 hands a table, paired);
  LBR6-fcpa6 and LBR6-wide-T not winning more against the shared arm (paired by deal), read
  against the spread of two exact runs of the same spec and layout, as 10b reads its measures
  (review finding 15: two index runs of one spec were +28.4 ± 10.8 apart on LBR6-wide-T in
  `phase8b/s1a/NO_WORSE.md`, so a single paired comparison can pass or fail on training
  noise); repeated on fresh seeds (`tools/seeds.py`, a fresh block); BR6 and the arena
  reported. The pre-registration (`l1/PREREG.md`) fixes the seeds, deals, looks, which two
  exact runs are the reference pair (an existing pair if one matches the arms' spec and
  layout, else a second exact arm on fresh seeds) and how the LBR excess is read against their
  spread, and BR6's tolerance, all before any run; group-sequential looks only if
  pre-registered (CLAUDE.md).
- **Harness**: `phase8b/s1a/lab.sh` and `specs.py` as the pattern: specs written by a script,
  runs logged to a JSONL, a summary script. Off-tree shares by street reported (safeguard 2).
- **If it fails**: B and C stop (DESIGN.md 7.1); E2 is the fallback. Report to Kevin.
- **Cost**: about 2 container-days at $0, about 3 if a second exact arm is needed.

## 9. Dependencies and merge order

```
P0 (this PR: types, stubs, golden 10a, gated contracts)
 |-- P1 menus ---------------------------------------------.
 |-- P2 group rule ----------------------------------------+-- L1 (needs P2, P4, P5; P3 for dense)
 |-- P3 dense by group --+-- P9 streamed export            |
 |-- P4 files, BR6 ------+---------------------------------'
 |-- P5 play lookup -----+-- P6 leaf plan, cells -- P7 search reads
 |-- P8 mixed tables (independent; cells already in P0)
 '-- 10b storage-rule checks, feature removed: after all
```

Merge order: P0; then P1, P2, P3, P4, P5, P8 in any order as each is ready (no file overlap);
P9 after P3; P6 after P5; P7 after P6; L1 as soon as P2, P4 and P5 are merged (P3 too for the
dense layout); 10b last. Each part rebases on `main` before merging and runs the full suite;
a conflict outside its own files means a rule-2 breach to fix, not to merge through. Parts 1,
2, 4 and 5 each delete their own tripwire file (rule 2), so no two parts edit one test file.

**The S1b.0 pin on `engine/` (found 12 Dec 2026, moved 13 Dec 2026).** S1b.0's judged run
(#243) pinned a digest of `main`'s whole `engine/` tree, and
`tools/s1b_r0s/tests/test_s1b_r0s.py::test_the_judged_config_is_the_plan` checked it against
the checkout, so every PR touching `engine/` failed the Python check until that run was done.
It is done (#247), and #248 checks `judged.json` against the judged runs' own sources record
instead (as #234 did for the pilot), so once #248 is on `main` the pin no longer holds back
this PR or the parts. No part edits that test or the S1b.0 configs.

## 10. Status (governance: completed, in progress, blocked, unimplemented)

| Requirement (Kevin's ten parts) | Status |
| --- | --- |
| (1) E1 named menus | unimplemented: interface, stub and contract in place |
| (2) E4a group ids | unimplemented: types, `from_assignment`, `check`, bands and the all-in bit in place; `build` and labels stubbed |
| (3) dense layout by group | unimplemented: stub and contract in place |
| (4) strategy file by group | partially: `GroupsInfo`, block layout (`block_*` and `node_*`) and the header record in place, BR6 refusing shared files; format 2, readers, the exact responder not yet |
| (5) play and search lookup | partially: `group_of`, `leaf_key` hook, the refusal guard and the call sites renamed to `node_*` in place; the shared lookups not checked or enabled |
| (6) E5 leaf tables per shared start | unimplemented: header fields, plan type, representatives, the keyed magic and cells in place |
| (7) search with pot-unit leaf values | unimplemented: `leaf_key`, `check_groups`, `WithCells`, `check_cells` in place; not wired into the readers |
| (8) E6 mixed bucket counts | unimplemented: `Cells` in place; builder and audit not |
| (9) E3 streamed export | unimplemented: stub and contract in place |
| (10) test harness | partially: golden fixtures (10a) completed; 10b completed (the storage rule's checks pass, `p10b/RESULT.md`; the `bp2-contracts` feature removed); L1 (10c) in progress (#258) |
| This document and the stubs (the architect's task) | completed; reviewed (PR #245) and revised for every finding (section 12) |

## 11. Raised once

1. **Leaf cells are flop buckets (E5 with E6).** `search::leaf::Start::cells`,
   `TableLeaves::leaf_cells` and `Deal::cell` index a turn leaf table by the blueprint's *flop*
   buckets (DESIGN.md 3.2, 4.2 and 6 took them to be turn buckets). With design B's flop of
   1,000: 19,694 starts x 1,000^2 cells x 16 lanes x 4 bytes = 1.26 TB in f32 (630 GB in f16),
   not 50 GB. The interface (part 0) takes the cells from a separate flop table of 200 buckets
   built over the blueprint's own turn table (k200's `flop.abs`): 50.4 GB as counted, and the
   search's flop abstraction stays today's. The cost: the leaf tables' resolution at the flop is
   k200's, as Mark 3's is today; the blueprint's own flop strategy still uses 1,000. An
   engineering choice inside the approved scope; Kevin may prefer another (e.g. f16 at 1,000 on
   the 512 GB machine), which changes parts 6 to 8 only.
2. **The representative's error is an unknown-cost trade-off** (safeguard 1). DESIGN.md 7.2
   listed "leaf values in pot units for shared starts: none expected". Members of a group share
   the strategy below the turn start but not their stacks behind (within one band), so their
   all-in lines and values in pot units differ. Part 6 measures it at lab scale in bb/100, by a
   paired search match against tables at every member (turn and flop starts); the result goes
   to Kevin before design B's leaf tables are built at full scale.
3. **BR6 on shared files** uses an exact responder (part 4): the responder does not forget, so
   BR6 measures the cost of forgetting, which is the storage rule's question. A responder on
   the shared storage would measure the shared game's own exploitability, a smaller number.
   Until part 4 lands, BR6 refuses a shared file (`EXACT_RESPONDER`), so no understated BR6 can
   be produced in between.
4. **`Limp::Merged` is refused** for sharing: its tree is a graph; design B has `limp=sb`.
5. **Design C stays count-only**: its full tree (1.17 billion decision points) is over the
   trainer's 2^30 and needs E4b, which is not in this build.
6. **Play memory**: design B's full tree must be in memory to read real hands (`TableGame` is the
   full tree): 149.6M nodes x 8 bytes + 320.8M edges x 12 bytes + a 4-byte group per node
   (held once: the file's layout shares the map's `Arc`), about 5.7 GB before the endings, on
   top of the mapped file. Reported, not a gate (decision speed and
   deployment are L5); it matters for Kevin's 8 GB Mac.
7. **Strict groups may exceed the estimate**: the counter's shared counts take each class's
   largest member; the strict rule splits members whose labels differ, so the true count is at
   least the estimate. Part 2 reports it; more than 10% over goes to Kevin.

## 12. The review of this PR (PR #245, `REVIEW_242.md`), point by point

Every finding is fixed in code, tests or this document; none is declined.

| # | Severity | Finding | What changed |
| --- | --- | --- | --- |
| 1 | High | Part 5's contract reached two of the six storage-reading methods | `bp2_p5_play.rs` now compares every public method that reads stored numbers at a decision point (`strategy`, `strategy_into`, `menu_at`, `action_probs`, `action_probs_uncounted`, `action_prob_for_range`, `mapped_action_prob_for_range`, plus `decision_point`, `fallback_point`, `decision_points_mapped`, `reading`) at every node and bucket and over real hands with off-menu actions, two, three and six seats, default and cloud settings, two read rules, both limp rules; coarse groups at every bucket. Checked with `SHARED_LOOKUP` lifted on this branch: green as is, and red (all four tests) when `action_prob_for_range` is made to read a node id as a block id. Part 5 also adds an LBR6 value test (`lbr6/tests/bp2_p5_lbr6.rs`) |
| 2 | High | Part 2's oracle reused the function under test; six-seat counts one-sided | Labels checked without `action_labels` or `offer`: nine hand-built states with masks written by hand, and an oracle that works out each size's landing from the state at every decision point of four trees (passes against today's trees). A two-lines-of-one-class test. Pinned exact counts, classes and fingerprints that part 2 must fill in (the tests `expect` them), its one other allowed edit (part 2, rule 3) |
| 3 | Medium | Tripwires in part 0's file would fail as parts 1, 2, 5 land | Moved to `bp2_wait_p1.rs`, `bp2_wait_p2.rs`, `bp2_wait_p5.rs` (and `bp2_wait_p4.rs` for finding 8's BR6 guard); each named part deletes its own (rule 2) |
| 4 | Medium | No plan for flop-start (`.pfleaf`) tables of a shared blueprint | Part 6's plan covers `Start::Flop` with the same median rule; its contract runs turn and flop starts; part 7's contract has the preflop solve's equivalence test with `equity_leaves == 0` (the unshared half checked on this branch) |
| 5 | Medium | The leaf storage check ran one way; misses fall back silently | `check_groups` (part 0) refuses both ways, a permuted identity counting as shared; part 7 calls it in every reader, tested directly and through `Search6::new` and `TablePreflop::new`; `equity_leaves == 0` asserted; a keyed header gets the magic `PSLEAF2\n`, so every reader built before this PR refuses it, which `deny_unknown_fields` added now could not do for them (`bp2_p0_leaf.rs`) |
| 6 | Medium | Equivalence tests used default settings only | `Settings::{Plain, Cloud}` in `tests/common/bp2.rs` (the resume test's cloud settings); parts 0 and 3's permuted-identity and dense-against-index tests run both, at two, three and six seats and with every seat limping, and assert pruning skipped actions; part 5 and part 9 use them too |
| 7 | Medium | The representative's error measured by a proxy, turn starts only | Part 6 measures it in bb/100 by a paired search match against tables at every member (`Representative::EveryMember`, `TableLeaves::every_member`), turn and flop starts, deals and seeds written down first; the table differences stay as a second figure; it goes to Kevin (section 11, item 2) |
| 8 | Medium to low | `Layout` kept the old names for block ids; BR6 ran on shared files | Renamed to `block_start`, `block_actions`, `block_buckets`, `block_street` (old names removed), every call site renamed to the id it passes; `respond` refuses a shared file until part 4 (`EXACT_RESPONDER`) |
| 9 | Low | Checkpoints did not record the group map | Part 3 writes `groups.json` (the run's `GroupsInfo`) beside the checkpoint and refuses a resume when it differs or is missing; part 3 adds the test |
| 10 | Low | 10b's representative-scale test is about 15 GB, not 9 | The full sum is in 10b (dense 9 GB, tree and map 5.7 GB); peak memory measured before training, fewer threads if needed, Kevin told if it still does not fit |
| 11 | Low | Part 9's byte-for-byte check forces two passes | Stated: a counting pass for `visited`, then header and blocks; no seeking back |
| 12 | Low | Design C cannot be counted in `table.rs`'s sizes test | Part 1 skips `six-bp2-c` in that loop; C's counts stay the counter's |
| 13 | Low | Play held the node-to-group map twice; `with_group_map` trusted its map | `GroupMap` holds an `Arc<[u32]>` that `Layout::of_table` shares; `with_group_map` runs `GroupMap::check` (length and shapes), tested in `bp2_p0_groups.rs` |
| 14 | Low | All-in labelled only through an `a` size | `ActionLabel::ALL_IN` (bit 63) set whenever the raise puts the actor all in, in the rule (part 2) and the hand-built cases |
| 15 | Low | L1's LBR condition should be read against two exact runs | Section 8: read against the spread of two exact runs, pre-registered |

The review's notes: a golden of a written `.leaf` file (header and values, byte for byte) is
added to `search/tests/bp2_golden.rs`, recorded on `main` at 2396d01 on one thread and four; a
shared test with unequal flop, turn and river bucket counts is added to `bp2_p0_groups.rs`
(`a_group_s_block_has_its_street_s_buckets`, with the `Uneven` bucketer in
`tests/common/bp2.rs`); format 1 with `groups` refused is part 4's (above); the
relaxed-atomics line is in part 3's report (above). The agreements with section 11's items 1,
3, 4 and 7 need no change.
