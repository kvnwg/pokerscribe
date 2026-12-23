# oppmodel: opponent notes (Phase 10, F2)

A model of each opponent as a deviation from our own solid strategy σ*, learned after every
hand, kept in a compact store the agent reads in a fraction of a microsecond, and turned into
notes a person can read. It is F2 of the Phase 10 plan (`docs/research/runs/phase10/README.md`,
sections 1.2, 1.3, 1.5 and 1.8); search will read it in F5 (the restricted opponent).

Status, 1 Dec 2026: built, and checked on our own bots in our own simulator (rule 4: no
real-player data anywhere). Nothing in the agent or the app uses it yet. M1 and N1 are
provisional: they ran on stand-in bots with the 20bb blueprint as σ*, and run again on F1's
bots and with B. The checks' full results are in `docs/research/runs/phase10/f2/README.md`.

| Check (plan, section 1.8) | Result |
| --- | --- |
| M1 (provisional): log-loss on the bots' actions in the last 100 hands of 500, held-out bots, at least 5% below σ* and below a B0-like count model, paired over sessions, z ≥ 2.5 | Pass. 39.9% below σ* (z 61.5) and 7.6% below the counts (z 9.2, the 5% margin included), 350 sessions. Tuning bots: 45.8% and 10.9%. A stricter count model that also bins raise sizes is 9.5% better than the model: "Things to know", 1. |
| N1 (provisional): confident notes agree in direction with the oracle's (the model after 200,000 hands of the bot), precision ≥ 0.90 pooled | Pass. 0.960 pooled (24,564 confident notes in 520 sessions of 300 hands), 0.967 on the held-out bots; 0.919 with a stricter reading (the oracle has a note of its own there). Recall 0.10 to 0.22. Tag: 13 of 1,989 confident notes disagree with the oracle. The switcher: 27% of switches noted within 40 hands, no change note elsewhere. |
| M2(a): read p99 ≤ 1 µs, range adjustment p99 ≤ 100 µs, update p99 ≤ 5 ms, memory ≤ 3.8 MB heads-up and 7.4 MB six-max a player | Pass, over two runs. Read p99 at most 198 ns (53 to 87 ns batched); range adjustment p99 at most 53 µs; update p99 2.2 to 4.4 ms, narrowly inside (median 0.5 to 0.8 ms); at most 0.74 MB a player heads-up and 1.59 MB six-max (an estimate), the spare copy included. |
| A known tilt is recovered; a player who plays σ* deviates by nothing; the model predicts a deviating player better than σ*; snapshots hold still; the file round-trips | Pass (`tests/recover.rs`). |
| L3: heads-up updates unchanged by the readings (the store and every update's numbers hash to the value pinned on the code before, exact on the CI runner's glibc, within tolerances elsewhere); one reading of one action is a plain decision; copies of one reading learn what the plain decision learns; the likelihood with parts is the brute-force sum over hands and parts; the parts' gradient and Hessian are the finite differences | Pass (`tests/readings.rs`, `src/update.rs` tests). |
| L3: Observer6 on a trained three-seat table (240 hands with raises of any size, every observer and opponent): every decision kept, off the tree or forced; the parts' likelihood under σ* is the blueprint's own for every hand (readings renormalized over those with two actions or more, the action's weights, the stored strategy at the raw bucket); a decision read one way is F2's plain decision; the combos are the hands not ruled out by the cards seen, the shown hand exactly at a forced showdown; every hand goes into a six-max store without a skip | Pass (`tests/observe6.rs`). |
| L3: the model's rows on the same table (60 hands): at θ = 0 the probability of the action taken (`tilted_probs`) and the rows at a node with a raise added off the menu (`node_rows`) are the floored blueprint's as the blueprint reads them; at any θ each row sums to 1; the evidence at a class is the prior's on an empty model and has a sample and a smaller spread after hands | Pass (`tests/observe6.rs`). |
| L3: the effective sample counted through the hierarchy (`PREREG_FC.md`, Amendment 1): the closed form on a worked path; one level gives its count; nothing from outside gives the class's own count; with nothing below L0 the limit is 20, 10, 6.7, 5.0 by level; a class with no decision of its own reaches 10 exactly when its L3 parent's count is 20; on 2,000 random paths the count lies between the class's own and the player's and never falls when a count rises; `evidence` reads the path's decayed counts and not the L5 node's | Pass (`src/model.rs` tests). |
| L3: rule 4's guards (only our own environments; the authorized list equals `AUTHORIZATION.md`'s table, empty) and the book (round trip to the byte, atomic save, every refusal) | Pass (`src/env.rs`, `src/book.rs` tests). |

