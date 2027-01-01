# search: depth-limited search on a blueprint (Phase 7 groundwork)

A heads-up agent that plays the blueprint before the flop and searches every decision after it,
following Modicum (Brown, Sandholm and Amos, "Depth-Limited Solving for Imperfect-Information
Games", 2018) for the flop and Pluribus (Brown and Sandholm 2019) for re-solving:

- **Ranges**: both players' ranges at the current public state, from the probabilities of every
  action taken (a Bayesian update per action, with card removal).
- **River and turn**: a subgame from the real state (real pot, stacks and bets, the real
  off-menu bets added), solved with the `subgame` crate, and played from the solved strategy.
- **Flop**: solved to the end of the flop only. At the leaves, the player who is not searching
  picks, hand by hand, one of four continuation strategies for the rest of the hand (the
  blueprint, and the blueprint biased toward folding, calling or raising); the searching player
  plays the blueprint.
- **Re-solving**: when the opponent makes a bet that is not in the street's tree, it is added and
  the street is solved again from its start.
- **Preflop search** (off by default, `Settings::preflop`): after an opponent's preflop raise far
  from every menu size, the rest of the preflop is solved from that raise over the 169 starting
  hands, with the flop starts valued from preflop leaf tables, instead of the blueprint reading
  the raise as a nearby menu size. "Preflop search" below.

This is groundwork, not the Phase 7 gate: it is built and measured on the 20 big blind Phase 5
blueprint on a 4 core machine. The plan and results of the measurements are in
`docs/research/runs/phase7_groundwork/` and in `docs/research/experiments.md` ("Phase 7
groundwork").

It reuses `subgame`, `blueprint` and `abstract_game` as they are, with three small additions,
each with a test:

- `subgame`: `Tree::from_parts` (a tree built from its nodes, so the search can build the turn's
  tree with the real off-menu bets in it) and frozen nodes (`Game::freeze`: a node whose
  strategy is fixed, which the solver and the best response follow; used for the searcher's own
  earlier decisions on a street when it is solved again). `tests/search_hooks.rs`.
- `blueprint`: `Blueprint::strategy_into` (the strategy at a node for one bucket, without a
  `PublicState`) and `read_action_prob_for_range` (the probability of an off-menu action as the
  blueprint reads it, for the range update); for the preflop search,
  `mapped_action_prob_for_range` (the same averaged over the mapping's draw) and
  `decision_points_mapped` (every abstract node a public state can be read as, with the
  probability of each reading). `tests/play.rs`.

## Use

```
cargo build --release -p search
S=/path/to/strategy.bps

# the leaf tables, once per strategy file (written next to it as $S.leaf); stopped, the same
# command goes on from the parts done. --lanes 16 for both players choosing at the leaves
target/release/search leaf --strategy $S --deals 16000000 --seed 7 [--lanes 16]

# search against the blueprint: duplicate deals, all-in equity, bb/100 with its SE
target/release/search match --strategy $S --deals 3000 --seed 7101 --threads 4 --out h2h.json

# two search agents: side B's settings as --b-NAME (here f16 values, once that option exists);
# --leaf FILE names the turn leaf tables in any command (by default $S.leaf; the preflop
# search's are always $S.pfleaf)
target/release/search match --strategy $S --deals 2000 --seed 8001 --against search --b-flop-iterations 200 --out ab.json

# one decision a JSON line on stdin, for tools/slumbot (search::serve has the protocol)
target/release/search serve --strategy $S --leaf $S.leaf --threads 8

# LBR against either agent; compare two runs on the same deals (paired)
target/release/search lbr --strategy $S --agent search --setting fcpa14 --hands 1500 --seed 7102 --out s.deals
target/release/search lbr --strategy $S --agent blueprint --setting fcpa14 --hands 1500 --seed 7102 --out b.deals
target/release/search compare s.deals b.deals

# two search agents on the same random draws (two close versions of an agent)
target/release/search match --strategy $S --deals 2000 --seed 8001 --against search \
    --leaf-choice both --shared-randomness 1

# timing per street, tree sizes, the same solves on 1, 2 and 4 threads, the range check
target/release/search bench  --strategy $S --hands 150 --seed 7104 --threads 4 --out bench.json
target/release/search trees  --stack-bb 200
target/release/search scale  --strategy $S --hands 40 --seed 7105 --spots 6 --out scale.json
target/release/search ranges --strategy $S --hands 300 --seed 7106 --out ranges.json

# the preflop search (off by default): its leaf tables ($S.pfleaf), then any command with
# --preflop on; and its paired match against the blueprint with larger preflop raises
# (the bench with --rescale plays that opponent instead of the blueprint, which never
# raises off the menu, so the preflop search is timed)
target/release/search leaf --strategy $S --start flop --deals 16000000 --seed 7 [--lanes 16]
target/release/search bench --strategy $S --preflop on --rescale 4 --hands 150 --seed 7104 --threads 4
target/release/search pair  --strategy $S --rescale 4 --deals 200 --seed 7108 --out pair.json

# the Phase 7 plan (or a leaf build alone) as a tools/cloud job
target/release/search --config docs/research/runs/phase7/phase7.json --checkpoint-dir DIR [--resume]

# Phase 9: the agent with a value network at the flop's leaves (here an untrained one, for
# timing), the data job in a work folder (or as a tools/cloud job: --config with a valuedata
# key), the trainer's arrays (tools/valuenet trains on them), F's labels from T, and O1
target/release/search netfile --kind flop_end --hidden 1024,1024,1024 --seed 1 --out f.psvnet
target/release/search bench --strategy $S --leaf-source fnet --value-net f.psvnet --hands 150 --seed 7104
target/release/search valuedata --config data.json --work DIR [--threads 4]
target/release/search netdata --work DIR --out ARRAYS
target/release/search netvalues --net t.psvnet --states DIR/pool-train.pbs --prune 0.001 --out ARRAYS --name f-train
target/release/search o1 --work DIR --net f.psvnet --out O1

# Phase 10: a raked table (K1: 5%, at most 3 big blinds, no flop no drop). The leaf tables
# built at the rake ($S.leaf then records it), then the agent searching at it
target/release/search leaf  --strategy $S --deals 16000000 --seed 7 --rake 5,3,nfnd
target/release/search match --strategy $S --deals 3000 --seed 7101 --rake 5,3,nfnd --out h2h.json
target/release/search lbr   --strategy $S --agent search --setting fcpa14 --hands 1500 --seed 7102 --rake 5,3,nfnd --out s.deals

# the flop solve's cost with the leaf values side by side, and what f16 values change
cargo run --release -p search --example leaf_layout -- --iterations 400 --repeats 3
cargo run --release -p search --example leaf_f16
```

Every command takes the settings as options (`--flop-target`, `--flop-iterations`,
`--turn-target`, `--turn-iterations`, `--river-target`, `--river-iterations`, `--prune`,
`--turn-river-menu allin|075|standard`, `--leaf-choice opponent|both`, `--play
average|final`, `--leaf-values f32|f16`, `--range-floor F|off`, `--preflop on|off` with
`--preflop-trigger`, `--preflop-target` and `--preflop-iterations`); without them it uses
`Settings::default()`. Every
command that loads a strategy file takes `--tables DIR`, the bucket tables it was trained with,
for a file trained on another machine (by default the folder the file names; the checksums are
checked either way).

In the arena and from Python the agent is `search:<strategy file>`, or
`search:<strategy file>?tables=<dir>` (with the leaf tables next to the file; without them the
flop's leaves are checked down):

```
python tools/b0_arena.py search:$S --stack-bb 20 --deals 100 --seed 7107
```

```python
import pokerscribe_engine as pe
S = "/path/strategy.bps"
report = pe.run_match([f"search:{S}", f"blueprint:{S}"], 100, seed=1, stack=2000)
print(report.summary())
```

From Rust, `SearchAgent` is an `lbr::Strategy`, so LBR (`blueprint::lbr_match`) and the arena
(`play::strategy_agent`) take it as they take the blueprint. Seated in the arena, a strategy
reports the chances it drew its action with, so the arena's AIVAT corrects its choices;
`play::answering_strategy_agent` also says what it would play at situations the hand didn't
reach, which AIVAT uses to value the other player's actions (the blueprint does, the search
agent doesn't: each answer would be a search). `search match` and the plan job score every
match with AIVAT beside the main figure, the blueprint answering (`runs::head_to_head`).
`search match --aivat off` leaves AIVAT out: every other figure of the report is the same to
the bit (`tests/rake.rs`), in less time (`docs/research/runs/speed/`).

## How it works

### Ranges (`agent.rs`)

Both players start the hand with all 1,326 combos at weight 1. Each action multiplies the actor's
weights by that combo's probability of the action, and each board card removes the combos that
hold it. Weights under 0.1% of the range's largest are left out of a solve (`--prune`; the
blueprint plays a hand that is left out).

- The opponent's probabilities are the blueprint's: of the exact real action when the blueprint
  has it, or else of the menu action the blueprint reads it as (`read_action_prob_for_range`,
  the same pseudo-harmonic mapping and translation seed the blueprint plays with). When even that
  is 0 for every live combo the weights are kept.
- The searcher's own probabilities are the ones it really played with: the blueprint's before
  the flop, and afterwards its own solved strategy at that decision. With the blueprint's numbers
  its real hand would drop out of its own range whenever the search plays something the
  blueprint never would.

The range check (`search ranges`) plays hands against the blueprint and, at every decision of
the search agent after the flop, checks that each player's real hand has weight and is in the
solve.

**Range floors** (`floor.rs`, ROADMAP 4.1 item 3, `docs/research/IDEAS.md` B1; off by
default, `--range-floor F`, `Settings::range_floor`). An opponent off the blueprint's model
(B0, Slumbot, LBR, the simulator's bots) can reach a street with its real hand at weight 0,
and the search then answers a range that can't hold it. A floor `f` mixes `f` of the
opponent's range at the start of the street just played back in, by mass, over the combos the
board doesn't block: `w <- (1 - f) w + f (|w| / |w0|) w0`, with `w0` every combo at weight 1
before the flop and the (floored) range at the last street's start after it. The total mass is
unchanged and every unblocked combo keeps at least `f` times its share there, so no real hand
reaches 0. The heads-up agent floors at the flop, the turn and the river (the flop after a
searched preflop included) and at the preflop search's root; the table preflop search
(`table_preflop.rs`, `TablePreflopSettings::range_floor`) at its root. Only opponents' ranges
are floored. **The prune**: after the flop the opponent's range is pruned first (combos under
`--prune` of its largest weight go to 0, the solve's own rule), then floored, and the solve
takes it whole, so every combo off the board is in it (Manager Fred, 2 Dec 2026: the floor
means what it says). A 0.5% floor would otherwise fall under the 0.1% line wherever the range
is concentrated. The searcher's own range is pruned as before; the preflop solve has no prune.
The cost is solve time, more combos on the opponent's side: on a k10 six-max lab file's pots of
two, 1.75 times the turn's solve time over all spots and 2.3 times the river's
(`docs/research/runs/phase8b/s1a/range_floors/RESULT.md`). A strategy change: off until judged (Kevin's rule of 2 Dec 2026,
strategy-changing settings wait for gate approval). Tests: `tests/agent.rs` (the flop bit for
bit against the unfloored ranges, the turn's bound, and an off-model opponent on a
thresholded blueprint whose real hand reaches 0 without a floor and never with one, and is in
every solve with it), `tests/preflop.rs`, `tests/table_preflop.rs`, `src/floor.rs`.

At a table the same floor is a primitive for the six-max agent (S4, paused): a
`table::RangeFloor` (a share, the prune, the seats floored: a searcher's opponents) given to
`table::replay_with` or `table::ranges_at_with` floors those seats at each street's start,
pruned first, against their (floored) ranges at the last street's start; without one they are
`replay` and `ranges_at`, bit for bit (`tests/table.rs`). `search table-ranges`
(`range_check.rs`) is the range check on a table blueprint: hands with one seat played by an
arena bot (or the blueprint, as a control) and the others by the blueprint, every seat's range
replayed with the blueprint as the model, and at each street's start how often a seat's real
hand is at weight 0 or out of the solve, with no floor and with each floor; `--spots K` also
times two-player turn and river solves with each. The lab count on a k10 six-max file is in
`docs/research/experiments.md` ("Range floors: the lab count").

### A street's tree (`street.rs`)

A street's betting is built over real `nlhe` states: at every decision the blueprint's menu
(`abstract_game::Menus::actions`, so every action is legal and sized exactly as the blueprint
sizes it), plus every real action that is not on the menu, at the decision where it was taken.
A real raise within 1% of the pot after the call (at least 2 chips) of a size in the tree counts
as that size.

**A pot of two at a table** (Phase 8b, build S2). The tree and the solves take any menu that
offers actions at a real state (`abstract_game::Offers`: a heads-up `Menus`, or a table
blueprint's `TableMenus`, whose lists depend on the players still in), and the flop's leaves
any blueprint that buckets hands and reads a real state as an abstract node (`LeafBlueprint`:
the heads-up `Blueprint`, and `TableBlueprint`). The two players are `pot_seats`: heads-up the
big blind (player 0) and the button, as in Phase 7; at a table the two seats not folded, the
first after the button out of position (player 0), whoever they are. The folded seats' chips
are in the real pot and the subgame pays the pot to its winner, so the payoffs are the real
ones with nothing to correct: a table pot solves bit for bit as the heads-up pot of the same
size, stacks and ranges (`tests/table_pot.rs`). Heads-up play is unchanged (Phase 9's
fingerprint of decisions holds).

**Leaf tables for a table's pots of two** (Phase 8b, build S2, `table_leaf.rs`). The leaf
build takes any `leaf::LeafGame`: the heads-up blueprint (its build unchanged), or
`table_leaf::TableLeaves`, a table blueprint's pots of two. Its leaves are the table tree's
turn starts with exactly two seats in (keyed by their table node, which `TableBlueprint`'s
`decision_point` returns there, so the flop solve at a table finds them as it finds the
heads-up ones); turn starts with three or more in have none (the multiway search, S3, values
those by rollouts). A value is the share of the pot (the folded seats' chips in it) of the
player out of position, in the big blind's place: a cell is `[out of position][in position]`
and a lane `4 x in position + out of position`, as the flop solve reads them. Each leaf's
subtree is copied once into a compact form (the table node, the street, which of the two acts,
the actions' kinds, and at each end the out-of-position player's net chips for each showdown
result, paid by `abstract_game::winnings` as `nlhe` pays them, side pots included); the
subtrees never share a node, so together they are at most the table tree. `search leaf` and the
cloud job read the strategy file's header and build either kind; for a table file the job first
says how many leaves have tables (a line without `iterations`, which the trainer contract's
progress reading skips). A table's pots of two are built without a rake only: the six-max game
has none yet, so a build at a rake (or from a table blueprint trained at one) is refused
(`LeafGame::payoffs`); the heads-up build takes Phase 10's rake as before.

### River and turn (`solve.rs`)

The tree is turned into a `subgame` spot with the real pot, stacks and bets and the two ranges,
and solved with Discounted CFR to a target exploitability:

- river: the blueprint's menu, to 0.5% of the pot or 1,000 iterations;
- turn: the turn's betting as above, and under it every river card with a smaller river menu
  (a bet of three quarters of the pot or all in, then all in only), to 2% or 300 iterations. The
  river is solved again with the full menu when it comes, so the turn's river only has to give
  the turn's actions sensible values.

### Flop (`flop.rs`, `leaf.rs`)

Discounted CFR over every combo of both ranges on the flop's betting (the same discounts as
`subgame`: alpha 1.5, beta 0, gamma 2), to 1% of the pot or 400 iterations. The ends of the flop
are valued three ways:

- a fold, exactly, with card removal;
- an all-in call, exactly, from the showdown equity of every pair of combos over all 1,176 turn
  and river cards (`equity.rs`);
- a leaf, where the flop ends with chips behind: Modicum's depth limit.

At a leaf the player who is not searching (the "chooser") makes one more decision with four
actions, one per continuation strategy, and the searcher plays the blueprint after it. The
four are the blueprint and three biased versions of it: at every decision of the rest of the hand
the probability of folding, of checking or calling, or of betting or raising (all sizes
together) is multiplied by 5 and the strategy renormalized. A factor of 5 is the one
Pluribus uses; the Modicum paper used 10. The chooser picks per hand, as the CFR iterations make it, so the searcher's
flop strategy has to hold up against whichever continuation suits each of the opponent's hands
best.

With `Settings::leaf_choice` `both` (Pluribus's way) both players choose at each leaf, four
continuations each, without seeing the other's pick: the leaf is a small simultaneous game,
solved by the same CFR as the rest of the tree (`flop::Problem::choices`, 1 or 4 per player). It
needs the 16-lane tables (below). A leaf's table holds its pairs of picks side by side
(`flop::Leaf::Table`, `[oop bucket][ip bucket][pair]`, 32-bit floats), and the solver values every
pair in one pass: the opposing reach by bucket for every pair at once, the sums over the cells,
then one pass over each combo's card-sharing combos. Both choosing costs about 1.45 times
Modicum's flop (a made-up 200 big blind flop, 900 combos and 170 buckets a player, 400
iterations on 4 threads: 4.8 s against 3.3 s); read a table per pair, as before 29 Nov 2026, it
cost 3.6 times (20.5 s against 5.7). The values are the same bit for bit either way (tested
against the old code, kept as the tests' reference; `examples/leaf_layout.rs`).

The value of each continuation comes from the leaf tables. A leaf of the flop is a start of the
turn; the blueprint reads it as one of its abstract turn-start nodes `d` (133 of them in the 20
big blind standard game). For each `d` and each lane the table holds, by the two hands' flop
buckets (the blueprint's own 200), the big blind's expected share of the pot at `d`: `(net + C)
/ P`, with `net` what it wins over the rest of the hand, `C` what it had put in and `P` the pot.
A share scales with the pot, so a real flop whose pot is not the abstract line's (an off-menu
bet) uses the same table. The tables are Monte Carlo averages over random deals (two hands, a
flop, a turn and a river): for each deal the abstract subtree under every `d` is walked exactly,
every action of both players weighted by its probability, with the deal's turn and river
buckets. A cell with few deals is pulled toward an additive fit of its row and column, with a
pseudo-count of 3 deals. In the solve, a combo pair's leaf value is the table cell of their
buckets, and card removal is exact: the bucket sums over the opposing range are corrected combo
by combo for the opposing combos that share a card. Where the blueprint can't place the leaf at
one of its nodes, the leaf is checked down (the equity table).

The lanes are pairs of continuations (`leaf::lane_of`). Modicum's 7 (`--lanes 7`, the default)
are the blueprint for both, the small blind biased three ways and the big blind biased three
ways; the 16 for both choosing (`--lanes 16`) are every pair, lane `sb x 4 + bb`. The 16 lanes
hold the 7 bit for bit (tested), so 16-lane tables also serve `opponent`; `both` refuses 7-lane
tables when the agent loads them.

The tables are built once per strategy file (`search leaf`) and saved next to it as `<file>.leaf`
with a hash of the strategy file, so a table built for another blueprint is refused.

The file (and each part of a build) holds the values lane by lane, `[node][lane][bb][sb]` in
32-bit floats. In memory a cell's lanes sit side by side, `[node][bb][sb][lane]`
(`leaf::LeafTables`, read through `LeafTables::node`), so a flop solve reads every lane of a pair
of buckets at once; `LeafTables::load` puts them side by side a node at a time as it reads, so
the files are the same as before the layout changed and no second copy is ever held. With
`Settings::leaf_values` `f16` (`--leaf-values f16`, off by default until it is judged) the values
are rounded to 16-bit floats as they load (to the nearest, ties to even; `leaf::f16_bits`), half
the memory (11.1 GB instead of 22.2 at 200 big blinds and 16 lanes), each within 2^-12 of its
size. Tables held in f16 are not saved: the file always holds the 32-bit values.

### Read or memory-mapped (`leaf.rs`; IDEAS.md A4)

Every command that loads a strategy file and leaf tables takes `--map on|off` (off by default,
and the cloud jobs always read): `on` memory-maps the strategy file and the leaf tables
instead of reading them into memory (`blueprint::Load`, `LeafTables::open_as`,
`SearchAgent::open`). The play is the same to the last bit, f32 and f16 alike:

- Mapped, the tables are read where they are in the file, lane by lane (`[node][lane][bb][sb]`),
  with no layout change and no copy; a value is the file's 4 bytes, and with `leaf_values`
  `f16` it is rounded as loading rounds it (`f16_bits`), so the solver sees the same numbers.
- A node's pages are asked for as a flop solve starts on it (`madvise` WILLNEED), so the system
  reads them ahead; the pages the solves have read stay while there is room and are dropped
  when memory is short, so the 22.2 GB of 16-lane tables at 200 big blinds play on a machine
  with much less memory. The price is speed when a node's pages aren't in memory (a read from
  the disk), and about 1 to 2 ms a flop solve to read the lane-by-lane file layout rather than
  the side-by-side one in memory (PR #60's measure: 8.0 ms against 6.7 ms to read a flop's
  tables). The measures are in `docs/research/experiments.md`, "A4".
- Opening checks what loading checks, with the same messages (magic, header, lanes, length,
  the strategy file's hash); `bench` and `serve` add `load` and `resident_now` (the memory
  split into private memory and mapped pages) to their reports.
- From Python: `search:<file>?map=1` (the py crate's README).

### Leaf values on the spot, without tables (`live.rs`, off by default)

`live=98/8/s60` in a `search6:` name works the flop's leaf values out while the searcher thinks, and opens no leaf tables. It draws 98 turn and river cards for the real flop, lets every hand of
the one player meet 8 hands of the other on each, and plays the file's own strategy to the end of the hand in all 16 pairs of versions, as the leaf tables do. The values are kept by up to 60
classes of hands a player, made for this one flop by k-means over how the hands do on the drawn cards (`c` by cards, `s` by spread, `file` the file's own flop groups).

- **More classes need more draws:** with 98 cards, 2 partners and 200 classes a cell gets about 4 draws, and the solver then plays against their luck (the reviewer's finding, `docs/research/runs/search_road/`).
- **`live-turn=48/16/s60`** does the same for a turn that stops at the river card, instead of solving turn and river to the end: about a tenth of the time. By a strict judge
  it gives up 0.8% of the pot more than the full solve; `48/400/s200` 0.5% more, and the lab test plays that one. `CARDS/all/CLASSES` lets every hand meet every other.
- **A bet the file doesn't know** before the searched street: the leaf plays on with the stacks and the pot of the real table (`Rest::with_real_chips`). An end whose betting the file can't follow at all
  is checked down, and `live::worked()` counts both.
- **The cards are drawn by the board alone**, so the same decision gives the same answer, and nobody's real cards go in.
- `Rest` is the rest of the hand from one start of a street: each player's chance to reach every end is a product of a turn factor and a river factor, so a pair of hands costs one pass over
  the ends. `Rest::of_walk` builds it in the outside bot's own game.
- Tests: `tests/live.rs`. What it is worth: `docs/research/runs/search_road/README.md`. A strategy change, off until judged.

### Building the leaf tables in parts (`leaf.rs`, `leaf_job.rs`)

The 200 big blind game's tables are 9.7 GB at 7 lanes (8,669 turn starts, 200 x 200 cells,
`f32`) and 22.2 GB at 16, and a build in one piece would hold about 29 GB of sums (67 GB at 16
lanes). So a build goes in parts of 256 turn starts (34 parts): each part plays all the deals
for its turn starts, is written to its own file (`part-NNNNN.leafpart`, with a checksum) and
its memory freed; the table file is then put together from the parts without loading them all,
each part's checksum checked again on the way (a table file longer than its header says is
refused on load). A build at 200 big blinds peaks at about 1.5 GB (2.65 GB at 16 lanes, which
take 1.35 times as long).

- **The same tables, bit for bit, whatever the threads, block size or parts.** Within a block
  of deals, the deals are sorted by cell (the two hands' flop buckets) and, within a cell, by
  their place in the stream; the cells are split into 64 ranges, and each (turn start, cell
  range) is one piece of work with its own slice of the sums. So every sum adds its deals in
  the stream's order, as a build on one thread does (`build_reference`, kept for the test).
- **Stops and goes on.** A checkpoint (`leaf.ckpt`) lists the parts done and a fingerprint of
  the build (the strategy file's hash, deals, seed, part size, turn starts, buckets, the
  smoothing). A stop gives up the part being built; going on, each listed part on the disk is
  checked (header, size, checksum) and a missing or damaged one is built again. A checkpoint of
  another build, a fresh start over a checkpoint and `--resume` with none are refused.
- **As a cloud job.** `search --config FILE --checkpoint-dir DIR [--resume] [--threads T]` is the
  same job under the `tools/cloud` trainer contract (`tools/cloud/README.md`, "The trainer"):
  the config is a `leaf_job::JobConfig` in JSON (strategy file, bucket tables, deals, seed,
  lanes, part size), the parts and the table file go in the checkpoint directory (artifacts
  `*.leafpart`, `*.leaf`), JSON lines on stdout (started or resumed, progress, each part with
  its speed and memory, done), SIGTERM saves and exits 75, and it exits 0 when the table file is
  written. A config with a `gate` is a plan instead (below).

Measured here (4 vCPU, Intel Xeon at 2.1 GHz) on a 2M-iteration 200 big blind `rich` k200
blueprint, every turn start at 65,536 deals: 1.6M walks (a turn start and a deal) a second on 4
threads, 34 parts of 5.5 to 17.7 s, peak memory 1.54 GB, a 9,709,339,447 byte file. At 16M deals
that is about 96 thread-hours here: about 1.3 hours on a c4a-highcpu-64 (an Axion core taken as
1.15 threads here), 1.76 hours at 16 lanes (`docs/research/runs/phase7/README.md`, "Sizes and
costs").

### The Phase 7 plan as a cloud job (`plan_job.rs`, `runs.rs`)

`search --config phase7.json --checkpoint-dir DIR [--resume]` with a plan
(`plan_job::PlanConfig`, `docs/research/runs/phase7/phase7.json`) plays the whole of Phase 7's
head-to-head plan on one machine, in order: the leaf build (the job above, its record
`leaf.state`), the decision-time bench on its own pool of 4 threads with the bound check (over
it, the job ends there), the pilot match, N by the size rule, the gate match in chunks, the
variants (other agent settings, reported), LBR against the blueprint and the gate agent on the
same seeds, and the repeat only after the gate passes. The runs themselves are `runs.rs`, shared
with the `match`, `lbr`, `compare` and `bench` commands.

- **The measure** (`gate.measure`): `aivat`, as registered, sizes N from the pilot's AIVAT sd
  and reads the gate and the repeat on the pooled AIVAT figure; `plain` uses the main figure
  (duplicate deals, all-in equity). AIVAT falls back to the plain figure, with the reason, when
  a result has no AIVAT figure or an agent has an unexplained decision (chances it reported
  that can't be the ones it played with). Both figures are pooled and written either way
  (`pool`, `decides`; `size.json`, `gate.json`, `repeat.json`, the variants).

- **The contract**: one checkpoint, `plan.ckpt` (the plan's fingerprint: the config and the
  strategy file's hash; and the step). The artifacts are the parts and the results (`*.json`,
  `*.deals`); the table file is put together again from the parts on a new machine. Every run
  (loading the tables, the bench, a chunk, an LBR run) plays on a worker thread while the job
  watches for SIGTERM: on it the run is given up and the job exits 75 within a second. Results
  are written whole and renamed, and a step skips the results already there, so a stopped job
  plays nothing again but the run it gave up, with the same seed and the same result.
- **What it refuses**: a plan that can't be played as written (lanes too few for an agent's leaf
  choice; a step that isn't a multiple of the chunk; two runs sharing a seed, among the bench,
  the pilot, every match chunk and every LBR run; an unknown LBR setting or field), a checkpoint
  of another plan, a fresh start over a checkpoint and `--resume` with none.
- **Its lines** on stdout: started or resumed, the build's lines (with `"step": "leaf"`), each
  step's result, the progress of each match in deals (`iterations`, `target_iterations`, with
  the peak memory), "saved on SIGTERM" with the step, and "done" with how it ended (`end.json`).

`docs/research/runs/phase7/README.md` has the runbook and the files it writes.

### Re-solving (`agent.rs`)

At each decision on a street the street is solved from its start, with the ranges at the start
of the street. Later on the same street that solve is used again as long as the opponent's
actions are in its tree. When the opponent makes an action that is not, the action is added at
its decision and the street is solved again from its start, with the searcher's earlier
decisions on the street frozen to the strategy it played them with (for every combo), so only
the opponent's play and the searcher's later play can change.

This is unsafe re-solving, as Pluribus does it: the opponent's range at the start of the street
is taken as it is, with no gadget holding the opponent's values to what it could get in the
earlier solve (safe and Reach subgame solving, Brown and Sandholm 2017). Why unsafe:

- it is what Pluribus does round by round, and in the subgame solving paper's experiments unsafe
  solving was usually less exploitable than the blueprint, though it carries no guarantee;
- a safe gadget needs the opponent's counterfactual values from the earlier solve for every hand;
  at a flop cut off by the leaf tables those values are themselves estimates, so the guarantee
  would be weak here anyway;
- the searcher's frozen earlier decisions keep what it already did consistent with the new solve.

LBR against the search agent is the check on whether this opens holes (below).

Every solve depends only on the public state and the settings (no time limits), so solves are
cached by the public betting and a match or an LBR run repeats exactly.

### Preflop search (`preflop.rs`, `agent.rs`, `solve.rs`; off by default)

Without it the agent plays the blueprint before the flop, and the blueprint reads an off-menu
raise as one of the two menu sizes around it (the pseudo-harmonic mapping, a draw between the
two). Pluribus searched in its first betting round when a bet was far off its menu. With
`Settings::preflop` on, and the preflop leaf tables next to the strategy file, so does this
agent. Loaded from a strategy file without those tables, it refuses to load ("Loading" below).

- **When.** At the searcher's preflop decision, once the opponent has made a raise whose size as
  a share of the pot (`abstract_game::pot_fraction`: what it adds beyond the call, over the pot
  after calling) is more than `trigger` (0.2, relative) from every raise of the menu there. The
  first such raise is the root. With the 200 big blind `rich` menu the menu's sizes are within
  20% of each other up to the largest size below all in, so only raises outside them search:
  opens from about 5.8 to 167 big blinds (the menu opens to 2, 2.25, 2.5, 2.75, 3, 3.5, 4 and 5
  big blinds, and all in), 3-bets and 4-bets more than 1.2 times the largest size or more than
  20% under the smallest (a min-3-bet), and the same later. A raise in between is still read by
  the mapping.
- **The subgame.** The rest of the preflop from just after the root raise, in the real state
  (pot, bets and stacks), with the menu at every decision. Pluribus solved its first round from
  the start; here that would be the whole preflop tree (2,116 decisions and 1,057 flop starts at
  200 big blinds, against 130 and 65 after an open, about 16 times the work), and a solve from
  the start can give the off-menu raise no reach at all, where the answer to it is undefined. The
  opponent's range at the raise is taken as given: unsafe, as on the other streets.
- **Ranges at the root.** Every move before the root updates the ranges as on the other streets
  (the blueprint's probabilities). The root raise itself is read as the blueprint reads it,
  averaged over its draw: `f σ(lower) + (1 - f) σ(upper)` for each hand
  (`Blueprint::mapped_action_prob_for_range`), not the one side the draw picks.
- **Hands.** The 169 starting hands, which is exact before the flop: the combos of a class are
  the same up to suits, and card removal between two classes is exact through the number of
  ways they can be dealt together (`pairs[a][b] / combos[a]` combos of `b` for each combo of
  `a`). Every class gets a strategy, so the hand held is always in the solve.
- **Ends.** A fold exactly; an all-in call by the exact all-in equity of the two classes
  (`data/preflop_equity.bin`, the table of `app/solver/data/preflop_equity.npz`, every board for
  every pair of combos; `app/tests/test_preflop_equity_bin.py` checks they are the same); a flop
  start with chips behind from the preflop leaf tables, as the flop's leaves are valued: the
  opponent (or with `leaf_choice` `both`, each player) picks one of four continuations, and a
  pair of picks is worth the big blind's share of the pot by the two starting hands. A share
  scales with the real pot.
- **Placing a leaf.** The real flop start is read in the abstract game every way its line can
  be: each off-menu raise as either menu size around it, with the mapping's probability
  (`Blueprint::decision_points_mapped`). Its value is the mix of those flop starts' tables,
  weighted by those probabilities, over the readings that reach a flop start: a raise read as
  all in ends the abstract hand before the flop. So a 6 big blind open called (read as 3 big
  blinds with probability 0.47, as all in with 0.53) is valued from the 3 big blind line's flop
  alone. A leaf with no such reading is checked down (the all-in equity).
- **The flop's ranges** after a searched preflop: the ranges at the root times the last preflop
  solve's strategy at every action after the root, for both players: the searcher's as it
  played (its earlier decisions are frozen in the later solves, so the last solve holds them),
  the opponent's as that solve models it (as Pluribus did, rather than the blueprint's reading
  of a line it doesn't have). An action no live hand of that solve makes keeps the range.
- **Re-solving** as on the other streets: an opponent's action after the root that is not in
  the tree is added and the subgame solved again from the root, the searcher's decisions since
  the root frozen to what it played.
- **The solver** is the flop's Discounted CFR (alpha 1.5, beta 0, gamma 2), the same stop
  (exploitability checked at iterations 8, 12, 16, ... against `target`, 1% of the pot at the
  root, and at most `iterations`, 400), playing the average or the last iteration (`play`). Its
  test against `app/solver/pushfold.py` at 10 big blinds: the same value (to 1e-4 big blinds),
  jam and call shares (to 0.2 points) and hands.
- **The preflop leaf tables** (`<strategy file>.pfleaf`, `search leaf --start flop`) are built as
  the turn's (`leaf.rs`: the same deals, walk, prior and parts, the same job), with the flop
  starts as nodes and the two starting hands as the cell: at 200 big blinds 1,057 nodes x 169 x
  169 cells, 0.85 GB of values at 7 lanes and 1.93 GB at 16. The walk of a flop start covers the
  turn starts under it too, so a build costs at least the turn build's walks; 1.29 times on the
  test blueprint here.
- **Cost.** Measured here (4 threads, Xeon 2.1 GHz) at 200 big blinds with the `rich` menu, on
  stand-in leaf tables: after an off-menu open (390 nodes, 130 decisions, 65 flop starts) 24 ms
  an iteration on one thread with the opponent picking, 62 ms with both (9 and 20 ms on 4
  threads); to 1% in 40 to 60 iterations, 1.0 and 3.9 s on one thread. After a 3-bet 5 to 15
  ms, after a 4-bet 1 to 4 ms. At the cap of 400 iterations after an open: 10 and 25 s on one
  thread. A preflop line is solved once: preflop solves have a cache of their own (4,096), so
  the later streets' solves don't push them out.
- **What it can't change.** Two search agents, or a search agent and the blueprint, raise only
  on the menu before the flop, so neither ever triggers the other's preflop search: their
  head-to-head results are the same with it on or off. Its effect shows only against an
  opponent that raises off the menu. Kevin's checks (pre-registered in
  `docs/research/runs/phase7_preflop/README.md`, with their costs): against the blueprint it
  reproduces the Phase 7 gate's chunk 1 bit for bit, and LBR `b56_14` wins less against it
  than against the agent without it, paired, at z <= -2.5 on 20,000 hands and again on 20,000
  fresh ones; then it is switched on for the Slumbot match. A paired match (`paired.rs`, an
  option there, not run) plays the agent with and without it on the same deals and draws
  against the blueprint with its preflop raises made larger (`Rescaled`, an opponent we own).
- **Loading.** An agent loaded from a strategy file (`with_leaf_tables`, every command) with
  the option on needs `<strategy file>.pfleaf`: without it the agent refuses to load, naming
  the file, rather than play the blueprint before the flop as with the option off. An agent
  built by hand (`SearchAgent::new`, `with_preflop_leaf`) plays the blueprint there without
  the tables.

### Value networks at the flop's leaves, the harvest, the data job (Phase 9 Stage 0)

Phase 9 (`docs/research/runs/phase9/README.md`) replaces the leaf tables at the flop's depth
limit with a counterfactual value network (the `valuenet` crate). Stage 0 builds the code and
runs nothing paid; no network is trained yet. With the default settings nothing changes: every
decision is main's bit for bit (`tests/phase9.rs`, a fingerprint recorded on main).

- **The leaf source** (`Settings::leaf_source`, `--leaf-source tables|fnet|tnet` with
  `--value-net FILE`; `netleaf.rs`). `tables` is Phase 7's. With `fnet` (a network at the end
  of the flop's betting) or `tnet` (one at the start of the turn, averaged exactly over the 49
  turn cards) each leaf of the flop is `flop::Leaf::Net`: worth what the network says for both
  players' reaches there at the current iteration, as counterfactual values turned into the
  solver's units (`netleaf::value_at_leaf`). The network is asked once per player's walk, for
  every leaf at once (two batched calls an iteration). A player who doesn't reach a leaf at an
  iteration is given its range at the start of the street, so its combos' values still count
  for its regrets. There are no continuation picks with a network: the network's values stand
  for the rest of the hand. The agent takes a network with `with_value_net` (it refuses one of
  the wrong kind: `fnet` needs `flop_end`, `tnet` needs `turn`), loads no leaf tables with a
  network source, and refuses to play a network source without one. `search netfile` writes an
  untrained network (random weights) for timing before one is trained.
- **The harvest** (`harvest.rs`, `SearchAgent::with_harvest`). Each flop solve the agent runs
  keeps both players' reaches at every leaf at one iteration, drawn uniformly from those run
  (reservoir sampling, `flop::harvest_keeps`), as ReBeL samples a random iteration: a network
  at the leaves is asked at every iteration, not only with the final ranges. The draw's seed
  is the sink's seed mixed with the solve's key, so a solve keeps the same iteration on any
  thread at any time, and a solve run twice gives the same records (`take_sorted` keeps one of
  each). A leaf neither player reaches at that iteration is left out. A record (`Pbs`) holds the
  table, every action up to the leaf, the flop and both ranges, in fixed-size binary records
  with a checksum (`PSPBS01`). Harvesting changes no decision.
- **Root values** (`solve::solve_street_values`, `subgame::exploit::root_values`): a turn or
  river solve can also give each combo's value at the root for both players, the labels'
  source; and with `solve_street_values_with(.., true)` each combo's best-response value
  against the other player's solved strategy, by lbr index for every combo off the board,
  the left-out ones included (`StreetSolve::best_response`): the data job's labels for the
  hands its solves leave out (Phase 9, section 2's amendment of 30 Nov 2026).
- **The data job** (`valuedata.rs`, `search valuedata --config F --work D`, or under the
  `tools/cloud` contract when the config has a `valuedata` key): the leaf tables, the harvest
  (S against the blueprint in chunks, S's flop on one thread so a chunk is the same on any
  machine; one deal a block, `HARVEST_BLOCK`, so a chunk keeps every thread busy, where the
  arena's 32 kept a 250-deal chunk on 8 of 64), the states solved (harvested ones picked by a hash of their key, random ones with
  DeepStack's recursive ranges over a hand-strength order), the leaf tables' values for O1, the
  examples (each state's turn card, the turn solved to the target, the counterfactual values of
  every combo at the root of the turn: the solved ones', and with `solve.best_response` the
  left-out ones' best responses', marked, `PSVEX02`), a second solve of some test examples for the label
  noise, and a manifest with every file's checksum. A stop gives up the unit being run (a leaf
  part, a harvest chunk, a shard) and exits 75; nothing finished is done again. The module's
  documentation has the config, the steps and the file formats.
- **The trainer's arrays** (`netdata.rs`): `search netdata` turns a finished job's examples into
  `.npy` arrays in the network's standard naming of the suits (so `tools/valuenet` needs no
  renaming of its own), every file checked against the manifest first; `search netvalues`
  gives a network's values at flop-end states as the flop search asks for them (F's labels from
  T, averaged over the turn card); `search o1` reads the offline check O1 (each solved harvested
  test state's error of F and of every lane of the tables against the example's flop-end
  estimate).

### Rake (Phase 10, F0)

At a raked table (`Settings::rake`, the table's rake in the hand's chips, `nlhe::Rake`; `--rake`
on the command line, in big blinds, `format::Rake`) the search counts the rake at every end of
the hand after the flop, as `docs/research/runs/phase10/README.md` (section 3.2) asks: every
hand there saw the flop, so no flop no drop has nothing to say, and the player who takes the
pot pays the rake of the called pot (each half of it in a split).

- **The flop** (`flop.rs`): a fold pays the winner the pot less the rake of the called pot
  (the folder's chips matched); an all-in call and a checked-down leaf give each player its
  equity in the pot less its rake. The game is general-sum, and a solve's exploitability is
  half its NashConv (both players' best-response gains), which is the exploitability as before
  without a rake.
- **The leaf tables** (`leaf.rs`, `leaf_job.rs`): built at a rake (`BuildConfig::rake`, the
  job's `rake`), the blueprint's continuation strategies play on the abstract tree rebuilt at
  that rake (`abstract_game::GameConfig::tree_with_rake`; the blueprint's own tree when it was
  trained at it), so a table's share is the big blind's net of the rake. Each node then holds a
  second block, the expected rake's share of the pot, after its shares in the file and in
  memory: the small blind's share is 1 less the two (`search::solve::leaf_table_ip`), as the
  two players' shares no longer add up to 1. A raked file is twice the size of an unraked one,
  and its header records the rake (`Header::rake`, left out when there is none, so an
  unraked file is byte for byte as before). The job's fingerprint names the rake only when
  there is one.
- **The turn and river** go through `subgame` at the same rake (`subgame::Game::with_rake`),
  stopping on half the NashConv.
- **What is refused**: leaf tables built at another rake than the search's (none with a rake
  or a rake with none, `solve::check_table_rake`: on load, in `SearchAgent::new` and in the
  flop's solve); the preflop search and the value networks at the leaves, which have no raked
  values yet (`Settings::check_rake`); flop-start (preflop) tables built at a rake; `--rake` in
  `search bench` and `search pair`, whose hands are played without one (`runs::play_hands`
  refuses an agent that searches at a rake); a strategy file trained with an ante, as every
  table here has none, unless `--any-ante 1` (`blueprint::check_ante`); a strategy file
  trained with a rake or an ante in the plan job and the value data job, whose hands are
  played without either, before anything is written (`runs::check_plain_table`).
- **The solve records** (`SolveRecord`) keep each solve's stop, NashConv / 2
  (`exploitability`), and the raw NashConv beside it (`nash_conv`); at a raked table the solve
  summaries of LBR and the bench (`runs::solves_by_street`) give both means on every street.
- **The runs** (`runs.rs`): `head_to_head_raked` plays the match at a raked table (the arena's
  rake, the results after it, the rake paid in the report) and `lbr_run_raked` runs LBR at one
  (its winnings after the rake, its values counting it); without a rake each is the plain run
  to the bit.

Without a rake (the default) every value, file and decision is as before, bit for bit
(`tests/rake.rs` pins a hash of tables built and hands played, printed on the commit before).

**Memory at 200 big blinds** (estimated 1 Dec 2026 from Phase 7's measurements, not run): the
16-lane tables hold 22.2 GB of values in f32 and 11.1 GB in f16, and the gate run peaked at
40.3 GB with 63 blocks in play on the 128 GB c4a-highcpu-64. A raked table holds twice the
values in either precision (`tests/rake.rs` checks `value_bytes`), and each flop solve keeps
the small blind's leaf values beside the big blind's, at most 0.1 GB more a block (the size
Phase 7 gave the flop's leaf values), so at most 6.3 GB more at 63 blocks:

| Tables | Values | Search run, peak |
| --- | ---: | ---: |
| unraked, f32 | 22.2 GB | 40.3 GB (measured) |
| unraked, f16 | 11.1 GB | about 29 GB |
| raked, f32 | 44.4 GB | about 62.5 to 69 GB |
| raked, f16 | 22.2 GB | about 40 to 47 GB |

Raked f32 fits the 128 GB machine with about 59 GB to spare, so raked tables stay f32 by
default, as unraked ones; f16 is the setting it was (`--leaf-values f16`). A raked build
needs its parts: in one piece the 16-lane sums would be about 134 GB (67 GB unraked), while a
part of 256 turn starts holds at most about twice the 2.65 GB measured unraked.

### Six-max (Phase 8b, `table.rs`)

The groundwork for Mark 4, the six-max search on Mark 3 (`docs/research/runs/phase8b/README.md`,
build S1), not yet an agent:

- **A round's root** (`RoundRoot`): the seats still in at the round's start in the order they
  act (after the flop the first after the button first, so in a pot of two the first to act is
  out of position, whoever they are: between the blinds the small blind, heads-up the big blind
  as in Phase 7), the seats all in (in the pot, not acting), every seat's chips in the pot and
  behind, and the folded seats' **dead chips**, a constant in every payoff of the round.
- **The subgame by round and players** (`subgame`, the plan's 1.2): preflop the blueprint;
  two players Phase 7's search; three or more the multiway solver, its subgame ending at the
  turn's card or right after the second raise on the flop, at the river's card on a turn with
  five or six, at the end of the hand otherwise. Players all in count.
- **Ranges** (`TableRanges`, `ActionModel`, `replay`, `ranges_at`; the plan's 1.5): every
  seat's weights over the 1,326 combos. An action multiplies its actor's weights by a model's
  probabilities; the board's cards remove combos; an action no live combo explains keeps the
  range and is listed (Phase 7's rule). The model is chosen per round and seat by the caller:
  `TableBlueprint` is one (Mark 3's reading: `mapped_action_prob_for_range`), and a solve's
  average strategy or an opponent model (hook H1) will be others. Folded seats remove nothing
  from anyone's range.
- **The census** (`Census`, the plan's check P1): hands by the street reached and the players
  in when its cards came (dealt) and when someone also acted (played), and per seat f (in at
  the flop) and m (of those, three or more), also counting only hands where the seat acts
  after the flop. Census counts add, and read back from JSON.

### Preflop search at a table, pots of two (`table_preflop.rs`; ROADMAP 4.1 item 2c; off by default)

`TablePreflop` is a table blueprint (Mark 3) that searches the rest of the preflop once the pot
is down to two players after another seat's action off the menu, and plays the blueprint
everywhere else, bit for bit (and off, `settings` `None`, everywhere). Three- and four-way
preflop search (Pluribus's rule allows up to four players) is deferred
(`docs/research/runs/phase8b/s1a/OFF_MENU.md`).

- **When** (Pluribus's rule, `off_menu_by`): an action before the flop of another seat more
  than one big blind (`TablePreflopSettings::trigger_bb`) from the size of every action of the
  blueprint's menu at that real state; a raise's size is the amount it raises to, a check or
  call's the bet it matches, so a limp where the menu has no limp is one when the smallest
  open is more than a big blind above it. Folds never.
- **The root**: the later of where the pot became one of two and just after the first such
  action. The two seats are `pot_seats` (0 out of position after the flop); the folded seats'
  chips are the preflop problem's dead chips (`preflop::Problem::dead`: part of the pot at
  every end and at the root, 0 heads-up, where nothing changes). The ranges there are the
  blueprint's readings of every action before it (`mapped_action_prob_for_range`, an off-menu
  raise averaged over the mapping's draw; an action nothing explains keeps the range).
- **The solve**: `solve_preflop` on the table state with the table's menus, its flop starts
  valued from the table file's preflop leaf tables (`search leaf --start flop` on the table
  file builds them, `TableLeaves` with `Start::Flop`) as a mix over the readings
  `TableBlueprint::decision_points_mapped` gives (each off-menu raise followed both ways with
  the mapping's probabilities, as the heads-up `decision_points_mapped`). Re-solving and the
  searcher's earlier decisions fixed as in the heads-up agent. After the flop the blueprint
  plays, reading the real line as always.
- **By name**: `pfsearch:<file>` in the Python bindings (`TablePreflop::open`, which needs
  `<file>.pfleaf`), and the same name in `search lbr6` (`table_preflop::lbr6_searcher`), its options read
  as the bindings read them (`?tables=DIR&read=RULES&map=1`, `table_preflop::split_name`),
  the command's `--tables` and `--load` for those not given. The default settings either
  way.
- **Counts** (`TablePreflop::take_counts`, `table_preflop::report`): its decisions before
  the flop, those after another seat's action off the menu, those in a pot of two (the
  rest are in pots of three or more, which the blueprint plays), those played from a solve
  or by the blueprint, and the solves run. `search lbr6` adds them to its report as
  `pfsearch`, under the name as given.

### The multiway solver (`multi/`, Phase 8b)

Phase 8b's plan (`docs/research/runs/phase8b/`, section 1.4) solves a pot of three or more
players at the table with Pluribus's search: external-sampling Monte Carlo CFR with Linear
weighting, in batches so a solve is the same on any number of threads (`cfr::BatchedMccfr`,
the cfr crate's README). Pieces S3b to S3d and S3f are here: subgames that run to the end of
the hand; subgames cut by the depth rule with the leaves' continuations and rollouts; the
ladder of menus, the searcher's frozen decisions, re-solving after an off-tree action and the
ranges between rounds; and the 10 s limit's bound on a solve.

- **The tree** (`multi/tree.rs`, `MultiTree::build`): from the real state at a round's start,
  over real `nlhe` states, any menu (`abstract_game::Offers`: the blueprint's or a search menu)
  at every decision and each real off-menu action at the decision where it was made (an
  `Extra`, as Phase 7's). Where a card comes there is a chance node with one child (the betting
  doesn't depend on the card); a hand that ends at a showdown before the river passes through a
  chance node for each card still to come. An ending keeps what every seat had put in and who
  had not folded, and pays as `nlhe` pays without a rake (side pots and odd chips,
  `abstract_game::winnings`; the six-max game has no rake yet): a seat's payoff is what it
  takes from the pots less what it put in after the root, so the payoffs add up to the pot at
  the root (dead chips included). `decisions()` counts decision points, the ladder's measure.
- **The game** (`multi/game.rs`, a `cfr::Game`): the root is a chance node that deals every
  holder's hand at once from the ranges (hands under the prune share of a range's largest
  weight left out, as Phase 7's 0.001): one after another, and from the start again whenever a
  hand shares a card with one before it, which is exactly the ranges' joint distribution. The
  outcome is a 32-bit seed for the draw. A later chance node deals one card from the rest of
  the deck. An information set is the node and the exact hand (one of 1,326) in the root's
  round, and the node, the cards dealt since the root and the hand's number after it
  (`LaterHands`: `ExactHands`, or `BucketHands` for the blueprint's buckets, Pluribus's way).
  The players are the seats that decide somewhere; a seat all in at the root holds a hand and
  is paid, but has no information sets.
- **Exact values and NashConv** (`multi/exact.rs`, `exact`): on a subgame that starts on the
  turn or the river and is played to the end of the hand, with two or three holders, each
  player's value under a profile and the value of its best response against the others', by
  a walk with every holder's reach over its hands.
  What a seat wins at a showdown depends only on how its hand compares with each other
  contender's (lower, equal, higher), so at an end of the hand the others' hands are summed by
  class from one rank-sorted sweep, with the hands that share a card taken out by inclusion and
  exclusion over the 52 cards (O(45 n) a hand for three holders). This is the check Q2's
  NashConv; with two holders it is `subgame`'s exploitability measure exactly (NashConv is
  twice it). From the turn, the walk below a chance node runs once for each river card (on
  every thread, `exact_on` to choose: the same numbers on any number), each counting
  1/(48 - 2h) for h holders as the game deals it, and the river's decisions read the policy's
  strategy for the information set the solver learns in (`MultiPolicy::later_probs`: the card
  and the hand's `LaterHands` number; `MultiSolve::average_policy` gives it). The profile's
  values and the best responses come from one walk, since the others play the same in both.
  A subgame from the turn with leaves at the river's card (lever (2) of the 10 s limit) has
  its own walk, `exact_limited`: at a leaf each seat able to act picks a continuation from its
  own hand, then every river card and every action of the rollouts' strategy (`LeafRest`,
  built once from the strategy the rollouts play, `StrategyRollout`'s), biased by each seat's
  continuation; the best response picks the continuation worth the most. NashConv in the
  depth-limited game, the rollouts averaged out, not in the game played to the end of the
  hand.

Convergence on a river (`examples/multi_river.rs`: random ranges, bets of half and the whole
pot, all-in raises; NashConv as a share of the pot, the median of seeds 1 to 3; batch 64,
linear throughout, no pruning):

| Players, hands a range, decision points | 25,600 | 102,400 | 409,600 | 1,638,400 | 6,553,600 |
| --- | --- | --- | --- | --- | --- |
| 2, 80, 10 | 0.118 | 0.050 | 0.021 | 0.011 | 0.0050 |
| 3, 50, 63 | 0.685 | 0.161 | 0.054 | 0.016 | 0.0085 |

Three players' 1.6M iterations take about 5 s on one thread, the four exact walks included.
From 409,600 on, four times the iterations cut NashConv by 1.9 to 3.4. The batch size changes
nothing there (batches of 1, 8, 64 and 256 within the seeds' spread at 1.6M, seed 1, three
players: 0.020, 0.019, 0.023, 0.018); no Linear weighting is far worse (1.68 at 25,600, 0.047
at 1.6M); larger ranges converge more slowly (three players at 1.6M: 20 hands 0.008, 50 hands
0.023, 150 hands 0.035). Q2's bar (under 2% of the pot by 1M iterations, median) is not quite
reached at 1M by three 50-hand ranges (0.029 in the test below; the table's median passes 0.02
between 409,600 and 1.6M), so real ranges on the plan's menus may need more iterations; the dry
run (S10) measures it on the answer-key spots.

**Leaves** (S3c: `DepthRule` in `multi/tree.rs`, `multi/rollout.rs`). The plan's depth rule
(`DepthRule::for_round`): a subgame from the flop stops where the turn's card would come or
right after the flop's second bet or raise, whichever comes first; one from the turn with five
or six players stops at the river's card; any other runs to the end of the hand. A card dealt
to an all-in runout is not a stop. At a leaf, each seat that hasn't folded and has chips left
(and decides somewhere in the subgame) picks one of four continuations: the strategy as it is,
or biased toward folding, checking or calling, or betting and raising, that kind's
probabilities times 5 and renormalized, as Phase 7's leaves bias the blueprint (Modicum's four,
which Pluribus uses too). The seats pick in seat order, but each pick's information set is the
leaf, the seat and its own hand only, so no seat sees another's pick: the picks are
simultaneous, as Pluribus's are. Then a chance node draws a seed for one rollout: the rest of
the board from the cards left (the board and every holder's hand out), made-up cards for the
seats that folded before the root, the leaf's real line dealt those cards
(`nlhe::State::with_deal`), and the hand played to the end by a `Rollout`, each seat through
its continuation. `StrategyRollout` plays an `lbr::Strategy` (Mark 3 at the table, which maps
the real line to its own tree as it does when it plays). A rollout pays as `nlhe` pays, from
the root as an ending does. A subgame with leaves and no rollout is refused.

The rollouts' check (Q3 at a small size, `tests/multi_leaves.rs`): on a three-way turn of a
four-seat table blueprint, at each of 19 leaves at the river's card, two random sets of picks,
2,000 rollouts each against the exact expectation (every river card and every action of the
biased strategy): 90 of 90 seat values within 3 standard errors, the largest gap 2.50. The full
Q3 (200 leaves, 10,000 rollouts each) is the dry run's (S10).

**The ladder** (S3d: `multi/ladder.rs`, `ladder`, `choose`; the plan's 1.4). Each round has a
fixed ladder of search menus, widest first; a list gives the sizes of the round's first bet,
its first raise and so on, as shares of the pot after calling, and past the list only all in:

| Round | Rungs, widest first |
| --- | --- |
| Flop | F1: 0.33, 0.5, 1, all in / 0.75, all in |
| Turn | T1: turn 0.33, 0.66, 1, all in / 0.75, all in / all in, river 0.75, all in / all in; T2: turn 0.33, 0.66, 1, all in / all in, river as T1; T3: turn 0.66, all in / all in, river as T1; T4: turn as T3, river all in only |
| River | R1: 0.33, 0.66, 1, all in / 0.75, all in / all in; R2: 0.66, 1, all in / all in; R3: 0.66, all in / all in |

`choose` takes the widest rung whose tree on the real state (with the round's off-menu actions
and the depth rule's leaves) has at most 2,000 decision points (`MAX_DECISIONS`;
`MultiTree::build_capped` stops building a rung once it passes the cap), else the narrowest
(`fits` false). A round keeps that rung when it is solved again. The engine counts the plan's
subgames (`docs/research/runs/phase8b/subgame_sizes.txt`) exactly: the flop's F1 (39, 116, 305
and 750 decision points for 3 to 6 players), the turn to the river's card on every rung (three
players 300, 102, 42 and 42; four 1,856, 488, 184 and 184; five 6,880, 2,030, 730 and 730, with
the plan's leaves too) and the river (three 168, 72 and 42; four 688, 336 and 184; five 2,030,
1,380 and 730; six 7,788, 5,256 and 2,724). A turn subgame to the end of the hand is smaller
than the plan's count, which gave every river a whole river tree at three times the turn's pot:
on the real tree a river after turn bets has fewer players or fewer chips behind. After a flop
bet of 4 big blinds called by all, three players' T1 has 1,260 decision points (the plan's
4,122) and four players' T3 1,704 (the plan's 5,520), so the rule picks T1 for three players
and T3 for four, a rung wider than the plan expected (T2 and T4). Five players on the turn get
T3 (730; T2 is 2,030), and the rivers R1, R1, R2 and, for six, R3 though it doesn't fit
(2,724), all as the plan.

**Frozen decisions** (`Frozen` in `multi/game.rs`, `MultiSpot::frozen`; the plan's 1.5 and
1.6). The searcher's decisions earlier in the round are frozen in later solves to the strategy
it played them with, for every hand: a `Frozen` is the decision's path from the root, its
actions, and a probability for each action and each of the 1,326 hands (`MultiSolve::freeze`
makes one from a solve). In the game a frozen decision is a chance node that draws the action
from the acting hand's row, so nobody learns there. Inside each of the actor's later
information sets this only scales its regrets by one constant (the frozen probability of its
own line), which regret matching ignores, and the average strategy is weighted by the actor's
own reach as it should be. `MultiSolve::strategy` gives the frozen row at a frozen decision,
and the exact walk follows it there with no best response (the seat played it already). A
frozen decision must be the tree's, have a probability for each action and hand and be frozen
once; an action the decision doesn't have may be listed only with probability 0 everywhere.
A hand whose row is all zero draws uniformly (it has no weight in the range).

**Re-solving** (`extras_for`, the plan's 1.6). A real action within `street::tolerance` of one
in the round's tree (1% of the pot after calling, at least 2 chips) reuses the solve
(`MultiTree::walk`). An action that isn't in the tree is added where it was made (`extras_for`
returns the round's extras with it, Phase 7's way), and the round is solved again from its
start with the same menus and the searcher's decisions so far frozen (`freeze` on the last
solve's nodes): the searcher's strategy at those decisions stays what it was, bit for bit.

**Ranges between rounds** (`MultiSolve::ranges_after`, the plan's 1.5). The next round's root
ranges are the current root's times the last solve's strategy (frozen or average) at each
action taken in the round, for every seat; a range that would have no weight left is kept as
it was. The walk covers the root's round only: an action past a leaf or a card is `Err(k)`.

**The limit** (S3f: `MultiBound`, `MultiSolve::run_bounded`; the plan's 2.3, Kevin's 10 s a
decision). A bounded run does whole batches until its iterations are done or one of two
stops comes first, checked between batches while the threads wait
(`cfr::BatchedMccfr::run_batches_while`):

- **The work cap** (`work`): no batch starts once the run's work has reached it. The work
  (`MultiSolve::work`) is the states the solver's walks visited (`cfr`'s nodes touched) plus
  the states the rollouts walked (`Rollout::play_counted`: for `StrategyRollout` each decision
  it asked the strategy about and the end; one a rollout for a rollout that doesn't count).
  It is counted, not timed, so a capped run is the same to the bit on any number of threads
  and any machine, and stops at the first batch that reaches the cap.
- **The clock guard** (`deadline`): no batch starts unless three batches at the run's mean
  pace so far end before the deadline (the two-player solves' rule, S4c), and none after it.
  This one depends on the machine; the plan uses it only where a decision has the threads to
  itself.
- **The minimum** (`min_iterations`, 4,096 for a multiway solve): `MultiRun::playable` is
  false for a run the cap or the clock stopped under it, and Mark 3 then plays the decision.
  A run that did its iterations is playable whatever the minimum: its budget is the caller's.

`MultiRun` reports the iterations reached, the run's work, the stop (`Done`, `Work` or
`Clock`) and the seconds. A run nothing stops is `MultiSolve::run`'s to the bit.

### Mark 4's agent, `search6` (Phase 8b, `six.rs`)

`Search6` is Mark 4 (the plan's builds S4 and S4b) on Mark 3, a `TableBlueprint`. S4a searches
pots of two only (the plan's variant V1, the gate's setting until C1 sets the multiway budgets);
S4b adds the multiway solver in pots of three or more, a setting (`Multiway::Search`).

- **Before the flop** Mark 3 plays, with its mapping of off-menu raises and limps (the plan's
  1.1).
- **After the flop** each round is played by the players in the pot at its start
  (`table::subgame`, 1.2). A pot of two is searched with Phase 7's search as its gate agent ran
  it (`SixSettings::gate`: both players choosing at the flop's leaves, the average played, 400,
  300 and 1,000 iterations, prune 0.001, f32), on the table's pot as S2 solves it
  (`solve_street_with` with Mark 3's menus and the leaf tables of its two-player turn starts).
  In a pot of three or more Mark 3 plays (`Multiway::Blueprint`), or the multiway solver
  searches it (`Multiway::Search`, below).
- **Ranges** (1.3 and 1.5, `Search6::round_ranges`): every seat's 1,326 weights at each
  round's start, through `table::TableRanges::update`. Every action is read by Mark 3 (exactly
  on its menu, an off-menu one by its mapping averaged over the draw) before the flop and in
  the rounds Mark 3 plays, and so is the opponent's in a pot of two. The searcher's own actions
  in a pot of two are read by the solve it played them from, so its hand stays in its range.
  In a searched multiway round every seat's actions are read by the searcher's last solve
  there (Pluribus's rule, 1.5): the others' by its average, the searcher's own by what it
  played, as far as the solve's tree goes (past the flop's leaves, and from a decision Mark 3
  played, Mark 3 reads them).
- **Re-solving**, as Phase 7's agent: one solve a round, reused while every action is in its
  tree; an off-tree action is added where it was made and the round solved again from its
  start, the searcher's earlier decisions frozen to the strategy it played them with.
- **Loading** (`Search6::open`): Mark 3's strategy file, its bucket tables, and the leaf tables
  of its two-player turn starts (`<file>.leaf` or a file named, built by `search leaf` from the
  same file). Without the leaf tables it refuses to load, as it does a preflop search setting
  (S11's, off in Mark 4). It takes Mark 3's read rules (`blueprint::ReadRules`, ROADMAP 4.1
  item 2): R0 for S1b.0 is the purified Mark 3 with `never-all-in` (Kevin, 3 Dec), and the
  rules then hold in Mark 3's play before the flop and in multiway pots, in every range read
  through it, and so in the ranges a pot of two is solved with.
- Every solve is cached by the public state (every seat's stack, the blinds, the ante, the
  button, the board and the betting) and the searcher's seat, so a match repeats exactly.
  Seated in the arena with `play::strategy_agent`, it reports the probabilities each action
  was drawn from, so AIVAT takes out the luck of its own choices; it gives no answers
  elsewhere (each would be a search).
- **The 10 s limit** (S4c; Kevin's decision 9, the plan's 2.3; `SixSettings::limit`, a
  `Limit`). Each solve of a pot of two can be bounded by:
  - a work cap by street (flop, turn, river): work is iterations times solver nodes times
    both players' live combos (Phase 7's cost model, `StreetSolve::work`). The cap becomes an
    iteration cap before the solve starts, so a capped match still repeats exactly;
  - a clock guard counted from the moment the decision is asked (`Strategy::action_probs`):
    no iteration starts that, by the mean so far, wouldn't leave room for one more and the
    last check (`flop::solve_until`, `subgame`'s time budget). For the bench, the replays
    and an app, never for matches;
  - a minimum (32 iterations): a solve the cap or the clock leaves short of it isn't
    played. Mark 3 plays the decision and the rest of the round, and the searcher's range
    follows Mark 3 there. A solve that reaches its target sooner is played.

  One solve a decision at most: a round's solves and fallbacks are cached. `take_counts`
  gives the decisions, those searched, those played from a solve the cap or the clock cut,
  the fallbacks, the hands pruned from a solve, the failed solves, the heaviest
  decision's work, and the solves run (`solves`, re-solves and solves a bound stopped
  included, each counted where it runs, whatever asked for it: a decision, a range query
  such as LBR6's, a plan). A round is solved once for the searcher in its seat, whatever its
  hand, and the solve reused at each of its decisions in the round. LBR6's questions still
  run solves of their own: on the lab R0 with candidate (b)'s settings, at `wide-t`, about 21
  a deal (six hands) against 38 decisions (3 Dec 2026). `Limit::default()` bounds nothing (S4a's agent, bit for bit); the caps
  come from C1's calibration (P3a). The multiway solves have their own caps and minimum
  (`MultiSix`, below) under the same clock.
- **Multiway search** (S4b; the plan's 1.2, 1.4, 1.6 and 1.7; `Multiway::Search(MultiSix)`).
  A round with three or more players at its start is solved from its start by `multi`'s
  batched Linear MCCFR, with the depth rule of 1.2 (the flop to the turn's card or right after
  the second raise, its leaves played out by Mark 3's rollouts; a turn of three or four to the
  end of the hand; a turn of five or six to the river's card; the river to the end), the
  widest rung of the ladder with at most 2,000 decision points (chosen at the round's first
  solve on the tree without off-tree actions, and kept by its re-solves), the searcher's exact
  hand in the round and Mark 3's buckets after it, and hands under 0.1% of a range's largest
  weight never dealt. Re-solving is Phase 7's (an off-tree action added where it was made, the
  searcher's decisions frozen to what it played). Each solve runs its street's iterations
  with a seed made from its public state, so a match repeats on any number of threads; under
  a work cap or the clock, one that stops under its minimum (4,096) leaves the round to Mark
  3. Mark 3 also plays a decision past the flop's second raise (beyond the round's leaves),
  and a hand the solve never dealt to the decision (its information set unmet: few
  iterations for a wide range). The rollouts don't count as Mark 3's decisions
  (`TableBlueprint::action_probs_uncounted`). `MultiSix::plan()`:

  | Field | The plan's | Here |
  | --- | --- | --- |
  | `iterations` (flop, turn, river) | P2's budgets, set in C1 | 262,144 each (P3a's uncapped budget), a placeholder |
  | `play` | `Average` (1.7) | `Final` is V2, reported (3.3) |
  | `turn_leaf` | off: turns of three or four to the end of the hand | on is trade-off T5 (to Kevin): to the river's card |
  | `work` (flop, turn, river) | P3a's caps, set in C1 | none |
  | `min_iterations` | 4,096 | 4,096 |
  | `batch`, `threads`, `prune` | 64, 16 in the bench, 0.001 | 64, 1, 0.001 (the answer is the same on any threads) |
  | `focus`, `keys` | the multiway fix's (below), off | off, `RootKeys::Exact` |

  `take_counts` adds the decisions played from a multiway solve (`multiway`, among those
  searched), those whose information set the solve never met (`unmet`) and those past the
  flop's leaves (`past_leaf`), and `row_updates`: the multiway decisions a solve was asked to
  play (played or unmet) by the regret updates of the row asked, in diagnostic (c)'s D6
  classes (0, 1 to 2, 3 to 9, 10 to 49, 50 or more; the solves count them, which changes
  nothing). Not built yet: multiway records for the timing report (S7).

- **The multiway fix** (option (c2) of diagnostic (c), PR #261;
  `docs/research/runs/s1b/multiway_fix/DESIGN.md`), two switches, off by default (every name
  so far plays as before, to the bit: `tests/multi_focus.rs` holds a solve and matches with
  `multi=average` and `multi=off` to hashes made by the code before it). Without them the row
  the searcher plays at a multiway decision is its exact hand's, which learns only in the
  traversals that deal it that hand: about one in 1,000 (a median of 3 regret updates in
  6,976 flop iterations, D6).
  - `MultiSix::focus` (`mfocus=on`; `MultiFix::focus`, `MultiGame::with_focus`): each
    iteration of a solve gets one more traversal, the searcher's, dealt its real hand (the
    others from their ranges given its cards), in which only that hand's rows of the root's
    round learn (`cfr`'s focus): an importance-weighted extra estimate of the same regrets and
    average, so the same targets, many more updates. The solve then depends on the hand: it is
    cached with it, and so are the ranges and solves of later rounds that read it
    (`Search6::focus_hand`). A range question (`action_prob_for_range`) asks each hand's own
    solves, exactly what the agent plays (A6); that costs a multiway solve for each hand asked
    at a focused round, so LBR6 against it is expensive (DESIGN 4). Not with `adapt=on`.
  - `MultiSix::keys` (`mkeys=bucket`; `RootKeys::Bucket`, `MultiGame::with_bucket_keys`): in
    the root's round every hand but the focused one is known by Mark 3's bucket on the board,
    so the solve's model of the others (and of the searcher's other hands) pools a bucket's
    combos; the focused hand keeps its exact row. Alone it is (c4), not run.
  - S_fix is `mfocus=on&mkeys=bucket`. Cost: one more traversal an iteration, a solve about
    (P + 1) / P as long (1.33 with three, 1.25 with four).

### A known bad version: the quick thinking step (`think.rs`)

`think:FILE[?tables=DIR][&read=RULES][&map=1][&n=50][&heat=1]` is the audit's thinking step (X28), kept
only so that the exam can show that it refuses it (`engine/crates/exam/README.md`). After the flop it takes
everybody for a copy of its own file and plays each move out 50 times. It wins from copies of its
file and not from strong files that sort cards differently.

### Mark 4 by name (Phase 8b, S5, `seat6.rs`)

`search6:FILE[?OPTIONS]` names the searcher on the table strategy file FILE, wherever an agent
is named: `search table-match` (beside table strategy files), `search lbr6` (`--against`,
`--play`), `search table-latency` (the latency harness), the Python bindings (`run_match`, `Strategy`) and so `tools/compare.py` and
`tools/simulate.py`. The options come in any order, each at most once, joined by `&` (never a
comma, which separates the agents of a list):

| Option | What it sets | Default |
| --- | --- | --- |
| `tables=DIR` | the file's bucket tables | the command's `--tables`, else the folder the file names |
| `leaf=FILE` | the leaf tables of its two-player turn starts (16 lanes: both choose) | `FILE.leaf` (must be there) |
| `read=RULES` | Mark 3's read rules (`blueprint::ReadRules`); R0 is `read=never-all-in` | none |
| `map=1` or `0` | map the strategy file and the leaf tables, or read them | the command's `--map`, else read |
| `iters=F/T/R` | the iteration caps of a flop, a turn and a river solve | the gate's, 400/300/1000 |
| `work=F/T/R` | the limit's work caps by street, each a number or `none` | none |
| `min=N` | the limit's minimum iterations | 32 |
| `leaf-choice=both` or `opponent` | who picks a continuation at the flop's leaves of a pot of two: both players (as Pluribus; 16-lane tables) or the searcher's opponent only (as Modicum; 7 lanes are enough, and 16-lane tables hold those 7 bit for bit) | `both`, the gate's |
| `leaf-values=f32` or `f16` | how the leaf tables hold their values: as the file holds them, or rounded to 16-bit floats when read (half the memory) | `f32`, the gate's |
| `multi=off`, `average` or `final` | pots of three or more: Mark 3 (V1), or the multiway search playing its average (the plan's) or its final iteration (V2) | `off` |
| `miters=F/T/R` | the multiway solves' iterations by street | 262,144 each (a placeholder until C1) |
| `mwork=F/T/R` | their work caps, each a number or `none` | none |
| `mmin=N` | the fewest iterations a capped multiway solve must reach | 4,096 |
| `mturn=end` or `river` | where a turn of three or four ends (`river`: trade-off T5) | `end` |
| `mthreads=N` | threads a multiway solve (the same answer on any number) | 1 |
| `mfocus=off` or `on` | the multiway fix's focus: each multiway solve also trains the searcher's real hand in a traversal of its own (`MultiSix::focus`, above); refused with `adapt=on` | `off` |
| `mkeys=exact` or `bucket` | how a multiway solve's root round knows the hands: exactly, or by Mark 3's bucket except the focused hand (`MultiSix::keys`); S_fix is `mfocus=on&mkeys=bucket` | `exact` |
| `mcache=N` | the multiway rounds the agent's cache keeps, first in, first out (at least 8; `Search6::with_multi_cache`). A round's solve is kept for its re-solves, about 7 MB at k10, so the default can reach about 7 GB a process over a long run (To do, below); a smaller cache solves a dropped round again from the same inputs: the same play bit for bit (`tests/six_multi.rs`), only slower when a round is asked for again. Not in the label, like `map` and `mthreads` | 1,024 |
| `preflop=off` or `two` | before the flop: Mark 3, or the table's preflop search of pots of two (`Search6::with_preflop`, `TablePreflopSettings::default()`, as `pfsearch:` plays; S1b's S_pf). Needs `FILE.pfleaf` (`search leaf --start flop`) | `off` |

The `m` options need `multi=average` or `multi=final`. Every other setting is
`SixSettings::gate`'s; the clock guard isn't offered (a match must repeat). Reports name it
`search6:` and the file's name, with the options that change the play (`read`, `iters`, `work`,
`min`, `leaf-choice`, `leaf-values`, `multi`, `miters`, `mwork`, `mmin`, `mturn`, `mfocus`,
`mkeys`, `preflop`) in that order, no directories. With the multiway search on, the report has
`row_updates` flat as `multiway_rows_0`, `_1_2`, `_3_9`, `_10_49` and `_50_plus`.

With `preflop=two` (`runs/s1b/b_lab/PREREG_PF.md`) every decision before the flop is the table
preflop search's (`table_preflop.rs`, above), bit for bit: Mark 3 except in a pot of two after
another seat's action off the menu by more than a big blind. From the flop on it is the
searcher, except that its own preflop actions are read by what it played (a decision the
search played by the solve's strategy, Mark 3's for a hand the solve left out), so its flop
search starts from the range it has; everyone else's are read by Mark 3, as without the option.
At a seat whose preflop decisions the search never played it is the searcher without the
option, bit for bit (`tests/six_preflop.rs`). Seated among copies of its own file (the arena's
R at the other seats) it never searches before the flop: every action there is on the menu. Its
counts are added to the searcher's, flat, so `tools/shards.py` adds them: `preflop_decisions`,
`preflop_off_menu`, `preflop_two`, `preflop_searched`, `preflop_fallback`, `preflop_solves`
(`PreflopCounts`); without the option the report has none of them. `search lbr6` also keeps the
preflop search's solve records and adds their times to its report, `preflop_solve_ms` (a list in
ms, clock times; `tools/shards.py` joins the shards' lists): S_pf's speed before the flop, which
`table-latency`'s sets, recorded by blueprints on the menu, never reach. In `search table-match` it is
seated with `play::strategy_agent` (it reports what it drew from, so AIVAT corrects its own
choices), one agent for every place its name has, and the line's `other_seats` gives its counts
(`take_counts`) with Mark 3's decisions and off-tree share. After `search lbr6`, each
`search6:` opponent's counts are added to the `--out` report under `search6` (printed to
stderr without one). `blueprint table-match` and `lbr6` are the same commands without it
(`blueprint::table_match`, `lbr6::cli`).

`search table-latency record|run|hardest` is `blueprint latency` (`blueprint::latency`; the
arena's README, "Latency") where an agent may also be a `search6:` name
(`seat6::latency_seat`), timing Mark 4 one decision at a time on a recorded set of six-max
decisions:

- `--threads T` (1 by default): its solves' threads (a pot of two's turn solves and the
  multiway solves; a name's own `mthreads=` is refused) and the size of rayon's pool, which a
  pot of two's flop solves use;
- `--clock-ms N`: its clock guard at N ms in `run` (off by default; refused in `record`,
  whose set must repeat);
- `run`'s report gives its counts under `seats` (by its name for reports, with the threads
  and the clock), beside the harness's times by street and pot type and its fallbacks by
  cause;
- `--x-ids ID,...`: for an `adapt=on` name (L3's X, frozen only), the book id it reads at each
  seat ("X by name", below).

```bash
search table-latency record --agents 'blueprint:F?read=never-all-in,...' --deals 100 --seed 1 --out set.json
search table-latency run --agent 'search6:F?read=never-all-in&multi=average' \
    --fallback 'blueprint:F?read=never-all-in' --sets set.json --threads 1 --out report.json --ms-out ms.json
```

On the k10 six-max lab file of the S1a screen (4 cores here): its leaf tables at 20,000 deals a
leaf took 5.5 minutes (295 MB); R0's searcher at one seat and R0 at five, at the gate's
iterations, played 60 hands (10 deals, one block of the arena, so on one thread) in 45 s, 23
of its 88 decisions searched, none cut, every decision corrected by AIVAT (2.1 GB at the peak).

### The census (`census.rs`; ROADMAP 4.2 and 4.5, (b)'s cost)

`search census --strategy FILE[?read=RULES] --deals 20000 --seed 1 --threads 0 --tables DIR
--map on|off --out FILE` plays one table strategy file in every seat at blueprint speed. It
counts every finished hand:
- `Census` (above): the shares of hands whose flop, turn and river were dealt and played, by
  players in, and f and m of the cost model;
- `Decisions`: the decisions by round and by the players in at the round's start, which is how
  a searcher solves a round.

The counts come from `CensusScorer`, which records each hand and scores it as all-in equity, so
the match is the arena's own (`tests/census.rs` checks the report is unchanged). The line gives
each count a hand and a seat-hand, the postflop and multiway decisions a hand, the speed, the
peak memory and the file's off-tree share.

On the lab R0 (k10, 2 threads, `docs/research/runs/s1b/b_lab/census/lab_r0.json`), 200,000
deals ran in 4.1 s at 0.79 GB: f 0.166, m 0.118, 0.234 multiway decisions a hand after the
flop. Mark 3's census is a brief for Kevin's Mac (`docs/research/runs/s1b/b_lab/CENSUS_MAC.md`).

### Is a searcher any good (`quality/`)

`search quality --agent NAME [--tables DIR] [--threads T] [--out FILE]` prints one page about a
`search6:` name, with a bar beside each figure. It plays no match, so there is no luck of the cards in
it. The bars and the seeds are `docs/research/runs/search_next/PLAN.md`'s; the results are in that
folder. Two names joined by a comma get the same spots and hands, and the second page says how it
compares with the first.

- **A, what the played move gives up** (`quality/spots.rs`). Real spots at the start of a round, from
  hands at the seven tuning tables and among copies of the file. The searcher's play for the round is
  scored against a best reply to a converged solve of the same spot, from the ranges the searcher
  itself starts from. Pots of two: the same solver, run on until it is within 0.1% of the pot (river)
  or 0.25% (turn, flop). Rivers of three: `quality/vector.rs`, a solver that updates every hand at
  once. The bar: less than the plain file gives up, by 2 standard errors, and at most 5% of the pot.
  The same solver judges rivers of four, only when they are named (`--kinds river4`). There is no cheap reference for rivers of
  five or more and for turns and flops of three or more, and the page says so. `--passes N` lets that solver learn longer than its 128 passes.
- **B, how well it guesses the others' cards** (`quality/reading.rs`). The weight on the real hand
  against a blind guess, in bits, at the start of the flop, the turn and the river.
- **C, thin rows and all-ins** (`quality/decisions.rs`). Over its own decisions: the share of rows with
  under 50 updates (also by the number of players), and how often it goes all in, against the file.

`--checks`, `--kinds`, `--spots`, `--hands F/T/R` and `--decisions` choose what to check and how much of
it. `--table NAME` takes check A's spots from one table, every one its hands have from the first deal on, so that a street's
gain can be counted a hand. Under 10 spots or hands, or 50 decisions, the page says "not judged". The checks call the functions
that the play calls (`Search6::start_ranges_for`, `solve_two`, `solve_multi`), so they can't test a
different searcher by mistake, and they change nothing in how it plays.

### The four repairs of pots of three (`docs/research/runs/search_next/PLAN.md`, step 6.2)

Each is one setting in a searcher's name and off unless named. With none of them a searcher plays as
before, to the bit.

- **More work on rivers of three**: `miters=FLOP/TURN/RIVER`, which was there.
- **A share of blind guess in the reading of opponents**: `blind=0.2`. At the start of a searched round
  every opponent's range is mixed with that share of a flat one (`Search6::start_ranges_for`). What is
  carried from round to round stays the betting's. Small weights are cut before the mixing, and the
  solve then cuts nothing.
- **A share that grows**: `blind=grow:START:WEIGHT` (`grow.rs`). Each opponent is seen as one who, hand
  by hand, plays like the file or plays blindly. The share is the chance of the second, from how
  likely the file is to do what the player did, and it is learned over a session. Seated in a session
  (`agents::KnowingPlayer`) the searcher keeps a note on every player. Asked as a plain strategy, by an
  attacker for example, it meets everybody for the first time.
- **Turns of three cut at the river card**: `mturn=river`, which was there. `search turn-judge --agent
  NAME` is its judge (`quality/turns.rs`): real turns with a sample of hands, solved for every hand at
  once over all rivers, against the searcher's turn solved to the end and cut at the river card.

Limps need no repair of their own when the file's tree has them: check B counts how many limps the file
still reads as raises.

### For lab matches: which hands are searched, whose leaf tables, how much is kept

Four more settings in a searcher's name (`docs/research/runs/search_next/MATCH.md`, `old_tables/PLAN.md`). All are off unless named.

- `flops=big` or `flops=two`: only hands whose flop three or more players, or just two, see are searched. The file plays the
  rest. When two searchers differ in big pots alone, `flops=big` in both leaves the difference between them the same to
  the last digit, and a match costs an eighth to a third. It doesn't go with `adapt=on`.
- `streets=river`, `streets=flop+river` and so on: only these streets are searched. The file plays the others and reads everybody
  there. Without the flop no leaf tables are needed. `docs/research/runs/search_next/streets/` asks what each street brings.
- `leaf-of=FILE`: the leaf tables are FILE's, not the strategy's own. Refused unless both files have the same tree and card
  tables. Without it, tables of another file are refused as before.
- `cache=N`: how many solves of pots of two are kept (at least 8; 1,024 without it). It bounds memory and never changes play.

### Search over any strategy (`over.rs`)

`over:streets=river&blind=0.2@NAME` searches the river (or `turn+river`, or `flop+turn+river` with `live=`) of pots of two on top of any agent that can say its chances: our
own files, and a file of another program once it has a reader. It asks two things of it, how it plays a hand and how
likely it makes a move with each hand, and it needs no tree, no card groups and no leaf tables.

- **On our own files it is `search6:` with the same streets, to the last digit** (`tests/quality.rs`,
  `search_over_a_strategy_plays_as_the_files_own_searcher_does`). Use `search6:` there: it does more.
- **A bet that the strategy never makes** is read as a mix of its two nearest raises (`over::nearest`), or by a reading of its own
  (`Over::read_by`), which our files bring.
- Options: `streets=` (needed), `iters=T/R` or `F/T/R`, `stop=SHARE` or `FLOP/TURN` (a solve stops when a perfect opponent wins less than this share of the pot), `blind-turn=` and `blind-river=` (another share for that street's solves, beside `blind=SHARE`), `blind=SHARE` or `X/Y` (Y after an
  odd size), `menu=NAME` (the bets of a solve; `six-lean` if the strategy isn't a file of ours), `live=` and `live-turn=` (above).
- `told=NAME` reads the others' moves by NAME's own chances instead of the file's, with no blind share: what search would win if it knew who sits there. Only for measuring what the guess costs.
- Near the file (`docs/research/runs/anchored/README.md`; off unless named): `known=0.01` on any searched street doesn't play a move that the
  file makes less than 1 time in 100 with the hand, and gives its share to the hand's other moves. With `only=raises` that holds for bets and raises
  alone, with `only=rest` for checks, calls and folds alone; `at=lead+checked` only at these spots (`over.rs` names them all); `upto=0.05` leaves a rare move up to 5% of the hand's play. With `unless=odd` the rule rests
  once somebody else has raised in this hand by a size that the file doesn't make there (`docs/research/runs/adapting/README.md`; tested
  at the exam's tables on 28 December 2026 and not taken, `x/README.md` there). On the river alone also `step=HEAT` (the file's
  mix times e^(value / heat)) and `anchor=HEAT` (a solve that pays for leaving the file), both in `anchor.rs`, with `floor=SHARE`.
- On the river (or, with `lean-streets=`, the flop and the turn) also `lean=SHARE`, `lean-on=FILE?tables=CARDS` once for each file (`lean.rs`, off unless named): a solve in which the
  other player, with this chance, holds and plays what these files and ours would on average, and else plays as is worst for us.
  `docs/research/runs/lean_on_several/README.md`.
- `search lbr6` reads it, one solve for all hands. The exam seats it by name (`arena/agents.json`).
- Not in it: pots of three or more, the growing blind share, a clock. The flop only on our own files and the outside bot's, whose leaf values `live.rs` can work out (`streets=flop+turn+river&live=...`).

### Empty chairs (`chairs.rs`)

A strategy file only follows hands with as many players as it was trained with. With fewer it was lost from the first card
and checked or called with everything, and so was all that stands on it. Now every agent and strategy that is opened by its name
(`agents::agent`, `agents::strategy`) is shown a hand of three to five players as one of its own table in which the empty chairs
have folded first (`nlhe::Chairs`; for a player at the table `arena::filled`). A full table isn't touched. Two players aren't
laid out, nor is a table with an ante. What a program opens another way (`council_named`, `both_named`, `over_reader`) sees the
table as it is. `docs/research/runs/empty_chair/README.md` has the figures.

### L3's X, opponent adaptation (`adapt.rs`)

`Adapt` (X, ROADMAP 5.8, `docs/research/runs/l3/DESIGN.md`) wraps a `Search6` (S) and an
opponent book (`oppmodel::Book`). Before the flop, in rounds of three or more and against an
opponent without a profile it is S, unchanged. In a searched pot of two after the flop against
an opponent j with a profile it runs its own round on S's machinery:

- **Ranges** (5.2): replayed from the hand's start as S replays them, our own actions in X's
  rounds read by what X played, and j's range for X's solve by the model
  (`w π_θ̂ + (1 - w) ℓ`, `Observer6::tilted_probs`); `round_ranges` gives both.
- **A commit** (5.3, 5.4): the reference solve (S's belief about j, our actual range, j's gift
  table) and, where a node of j's is material (`p = p_max w m`, `L3Config::materiality`), X's
  solve with j held to the model's rows there (`Extras::restrict`, `Observer6::node_rows`) and
  both best responses for S's belief about j (`Extras::best_response_for`). D = BR(X) -
  BR(reference) in big blinds a hand; λ = 1 if D <= 0, else min(1, B'/D), B' the budget left
  after the hand's earlier charges. An action off the tree starts a new commit, our earlier
  decisions frozen to the mixture's rows in both solves.
- **The answer** is the behavioural mixture `q P_X + (1 - q) P_S`, `q = λ Π P_X / (λ Π P_X +
  (1 - λ) Π P_S)` over our earlier decisions in the commit: no draw, the same answer from any
  thread, independent of our cards as a branch.
- **After the hand** (`observe_hand`): each round's charges λ max(D, 0) (and the shadow
  ledger's, at the other γ) and the gifts of j's decisions from the reference solves, worked
  out with the view the decisions read; then each opponent's model updated from what our seat
  saw (`Observer6`), the ledgers committed, a new view. Decisions read a view (each seat's
  model snapshot and budget) made when the book or the seats' ids (`set_ids`) change, under a
  process-wide generation that keys every cache. `new_stream`, `save_book`, `load_book`,
  `ledger`, `take_counts`.
- **FC-M's readers** (`PREREG_FC.md`): with `set_scoring(true)` each hand learned has each
  opponent's decisions scored first (`HandScore`: minus the log-likelihood under the model,
  under σ*, under the B0-like counts and under the counts with sizes, the counts learning
  each stream afresh; `take_scores`), M1-6's numbers. Reads only: the same reports and book
  bytes on or off. `observe_models` learns a hand into the models alone (no rounds, no
  ledgers, so another agent may play X's seat): N1-6's oracle books. `notes(id)` and
  `posterior_means(id)` read a player's notes and θ̂.
- **The clock** (8): X's solve runs only where it fits in what the reference solve left
  (`x_fits`: a quarter more than the reference's time); otherwise λ = 0 for the commit,
  counted (`l3_skipped_clock`, `l3_skipped_clock_resolve`).

- **`safety=kappa`** (trade-off T3, DESIGN 5.4; built and off, Kevin's K4 of 11 Dec 2026):
  one solve a commit instead of two. D is predicted, κ[street] × the commit's largest
  `p × |θ̂|` over j's material nodes (|θ̂| the class's largest posterior mean), and λ is the
  measured form's `min(1, B / D)`. The one solve holds j at each node with `λ p` (the model's
  range for j), so it is S's own solve at λ = 0 and the measured form's X solve at λ = 1; its
  gift table is the commit's, and with λ > 0 its unrestricted best response is logged
  (`br_bb`) to check κ. No clock rule (no second solve). κ by street comes from
  `l3.json`'s `kappa`, calibrated on measured commits (`tools/l3_kappa.py`: each street's
  0.95 quantile of D / `p × |θ̂|`); without it the option is refused. Every round report
  carries each commit's `p_size` (`p × |θ̂|`) beside its D, and `measured` (the measured
  form's X solve and both passes ran: not where the clock skipped X), so measured runs
  calibrate κ (`tools/compare.py` saves them as each X stream's `commits`).
  Tested in `tests/adapt.rs` (S bit for bit at no budget, the measured form's X at a full
  one, a small budget never overspent).

Rounds of three or more players are S's, with S's multiway search where S has it
(`multi=average` or `final`, as S_pf plays): X's ranges read such a round as S does, by the
solve of S's last decision there played from one (`Search6::multiway_reading`,
`MultiRound::step`), up to where S's reading ends, and j's actions in it by the model over
that solve's reading (DESIGN 5.2). Tested in `tests/adapt.rs`
(`x_reads_s_s_multiway_rounds_by_its_solve_as_s_does`: S bit for bit where nothing is
material, the model's range S's belief at w = 0, S's belief with a learned book). Version 1
refuses `gifts=support` (not built) and `alias=` without a frozen book. Rule 4: a book exists
only in our own environments.

**Ids.** X keys its book by the players' ids, given either by seat (`set_ids`, the simulator's
`sim:<bot>`) or by place (`set_places`): X sits at a place of a rotating lineup, each other
place has its id, and every query works out the rotation from X's own seat (the seat it acts
at, or watches the hand from), so a seat maps to its place. A frozen X can then play a
duplicate match's rotations on any threads; a learning X plays one stream (`--rotation`,
below), as its book depends on the order of the hands.

**X by name** (`adapt_host.rs`, DESIGN 9). A `search6:` name with `adapt=on` is X on that
name's S, off by default:

| Option | What it sets | Default |
| --- | --- | --- |
| `adapt=on` or `off` | X, or S (`off` is the plain name) | `off` |
| `book=FILE` | the book X starts from (it must exist, and be for the same model configuration) | an empty book |
| `env=simulator` or `arena` | the environment the name is for, checked against the host's: the simulator for `tools/compare.py`, the arena for `search table-match`, `search lbr6` and `search table-latency`; nothing else is accepted (rule 4) | the host's |
| `l3=FILE` | L3's constants and the model's (`L3File`, format `pokerscribe-l3/1`, unknown keys refused, notes never read) | the code's |
| `frozen=1` or `0` | a book that never learns (a frozen-book run) | `0` |
| `alias=FROM=TO` | read the player with id FROM as the book's TO (needs `frozen=1`) | none |

These options without `adapt=on`, an empty value, unknown options and malformed values are
errors, never a silent S, and a host that doesn't seat X (`Named::open`, the bindings'
`run_match`) refuses an `adapt=on` name rather than play S in its place. σ* for the book (DESIGN 4.3) is the strategy file's sha256 (streamed, cached by
path, length and time), its name and its tables folder's. Reports name X `search6:FILE` with
S's options then `adapt=on`, `book=` (file name), `env=`, `l3=`, `frozen=1` and `alias=`.

- `search table-match` seats X at the one place its name holds (two copies of an X name are
  refused), with the other places' ids `arena:<agent name>#<place>` (no directories), and
  `x_agent` plays it: pure queries to decide, and at the end of each hand, unless frozen,
  `observe_hand` on the hand as X's seat saw it (the cards shown at a showdown,
  `real::rebuild_seen`). A learning X needs `--rotation R`: the duplicate match's hands at
  rotation R only, one stream on one thread (`MatchConfig::fixed_rotation`; the arena's
  README), so the hands reach the book in order. The line's `other_seats` gives `l3`: X's
  counts, S's report, `frozen` and each opponent's ledger.
- `search lbr6` plays X at every place of the lineup, one X for each (five, sharing one
  blueprint, `Search6::sibling`), the LBR6 seat's id `arena:lbr6-<settings>`; the hook is asked
  once a place (`lbr6::cli::Ask`). Frozen, the duplicate run as usual; learning, `--rotation R`
  (one of the six streams). Its report adds `l3` beside `search6`.
- The Python bindings' `Strategy` opens X in the simulator's environment only
  (`adapt_host::simulator_x`, after the bindings' tripwire on the app's reader modules) for
  `tools/compare.py --sessions`: the ids `sim:<bot>` (`simulator_seat` checks them: `None` at
  X's seat only), and `observe_seen` for the finished hand the simulator has, every seat's
  real cards in it: only X's own and those shown at a showdown reach the book, the others made
  up (`rebuild_seen`), as the arena's view gives them.
- `search table-latency run` times a frozen X (FC-S, DESIGN 8; a learning X is refused: the
  harness never ends a hand) in the arena's environment. `--x-ids ID,...` gives the book id X
  reads at each seat of the recorded sets, one a seat in seat order (the agents keep their
  seats in `record`), `-` for none; X's own seat at each decision reads none. The ids are in
  our own namespaces only (`arena:`, `sim:`; rule 4), and their count is checked against
  every decision's table (and `record`'s `--agents`) before any file is read
  (`adapt_host::latency_ids`). At the start of each decision's hand X takes them by place with
  itself at its seat (`set_places`), off the decision's clock (`Guarded` waits for the start
  of a hand), then decides as in a match (`adapt_host::x_latency_agent`). Its report under
  `seats` is `x_report` with the threads, the clock and the ids. With an empty book X answers
  as S on every decision (L-0); `--ms-out`'s `action` compares two runs decision by decision.

## Settings

`Settings::default()`, fixed before the measured runs:

| | Target (share of the pot) | Iterations at most |
| --- | --- | --- |
| Flop (depth-limited) | 1% | 400 |
| Turn (every river card, river menu "075") | 2% | 300 |
| River (blueprint menu) | 0.5% | 1,000 |

Combos under 0.1% of the largest weight are left out. In a match each solve runs on one thread
for the turn (`turn_threads`, matches run deals in parallel) and the flop uses the global thread
pool. `leaf_choice` is `opponent` (Modicum: only the opponent chooses at the flop's leaves) or
`both` (Pluribus, on 16-lane tables); `play` is `average` (each solve's average strategy, as
CFR's guarantee is for) or `final` (its last iteration, `subgame::Play::Final`, the
exploitability then measured for that strategy). `leaf_values` is `f32` (the leaf tables as the
file holds them) or `f16` (rounded when loaded, half the memory), for the turn's tables and the
preflop's; the tables an agent is given must be held as its settings say. `preflop` is `None`
(the blueprint plays every preflop decision); `Some(PreflopSettings::default())` searches after
an off-menu raise with `trigger` 0.2, `target` 1% of the pot at the raise and at most 400
`iterations`, on the flop's `leaf_choice` and `play`. `leaf_source` is `tables` (Phase 7's leaf
tables); `fnet` and `tnet` value the flop's leaves with a value network instead (Phase 9, above).
`rake` is none (Phase 10, above).

## Results (Phase 7 groundwork, 20 big blinds)

On the Phase 5 standard-k200 blueprint (20 big blinds, the standard menu, 200 buckets a street),
on 4 cores (Intel Xeon at 2.1 GHz), pre-registered in `docs/research/runs/phase7_groundwork/`
(`README.md` the plan, `results.md` the results and the raw outputs). Groundwork, not the Phase
7 gate.

| | Result |
| --- | --- |
| Search against the blueprint, 3,000 deals | -2.51 ± 4.56 bb/100 (z -0.55): no gain, no loss |
| LBR `b56_14` (56 bet sizes), 1,500 hands | blueprint +118.0 ± 14.0, search +75.5 ± 14.3; paired -42.5 ± 12.2 (z -3.47) |
| LBR `fcpa14`, 1,500 hands | blueprint -25.1 ± 16.6, search -53.0 ± 16.2; paired -27.9 ± 11.8 (z -2.35) |
| The same on fresh seeds, 6,000 hands | `b56_14` paired -34.1 ± 6.4 (z -5.33); `fcpa14` -6.4 ± 6.0 (z -1.07) |
| Pooled, 7,500 hands | `b56_14` blueprint +112.8 ± 6.6, search +77.1 ± 6.7, paired -35.8 ± 5.7 (z -6.30); `fcpa14` paired -10.7 ± 5.3 (z -2.01) |
| Real hand in the range and in the solve, 300 hands against the blueprint | 100% of 415 decisions, both players |
| B0, 100 deals | B0 -4.70 ± 22.08 against search (+11.78 ± 18.25 against the blueprint); no illegal action |

- **Head-to-head** the search neither gains nor loses against its own blueprint. Against the
  blueprint its ranges are exact and it never re-solves (the blueprint only bets its own menu),
  so its edge can only be exact hands over 200 buckets, which at 20 big blinds is small next to
  its own solving error.
- **Against LBR** the search is less exploitable than the blueprint, most of all against
  `b56_14`, whose sizes are mostly off the menu: there the search adds each size to its tree and
  re-solves (18% of its flop solves were re-solves), which most likely is where the gain comes
  from. That is the part of the blueprint's
  weakness the Phase 5 gate found (about 18% of its decisions off the tree).

Decision time on 4 threads (`search bench`, 150 hands against the blueprint; a decision that
reuses its street's solve takes under a millisecond):

| Street | p50 | p95 | Max | Iterations (mean) | Exploitability (mean, share of the pot) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Flop | 480 ms | 752 ms | 1,044 ms | 46 | 0.88% |
| Turn | 2,228 ms | 6,021 ms | 6,677 ms | 55 | 1.76% |
| River | 39 ms | 158 ms | 206 ms | 71 | 0.45% |

A turn solve costs 0.010 microseconds per solver node, iteration and combo on one thread and
runs 3.0 to 3.3 times faster on 4 threads (8% serial); a flop solve 2.3 to 3.0 times (17%
serial). For the Phase 6 game (200 big blinds, `rich` menu, 200 buckets) on 64 cores, with an
Axion core taken as fast as one here: about 0.3 to 0.6 s on the flop, 1.5 to 3 s on the turn
(2.5 to 5 s at the slow end), under 0.3 s on the river. Its leaf tables would be 9.7 GB (8,669
turn starts) and take about 2 hours to build on 64 cores at 16M deals. `results.md` has the
method.

### Not done

- Ranges against opponents that are not the blueprint: a hand the blueprint would never play
  that way gets weight 0 (the search then plays it as the blueprint). Measured on a k10
  six-max lab file (`search table-ranges`, `docs/research/experiments.md`), not against
  Slumbot. A range floor is built (above, off) and not judged.
- A safe re-solving gadget, to compare with the unsafe form under LBR.
- Leaf values by rollout during the search (as Modicum did): a 200 big blind game's tables are
  large.
- The flop's serial share (17%): the leaf lookups and the equity table are the next things to
  parallelize.
- The preflop search's checks: pre-registered (`docs/research/runs/phase7_preflop/`), not
  run. Its leaves are placed by the readings of the real line; a flop start whose stacks are far
  from every reading's (a raise of 95% of the stack read as a smaller size) is valued at the
  reading's depth, which is an approximation. No safe gadget at its root either.

## Tests

- `tests/latency.rs` (`docs/research/README.md`, "Decision speed"): the search agent on a small blueprint
  behind `arena::latency::Guarded`: in time it plays exactly as unguarded and every decision
  is its own; with a guard of a microsecond the blueprint answers (counted as fallbacks), every
  decision well inside the deadline. `search latency record|run|hardest` runs the arena's
  latency commands with `search` and `blueprint` as agents (`arena/README.md`, "Latency").
- `src/street.rs`: a raise within the tolerance reads as the menu size, an off-menu one is added
  as an extra action; the river conversion solves; the turn's tree deals every river card (48).
- `src/flop.rs`: exploitability falls to the target (one thread and many give the same answer);
  leaf tables made from the equity give the checked-down values, with either player or both
  picking; a player picks the continuation that pays it most; picks neither player sees play
  as a simultaneous game (rock, paper, scissors at the leaves: a third each where both reach);
  a pick that changes nothing is the same as no pick; the last iteration can be played; a
  frozen node keeps its strategy; with a leaf's pairs of picks side by side, whole solves
  (strategies, picks and exploitability) are the old code's (a table per pair) bit for bit on a
  wide 200 big blind flop (240 combos and 37 buckets a player, some combos at weight 0, some
  leaves checked down) for every way of choosing, both ways of playing a solve, on one thread
  and many and to a target, and on the small flops with a frozen node. At a raked table: with
  the same strategies, a fold pays the winner the pot less the rake of the called pot and costs
  the folder the same as without, and a showdown or a checked-down leaf is each player's equity
  in the pot less its rake (capped and not); raked tables of the raked equity give the raked
  check-downs for each player reading its own share, whoever picks; the raked flop's half
  NashConv falls to the target, and the rake changes the play.
- `src/plan_job.rs`: the registered plan (`phase7.json`) reads, with the seeds and caps of the
  pre-registration; the size rule rounds up within its limits; chunks pool by deals; a plan that
  can't be played is refused; the bound check names the streets over.
- `src/leaf.rs`, `src/equity.rs`: the lanes' bias, the shrink, and the exact equity; every
  16-bit float comes back from its 32-bit value exactly, a 32-bit float rounds to the nearest
  (ties to even, subnormals and overflow included), and a share is within its bound; in memory
  a cell's lanes sit side by side while the file is written byte for byte as before, read back
  as written, and held in f16 every value is the rounded one (and not saved).
- `src/leaf_job.rs`: a part damaged on the disk after it was written stops the table file (and
  leaves no half-written file); a table file with a byte too many is refused.
- `tests/table_leaf.rs` (Phase 8b, S2): on a table of four at 20 big blinds, the leaves are
  the turn starts with two seats in, found again from the real betting, with their seats,
  chips in and pot; each leaf's walk gives in all 16 lanes what an independent expectation over
  the real game gives (`nlhe`'s payouts, the stored strategy by real buckets, the lanes' biases
  by position), at every leaf on several deals; the build in parts is the reference bit for
  bit; a raked build is refused; a flop solve at a table values every leaf from these tables
  (none by equity), and the tables change its strategy. In `tests/cloud_job.rs` (ignored, needs built bucket tables): a
  table strategy file's tables through the cloud job and `search leaf`, the same bit for bit
  as a build in one piece.
- `tests/table_preflop.rs` (ROADMAP 4.1 item 2c): on a trained table of four at 20 big blinds
  with its preflop leaf tables, off the agent is the blueprint bit for bit at every decision
  of 300 hands with raises of any size and limps, and on it is still the blueprint wherever
  it doesn't search; it searches exactly where the rule (worked out apart from the code) says,
  from the root it says (lines by hand: an odd open, one within a big blind, a limp, three in
  the pot, a 3-bet off the menu, the searcher's own odd open, after the flop); a searched
  answer is legal, its range reading is play's number; the root is the real pot with the dead
  chips, its ranges the blueprint's readings; an answer off the solve's tree is solved again
  with the searcher's raise fixed, one on it reuses the solve; and a call that is right only
  with the dead chips in the pot is made (32o and 42o call 200 into 650). Its counts follow
  the rule decision by decision (preflop, after an action off the menu, in a pot of two;
  searched and fallbacks add up to the pots of two; off, only its preflop decisions), and
  `search lbr6` reads `pfsearch:` names as the bindings do (S1b step 3(a)'s arm, each
  option alone; another order, an unknown option, a bad `map=` or read rule refused) and
  refuses a missing file and a file without a table spec. In `src/preflop.rs`:
  the dead chips are paid at a fold, a checked-down flop and an all-in with chips handed back,
  and the two players' values add up to the pot with them. Heads-up the preflop search is the
  same bit for bit (`tests/preflop.rs` unchanged; and checked once by a digest of 177
  decisions, 135 searched, before and after the change).
- `tests/table_pot.rs` (Phase 8b, S2): the pot's two seats at a table (out of position first,
  the small blind between the blinds, heads-up the big blind) and a pot of three refused; a
  six-max pot with both blinds' chips dead solves on the flop (leaves by equity), the turn and
  the river bit for bit as the heads-up pot of the same size, stacks and ranges, with the same
  tree (actions, chips, players, folds), and so does a pot between the blinds; `six-lean`'s menus
  build a legal tree at a table, an off-menu bet added where it was made, whose turn and river
  solve.
- `tests/l3_hooks.rs` (L3, `docs/research/runs/l3/DESIGN.md`, 5.3 and 5.4): `Extras`'s
  restrictions, kept combos, best-response value and gift table on a six-max pot of two on
  the flop (leaves by equity), the turn and the river. Left at their defaults, restricted at
  p = 0 or nowhere, kept combos that are live already, and the measures asked for: the plain
  solve bit for bit. At p = 1 IP's rows are the model's, at 0.5 at least half of them; kept
  combos below the prune or at 0 join at their weights on the range's scale, the board's are
  left out; the two best responses give the solve's own measure; with the model equal to the
  range the measure is the reference's to the bit, and a far-off model at p = 1 is more
  exploitable than the reference (D > 0); a best response's range with combos the solve left
  out, and restrictions that don't fit, are errors. The gifts' arithmetic: `src/flop.rs`
  (`flop_gifts_match_perturbations_of_the_strategy`: the numerator against the value change of
  moving an action's share back onto the row and of playing the action with every hand, the
  meeting mass from the combos' cards, zero mean for a follower at every floor, and the two best responses
  against the unrestricted measure) and `subgame`'s `tests/gifts.rs`.
- `tests/adapt.rs` (L3, DESIGN 5.7 and 10; a table of four at 20 big blinds, the agent in the
  big blind against a station that limps, calls and bets 40% of the pot (off the menu) or the
  menu's size, and two seats that fold): where nothing is material (an empty book, or p = 0
  with a book that learns every hand) X plays S's probabilities bit for bit for the hand and
  a sample of hands at every decision, its reference solves are S's, and the ledger adds up
  the gifts and pots; with no budget (B_start = 0, ε0 = 0, γ = 0) λ = 0 in every commit with
  D > 0 against a learned station, the risk and budget stay 0, the shadow ledger adds up the
  reports, and X is S until something mixes; with a small budget the answer is the
  behavioural mixture worked out from the two solves' rows (fractional λ, later decisions of
  a commit), our turn range is the flop's mixture and the turn's reference solve holds it;
  the model's range for j is S's at w = 0 and, for a learned station, the replay worked out
  here (`tilted_probs`, the blueprint's reading, F2's strength), keeping hands σ* never
  limps with; 10,000 queries from four threads in different orders give the same answers and
  leave the book's bytes, the ledger and the generation unchanged; a new stream is a fresh
  object and the generation only grows; with no time the blueprint plays (as S), with the
  clock squeezed X's solve is skipped and counted at a round's first commit and at re-solves;
  the constants' checks, λ and the materiality against hand values, and the options version
  1 refuses; ids by place (X at place 2 of four) give the probabilities, the hand reports,
  the book's bytes and the counts of ids by seat over a sample of hands, and a place that is
  X's own or off the table is refused; X learns only what its seat saw (`observe_seen` on the
  hand with every real card, on the same hand with the hidden seats' cards made up, and
  `observe_hand` on the real hand: the same reports and book bytes, hidden and shown cards
  both met); with a book of 100 hands of the station, the effective sample materiality reads
  at each of the station's classes after the flop lies between the class's own count and the
  player's, some classes under `n_eff_min` on their own pass it on their parents' evidence and
  are material, and X restricts the station's nodes in its commits (`PREREG_FC.md`,
  Amendment 1).
- `tests/agent.rs` (a small blueprint trained in the test): the leaf tables are the same on 1
  and 3 threads; built in parts, on any threads and block size, they are the sequential build's
  bit for bit, and a stop gives up its part; the leaf job stops after some parts, refuses a fresh
  start over a checkpoint, a resume with none and another build's checkpoint, builds again a
  damaged and a missing part, and gives the one-piece build's tables; 16-lane tables hold the 7
  lanes bit for bit, and both players pick on them (playing the average or the last iteration),
  while 7-lane tables are refused; a flop leaf's table read a cell at a time is the one read
  lane by lane from the file's order, bit for bit (7 and 16 lanes, every way of choosing, and
  the rounded values in f16); the agent plays legal actions on tables held in f16, close to the
  f32 agent, and tables held one way with settings that say the other are refused; two copies
  of the agent on shared randomness come out at zero deal by deal, and apart without it; the
  plan job plays every step, stops on request and goes on
  (nothing done is played again, no part built again, the table file the one-piece build's), and
  plays no match when a street is over its bound; the agent only plays legal
  actions and its real hand stays in its own range; an off-tree bet is added and the street is
  solved again with the searcher's check frozen, and an on-menu bet reuses the solve; the same
  public state gives the same answer.
- `tests/hidden_info.rs` (S0-min item 1, roadmap of 2 Dec 2026; small blueprints trained in the
  test): no agent path sees a card its seat can't. Each hand is played as dealt and with the
  opponents' hole cards replaced, and again with the board still to come replaced, against
  card-blind opponents; the agent's decisions, probabilities and AIVAT answers are the same bit
  for bit, and every action is legal. The arena's bots, the gate's seat
  (`blueprint::seat`) with heads-up and table blueprints, `search::play` with the blueprint, the
  search agent and the rescaled opponent, strategies asked at the real state (as Python asks
  them), heads-up LBR, and `search serve`. A player fed the opponents' cards (through a
  thread-local back door to the deal being played) is caught. The five worlds of a check play
  side by side in threads, each with its own agent (about 50 s in all on 4 cores).
  `docs/research/experiments.md`, "S0-min 1".
- `tests/cloud_job.rs` (ignored; set `BLUEPRINT_TABLES`, as the nightly workflow does): the
  leaf job through the binary under the `tools/cloud` contract on a blueprint whose tables
  folder is gone (so every load needs `--tables`): `--resume` with nothing to resume and an
  unknown option fail, SIGTERM after a part exits 75, the resume goes on from the parts saved
  and finishes, the tables are the one-piece build's; `search leaf` gives the same and deletes
  its parts; the agent and `search bench` load with `--tables`. The plan job the same way at 16
  lanes: SIGTERM after the size step exits 75 within 5 s, and the resume plays the rest.
- `docs/research/runs/phase7/plan_rehearsal.py`: the real `tools/cloud` supervisor runs the plan
  with a local folder as the bucket, a SIGTERM during the gate match, and a new machine with an
  empty disk that resumes from the bucket without building a part or playing a result again.
- `../subgame/tests/closed_form.rs`: a solve can hand back its last iteration (its strategy,
  exploitability and values recomputed for it).
- `src/preflop.rs`: the class tables count every pair of combos (1,326 x 1,225) and hold the
  exact all-in equity (AA against KK over every board); sums over the 169 hands are the sums
  over every pair of combos; push-or-fold at 10 big blinds is `app/solver/pushfold.py`'s
  equilibrium; exploitability falls to the target, the same on 1 and many threads, a table of
  the equity is the same as checking down, the last iteration can be played; a player picks the
  continuation that pays it most; a mix of tables is the table of the mixed shares; a frozen
  node keeps its strategy; values count from a mid-street root.
- `tests/preflop.rs` (the small blueprint): preflop leaf tables are the same on 1 and 3 threads
  and in parts, hold the seven lanes in sixteen, and the leaf job builds them; off by default
  (and on without the tables) the agent's preflop and later decisions and ranges are those of
  the agent without the option; on-menu raises are not searched and change nothing; an off-menu
  open is searched from the raise (legal play, aces never fold); the same answer on any
  threads; an off-tree re-raise is solved again with the 4-bet frozen, an on-tree one reuses the
  solve; the hand held stays in its range through a searched preflop; the flop's ranges are the
  root's times the last solve's strategy; 7-lane preflop tables are refused when both pick;
  the paired match is 0 on every deal against an opponent that raises on the menu, differs
  where the rescaled opponent raises off it, and is the same on any threads; the bench against
  the rescaled opponent at scale 1 is the bench against the blueprint, and at scale 4 it times
  preflop solves; an agent loaded with the option on and no preflop tables is an error naming
  the file.
- `tests/cloud_job.rs` (ignored, nightly with built tables): `search bench --preflop on` fails
  without `<file>.pfleaf`, a misspelt switch (`--preflop-search on`) is refused rather than
  ignored, `search leaf --start flop` builds the tables, and the bench then runs.
- `app/tests/test_preflop_equity_bin.py`: the Rust crate's equity table is the npz's.
- `tests/table.rs` (Phase 8b, S1; a small six-max blueprint trained in the test): round roots
  on hands set by hand (players in acting order, all-in seats, dead chips, a pot between the
  blinds with the small blind out of position, heads-up as Phase 7) and on 400 random hands of
  2 to 6 players (every seat acting is in the root, the pot is the chips committed, the first
  able to act at a round's start is the one to act); the subgame table; an update multiplies by
  the model (on the menu the blueprint's own number) and keeps what nothing explains;
  replayed ranges are the updates in order with the board removed, the blueprint's own play
  explains every action and keeps every real hand, and a model per seat changes only that
  seat; the census on three hands set by hand, f, m, adding and JSON. A range floor on
  replayed ranges (200 hands, one seat read by a model that rules its real hand out): without
  one `ranges_at_with` is `ranges_at` bit for bit; with one the floored seats' flop ranges are
  the unfloored ones pruned and floored, bit for bit, the searcher's untouched, every combo off
  the board above 0 on every street with the floor's share kept, and the ruled-out real hand
  back; bad floors refused. The range check (`range_check.rs`) repeats on its seed, has no real
  hand at 0 or out of the solve with a floor, on the same looks, and a pot of two solved under
  a floor takes every combo off the board for the opponent and the same combos for the
  searcher.
- Range floors, heads-up (`tests/agent.rs`, `tests/preflop.rs`, `tests/table_preflop.rs`,
  `src/floor.rs`): the floor keeps the mass and lifts every live combo; pruned first, a range
  solves whole as it solved pruned; at the flop the opponent's range is off's pruned and
  floored, bit for bit, and the agent's own is off's; the turn keeps the floor's share; on a
  thresholded blueprint an off-model opponent's real hand reaches 0 without a floor, never with
  one, and is in every solve; the preflop root and the flop after it are floored as worked out
  by hand; the table preflop search floors only the other seat at its root (off, the same
  ranges object), plays the solve of the floored ranges, and refuses bad floors.
- `tests/six.rs` (Phase 8b, S4a; a table of four at 20 big blinds, its leaf tables built in
  the test): before the flop and in pots of three or more `search6` plays Mark 3 exactly,
  over 60 hands (every other one called around before the flop, so that pots of four see
  it), and every action it gives is legal; a pot of two is solved as S2
  solves the table's pot, bit for bit, on the flop with Mark 3's ranges and on the turn with
  the searcher's flop actions read by its own flop solve and the opponent's bet by Mark 3; it
  plays the solve's row for its hand; an off-menu bet is added where it was made and the flop
  solved again with the searcher's check frozen; seated in the arena against three Mark 3 it
  plays only legal actions and the same match on 1 and 3 threads; loading refuses missing leaf
  tables and a preflop search; the cache key names every seat's stack. The limit (S4c): a
  work cap cuts a flop and a turn solve to the iterations it pays for, bit for bit the solve
  run to that many, and a second agent plays the same; a cap under the street's own changes
  nothing; under the minimum Mark 3 plays the decision and the rest of the round, and the
  turn's ranges read the big blind's flop actions by Mark 3; a clock with no time left falls
  back and an hour's changes nothing; with no limit every decision is counted and none is
  cut. Ignoring the cap, or the minimum, fails them. With R0's `never-all-in` (an open
  between 4 and 19 big blinds that it reads differently), Mark 3's play before the flop, every
  seat's range at the flop and the flop's solve are those of the blueprint with the rules, and
  a range differs from the plain reading's. What LBR6 reads of it is what it plays (A6's
  condition, `lbr6`'s `a6.rs`): over 24 hands, bets of any size among them, at every decision
  (Mark 3's before the flop and in pots of three or more, searched in pots of two) its range
  answer for each action any hand plays, and for a fold facing a bet, is each hand's own
  probability of it to 1e-12, whether a range query or a play ran the solve (the largest gap,
  about 1e-16, is Mark 3's range path against its play). `tests/six_multi.rs` and
  `tests/six_preflop.rs` check the same in multiway rounds and with the preflop search on.
- `tests/six_multi.rs` (Phase 8b, S4b; the table of four at 20 big blinds, a flop of three
  after a limp, a completion and a check): a multiway flop is solved as `multi` solves it, bit
  for bit, from Mark 3's ranges on F1 with the depth rule's leaves, on two threads too, and the
  agent plays the average for its hand; an off-tree bet (three quarters of the pot) is added
  where it was made and the flop solved again on the same rung with the searcher's check
  frozen; the turn's ranges are the flop's times the last solve's strategy at every check
  (the agent's walk is `MultiSolve::ranges_after`'s), and a turn of three is solved to the end;
  a hand the solve never met is Mark 3's; under the minimum Mark 3 plays the round and the
  turn's ranges are Mark 3's reading, and with no minimum the capped solve is played and
  counted; past the flop's second raise Mark 3 plays; V2 plays and freezes the final
  iteration; T5's switch ends a turn of three at the river's card; the gate's setting leaves
  multiway pots to Mark 3; seated in the arena beside Mark 3 and two calling stations it plays
  only legal actions and the same match and counts on 1 and 3 threads. The round is solved
  once for the searcher whatever its hand and however often it is asked (`solves`); in the
  latency harness (`blueprint::latency::command` with a hook) its seat is opened once, the
  same seed records the same set, it decides every point itself and `run`'s report has its
  counts under `seats` (a run without it has none).
- `tests/census.rs` (ROADMAP 4.2, (b)'s cost):
  - the decisions by round and players at the round's start, on three hands set by hand
    (adding, the JSON form);
  - the census scorer leaves a six-bot match's report as the arena's, its counts agree with
    the census's rounds dealt and played, and one thread counts the same as three.
- `tests/seat6.rs` (Phase 8b, S5): a bare `search6:` name is the gate agent; every option
  sets what it names and nothing else, in any order, and the name for reports (no
  directories, the play's options in a fixed order) reads back as the same settings; the
  multiway search is off unless named, its options need it and read back the same; bad
  names are refused (no file, an option twice, an unknown one, the clock, `iters` and `work`
  not three positive numbers, a bad read rule or `map`); the hooks answer only `search6:`
  names and refuse one that can't be loaded. With built tables (`BLUEPRINT_TABLES`): on a
  small table file with leaf tables from `search leaf`, `search table-match` seats R0's
  searcher beside the file (every action legal, the same results and counts on 1 and 3
  threads, its counts under its name, some decisions searched) and refuses an unknown option
  and missing leaf tables; `search lbr6` plays LBR6 against it and adds its counts (fewer
  solves than decisions) to the report; `search table-latency` records a set with it and
  the file and one with three calling bots (54 three-way points whatever the file, which
  lock-free threads train differently each run), times it on both with two threads and the
  clock guard on (its counts, threads and clock under `seats`), and refuses the clock in a
  recording and a name's own threads. On the same kind of file `search lbr6` plays
  LBR6-wide-T against `pfsearch:` (the table preflop search): refused without its preflop
  leaf tables, then the same deal rows on 1 thread with the command's tables and on 3 with
  the name's (`?tables=...&map=1`), its counts added under `pfsearch` with some pots of
  two searched. Without
  files, the latency hook answers only `search6:` names and refuses its bad options before
  reading any file. L3's options (`l3_s_options_need_adapt_on_and_are_strictly_parsed`): each
  needs `adapt=on`, `env=` takes only the simulator or the arena, `alias=` needs `frozen=1`,
  empty and malformed values are refused, the name for reports reads back, and every host
  that doesn't seat X refuses the name before reading a file. With built tables
  (`search_table_match_and_lbr6_play_l3_s_x_by_name`): with an empty frozen book X is S, so
  `search table-match` gives S's deal rows bit for bit on 1 and 3 threads; a fixed rotation
  gives the duplicate match's rows at that rotation; a learning X needs `--rotation` and plays
  every action legally, learning at the end of each hand (ledgers for the places it met, an S
  decision count above 0); `search lbr6` plays LBR6 against a frozen X at every place with
  S's deal rows and against a learning X on one stream, its report's `l3` naming the LBR6
  seat's id; a learning X without `--rotation`, two copies of X and `env=simulator` in the
  arena are refused.
- `tests/adapt_host.rs` (L3): the `l3=` file takes the code's defaults for what it leaves out
  and refuses an unknown key (at the top and in both blocks), another format and constants
  `L3Config::check` refuses; `arena_ids` names each place's agent without directories, keeping
  the prefix; the simulator's ids name X's seat once (`None`) and the others in `sim:`.
- `tests/phase9.rs` (Phase 9 Stage 0, the small blueprint): with the default settings every
  decision (8 hands and two off-tree bets) is main's bit for bit, by a fingerprint recorded on
  main (checked exactly on x86_64 Linux, where it was recorded: elsewhere the system's `powf`
  can differ in the last bit, and the test checks the decisions repeat); the depth-limited
  solver with exact values at its leaves reaches the full solve's value, checked one street
  lower than the flop (a turn tree whose leaves at the end of the turn's betting are valued by
  exact river solves averaged over the river card as `netleaf` averages a T network over the
  turn card, against `subgame`'s full turn solve, within twice the sum of the three solves'
  exploitabilities); the agent with an untrained F or T network at the flop's leaves
  plays legal actions, a network of the wrong kind is refused and a network source without a
  network is an error; the harvest is the same on 1 and 3 threads, harvesting changes no
  decision, a harvest chunk (`valuedata::harvest_chunk`) is the same bytes in blocks of 1, 7
  and 32 deals on 1, 2 or 3 threads, every record rebuilds its state at the end of the flop with ranges that are
  positive and largest 1, and the records' file reads back and refuses damage; a turn solve's
  best-response values are at least each solved combo's value, add up over the solved combos
  to the solver's own exploitability, cover every combo off the board (pruned and left-out
  ones too) and are the same on two threads.
- `src/flop.rs` (Phase 9): the harvest's draw keeps each iteration of a solve with the same
  chance (40,000 seeds, 40 iterations).
- `tests/valuedata.rs` (the small blueprint): the data job stops at its first shard, refuses a
  fresh start over the checkpoint, another config on `--resume` and a resume with none, goes on
  without writing a finished file again, and gives the same bytes on 1 thread as on several;
  its examples' values add up to 0 for both players, weighted by their ranges, the masks hold
  the combos dealt, and every other combo off the board has a best response's label (code 2 in
  the arrays, also for F's labels with `--best-response on`); the mean of the per-card labels over every turn card is the exact
  average over turn cards of the end of the flop; random ranges follow the hand-strength order
  (on 2c 7d Kh, KK is near the top and above AA, which is above 3d5d, and each half of the order
  holds about half the range).
- `tests/cloud_job.rs` (ignored, nightly with built tables): `search netfile` writes networks of
  both kinds that load, `search bench` plays with `--leaf-source fnet` and `tnet`, and a network
  of the wrong kind, a network without a source and a source without a network are refused; the
  data job under the trainer contract exits 75 on SIGTERM after a harvest chunk, refuses a fresh
  start over its checkpoint, finishes on `--resume`, and `search valuedata` on one thread in
  another folder writes the same files.
- `tests/rake.rs` (Phase 10, the small blueprint): without a rake, tables built (7 and 16
  lanes) and hands played by the agent on them and without them hash as on the commit before
  the rake, bit for bit; on a blueprint with one bucket after the flop (each table a plain
  mean), raked tables take the rake from the pot: every node's rake share is above 0, and the
  big blind's share falls by some of it but not all (the rest is the small blind's), the same
  deals and strategies as the unraked build; a raked file saves and loads (f32 and f16, its
  header naming the rake) and a byte short is refused; raked tables built in parts, on 3
  threads, are the sequential build's bit for bit (K1 on 7 lanes, 10% uncapped on 16); the
  raked leaf job gives the one-piece tables, its config names the rake (an unraked one as
  before), refuses flop starts at a rake, and the same job without the rake is another build;
  the agent plays legal actions at K1 on raked tables and without tables (every solve's half
  NashConv finite), and plays otherwise than without the rake; the settings refuse a rate over
  100%, the preflop search and the value networks at a rake, and tables built at another rake
  (or none) are refused, by the check and by `SearchAgent::new`; matches and LBR at a raked
  table are the plain runs bit for bit without a rake, and at K1 the house takes chips and
  LBR's results change. Also: a raked table holds twice the values in f32 and f16; the small
  blind's leaf values (`solve::leaf_table_ip`) are 1 less the big blind's share and the rake's,
  cell by cell and lane by lane, on 5-bucket tables of our own at 7 and 16 lanes, and none for
  unraked tables (the test fails if the rake is left out); the raked agent's solve records
  carry the raw NashConv, twice their stop, and the bench's hands refuse it; the solve
  summaries give both means at a rake and neither without; `search bench` and `search pair`
  refuse `--rake`; the plan job and the value data job refuse a blueprint trained with a rake
  or an ante before writing anything (the test fails without the check).
- `../subgame/tests/best_response.rs`: the best-response labels against a brute force over
  every pure strategy of the hand, on small exact games.
- `../subgame/tests/search_hooks.rs`, `../blueprint/tests/play.rs`: the hooks above (and every
  reading of an off-menu raise with its probability, and the reading averaged over the draw).
- `tests/mapped.rs` (the small blueprint): mapped leaf tables hold the loaded values bit for
  bit (turn tables of 7 and 16 lanes and flop tables, f32 and f16; saved again, the same file
  as the loaded tables saved again, with the original's values); a damaged table file (empty, wrong magic, cut short, too long, a header too
  long, too few lanes) is refused with the same message as by loading; the agent on mapped
  files (16 lanes, `both`, with and without the preflop search) plays the same answers and the
  same solves as on loaded ones, 40 hands, bit for bit.
- `app/tests/test_engine_bindings.py`: `search:<file>` (and `search:<file>?tables=<dir>`) is
  named in the arena's errors when the file is missing or damaged, read or mapped (`?map=1`).
- `tests/multi_focus.rs` (the multiway fix, `docs/research/runs/s1b/multiway_fix/DESIGN.md`):
  without the switches a multiway solve and the agent's matches (`multi=average`, `multi=off`)
  are the ones the code before the fix made, to the bit; counting the updates changes nothing
  solved; with the focus the focused hand's row at its first decision learns every iteration
  (257 regret updates in 256 iterations, against 1) and its rows of the round many times more,
  the same on 1 and 3 threads; with bucket keys the other hands share their bucket's row and the
  focused hand keeps its own; seated with the fix it plays legally, the same match whatever a
  solve's threads, fewer rows unmet and most rows asked in the top classes; a range question
  reads what it plays, hand by hand, in multiway rounds and the rounds after them; the name's
  `mfocus` and `mkeys`.
- `tests/multi.rs` (the multiway solver, Phase 8b): every action in the tree is legal and leads
  to its child's real state, an extra is only where it was made, and every ending pays what
  `nlhe` pays from the root (adding up to the root's pot); an all in on the flop runs out the
  turn and the river before the showdown; 200,000 deals of three small ranges sharing cards
  follow the exact joint distribution (within 5 standard errors each); later cards come from
  the rest of the deck and key the information sets; a solve is the same bit for bit on 1, 2
  and 5 threads; the exact walk gives `subgame`'s values and best responses on two players (to
  1e-9) and a brute force's on three (every pair of the others' hands paid one by one, on a
  board with ties); and in release builds, the checks Q1 and Q2 at small sizes: two players
  reach under 1% of the pot of exploitability by 1M iterations, NashConv falling as they
  quadruple, with the value out of position within 1% of the pot of `subgame`'s equilibrium,
  and a three-way river's NashConv falls the same way and ends under 5% of the pot (2.9%).
  Each of three changes on purpose fails them: no same-hand term or no shared-card term in the
  exact walk, and a deal that draws again only the hand that clashed.
- `tests/multi_turn.rs` (the exact walk from the turn): on two and three players, with lines
  that go all in on the turn, the walk's values under a strategy made up for every
  information set are the game's own, deal by deal through `cfr::Game` (its chance outcomes,
  keys and payoffs; to 1e-9); its values and best responses are a brute force's (every river
  card, every pair of the others' hands); it is the same to the bit on 1, 2, 3 and 8 threads;
  and in release builds a three-way turn's NashConv falls as the iterations quadruple (to 41%
  of the pot at 1M, 20 big blinds, 30 hands a range: each river card has information sets of
  its own, so a turn learns far slower than a river).
- `tests/multi_limited.rs` (the walk of a depth-limited subgame, lever (2)): on a three-way turn
  stopped at the river's card, rollouts through a table blueprint, the walk's values and best
  responses under a strategy made up for every information set and pick are a brute force's
  (every deal, every profile of continuations, every river card and every action of the
  strategy; to 1e-9), the same to the bit on 1, 2, 3 and 8 threads; with one hand a seat its
  values are the mean of 200,000 of the game's own playouts, the rollouts included (within 4
  standard errors); and in release builds a solve's NashConv in the depth-limited game falls
  as the iterations quadruple (to 4.2% of the pot at 256,000, 20 big blinds, 30 hands a range,
  against 41% at 1M for the same turn played to the end of the hand).
- `tests/multi_leaves.rs` (the leaves, S3c): the depth rule stops where the plan says (no
  decision after the flop or after the second raise; leaves at the turn's card and at the
  second raise; the river's card for five on the turn; a leaf's choosers are the seats not
  folded with chips left); at every leaf each picker in seat order has four continuations and
  a key of its own hand only, whatever the earlier picks, and every rollout pays the whole pot
  at the root with nothing to the folded seat; the bias of each continuation is Phase 7's (a
  fold, a call and two raises; a check and a raise); rollouts through a table blueprint match
  the exact rest of the hand (above); a solve with leaves is the same bit for bit on 1 and 3
  threads; and a seat learns the continuation that pays it most (a rollout that pays only
  continuation 2: under the average profile, every pick reached is on it). Each of four
  changes on purpose fails them: the bias on the wrong kind, the earlier picks in a pick's
  key, the chips put in before the root left out of a rollout's payoff, and made-up cards for
  the holders in a rollout.
- `tests/multi_limit.rs` (the limit, S3f), on a three-way flop with leaves and rollouts: a
  bounded run that nothing stops (no bound, or a cap and a deadline far away) is a plain run to
  the bit on 1 and 3 threads, and two bounded runs add up to one; the work is the solver's
  nodes touched plus the rollouts' states, the same on 1 and 3 threads; `StrategyRollout`'s
  count is one state for each decision it walked and the end, with the same payouts and draws
  as `play`, and a rollout that doesn't count counts one; a cap of half a run's work stops at
  the first batch that reaches it (the batch before is under it), the same to the bit as a
  plain run of those iterations and on 1, 2 and 3 threads; a cap of one state stops after a
  batch and of none before any, under the minimum not playable, and a run that does its
  iterations is playable under it; a deadline already passed starts no batch, and a budget far
  past a deadline 0.1 s away is stopped by the clock near it.
- `tests/multi_resolve.rs` (the ladder and re-solving, S3d): the ladder is the plan's, every rung
  holding Mark 3's sizes where its round starts; the engine's counts equal
  `subgame_sizes.txt`'s (above); the widest rung that fits is chosen at seven spots (every
  wider rung over the cap, the capped build the whole tree); every decision is found by its
  path, across the river's card; a frozen decision draws each hand's action from its row, has
  no information set, solves the same on 2 and 3 threads, takes its actions in any order, and
  is refused when it isn't the tree's, has the wrong number of probabilities, is frozen twice
  or plays an action the decision doesn't have; the ranges after a frozen check drop exactly
  the hands that bet, and a range with no weight left is kept; in release builds, a
  two-player river with the first check frozen for every hand solves to the values of the
  subgame after the check (within 1% of the pot at 1M iterations, the actor's best response
  too); an off-tree half-pot bet on a three-way river is added after the check and the round
  solved again with the check frozen (the root's strategy the same bit for bit), the ranges
  after it being the check's and the new solve's bet; and a flop round's ranges follow its
  solve through a leaf. Each of twelve changes on purpose fails them: a frozen decision
  played as a player's, a best response at a frozen decision, no zero-weight rule, the ladder
  narrowest first, the frozen row of the wrong seat, a path stopping at a card, the frozen
  list ignored, the ranges multiplied by the first action's probability, a decision frozen
  twice, a missing action played, the frozen probabilities matched by position and not by
  action, and no size check.

- `tests/quality.rs` (`search quality`, a small six-seat file): the river reference nears an equilibrium
  by the exact measure (`multi/exact.rs`), gives up little against its own best reply, and no play beats
  that reply; a hand that always wins or always folds is worth what it should be; every kind of spot is
  scored the same on one thread and on several; a searcher as good as the reference gives up next to
  nothing; bits count from a blind guess; a searcher of pots of two reads the others as the file does;
  decisions are counted by the size of the pot, and a solve of 64 iterations fails the bar on thin rows;
  the hands come from the tuning tables and from copies, never from a held-out table. In `page.rs`: a
  bar isn't read on a handful.

## To do

- **Bound `Search6`'s caches by memory, not by entries.** `Search6` (`src/six.rs`, `Caches`)
  keeps the last 1,024 entries of each kind (`CACHE_ENTRIES`, first in, first out) for as long
  as it lives; nothing calls `clear()` during a run. Here the caches only saved time: a probe
  with 8 entries played the same deal rows and results bit for bit and took 14% longer
  (`docs/research/runs/phase8b/leaf_load/memprobe/`). Measured on the lab file (`lab_n.bps` and
  its leaf tables, k10, `read=never-all-in+near-all-in`), LBR6-wide-T against S on Phase 8b's
  leaf-load command (4 Dec 2026):
  - A process holds 0.52 GB before any entry (the file and the leaf tables, read in).
  - Two-player solves: about 32 entries a deal, about 0.3 MB each. Full by about deal 30, about
    0.3 GB.
  - Ranges: about 4.7 a deal, 64 kB each (six seats, 1,326 combos, f64). Full by about deal 220,
    64 MB.
  - Multiway rounds: about 1.2 a deal, about 7 MB each (the round's whole `MultiSolve`, kept for
    its re-solves). Full only at about deal 880, about 7 GB.
  - 100 deals on 2 threads: 1.72 GB with 1,024 entries, 0.88 GB with 8. A run of 1,000 deals
    on 4 threads had an RSS of 8.7 GB near deal 900 (the container's used memory reached
    9.6 GB), close to the ceiling, about 9 GB a process.
  - Where it bites: many processes at once (the cloud's 62 shards of S1b.0 (b), planned at
    1.3 GB each, read 1.8 GB each after 12 minutes and were stopped; about 3 to 4.5 GB each at
    their end, `docs/research/runs/s1b/b_lab/cloud/CLOUD.md`, "Memory"), two long runs side by
    side in a 15 GB container (Phase 8b's leaf-load run C, `docs/research/experiments.md`), and
    an agent that plays for days. A bigger subgame tree makes each multiway entry bigger.
  - Not the caches, but on the same bill: `search lbr6` and `table-match` don't size rayon's
    pool, so each process has one thread a core (64 on the cloud's machine), and glibc's
    per-thread arenas hold more. On one E against S shard after 12 CPU-minutes: 1.36 GB with
    `RAYON_NUM_THREADS=1`, 2.07 GB with 64 threads, 1.45 GB with 64 and `MALLOC_ARENA_MAX=2`.
    A job that runs many one-thread processes should set one of them.
  - The fix: a byte budget for each cache (an entry's size is known when it goes in), or drop
    a hand's multiway rounds when its deal ends. Either must leave play bit for bit unchanged.
    The test: the same run's deal rows with the cache at its default and at a few entries.
  - **Done for the multiway rounds** (8 Dec 2026, for S1b's launch, `docs/research/runs/s1b/
    launch/`): `mcache=N` (`Search6::with_multi_cache`, at least 8) keeps N rounds instead of
    1,024, so at 32 the rounds hold about 0.2 GB at k10. The same match bit for bit at 8 and
    at the default (`tests/six_multi.rs`); the deal rows of LBR6-wide-T against S on the lab
    file at `mcache=8` and at the default are compared in the launch's dry run
    (`docs/research/runs/s1b/launch/dry_run/`). The two-player solves and ranges (about
    0.4 GB together when full) keep their 1,024.

## Layout

- `src/agent.rs`: `SearchAgent` (ranges, the per-street solves, re-solving, the `Strategy`).
- `src/street.rs`: a street's tree over real states; conversion to `subgame`.
- `src/solve.rs`: `Settings`, the solve of one street.
- `src/floor.rs`: range floors (ROADMAP 4.1 item 3, off by default): the floor and the prune
  before it.
- `src/flop.rs`: the depth-limited flop solver.
- `src/preflop.rs`: the depth-limited preflop solver over the 169 starting hands.
- `src/paired.rs`: the preflop search's paired match and its opponent (`Rescaled`).
- `data/preflop_equity.bin`, `data/make_preflop_equity.py`: the preflop all-in equity table and
  the script that writes it from the npz.
- `src/leaf.rs`: the leaf tables (build, a build's part, save, load), of turn starts or of flop
  starts; in memory a cell's lanes side by side, in f32 or f16, read a node at a time
  (`LeafTables::node`) or a lane at a time (`leaf::Lane`, the preflop solver's reads); or
  memory-mapped, read lane by lane from the file (`LeafTables::open_as`).
- `src/leaf_job.rs`: the build in parts, resumable, and as a `tools/cloud` job.
- `src/table_leaf.rs`: a table blueprint's pots of two as a game the leaf tables are built for
  (Phase 8b).
- `src/table_preflop.rs`: a table blueprint with the preflop search of pots of two (ROADMAP 4.1
  item 2c), off by default.
- `examples/widen_leaf.rs`: a stand-in 16-lane table file from a 7-lane one (the 9 lanes where
  both players are biased made up), for measuring memory and speed only (A4).
- `src/over.rs`: search over any strategy, on the turn and the river, and on the flop with leaf values on the spot (`over:OPTIONS@NAME`).
- `src/lean.rs`: solves that lean on several files (`lean=`).
- `src/live.rs`: leaf values worked out on the spot (`live=`, `live-turn=`).
- `src/plan_job.rs`: the Phase 7 plan as one `tools/cloud` job.
- `src/quality/`: `search quality`, the checks of a searcher without a match (`spots.rs`, `reading.rs`,
  `decisions.rs`), their hands (`hands.rs`), the reference for rivers of three (`vector.rs`) and the
  page (`page.rs`).
- `src/census.rs`: `search census`, the counts of a file among copies of itself (ROADMAP 4.5).
- `src/runs.rs`: a match, an LBR run, a paired comparison and the bench, for the commands and
  the plan job.
- `src/equity.rs`: exact flop all-in equity.
- `src/real.rs`, `src/cards.rs`: real states from public information; card and combo numbering.
- `src/table.rs`: the six-max real state for search (Phase 8b): round roots, the subgame by
  round and players, every seat's range and its updates (with a range floor or without), the
  census.
- `src/range_check.rs`: the range check on a table blueprint (`search table-ranges`) and its
  timing solves.
- `src/seat6.rs`: Mark 4 by name (`search6:FILE?OPTIONS`), its seat in `search table-match`
  and `search table-latency` and its opponent in `search lbr6`.
- `src/adapt.rs`: L3's X: Mark 4 adapting to its opponents with an opponent book (the
  model's ranges and restricted solve, the measured budget, the behavioural mixture, the
  ledger after each hand).
- `src/adapt_host.rs`: X in the hosts: an `adapt=on` name opened, the `l3=` file, X seated in
  the arena (learning at each hand's end), the places' ids, X's report and its LBR6
  opponents.
- `src/six.rs`: Mark 4's agent `search6` (Phase 8b): Mark 3 before the flop, Phase 7's search
  in pots of two, the multiway solver in pots of three or more (S4b, a setting), the ranges
  through the rounds.
- `src/play.rs`: a `Strategy` seated in the arena.
- `src/both.rs`: the council with a searcher under it, by name `both:COUNCIL|SEARCHER`, and two words that are off unless named: `rest=` (where the searcher
  isn't asked) and `hands=posterior:` (the council tells the searcher what the others hold; `posterior@river`: on the last card only).
  Both words go with a shelf of books too (`src/shelf.rs`): each book has a searcher of its own, and every one of them hears the council.
- `src/council_river.rs`: rivers of two under the council, worked out once for each way to guess the other's hands; the word behind `hands=`
  (`docs/research/runs/council_guess/README.md`).
- `src/netleaf.rs`: leaf values from a value network (Phase 9): the query, the conversion to
  the flop solver's units, the average over the next card for a network one card later.
- `src/harvest.rs`: the flop leaves' public belief states kept from the agent's solves, and the
  fixed-size record files with a checksum.
- `src/valuedata.rs`: Phase 9's data job (the harvest, the states, the labels, the manifest).
- `src/netdata.rs`: the trainer's arrays, a network's values at flop-end states, and O1.
- `src/multi/`: the multiway solver (Phase 8b): the tree and the depth rule (`tree.rs`), the
  subgame as a `cfr::Game` with frozen decisions (`game.rs`), exact values and NashConv on
  turn and river subgames (`exact.rs`), rollouts from the leaves (`rollout.rs`), the ladder and the
  rung choice (`ladder.rs`), the solve, re-solving and the ranges after a round (`mod.rs`).
- `examples/multi_river.rs`: the multiway solver's convergence on a river, as above.
- `src/bin/search.rs`: the command line.
- `examples/leaf_layout.rs`: the flop solve's cost and a fingerprint of its result (the same
  on the old code), the cost of reading a flop's tables, and the memory of a table load.
- `examples/leaf_f16.rs`: what f16 leaf values change, on a solve the size of the 200 big
  blind agent's and on the agent on a small blueprint.

## A book before the flop (`book_maker`)

Learns our whole play before the flop anew beside a finished file, where each of the others is one of several files with chance `p` and else a player who learns to beat us.
The program is `examples/book.rs` (its head lists the words); a file is read with a book by `read=...+book:PATH`, off unless named. Rule and results: `docs/research/runs/book/README.md`.
