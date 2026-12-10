# L3: opponent adaptation inside six-max search, the design

Written 10 Dec 2026 by the L3 worker for Manager Fred, for an independent review before any code
(Kevin's instruction: design first, review, then code with thorough tests; quality over speed).
**Nothing here is built or run. $0.** Every number marked "proposed" is fixed later in a
pre-registration (`experiments.md` and a `PREREG` file in this folder), never after seeing a result.
ROADMAP 5.8 is the plan this implements; Phase 10's plan (`../phase10/README.md`, section 1) is the
heads-up design it extends to six-max. B0, the gates already set and every rule in `CLAUDE.md` and
`docs/research/README.md` are unchanged.

## 0. In short

- **What.** X, the searcher with opponent adaptation: today's six-max searcher (S_pf on the lab
  bot) plus a profile per opponent. Each profile is Phase 10's F2 model (a Bayesian tilt of our
  own blueprint σ*, pooled over a tree of situations), learned after every hand from what we saw,
  kept in a book that is saved to disk and loaded again, so it carries across tables and
  sessions. Section 3.
- **How it exploits.** Only inside search, in two ways, both bounded by the evidence: the
  opponent's range is corrected by the model (a likelihood ratio against σ*, weighted by the
  model's confidence), and in each solve of a pot of two the opponent is held to the model with
  probability p(I) = p_max · w(I) · m(I) at each of its information sets (w the model's
  confidence there, m 1 where it has found something material, else 0), otherwise it plays
  freely (the data-biased response of Johanson and Bowling 2009, inside depth-limited search).
  Section 5.
- **How it stays safe.** Three layers. (1) The model stays near σ* until the evidence is strong
  (partial pooling, forgetting, a change detector, all built in F2). (2) p grows with the
  confidence w and is zero in situations where the model has found nothing material. (3) A
  per-opponent safety budget in the sense of Ganzfried and Sandholm (2015): every round where X
  exploits, X also runs S's own unrestricted solve, measures how much more an unrestricted
  opponent could take from X's strategy than from S's (one best-response pass each), and spends
  that from a budget funded only by the opponent's measured mistakes and a small allowance per
  round. When the budget can't cover it, X plays S's solve for that round. Section 5.4.
- **Where X differs from S.** Version 1 (the prototype): only in searched pots of two after the
  flop, against a modelled opponent. Before the flop, in pots of three or more and in every
  fallback, X plays exactly as S does. With an empty book X is S bit for bit (a test).
  Multiway pots and preflop come later, each with its own safety measurement (section 13).
- **Rule 4.** Profiles are built only against our own bots, in our simulator and arena. The
  feature is off by default, and it can't be switched on outside those two environments: the
  engine refuses any other environment unless a list, empty today and checked by a test against
  `AUTHORIZATION.md`, names it; the app has no code path to it (a test scans `app/`); book files
  record their environment and are refused elsewhere. Section 7.
- **Decision time.** Research: reported, never a gate. The app: a hard 10 s deadline through the
  latency harness's guard, the blueprint's move as the fallback, the model's update off the
  decision path, and the extra solve attempted only if time is left after S's. Measured with the
  latency harness on the same decision sets as S: p50, p95, p99 and worst case, by street and
  pot type, the layer's own time apart. Section 8.
- **No leakage in duplicate play.** A deck's six rotations become six separate streams, each a
  session with its own book, so the agent never learns from one rotation of a deck before
  playing another. Standard errors take the session as the unit. Section 9.