## Use

```bash
cd engine
```

```bash
cargo test --release -p oppmodel
```

```bash
cargo run --release -p oppmodel --bin oppmodel -- m1 --bp <strategy.bps> --tables <dir> --out m1.json
```

- The tests take a few seconds once built.
- The checks binary has three commands, each on our bots in our simulator: `m1` (`--sessions`
  50, `--hands` 500, `--bots a,b` for a subset), `n1` (`--sessions` 40, `--hands` 300,
  `--oracle-hands` 200,000) and `bench` (`--hands` 100,000; M2(a), one thread: run it alone;
  it exits with code 1 when a bound is exceeded).
  The F2 runs used the 20bb heads-up blueprint (`standard-k200`, 64M iterations) and its
  tables; `docs/research/runs/phase10/f2/README.md` has the commands and times.

In code:

```rust
use oppmodel::{notes, page, Format, HandObs, ModelConfig, NoteConfig, Observer, Scratch, Store};

let mut store = Store::new(Format::HeadsUp, ModelConfig::default());
let villain = store.add_player();
let mut scratch = Scratch::new();
let mut observer = Observer::new(&blueprint); // σ* and the buckets come from the blueprint
let mut obs = HandObs::default();

// After each hand: what we saw of the opponent (their cards only if shown), then the update.
observer.observe(&finished_state, me, villain_seat, &mut obs);
store.update(villain, &obs, &mut scratch); // builds the new entry beside the old, then swaps

// At a decision: a snapshot never changes under you, and never waits for an update.
let model = store.snapshot(villain);
let read = model.read(&situation.path(Format::HeadsUp)); // θ̂ (six numbers) and confidence w
model.adjust_range(&read, &spot, taken, &hand_buckets, &mut range, &mut factors);

// For people, never for decisions:
println!("{}", page(&model, store.config(), &NoteConfig::default(), "Seat 2"));
```

## How it works

**The tilt** (`tilt.rs`). At a decision of class c with hand h the opponent plays
π_θ(a | h) ∝ σ̃*(a | h) · exp(θ_c · φ(a, h)), where σ̃* is σ* with a floor (2% spread over the
actions, so an action σ* never takes keeps a finite likelihood) and φ has six features:

| Feature | φ | A positive number says |
| --- | --- | --- |
| 0 aggression | 1 for a bet or raise | more bets and raises than solid play |
| 1 folding | 1 for a fold | folds more |
| 2 bluffing | raise · 2 (0.5 - s) | aggression that grows as hands get weaker |
| 3 trapping | raise · -4 (s - 0.5)² | the strongest hands bet less, the middle more |
| 4 size | raise · (size place - 0.5) | bigger sizes |
| 5 size tell | size feature · 2 (s - 0.5) | bigger sizes with stronger hands |

s is the hand's place in the player's own range at that point (by bucket, 0 the weakest).

**Classes** (`class.rs`). A decision's class is a path in a fixed tree: L0 the player, L1 the
street, L2 what is faced (first, checked to, a bet, a raise), L3 the pot type and players in
the pot, L4 position and depth band, L5 board texture and size faced (after the flop only).
L0 to L4 are dense arrays (1,173 nodes heads-up, 2,197 six-max); L5 keeps only the classes met,
in an open-addressing hash table.