- **The gate** is ROADMAP 5.8's: gains against imperfect bots (development tables pooled,
  z ≥ 2.5) and no worse against equilibrium agents (x - 2.5 SE > -2.0 bb/100 against the
  incumbent's field and PIR), each repeated; with the project's exploiter condition and a
  bait-and-switch condition added. Never tuned on `HELD_OUT_TABLES`. Section 12.
- **Order.** This design, its review, then the prototype on S_pf with tests (section 10) and a
  pre-registered free check at lab scale against the training tables (section 11). Then the
  later versions and the paid gate, each back to the manager and Kevin. Section 13.

## 1. Kevin's requirements (10 Dec 2026) and their status

Tracked as the governance rules ask: completed, in progress, blocked or unimplemented. Today
everything is unimplemented except the design itself.

| | Requirement | Where in this design | Status |
| --- | --- | --- | --- |
| R1 | An opponent model inside six-max search: a profile per opponent, built over hands, saved to disk and reloaded so it carries across tables and sessions | 3, 4, 6 | Designed; unimplemented |
| R2 | Reuse Phase 10's F2 model where sound; check that M1 and N1 are still provisional | 2, 4 | Checked: M1 and N1 are provisional (stand-in bots, the 20bb heads-up blueprint as σ*). Re-run in six-max as checks M1-6 and N1-6 (10, 11, 12) |
| R3 | Exploitation through search with restricted or data-biased responses and safe exploitation (Johanson et al. 2007, 2009; Ganzfried and Sandholm 2015), so the bot doesn't become exploitable; confidence grows with hands seen | 5 | Designed; unimplemented |
| R4 | The finished app decides in under 10 s, always: a hard deadline with a fallback to the blueprint's move; the layer's added time measured with the latency harness (p50, p95, p99, worst case); in research, speed reported, not a gate | 8 | Designed; the app part depends on the app bridge (L5, paused): the mechanism and its tests are built now, the app's own measurement comes with L5 |
| R5 | Rule 4: profiles only against our own bots; no notes on real players until `AUTHORIZATION.md` names an environment that authorizes it; off by default and impossible to enable against a live site without that | 7 | Designed; unimplemented |
| R6 | Never tune on `HELD_OUT_TABLES` | 4.6, 11, 12 | Designed (constants set on the training tables only, frozen in `l3.json` before any judged run) |
| R7 | The gate is ROADMAP 5.8's: gains against imperfect bots, no worse against equilibrium agents, repeated | 12 | Designed. One part is blocked today: PIR-1 is not built (ROADMAP section 6), so G2b can't run until it is; the condition stays in the gate as written |
| R8 | Steps: this design and its PR; after the review, the prototype on S_pf with tests and a pre-registered free check at lab scale against the training tables | 10, 11, 13 | This file is step 1 |

## 2. What is reused, and what is new

**F2, the opponent model** (`engine/crates/oppmodel`, built 1 Dec 2026, merged): the tilt, the
class tree with exact Gaussian belief propagation, the online Laplace update after each hand with
hidden hands summed over, exponential forgetting, the change detector, the population prior, the
image features, the store with snapshots and double buffering, the file format with a checksum,
and the notes. It is reused as built. What it lacks for this work:

| Gap | Why | Fix (this design) |
| --- | --- | --- |
| The observer reads heads-up hands with a heads-up `Blueprint` | six-max σ* is a `TableBlueprint` | `Observer6` (4.2) |
| M1 and N1 are provisional | stand-in bots (a Rust port of the simulator's), the 20bb heads-up blueprint as σ* and as the player the bots face | M1-6 and N1-6 on the simulator's own bots with the six-max σ* (10, 11, 12) |
| Six-max memory is an estimate (1.59 MB a player, the spare copy included) | no six-max σ* existed | measured in the prototype (M2-6) |
| One size number can't follow preflop open sizes (M1: 9.5% worse than counts that bin sizes) | the plan's risk 4 | kept as a known limit in version 1 (X doesn't change preflop play); a number per menu size at L1 and L2 is a later build (13) |
| No names: a store holds players by number | profiles must follow opponents across tables and sessions | the book (6) |
| No link to search | F5 was never built | X (5) |

**Phase 10's plan** (approved by Kevin, 1 Dec 2026): the exploitation design of its section 1.4
(model ranges, the restricted opponent in the solves, a safety budget), the checks M1, N1 and M2,
the gate's shape (E1 to E6) and the rule that a store lives in one session in the arena and never
crosses the replays of a duplicate deal (O4). Three departures, each argued below: version 1
leaves the flop's leaves to the opponent's free choice (no "model lane", 5.3); the safety budget
is measured per round by best-response passes instead of read from a calibrated ratio κ (5.4;
the κ form stays as an option); and the six-max portfolio of restricted-response blueprints
(Phase 10's interim six-max plan, X6) is not built, since search now exists to hold the
restriction.

**Today's searcher** (`engine/crates/search`, `six.rs`, `seat6.rs`, `table_preflop.rs`): S_pf on the
lab bot is `search6:LAB_N?read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=lab_n.bps.leaf&map=1&preflop=two`
(`../s1b/b_lab/PREREG_PF.md`), carried forward by the manager on 7 Dec. Its hooks this design
uses: the `ActionModel` trait for range updates (`table.rs`), the frozen-node mechanism of both
two-player solvers (`subgame::cfr`, `frozen_at`; `flop.rs`, `Problem::frozen`), the
best-response functions (`subgame::exploit`, `flop::Solver::exploitability_of`), the solve cache
and `Search6::clear`, the limit and its clock guard (`SixSettings::limit`).

**Measurement** (all built): `tools/compare.py` ("replayed 6 times"), the arena and its rows,
`search lbr6` (LBR6 and LBR6-wide-T), `search table-latency` and `arena::latency::Guarded`,
`tools/sequential.py`, `tools/seeds.py`.

## 3. Architecture

```
                 per decision (read only, never waits)              after each hand (off the decision path)
 host ──state──▶ X ──▶ S's machinery (ranges, solves, caches)        host ──finished hand, ids, shown cards──▶ X
 (simulator,      │      ▲                                                                                    │
  arena, LBR6,    │      │ model ranges, restriction table,                                                   ▼
  latency)        │      │ p(I), budget                                                         Observer6 ──▶ HandObs per opponent
                  ▼      │                                                                                    │
               Adapt ────┘ reads a snapshot of each opponent's profile                                        ▼
                  │                                                                              Book: Store.update, ledger, save
                  └─▶ action probabilities (the host draws as today)
```

Five parts, each a module with its own tests:

| Part | Crate, file (proposed) | Does |
| --- | --- | --- |
| **Book** | `oppmodel`, `book.rs` | The store, the opponents' ids, each opponent's safety ledger and counters, the environment and σ*'s identity; save and load (6) |
| **Observer6** | `oppmodel`, `observe6.rs` | A finished six-max hand and the table blueprint σ* to one `HandObs` per opponent (4.2) |
| **Restriction** | `subgame` (`cfr.rs`), `search` (`flop.rs`, `solve.rs`) | A fixed opponent strategy mixed in with probability p at chosen nodes of a two-player solve, beside the frozen nodes (5.3) |
| **Adapt** (X) | `search`, `adapt.rs` | Wraps a `Search6`: model ranges, the restricted solve, the safety scheme, the gifts, the ledger; same `Strategy` and `Player` interfaces as `Search6` (5) |
| **Guards** | `oppmodel`, `env.rs`; tests in `oppmodel`, `search`, `py`, `app/tests` | Rule 4 (7) |

Hosts (section 9): the Python bindings (`Strategy` gains `observe_hand`, `save_book`,
`load_book`, `new_stream`), `tools/compare.py` (a session mode), the arena (sessions with a fixed
rotation), `search lbr6` (sessions), `search table-latency` (a frozen book).

**By name**: X is S's name with `adapt=on` and its options (`book=`, `env=`, `l3=` for a config
file, `frozen=1` for a book that never updates, used by the latency harness). Without `adapt=on`
the name is S's, unchanged, and nothing of this design runs.

**Threads.** A decision reads `Arc` snapshots of the profiles it needs (F2's store: a reader never
waits for an update). The update after a hand (at most five opponents, F2's p99 4.4 ms each on
the heads-up blueprint) runs on the host's thread between hands in research, where a match must
repeat exactly; in the app it runs on a background thread, and a decision that starts before it
finishes uses the previous hand's profiles.

**Caches.** `Search6` caches solves and ranges by public state. X's solves also depend on the
book, so X clears its caches at every observed hand (`Search6::clear`) and keys its own caches by
the book's generation number as well, so a stale solve can't survive an update (a test). S, a
separate object, keeps its caches as today.

## 4. The model

### 4.1 F2 as built

π_θ(a | h, I) ∝ σ̃*(a | h, I) · exp(θ_c · φ(a, h)), σ̃* being σ* with a 2% floor spread over the
actions, φ six features (aggression, folding, bluffing, trapping, size, size tell), c the
situation's class (L0 the player to L5 board texture and size faced), θ_c pooled down the class
tree. Its read gives θ̂ and a confidence w = Σ τ_l² n_l / (n_l + 20) / Σ τ_l² (n / (n + 20) when
every level has seen n decisions). Details: `engine/crates/oppmodel/README.md`. Six-max classes are
built (`Format::SixMax`: four positions, two or three-plus players, 2,197 dense nodes).

### 4.2 Observer6: σ* in six-max

σ* is the searcher's own blueprint with its read rules (on the lab bot: `lab_n.bps` with
`never-all-in+near-all-in`), the strategy S itself assumes when it reads an opponent's action. For
each finished hand and each opponent seat j that acted:

- For each of j's decisions: the class (`observe::situation_of`, already six-max), the
  blueprint's decision point and menu at that public state (`TableBlueprint::decision_point`,
  `menu_at`), the menu action the real one is read as (on the menu exactly; off it, the
  blueprint's mapping: the observer records both mapped actions and their probabilities, and the
  likelihood averages over them, as S's range reading does), and σ* for every bucket of the
  street (`TableBlueprint::strategy`), buckets in strength order (after the flop the tables'
  order, weakest first; before it the 169 classes by `PREFLOP_STRENGTH`, as F2).
- Decisions the abstract game can't follow and decisions with one action are left out (F2's rule).
- The combos j could hold, with card removal by what we saw (our cards, the board), and the
  bucket of each on every street; the shown hand only at a forced showdown (hands shown at will
  count as hidden, F2's rule).
- The image features: whether we bet or raised, and whether our cards were shown after a bet.

The mapping case is the one structural change to `HandObs`: a decision may carry two (action,
probability) readings instead of one taken index. Heads-up F2 keeps one reading, so its results
are unchanged (a test).

**What the lab bot changes.** lab_n uses 10 buckets a street after the flop (k10), so the
strength s(h) that the bluffing, trapping and size-tell features read takes 10 values. Coarse,
but the same for X and for σ*; the incumbent at scale has 200.

### 4.3 Identity: who a profile is about

A profile is keyed by an opaque id the host gives, namespaced by the environment: in the
simulator `sim:<bot name>` (the simulator's names follow a bot from seat to seat and table to
table, `station0` to `station4`, `nit1`, and so on, so the same bot meets its own profile at
another table), in the arena `arena:<agent name>#<place>`, for LBR6 `arena:lbr6-<grid>`. The
book refuses ids outside its environment's namespace (7.1).

### 4.4 Population, image, change detection

As F2: the population prior is the mean of the book's players' L0 numbers (those with 30
decisions or more), shrunk toward 0; the image coefficients are learned only from an opponent
who reacts; the change detector, on a declared change, keeps 30% of each node's information and
distance from its prior, so w falls and p with it. The safety ledger (5.4) is kept across a
change: gifts already measured are not taken back, but the lower w cuts what X risks next.

### 4.5 What decisions read

Only θ̂, w and the posterior's per-feature spread at a class (F2's `read`, about 0.1 µs). The notes
are for people; decisions never read them (F2's rule).

### 4.6 Constants

F2's defaults (`ModelConfig::default`), unchanged unless the prototype's development on the
training tables shows a reason; L3's own constants (5.5) are set the same way. All are written to
`docs/research/runs/l3/l3.json` and frozen before any judged run. They are chosen on the
training tables (`TUNING_TABLES`), the arena's simple bots, B0, R and LBR6-wide-T only; never on
a held-out table or any other development table in ROADMAP 2.6's sense (the tables the gate
judges on).

## 5. From the model to play

### 5.1 Where X differs from S (version 1)

| Decision | X, version 1 |
| --- | --- |
| Before the flop | S_pf's, bit for bit (the blueprint, or the preflop search of pots of two after an action off the menu) |
| A round with three or more players at its start | S's (the multiway search, or the blueprint where S plays it) |
| A searched pot of two after the flop, the opponent j | **X's**: model ranges for j, the restricted solve, the safety scheme |
| A fallback (a bound, a failed solve, past the leaves) | S's |

So every way X can lose to S is inside searched pots of two, where the safety budget measures it.
Why this order: those pots are where the solve already reasons about one opponent and where the
safety measurement is exact within the round (a two-player zero-sum subgame with the folded
seats' chips as constants). Multiway pots and preflop are later versions (13), each with its own
measurement, once the free check shows how much of the gain and of the play is there (it reports
X's decisions and differences by pot type).

### 5.2 Model ranges

S's range for each seat at a round's start comes from replaying the hand with an `ActionModel` per
action (the blueprint's reading for others' actions, its own solves for its own). X takes S's
ranges and multiplies opponent j's weights, for each of j's actions in the hand so far, by the
model's likelihood ratio against σ*, mixed by the confidence:

factor(h) = w_t · r_t(h) + (1 - w_t), with r_t(h) = exp(θ̂_t · φ(a_t, h)) / Σ_a σ̃*(a | b_t(h)) exp(θ̂_t · φ(a, h)),

θ̂_t and w_t read at the class of j's t-th decision, b_t(h) the hand's bucket then (an action off
the menu: the ratio averaged over the mapping's two readings with its probabilities). Three
properties: with w = 0 the factor is 1 and X's ranges are S's to the last bit; where S reads j's
action by the blueprint the corrected likelihood is exactly w π_θ̂ + (1 - w) σ̃* in F2's floored
form; where S reads it otherwise (a searched multiway round reads every seat by its solve) the
model's deviation from σ* is applied on top of S's belief. A test checks each. Version 1 uses
these ranges only in X's own solves (5.3); S's reference solve (5.4) keeps S's ranges.

### 5.3 The data-biased restricted opponent in the solve

In each X solve of a pot of two (flop, turn, river), at each node I where opponent j acts:

σ'_j(a | h, I) = p(I) · π_θ̂(a | b(h), I) + (1 - p(I)) · σ_free(a | h, I),

where π_θ̂ is the model's strategy for j at I's class (F2's `tilt_table`, by bucket), σ_free is the
strategy the solver is learning for j (regret matching, as today), and the rest as follows:

- **σ* at I** is the blueprint's strategy at I's public state (its decision point; through its
  mapping where the state is off its tree), its actions matched to the node's actions by
  `TableBlueprint::menu_at`. The two-player solves already use the blueprint's menus, so a node's
  actions are the blueprint's except an action added off the tree, which takes the floor's share.
- **s(h)**, the hand's strength in j's range, is F2's: the place of h's bucket in j's solid
  (σ*-based) range. In a solve it is computed once from S's range for j at the round's root, by
  the street's buckets, and not updated down the tree (an approximation of F2's "range along the
  line"; the update after the hand keeps F2's exact form).
- **Which nodes.** Version 1 restricts j only at the nodes of the solve's own street: the flop
  solve's flop nodes (its leaves stay free, below), the turn solve's turn nodes (not the river
  under it, which uses a smaller menu and is solved again with the restriction when the river
  comes), the river solve's river nodes.

and

p(I) = p_max · w(I) · m(I).

w(I) is the model's confidence at I's class; m(I), the **materiality**, is 1 if the posterior
gives some feature at that class at least 0.80 probability of its sign and a mean of at least
0.25 in size (the notes' "some evidence" bar), else 0. Without m, a model that has learned "this
player plays like σ*" with high confidence would make X run a restricted solve that changes
nothing and costs a second solve (5.4).

This is Johanson and Bowling's data-biased response (2009): the opponent is restricted per
information set, in proportion to the evidence there, instead of once at the root (the restricted
Nash response of Johanson, Zinkevich and Bowling 2007). In CFR it is a game in which j's strategy
set is restricted to σ' ≥ p · π_θ̂ at each I, a convex set, so regret matching on σ_free with the
usual counterfactual regrets (the value of each action minus the value of σ_free at I; the
constant factor 1 - p doesn't change regret matching) converges to the equilibrium of the
restricted game, and our average strategy is the counter-strategy. The value passed up from I
uses σ'; the reach passed down uses σ'. Our nodes are unchanged.

**In code**: a `restricted_at(node) -> Option<(p, fixed rows)>` beside `frozen_at` in
`subgame::cfr` (turn and river), and `Problem::restricted` beside `Problem::frozen` in `flop.rs`.
The fixed rows are built once per solve (Phase 10's estimate: 15 to 25 µs a node, a turn tree's
600 to 1,000 opponent nodes in 10 to 25 ms on one thread at 200 buckets; less on k10). With p = 0
at every node the solvers take the old path, bit for bit (tests on the river, the turn and the
flop).

**The flop's leaves**: in version 1 the opponent still chooses its continuation freely among the
four lanes, as in S. Phase 10's "model lane" (with probability p, the mix of lanes nearest θ̂'s
turn and river numbers) is a later step: the turn and the river are searched again when they
come, with the restriction, so the leaves only need sensible values, and leaving the choice free
there is the conservative side.

### 5.4 Safe exploitation: the measured budget

Ganzfried and Sandholm (2015) prove, for two-player zero-sum games, that an agent which risks in
each hand at most what the opponent has given away so far (plus a fixed allowance) never falls
below the game's value in expectation, and that measuring the gifts in expectation ("risk what
you've won in expectation") works better than counting realized winnings. Six-max has no game
value between us and one opponent, so the reference here is S: X may lose against an
unrestricted opponent at most what S would, plus what that opponent has given away. Per opponent
j the book keeps a ledger in big blinds:

B_j = ε0 · n_j + G_j - R_j,

n_j the searched pots of two X has played against j, G_j the gifts measured, R_j the risk spent.

A searched round in which p = 0 at every node of j's (no material class anywhere in the tree)
is S's: S's solve alone, with S's ranges, exactly as S. **Each searched round against j with
p > 0 somewhere in the tree:**

1. **S's solve**: S's own solve of the round (S's ranges and combos, no restriction), exactly as
   S would run it.
2. **X's solve**: model ranges for j (5.2), restriction p(I) (5.3), the same menus, iterations
   and leaves; j's combos those live under the model's range or S's, ours as in S's solve.
3. **Two best-response passes**, j's range set to S's range (pruned as S prunes it) in both:
   BR(S's strategy) on S's game, BR(X's strategy) on X's game with j's combos outside S's live
   set at weight 0. Both are over the same opponent range and our same range, so D = BR(X's
   strategy) - BR(S's strategy), in chips, is the most an unrestricted opponent holding what S
   believes could gain from X's play of the round over S's.
4. **Commit for the round**: λ = 1 if D ≤ 0, else min(1, max(0, B_j) / D). X follows X's solve
   for the whole round with probability λ, else S's, drawn once at X's first decision of the
   round from that decision's seed (so a match repeats). A best response's value is convex in
   our strategy (the opponent maximizes a function linear in the mixture), so following X's
   solve with probability λ and S's otherwise is exploitable by at most λ · BR(X) + (1 - λ) ·
   BR(S): the round's extra over S is at most λ · D ≤ B_j.
5. **Charge**: R_j += λ · max(D, 0).
6. **Re-solves.** An action off the tree starts a new commit from that point: both solves run
   again from the round's start with the action added, X's earlier decisions in the round frozen
   to what it played in both, D is measured again on the new trees, and if X was on X's branch
   the branch is drawn again with the remaining budget (charged as in 5); on S's branch X stays
   on S's.

**After each hand, the gifts.** At each of j's decisions on the real path of a searched round,
from S's solve of that round (its average strategy for both players, the honest ranges):

g = Σ_h r_j(h) · [v_j(I, h) - v_j(I, a, h)] / Σ_h r_j(h),

r_j j's reach-weighted range at I, v_j(I, h) j's counterfactual value at I under S's strategy for
j, v_j(I, a, h) the value of the action j took. An opponent that plays as S's solve expects to give
nothing (g averages 0; an action S's solve never takes gives a positive g). This is "in
expectation" in Ganzfried and Sandholm's sense: it doesn't need j's cards and doesn't carry the
cards' luck. G_j += g, unclipped (clipping would bias it upward). Decisions outside searched pots
of two give no credit (conservative).

**What it guarantees, and what it doesn't.** Per round, the extra exploitability of X's play over
S's, measured against an unrestricted opponent with S's beliefs about its range, is at most what
the budget holds; summed over hands, at most ε0 · n_j plus j's measured gifts. It doesn't bound an
opponent whose real range differs from S's beliefs (S isn't bounded there either), and it holds
within each round's solve, not across rounds: an opponent can bait across streets. The gate's
exploiter condition and the bait-and-switch condition (12) measure those.

**Cost.** Two solves and two best-response passes in every round where X exploits (a best
response is one tree walk, a small fraction of a solve's iterations). Against equilibrium
opponents the materiality test keeps p at 0 and X runs only S's solve. Decision speed is
reported, not gated; the free check measures the ratio.

**The cheaper option (trade-off T3, not the default).** Phase 10's form: one solve, p_max capped
before solving from a ratio κ (extra exploitability per unit of p and of the size of θ̂, by
street) calibrated on the training tables, the best-response pass logged to check κ. It saves
about half of the search time in exploited rounds at an unknown cost in safety; it is built as an
option and judged later on the no-worse bar with the exploiter and bait-and-switch conditions,
and goes to Kevin before it is adopted (safeguard 1: an unknown cost counts as over the line).

### 5.5 L3's constants (set on the training tables, frozen in `l3.json`)

| Constant | Meaning | Starting value (proposed) |
| --- | --- | --- |
| p_max | the most the opponent is held to the model at full confidence | 0.8 |
| materiality | probability of the sign and size of a feature at a class | 0.80 and 0.25 (the notes' "some evidence") |
| ε0 | the allowance per searched pot of two against j, in big blinds | 0.05 |
| B_start | each new opponent's budget | 0 |
| safety | `measured` (5.4), `kappa`, or `off` (for tests only, refused in judged runs) | `measured` |
| ranges | `model` (5.2) or `sigma` (S's ranges in X's solve) | `model` |

The development procedure on the training tables, its seeds and what it may change are written
in the prototype's pre-registration before it starts.

### 5.6 Confidence grows with hands

w per class rises as n / (n + 20) with the decisions seen there (pooled with the broader classes
above it); p rises with w and only where something material was found; the budget rises with the
measured gifts. A new opponent meets S; a player who changes style loses most of its
confidence at the change point. The free check reports the learning curve: X - S by hands into
the session, in blocks of 50.

### 5.7 Properties that are tests

1. An empty book: X plays S's probabilities at every decision, bit for bit.
2. `safety=measured` with B_j = 0 and ε0 = 0: X plays S's solve in every round with D > 0
   (λ = 0), and every round it plays its own has D ≤ 0, so the ledger never goes below 0.
3. p = 0 everywhere and `ranges=sigma`: X's solve is S's solve, bit for bit.
4. X's play before the flop, in multiway rounds and in fallbacks is S's at every book state.
5. The branch drawn holds through re-solves in a round; X's own range follows the branch it
   played.

## 6. The book: data format and persistence

**One file per book**, written only where rule 4 allows (7): today in the simulator's and the
arena's work folders, never in the repository, never in the app's data folder.

```
"PSOPBK1\n"                          8 bytes
header length                        u32
header                               JSON, UTF-8 (below)
store                                F2's store bytes, unchanged ("PSOPPMD\n", version 1, its own checksum)
checksum                             u64, FNV-1a over everything before it
```

The header:

```json
{
  "format": "pokerscribe-opponent-book/1",
  "environment": "simulator",
  "sigma_star": {"file_sha256": "...", "read_rules": "never-all-in+near-all-in", "tables": "k10"},
  "model_config": {"...": "F2's ModelConfig"},
  "l3_config": {"...": "5.5"},
  "hands": 1800,
  "players": [
    {"id": "sim:station0", "slot": 0, "hands": 1800, "searched_pots": 212,
     "gifts_bb": 31.4, "risk_bb": 18.9, "budget_bb": 23.1, "changes": 0}
  ]
}
```

**Rules.** Saved atomically (a temporary file, written, flushed, renamed over the old one), at the
end of a session and every 100 hands, so a crash loses at most 100 hands. Refused on load, with a
message that says why: a bad checksum, an unknown magic or version, an environment other than the
caller's (7), a σ* whose file sha256 or read rules differ from the agent's (θ is a deviation from
one σ*; a book built on another blueprint means something else), or an id outside the
environment's namespace. Nothing else is in the file: no timestamps of real play, no screen names,
no cards except the showdowns F2 keeps for the notes.

**Size.** F2's estimate for six-max is at most 1.59 MB a player in memory with the spare copy, and
the file holds one copy; a table's five opponents, under 10 MB. Measured in the prototype (M2-6).

**Across tables and sessions.** A host that names a book (`book=PATH`) loads it at the start (or
starts it empty if the file doesn't exist) and saves it at the end. The same bot at another table
finds its own profile (4.3). In judged runs every stream starts from an empty book, as Phase 10
required ("never carried from tuning tables into a judged run"); carried books are measured in a
reported condition (12, warm start).

## 7. Safety

### 7.1 Rule 4: our own bots only, off by default, not possible against a live site

1. **Off by default.** Adaptation runs only for a name with `adapt=on`. Every existing name, tool
   and default is unchanged.
2. **An environment is required, and only our own are accepted.** `oppmodel::env::Environment` is
   `Simulator`, `Arena` or `Live(name)`. A book, an `Observer6` and X can be made only with one.
   `Live(name)` is refused unless `name` is in `AUTHORIZED_LIVE_ENVIRONMENTS`, a constant that is
   empty today. A test reads `AUTHORIZATION.md`'s table of environments authorized for opponent
   notes (added by this design's first code PR, empty, under the status table) and fails if the
   constant and the table differ, so neither changes without the other, and the table changes only
   when Kevin records an authorization there.
3. **The app has no path to it.** A test scans `app/` and fails if any file mentions the adaptive
   names or calls (`adapt=`, `observe_hand`, `save_book`, `load_book`, `Environment`). The app
   doesn't connect a Rust agent at all today (the app bridge is paused); when L5 connects one, it
   passes `Live(platform)`, which is refused.
4. **Book files are tagged.** A book made in the simulator or the arena records it and opens only
   there; ids must carry the environment's prefix (4.3).
5. **Notes.** The note page (`oppmodel::page`) is generated only from a book whose environment is
   `Simulator` or `Arena`.

What this doesn't do: it can't stop a deliberate code change. The guards make an accidental or
casual use impossible and any deliberate one visible in review, and CLAUDE.md forbids loosening a
test to make a check pass.

### 7.2 Strategic safety: what keeps X from becoming exploitable

| Layer | Mechanism | Checked by |
| --- | --- | --- |
| The model | Partial pooling toward σ*, confidence w, forgetting, the change detector, the floor (F2) | M1-6, N1-6; θ̂ near 0 against R (the free check) |
| The restriction | p = p_max · w · m: little data or nothing material, no restriction | the learning curve; tests 5.7 |
| The budget | 5.4: per round, extra exploitability over S at most the budget; the budget funded by measured gifts and ε0 | the ledger in every report; G3 and G4 |
| The scope | Version 1 changes only searched pots of two | test 5.7 (4) |
| The gate | The exploiter condition and a bait-and-switch adversary, against S as the anchor | G3, G4 (12) |

## 8. Decision time and the 10 s deadline

**Research (every match, every gate).** No clock: fixed iteration counts, so a match repeats
exactly. Speed is reported for X as for every major version (ROADMAP 2.12), never a gate.

**The app (L5's track, the mechanism built now).** X sits behind `arena::latency::Guarded` with a
10 s deadline and a margin (500 ms by default; set on the app's machine with L5): if X hasn't
answered by the guard time, the blueprint's move at that state answers, and a legal action comes
back before the deadline even when X is late, stuck, panics or answers illegally. Inside X, under
its clock guard (`Limit`, `--clock-ms`):

1. the blueprint's move is always available (the guard's fallback);
2. S's solve runs first, under S's own clock rules, exactly as S would;
3. X's solve and the two best-response passes run only if, by S's solve's time and the mean
   iteration time, they fit in what is left; otherwise X plays S's solve for the round (counted as
   `l3_skipped_clock`);
4. the update after a hand never blocks a decision (3, threads).

So the layer can only add time where it fits, and the deadline holds whatever happens. What can't
be promised here: S_pf itself on this container takes 16.0 s at p95 and 51.7 s at worst
(`../s1b/b_lab/results_pf/README.md`, "Speed"), so under a 10 s guard on this machine S already
falls back to the blueprint on more than 5% of decisions; how often X exploits within 10 s on
Kevin's Mac depends on L5's agent and machine.

**What the latency harness measures** (the prototype, on the container, the registered set of
S_pf's speed run: 300 deals on seed 1,301,538, 800 decisions; and a set recorded at the training
tables' bots, so the opponents deviate):

| Run | Agent | Reported |
| --- | --- | --- |
| L-S | S_pf | p50, p95, p99, worst; by street and pot type |
| L-0 | X with an empty book | the same; its decisions must equal L-S's bit for bit and its times are the layer's fixed overhead |
| L-W | X with a frozen warm book (10,000 hands of the stations table, `frozen=1`, every opponent material, B_j large so X's branch always runs) | the same; the worst case for time |
| L-Wc | L-W with `--clock-ms 9500` behind `Guarded` at 10 s | fallbacks by cause, `l3_skipped_clock`, deadline violations (must be 0) |

Beside them: the layer's own time per decision, split (model reads and range factors, building the
restricted rows, X's solve, the best-response passes, the gifts after the hand), and M2-6, F2's
micro-benchmark on six-max σ* (a read, a range factor, the update after a hand by players in it,
memory a player). The added time is X's time minus S's on the same decision, paired.

## 9. Hosts, sessions and no leakage

**The rule (Phase 10's O4).** X never learns from one replay of a deal before playing another
replay of the same deal: it would have seen cards it then plays against.

**compare.py, a session mode** (`--sessions M`, proposed): X must be the base variant (it plays
every hand and learns from its own hands); S is the other variant, asked at each of X's decisions
and replaying the hand when they part, as today. The hands are the duplicate method's hands,
reordered: a session is M decks; within it, stream r plays rotation r of the session's decks in
order, each stream starting from an empty book (or a named one, in warm-start runs), and the six
streams follow one another. Nothing else changes: the same decks, seats, keyed bot randomness and
"replayed 6 times" resampling. The resampled replays after a split never update the book (they are
not hands X played); only the first play of each hand does. `--jobs` splits by session. With X as
the base the report's difference is S - X; the session mode prints it as X - S.

**Standard errors.** Within a stream X's play at deck d depends on the decks before it, so hands
are not independent across decks: a session whose early hands mislead the model stays worse. The
judged SE takes the **session** as the unit (the sum over its decks and rotations); the deck-unit
SE is reported beside it, and their ratio says how much the learning correlates hands.

**A check of the reordering**: with two stateless variants (S against R), the session mode's
results equal the duplicate method's exactly, hand for hand (a test, and a step of the free
check's equivalence).

**The arena** (`MatchConfig::fixed_rotation(r)`, proposed): plain play with every deal at rotation
r, on one thread in deal order; six runs make the duplicate set, their rows pair by deal and
rotation with an ordinary duplicate match's rows (the same hands). X's player keeps its book for
the run; `end_hand` gives it the hand (the view's `shown`, the ids of the places).

**LBR6.** `search lbr6 --against` an X name runs each shard as one session in deal order (one
thread for X; LBR6's own queries in parallel as today). LBR6's questions to X ("what would you do
with these cards here") read X's current snapshot and never update it.

**The bindings.** `Strategy` with an X name holds the book; `new_stream(id, book=None)`,
`observe_hand(final_state, ids, shown)` (after the first play of each hand only), `save_book(path)`,
`load_book(path)`, and `ledger()` for reports. `probabilities` is unchanged.

## 10. Tests (the prototype)

Every new path gets unit tests and an integration test; the bit-for-bit properties are the
backbone. Tolerances for the statistical ones are written in the test before it first runs.

| Part | Tests |
| --- | --- |
| Observer6 | On constructed six-max hands: every opponent decision read, σ* rows sum to 1, the taken action's index right on the menu, both readings and their probabilities off it; classes as `situation_of`; shown cards only at forced showdowns; combos with card removal by what we saw; one action and off-tree decisions left out. Heads-up `Observer` results unchanged (F2's tests pass as they are) |
| Model on six-max | Recovery: a synthetic six-max player playing σ* tilted by a known θ at two classes, θ recovered within the tolerance of F2's `recover.rs`; a seat playing σ* (R) leaves θ̂ near 0 (no material class after 2,000 hands) |
| Book | Round trip byte for byte; refusals (checksum, magic, version, environment, σ* sha256, read rules, id namespace), each with its message; an interrupted save leaves the old file readable; ids survive reordering of seats and tables |
| Rule 4 | Off by default (names without `adapt=on` give S's objects, bit for bit); `Live(_)` refused; the constant equals `AUTHORIZATION.md`'s table (empty); the `app/` scan; notes refused for a `Live` book |
| Restriction (river, turn, flop) | p = 0: bit for bit the old solve; p = 1 at every opponent node: our strategy is a best response to the fixed model (its value within tolerance of a direct best response computed against the fixed strategy); 0 < p < 1 on a set of spots: our value against the model rises and our exploitability (honest best response) rises with p; restricted and frozen nodes together |
| Adapt (X) | 5.7's five properties; the λ draw repeats; caches keyed by the book's generation (no stale solve after an update); the gift on a hand-built river spot equals its hand computation; gifts against S's own solve's strategy average 0 within tolerance; the ledger after a known sequence of rounds; `l3_skipped_clock` under a short clock |
| Hosts | compare's session mode with S against R equals the duplicate method hand for hand; resampled replays never call `observe_hand`; the session SE against a hand computation; the arena's fixed rotations give the duplicate match's rows; LBR6's queries leave the book unchanged |
| Deadline | `Guarded` over an X made slow by a test hook answers with the blueprint's move before the deadline; the update thread never blocks a decision (a test that holds the update and times a decision) |

Python tests go in `app/tests` or `tools/tests` as the suite has them, Rust tests in each crate's
`tests/`. CI's rule holds: nothing skipped; slow ones `#[ignore]` and run by `rust-slow.yml`.

## 11. The free check at lab scale (outline; registered in step 2)

Safeguard 2's small version, at $0 in the container, against every kind of opponent the gate uses
that exists in the training set: the training tables and bets off the agent's menu. **X** is S_pf
on lab_n with `adapt=on`; **S** is S_pf. Fixed in `PREREG_FC.md` before any run, after a timing
pilot that is never pooled:

| | Measure | Size (proposed) | Reading |
| --- | --- | --- | --- |
| FC-T | X - S at each of the seven training tables, compare.py session mode, "replayed 6 times", luck-adjusted; pooled with the session as the unit | 10,800 hands a table: 6 sessions of 300 decks (streams of 300 hands) | **Stop** if pooled z < -2 or any table z < -2.5 (ROADMAP's free-check rule; per table on the deck-unit SE, flagged as approximate with six sessions) |
| FC-E | LBR6-wide-T against X minus against S_pf, paired by deal with S_pf's judged rows (seed 1,301,536; `../s1b/b_lab/results_pf`) | 2,400 deals (20 shards of 120, each a session) | **Stop** if Δ + 1.96 SE ≥ 20 (Te, provisional) |
| FC-A | X at one seat among five R minus S_pf there, paired with (b)'s arena rows (seed 1,301,537), fixed-rotation sessions | 1,215 deals (3 shards) | Reported; **stop** if \|x\| > 2.5 SE or the book finds material classes against R in more than 5% of R's decisions (σ* is R, so the model should find nothing) |
| FC-M | M1-6 and N1-6 on the training bots from FC-T's streams: the model's log-loss on each stream's last 100 hands against σ* and against B0-like counts; confident notes against an oracle (200,000 hands of each style) | from FC-T | Reported (the judged M1-6 and N1-6 run on development bots before the gate) |
| FC-S | The latency runs of section 8 | 800 decisions | Reported |

Also reported: the learning curve, X's decisions and differences by street and pot type, the share
of rounds exploited, λ's distribution, D by street, the ledger by bot, `l3_skipped_clock`, the
off-tree share. **Any systematic problem** (a budget that only falls, a detector that fires on
stable bots, a θ̂ that drifts against R) stops the check and is reported before anything is paid.

**Compute**: S_pf's T took 68.2 CPU-hours for 75,600 hands in this container type; FC-T asks both
X (every hand) and S (every decision, and replays) for about 2 to 3 times that, about 150 to 200
CPU-hours, about two days on 4 cores; FC-E about 25, FC-A about 10. All $0. The pre-registration
fixes the sizes after the pilot's timing and may shrink FC-T's hands with the reason written down.

**Seeds** (proposed): the L3 sub-block 1,311,001 to 1,312,000 of the roadmap's "later" range,
allocated in `docs/research/seeds.json` with the pre-registration (FC-E and FC-A reuse S_pf's and
(b)'s seeds on purpose, to pair with their rows).

**Files**: lab_n.bps, its leaf and pfleaf (sha256s in `../s1b/b_lab/PREREG_PF.md`), from the
encrypted branch or Kevin's Mac; the key comes to the worker from the manager by message, never in
the repository.

## 12. The gate (ROADMAP 5.8; numbers proposed)

Run on the incumbent at the time (the searcher on S1b's blueprint), X against S on that
searcher, after the checks before it pass. Conditions:

| | Condition | Reading | Opponents and bet sizes (safeguard 3) |
| --- | --- | --- | --- |
| G1 | **Gains against imperfect bots**: X - S, the development tables pooled (the four held-out tables, and fresh development tables if built by then), compare.py session mode, "replayed 6 times" | z ≥ 2.5, session-unit SE; sequential looks allowed (case A, rule 1) | held-out bot families (overbets 1.1 to 1.8 pots, min-bets, a trapper, a mimic, switchers, regulars, wildcards); their own sizes |
| G2a | **No worse against equilibrium agents, the incumbent's field**: X - S, each at one seat among five of the incumbent's blueprint, arena, fixed-rotation sessions, paired by deal | x - 2.5 SE > -2.0 bb/100 | the blueprint's menu only |
| G2b | **No worse against PIR**: the same among five PIR-1 at the same blueprint and budget | x - 2.5 SE > -2.0 | PIR's search menus. **Blocked until PIR-1 is built** (ROADMAP section 6); it stays in the gate as written and goes to Kevin if PIR-1 isn't ready when the rest is |
| G3 | **The exploiter condition** (ROADMAP 2.2): for each e in D (LBR6, LBR6-wide-H; ABR6 if built), Δe = (e against X) - (e against S), paired by deal, each shard a session | Δe + 1.96 SE < Te (Kevin's Te); read once | LBR6's pot and all in; wide-H's held-out grid (0.35, 0.8, 1.4, 3 pots, opens 2.2x, 4x, 6x) |
| G4 | **Bounded loss against a bait-and-switch adversary**: one seat plays a training style (station bait, then nit bait) for 200 hands and then LBR6-wide-H for 400, the other four the incumbent's blueprint; X - S session totals | z > -2.5 on each bait (Phase 10's E5, Kevin's weak reading) | the bait's sizes, then wide-H's grid |
| G5 | **Repeat**: G1 to G4 on fresh seeds | each by its own rule | |

Promotion: all of G1 to G5 pass. X then replaces S as the searcher.

**Before the gate (pass or stop; read once, never used to change a constant)**: M1-6 on the
development bots (F2's bar: log-loss at least 5% below σ* and below the B0-like counts, paired
over sessions, z ≥ 2.5); N1-6 (confident notes' precision at least 0.90 pooled); the free check at
the incumbent's scale (training tables and LBR6-wide-T, as section 11); the latency report; the
independent review (safeguard 4) of the paid plan.

**Reported, never judged**: the training tables per table; B0 head to head at the training and
development tables (the exploitative board); the learning curves; a warm-start condition (books
carried from earlier sessions of the same bots on other seeds); the ledger; decision speed; the
model's checks.

**Power** (from Phase 10's heads-up figures, to be replaced by the free check's sd): X - S differs
in far more hands than S_pf - S did (exploitation changes play in most pots of two against a
modelled bot), so its sd is larger; G1's N comes from the pilot by the sizing rule (ROADMAP 2.1)
at an edge proposed after the free check. G4 can only catch a large loss (LBR's variance
dominates); the budget is what bounds it in principle.

**Cost**: ROADMAP 5.8's $50 to $150, central $80, re-estimated from the free check's measured
CPU per hand before any cap goes to Kevin.

## 13. Build order and versions

| Version | Contents | Cost | Ends with |
| --- | --- | --- | --- |
| **L3.0, the prototype** (step 2) | Observer6, the book, the guards, the restriction in both two-player solvers, X version 1 with the measured budget, the hosts' session modes, the latency runs, the κ option built but off | $0 | the free check read once; a report to the manager |
| L3.1 | The restriction in the multiway solver (`multi`'s MCCFR, the same per-node mix) with its own measured budget; the flop's model lane; the bait-and-switch adversary (needs the simulator's styles in the arena, Phase 10 F1, from F2's port in `oppmodel`'s check binary, with O2's equivalence check: the same action frequencies within 4 SE over 100,000 decisions); M1-6 and N1-6 on development bots | $0 | a second free check |
| L3.2 | Preflop: the restricted opponent in the preflop search of pots of two; a number per menu size at L1 and L2 (F2's open item); then, only if L3.1 shows the value is there, multiway preflop (unbuilt in S) | $0 | a third free check |
| L3.3 | The gate (12) on the incumbent | $50 to $150, cap to Kevin | promotion or not |

Each version keeps every earlier test passing; each new place where X may differ from S gets its
own safety measurement before it is turned on.

## 14. Trade-offs (safeguard 1), risks, and questions for the review

**Trade-offs listed** (each a choice at a possible cost to play or a gain left out):

| | Choice | Cost to play against S | Measured by |
| --- | --- | --- | --- |
| T1 | Version 1 exploits only in searched pots of two | none against S (X is S elsewhere); a gain left out, unknown | X's differences by pot type (FC-T) |
| T2 | Free lanes at the flop's leaves | none against S; a gain left out | L3.1's model lane against version 1 |
| T3 | The κ option instead of the measured budget | unknown (counts as over 2 bb/100): **to Kevin before adoption** | G3, G4 on the option |
| T4 | Under the app's clock, X's solve dropped when it doesn't fit | the gain in those rounds; never below S under the same clock | `l3_skipped_clock` share |
| T5 | The free check's size (10,800 hands a table, six sessions) | none (a check, not a gate); low power per table | stated MDEs |
| T6 | k10 buckets on the lab bot | prototype only | the gate runs on the incumbent's buckets |

**Risks.**

1. **The model's family is too narrow** for some bots (F2's risk 4): a bot whose deviation the six
   features can't express is predicted no better than σ*. M1-6 per bot shows where.
2. **σ* is a lab blueprint** whose own errors look like deviations. Against R the model must find
   nothing (FC-A).
3. **Ranges built from a wrong model** can mislead every later solve in the hand. The budget
   measures the cost against S's beliefs; G3 and G4 measure the rest.
4. **Sessions correlate hands**; the session unit fixes the SE at the price of fewer units.
5. **Speed**: the second solve roughly doubles the time of exploited rounds. Reported; T3 is the
   lever if it matters for strength per dollar.
6. **The opponents are bots, not people.** Held-out bots judge; nothing in the model is
   bot-specific.

**Questions for the review** (answered before the prototype's first commit):

1. Is the budget's reference (S, against S's beliefs about j's range) the right six-max reading of
   Ganzfried and Sandholm's guarantee, and is the per-round commit with λ (5.4, steps 4 to 6,
   re-solves included) sound?
2. Is gifts-in-expectation from S's solve unbiased enough, given S's solve is only near an
   equilibrium (400, 300 and 1,000 iterations)? An alternative is to count only actions outside
   S's solve's support.
3. Is the materiality rule the right way to keep X equal to S against equilibrium agents, or
   should p simply scale with the size of θ̂?
4. Are there leakage paths besides the replays of a deal (the shared caches of the binding's
   process between the X and S variants, the resampled replays)?
5. Is the session-unit SE right, or does the gate need a session-level model with more units
   (shorter sessions)?
6. Anything in the guards (7.1) that a careless change could slip past?

## 15. Sources (paraphrased; no code read or copied)

- M. Johanson, M. Zinkevich, M. Bowling, "Computing Robust Counter-Strategies", NIPS 2007
  (restricted Nash response).
- M. Johanson, M. Bowling, "Data Biased Robust Counter Strategies", AISTATS 2009 (the
  restriction per information set, by the data there).
- S. Ganzfried, T. Sandholm, "Safe Opponent Exploitation", ACM Transactions on Economics and
  Computation 2015 (risk only what the opponent has given; gifts in expectation).
- D. Milec, O. Kubíček, V. Lisý, continual depth-limited responses (restricted responses in
  depth-limited search), as cited in Phase 10's plan [CD].
- F. Southey et al., "Bayes' Bluff", UAI 2005 (hidden hands in the likelihood).
- R. Adams, D. MacKay, "Bayesian Online Changepoint Detection", 2007.
- Phase 10's plan, section 1.6, has the rest of the list this design inherits.