**The tree** (`model.rs`). Each node holds y_l, the typical θ of the situations under it, with
y_l = y_parent + x_l and x_l ~ N(0, τ_l² I); τ is 1, 0.6, 0.6, 0.45, 0.35, 0.3 from L0 to L5,
and L0's parent is the population's numbers. A narrow situation therefore leans on the broader
ones until it has evidence of its own. The posterior is exact on the tree for the Gaussian
evidence terms (Gaussian belief propagation): a node stores A = (I + τ² J)⁻¹ and b = τ² A h for
the information (J, h) of the hands in its subtree, a class's posterior mean is read top-down
as m = A m_parent + b (one 6 by 6 product a level), and a node passes τ⁻² (I - A) and τ⁻² b up
to its parent.

**The update after a hand** (`update.rs`). The hand's likelihood under the tilt: the hand
known when shown, summed over every hand the player could hold when not (by bucket, each
street). Three Newton steps on the hand's classes together (their priors from the tree), then
each class's evidence (minus its block of the Hessian, kept positive semi-definite, and the
matching natural mean) goes in at the class's deepest node and up the path. A hidden hand's
Hessian includes the covariance over the hands it could be, so a hidden hand counts for less
than a shown one, as it should.

**Forgetting.** Evidence loses half its weight in 1,000 of the player's hands: each node's
information decays by 2^(-1/1000) a hand, applied lazily when the node is next updated
(`n_eff` decays by the same factor).

**Changes** (`changes.rs`). Bayesian online change-point detection (Adams and MacKay 2007) on
four signals a hand: plays the hand before the flop, raises given it plays, bets or raises at
its first decision after the flop, folds to a bet there given it did not raise. Chained like
that, the signals are independent given the rates. A change is declared when the chance that
the current run is shorter than 15 hands passes 0.5, at most once per change; the model then
keeps 30% of every node's information and of its distance from the prior.

**The image.** Two coefficients (how the player reacts to our bluffs shown and to our
aggression in the last 100 hands), each six numbers with a tight prior (τ 0.15).

**The population.** The mean of the players' L0 numbers (those with at least 30 decisions),
shrunk toward 0 by two pseudo-players; a new player's L0 prior.

**Reads.** `read` returns θ̂ and a confidence w = Σ τ_l² n_l / (n_l + 20) / Σ τ_l², which is
n / (n + 20) when every level has seen n decisions. `adjust_range` multiplies each hand's weight
by w π_θ̂(taken) + (1 - w) σ*(taken), by bucket. `tilt_table` gives π_θ̂ for every bucket of a
spot (the restricted opponent's fixed part, F5).

**Notes** (`notes.rs`). Fixed templates, no language model. A note is about one dense node and
one feature: confident at a posterior probability of the direction of at least 0.95 and an
effective sample of at least 30, "some evidence" at 0.80 and 10, nothing when the deviation is
under 0.25. Fold and aggression notes quote the player's frequency beside solid play's with the
same hands; bluffing and trapping notes quote the hands shown at showdowns beside what solid
play would have shown. A note is written only when what it quotes agrees with θ's direction.
Also image notes and change notes.

## The store

`Store` holds one entry per opponent behind an `RwLock<Arc<PlayerModel>>`. `snapshot` clones the
`Arc` (a reader keeps a consistent model for as long as it likes); `update` copies the current
entry into the spare buffer (no allocation once warm), updates the copy and swaps it in.
`update` takes `&self`, so different players can be updated from different threads.

| Part | Bytes |
| --- | ---: |
| A class node: b (6), A's upper triangle (21), n_eff, decisions, showdowns, last hand; f32, two cache lines | 128 |
| L0 to L4, dense | 150 KB heads-up, 281 KB six-max |
| L5, a class met (node, plus the hash table at most half full) | about 144 |
| Counts beside each dense node, for the notes only (not in the plan's layout) | 64 a node: 75 KB heads-up, 141 KB six-max |
| Change detector (501 run lengths by 4 signals) | 18 KB |
| Showdowns kept for the notes (1,000) | 48 KB |

The file (`save`, `load`) is the same layout: a header (`PSOPPMD`, version 1, the format, the
constants as JSON), each player's arrays, an FNV-1a checksum. A damaged file is refused. Files
are for places where rule 4 allows keeping notes; in the arena a store lives in memory for one
session.

## Where F2 departs from the plan, or chose what it left open

Confirmed by Manager Fred, 1 Dec 2026 (the plan's "F2 notes").

1. **The node keeps A and b, not a mean and a precision.** The plan's layout (section 1.5) has
   each node keep its own 6 by 6 block. Built that way, every node on a path took the full
   information of each hand, so a hand counted once a level; on the recovery test (8 seeds of
   3,000 hands) the error was 1.8 times the tree's (0.25 against 0.14, RMS over the six
   numbers). The tree keeps the same 128 bytes and the same read cost.
2. **Forgetting is exponential, not a random walk.** The plan's drift adds q to each variance a
   hand. Decaying the information instead (half-life 1,000 hands) has the same effect on a
   node's weight, keeps every node's A and b exact, and costs nothing at reads.
3. **The change detector**: hazard 1/1,000 hands, a 15-hand window, threshold 0.5; signals
   chained so they are independent; one declaration per change; after a declaration the
   run-length posterior keeps only runs shorter than the window. Earlier settings (hazard 1/250,
   unchained signals) declared 13 to 22 changes in 3,000 hands of a stable player, and every
   one pulled the numbers back toward the prior. The switcher (30 hands a style) is mostly too fast for four weak signals: N1 has the
   figures.
4. **The count model of M1** is B0's profiles (`app/poker/profiles.py`): fold, check or call,
   bet or raise, by street and what is faced, with σ*'s average as the prior mean at the
   model's prior strength (20 decisions); within "bet or raise" the sizes split as σ* splits
   them, since B0 reads no sizes. The stricter one with three size bins is reported beside it.

## Things to know

1. **One size number is too few for pre-flop raise sizes.** The bots open to 3 or 4 big
   blinds, read as the third of the four sizes on the 20bb blueprint's menu, and feature 4
   moves every size in one direction, so it can't single out the third of four. Counts by size bin do (M1: "pre-flop, a bet",
   29,223 nats against the model's 34,374). This is the plan's risk 4 ("the tilt family is too
   narrow"); a per-size feature at L1 and L2 would fix it, a later build.
2. **σ* and B are the 20bb blueprint** here, not S at 200bb: the dry-run setting. B (the
   player the bots face) is the same blueprint.
3. **The bots were stand-ins** when these numbers were read: a Rust port of `bot_decide` in
   `tools/simulate.py`. Since 23 Dec 2026 the checks use the arena's (`arena::simbots`), the same rules
   with the same random numbers, tested against the Python.
4. Six-max memory is an estimate: the heads-up stores' classes mapped onto six-max positions.
5. **Bluffing and trapping notes are often withheld.** Their numbers are relative to the
   player's own aggression and to σ*'s range on the line; the counts they quote are raw
   showdowns. When the two disagree the note is not written (a quarter of the oracles' notes
   in N1).
6. **The update's p99 is close to its bound** (4.4 ms of 5). The tail is hidden hands that
   reach the river: an outer product over the hand's class numbers for each hand the player
   could hold, in each Newton step. Grouping hands with the same bucket on every street (they
   share a gradient) would cut it several times; left until needed (`bench` fails if the
   bound is exceeded).

## L3: six-max readings, the book and rule 4's guards

Added for L3, opponent adaptation inside six-max search (`docs/research/runs/l3/DESIGN.md`).

- **Readings** (`obs.rs`, `update.rs`; DESIGN 4.2). A six-max decision is read through the
  blueprint's mapping, which can read one public state as several decision points, each with
  a probability (`blueprint::TableBlueprint::mapped_readings_of`), and the real action as one
  or two edges there. Such a decision has parts (`Part`): each a reading and an edge, weighing
  the reading's probability times the edge's weight. Its likelihood for a hand in bucket b is
  Σ_c q_c π_θ(a_c | b), each part tilted from its own σ* and actions with the decision's θ.
  The reading is hidden as the hand is: the update's gradient is the parts' average under
  their posterior, and the information E_ρ[C_c] - Cov_ρ[g_c] (the complete-data fallback
  takes E_ρ[C_c]). The solid range along the line weighs each hand by Σ_c q_c σ̃*_c(a_c | b).
  The decision's own fields are the main reading's, which the notes' counts, the change
  detector and the showdown list read. A decision read one way, every heads-up one, has no
  parts and runs as before to the bit (`push_read_decision` makes one reading of one action a
  plain decision).
- **Observer6** (`observe6.rs`; DESIGN 4.2): the six-max observer, F2's `Observer` for a
  table blueprint. For each of the opponent's decisions it takes every reading of the public
  state that reads the action (`mapped_readings_of`), keeps those with two actions or more,
  renormalizes their probabilities, and pushes the decision with its readings (the likeliest
  as the main one); a decision no reading reads is off the tree and left out. Buckets in
  strength order as F2; card removal by the observer's cards, the board and any hand a forced
  showdown turned up. It needs an `Environment`. For L3's search (DESIGN 5.2, 5.3) it also
  gives the model's probability of an action at θ̂ by bucket (`tilted_probs`, over the
  readings an observation keeps) and the model's rows at a node of a solve's tree
  (`node_rows`: σ* over every reading of the state, each tree action read as the mapping
  reads it, an action added off the menu given only the floor's share, floored and tilted).
  `PlayerModel::evidence` gives what L3's materiality reads at a class: the posterior mean
  and spread of each feature and the effective sample of the class's L4 node, counted
  through the hierarchy (`hierarchical_n_eff`, 16 Dec 2026, `docs/research/runs/l3/PREREG_FC.md`
  Amendment 1): from L0 down, each level's own count plus its parent's evidence from outside
  the class worth x n0 / (x + n0), so a sparse class under a watched parent counts what the
  parent has seen, at most n0 decisions a level. The notes keep each node's own count.
- **The book** (`book.rs`; DESIGN 6): one file holding the store, the opponents' ids, each
  one's safety ledger (the gifts, the risk and the budget, the shadow ledger) and counters,
  the environment and σ*'s identity, with a checksum, saved atomically and refused on load
  with the reason. `*.psbook` is ignored by git.
- **Rule 4's guards** (`env.rs`; DESIGN 7.1): a book, the six-max observer and the adaptive
  agent need an `Environment`, and only the simulator and the arena are accepted. A live
  environment is refused unless listed in `AUTHORIZED_LIVE_ENVIRONMENTS`, which is empty and
  which a test holds equal to the table "Environments authorized for opponent notes" in
  `docs/research/AUTHORIZATION.md` (also empty), failing closed.

## Files

- `src/class.rs`: the class tree, situation to path, labels.
- `src/tilt.rs`: features, the floor, the tilt, strength in range.
- `src/obs.rs`: what a hand shows of a player (`HandObs`), the change signals.
- `src/observe.rs`: from a finished `nlhe` hand and the blueprint to a `HandObs`.
- `src/observe6.rs`: the same for a six-max table blueprint, over its mapped readings (L3).
- `src/model.rs`: nodes, the L5 table, the player's model, reads.
- `src/update.rs`: the update after a hand.
- `src/changes.rs`: the change detector.
- `src/notes.rs`: notes and the note page.
- `src/store.rs`: the store and its file.
- `src/linalg.rs`: 6 by 6 algebra.
- `src/config.rs`: the constants.
- `src/env.rs`: rule 4's guards (L3).
- `src/book.rs`: the opponent book (L3).
- `src/count.rs`: the count models M1 compares against (B0-like, and with three size bins),
  used by the checks and by L3's M1-6 (`search::adapt`, FC-M).
- `src/bin/oppmodel/`: the checks (M1, N1, M2(a)) and the stand-in bots.
- `tests/recover.rs`: recovery and the store.
- `tests/readings.rs`: decisions read several ways (L3), and heads-up unchanged.
- `tests/observe6.rs`: the six-max observer against the blueprint (L3).
