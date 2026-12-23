# L3: opponent adaptation inside six-max search, the design

Written 10 Dec 2026 by the L3 worker for Manager Fred, for an independent review before any code
(Kevin's instruction: design first, review, then code with thorough tests; quality over speed).
**Revised 10 Dec 2026 after the independent review** (`review_238.md`, PR #239): every finding is
answered in section 16, and the decisions that go to Kevin are in section 17. **Nothing here is
built or run. $0.** Every number marked "proposed" is fixed later in a pre-registration
(`experiments.md` and a `PREREG` file in this folder), never after seeing a result. ROADMAP 5.8 is
the plan this implements; Phase 10's plan (`../phase10/README.md`, section 1) is the heads-up
design it extends to six-max. B0, the gates already set and every rule in `CLAUDE.md` and
`docs/research/README.md` are unchanged.

## 0. In short

- **What.** X, the searcher with opponent adaptation: today's six-max searcher (S_pf on the lab
  bot) plus a profile per opponent. Each profile is Phase 10's F2 model (a Bayesian tilt of our
  own blueprint σ*, pooled over a tree of situations), learned after every hand from what we saw,
  kept in a book that is saved to disk and loaded again, so it carries across tables and
  sessions. Section 3.
- **How it exploits.** Only inside search, in two ways, both bounded by the evidence: the
  opponent's range is rebuilt by replaying its actions with the model's likelihood mixed with
  σ*'s by the model's confidence, and in each solve of a pot of two the opponent is held to the
  model with probability p(I) = p_max · w(I) · m(I) at each of its information sets (w the
  model's confidence there, m a materiality between 0 and 1 that is 0 unless the model has found
  something material), otherwise it plays freely (the data-biased response of Johanson and
  Bowling 2009, inside depth-limited search). Section 5.
- **How it stays safe.** Three layers. (1) The model stays near σ* until the evidence is strong
  (partial pooling, forgetting, a change detector, all built in F2). (2) p grows with the
  confidence w and with the materiality, and is zero where the model has found nothing. (3) A
  per-opponent safety budget in the sense of Ganzfried and Sandholm (2015): every round where X
  exploits, X also runs S's unrestricted solve from the same point with our actual range,
  measures how much more an unrestricted opponent could take from X's strategy than from S's
  (one best-response pass each), and plays the mixture "X's solve with probability λ, S's
  otherwise" in its behavioural form, λ = min(1, budget / D). The budget is funded by a small
  allowance per round and, under the funding rule Kevin chooses (17, K2), by the opponent's
  measured mistakes. The bound holds per round, against an opponent holding the range S believes
  it holds; it is not a whole-hand bound and doesn't cover an opponent whose range differs from
  S's beliefs. The gate's exploiter conditions measure the rest. Section 5.4.
- **Where X differs from S.** Version 1 (the prototype): only in searched pots of two after the
  flop, against a modelled opponent. Before the flop, in pots of three or more and in every
  fallback, X plays exactly as S does. With an empty book X is S bit for bit (a test).
  Multiway pots and preflop come later, each with its own safety measurement (section 13).
- **Rule 4.** Profiles are built only against our own bots, in our simulator and arena. The
  feature is off by default, and it can't be switched on outside those two environments: the
  engine refuses any other environment unless a list, empty today and checked by a fail-closed
  test against `AUTHORIZATION.md`, names it; the app has no code path to it (a test walks every
  module the app imports, and the binding refuses adaptation in a process that has loaded the
  app's reader); book files record their environment and are refused elsewhere. Section 7.
- **Decision time.** Research: reported, never a gate. The app: a hard 10 s deadline through the
  latency harness's guard, the blueprint's move as the fallback, the model's update off the
  decision path, and the extra solve attempted only if time is left after S's. Measured with the
  latency harness on the same decision sets as S: p50, p95, p99 and worst case, by street and
  pot type, the layer's own time apart, on one thread and at the app's thread count. Section 8.
- **No leakage in duplicate play.** A deck's six rotations become six separate streams, each a
  session with its own book, so the agent never learns from one rotation of a deck before
  playing another; the same for LBR6, whose duplicate replays are replaced by six streams in
  learning runs. Standard errors take the session as the unit, with a t reference when sessions
  are few. Section 9.
- **The gate** is ROADMAP 5.8's: gains against imperfect bots (development tables pooled,
  z ≥ 2.5) and no worse against equilibrium agents (x - 2.5 SE > -2.0 bb/100 against the
  incumbent's field and PIR), each repeated; with the project's exploiter condition, a
  frozen-book exploiter measurement and a bait-and-switch condition added. PIR-1 isn't built, so
  an interim stand-in for the PIR condition is G2b' (Kevin's decision, 17, K1). Never tuned on
  `HELD_OUT_TABLES`. Section 12.
- **Order.** This design, its review (done, #239), these answers, then the prototype on S_pf
  with tests (section 10) and a pre-registered free check at lab scale against the training
  tables (section 11). Then the later versions and the paid gate, each back to the manager and
  Kevin. Section 13.

## 1. Kevin's requirements (10 Dec 2026) and their status

Tracked as the governance rules ask: completed, in progress, blocked or unimplemented. Status
as of 11 Dec 2026, with the prototype (step 2) built; no run of the free check has been made
(the lab files' key arrived on 11 Dec; the pilot runs on a commit of main with this code).

| | Requirement | Where in this design | Status |
| --- | --- | --- | --- |
| R1 | An opponent model inside six-max search: a profile per opponent, built over hands, saved to disk and reloaded so it carries across tables and sessions | 3, 4, 6 | **Completed in the prototype**: X (`search::adapt`) on S_pf, a profile per opponent id in the book (`oppmodel::Book`, `.psbook`), saved and reloaded (`save_book`, `load_book`, `book=`), carried across streams and tables by id; tested. Its value is measured by the free check |
| R2 | Reuse Phase 10's F2 model where sound; check that M1 and N1 are still provisional | 2, 4 | F2 reused (`oppmodel`: the model, the store, the notes; Observer6 for six-max). M1 and N1 checked as provisional. M1-6 and N1-6's readers (FC-M) built and tested; their runs **blocked** with the free check's |
| R3 | Exploitation through search with restricted or data-biased responses and safe exploitation (Johanson et al. 2007, 2009; Ganzfried and Sandholm 2015), so the bot doesn't become exploitable; confidence grows with hands seen | 5 | **Completed in the prototype**: restricted CFR (the data-biased response) on the river, turn and flop, the measured budget (D, λ, the ledger, both funding rules: γ = 1 played, γ = 0's shadow ledger), the behavioural mixture, gifts by posterior; tested. The funding rule is decided after the free check (17, K2). `safety=kappa` (T3) built and off (K4), with its calibration reader; tested. **Unimplemented**: `gifts=support`, refused by name |
| R4 | The finished app decides in under 10 s, always: a hard deadline with a fallback to the blueprint's move; the layer's added time measured with the latency harness (p50, p95, p99, worst case); in research, speed reported, not a gate | 8 | **Completed for research**: `Guarded`'s end-of-hand queue, X's clock rules (`l3_skipped_clock`, `l3_skipped_clock_resolve`), X in the latency harness (FC-S); tested. **Blocked** (scheduling, not technical): the app's own measurement comes with L5, paused |
| R5 | Rule 4: profiles only against our own bots; no notes on real players until `AUTHORIZATION.md` names an environment that authorizes it; off by default and impossible to enable against a live site without that | 7 | **Completed**: off by default (S's objects bit for bit without `adapt=on`); the environment guard (`Live` refused, the authorized table empty, a test holding it to `AUTHORIZATION.md`'s and failing closed); the bindings' tripwire and the import-closure scan from `app.main`; no tracked book file; tested |
| R6 | Never tune on `HELD_OUT_TABLES` | 4.6, 11, 12 | **Completed so far**: `l3.json` holds the code's defaults, nothing tuned; the development round (`PREREG_FC.md`) may move only p_max and ε0, on the training tables. An obligation for every later run |
| R7 | The gate is ROADMAP 5.8's: gains against imperfect bots, no worse against equilibrium agents, repeated | 12 | Designed; unimplemented (the gate follows the free check). **Blocked in part**: PIR-1 is not built (ROADMAP section 6), so G2b can't run until it is (a technical blocker); it stays in the gate as written. The interim stand-in is G2b' among five R0 (Kevin, 11 Dec 2026: 17, K1) |
| R8 | Steps: this design and its PR; after the review, the prototype on S_pf with tests and a pre-registered free check at lab scale against the training tables | 10, 11, 13 | Step 1 completed and reviewed. Step 2 **in progress**: the prototype and its tests built, the free check pre-registered in draft (`PREREG_FC.md`), every condition's pieces built; the lab files' key arrived on 11 Dec 2026, and the pilot runs once this code is on main (`PREREG_FC.md`, "The build") |

## 2. What is reused, and what is new

**F2, the opponent model** (`engine/crates/oppmodel`, built 1 Dec 2026, merged): the tilt, the
class tree with exact Gaussian belief propagation, the online Laplace update after each hand with
hidden hands summed over, exponential forgetting, the change detector, the population prior, the
image features, the store with snapshots and double buffering, the file format with a checksum,
the range adjustment (`adjust_range`, the mixed likelihood w π_θ̂ + (1 - w) σ*) and the notes.
It is reused as built. What it lacks for this work:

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
and `Search6::clear`, the limit and its clock guard (`SixSettings::limit`). The next blueprint
(S1b's, draft PR #237) is planned to keep Mark 3's game, file format and leaf tables, so what is
built on S_pf should carry over to the incumbent unchanged.

**Measurement** (all built): `tools/compare.py` ("replayed 6 times"), the arena and its rows,
`search lbr6` (LBR6 and LBR6-wide-T), `search table-latency` and `arena::latency::Guarded`,
`tools/sequential.py`, `tools/seeds.py`.

## 3. Architecture

```
                 per decision (pure: reads a snapshot, never waits,       after each hand (off the decision path)
                 never changes the book)
 host ──state──▶ X ──▶ S's machinery (ranges, solves, caches)        host ──finished hand, ids, shown cards──▶ X
 (simulator,      │      ▲                                                                                    │
  arena, LBR6,    │      │ model ranges, our actual range,                                                    ▼
  latency)        │      │ restriction table, p(I), λ                                           Observer6 ──▶ HandObs per opponent
                  ▼      │                                                                                    │
               Adapt ────┘ reads a snapshot of each opponent's profile and ledger                             ▼
                  │                                                                Book: Store.update, ledger (charges, gifts), save
                  └─▶ action probabilities (the behavioural mixture; the host draws as today)
```

Five parts, each a module with its own tests:

| Part | Crate, file (proposed) | Does |
| --- | --- | --- |
| **Book** | `oppmodel`, `book.rs` | The store, the opponents' ids, each opponent's safety ledger and counters, the environment and σ*'s identity; save and load (6) |
| **Observer6** | `oppmodel`, `observe6.rs` | A finished six-max hand and the table blueprint σ* to one `HandObs` per opponent (4.2) |
| **Restriction** | `subgame` (`cfr.rs`, `exploit.rs`), `search` (`flop.rs`, `solve.rs`) | A fixed opponent strategy mixed in with probability p at chosen nodes of a two-player solve, beside the frozen nodes, with its own regret baseline; best responses treat those nodes as free (5.3) |
| **Adapt** (X) | `search`, `adapt.rs` | Wraps S's machinery: model ranges, our actual range, the restricted solve, the reference solve, the safety scheme, the behavioural mixture, the gifts, the ledger; same `Strategy` and `Player` interfaces as `Search6` (5) |
| **Guards** | `oppmodel`, `env.rs`; tests in `oppmodel`, `search`, `py`, `app/tests` | Rule 4 (7) |

Hosts (section 9): the Python bindings (`Strategy` gains `observe_hand`, `save_book`,
`load_book`, `new_stream`), `tools/compare.py` (a session mode), the arena (sessions with a fixed
rotation; `Guarded` delivers every `end_hand`), `search lbr6` (five X instances at the five
places, six-stream sessions for learning runs), `search table-latency` (a frozen book).

**By name**: X is S's name with `adapt=on` and its options (`book=`, `env=`, `l3=` for a config
file, `frozen=1` for a book that never updates, `alias=` with `frozen=1` only, 9). Unknown options
and malformed values are errors (so `adapt=onn` is refused, never a silent S). Without `adapt=on`
the name is S's, unchanged, and nothing of this design runs.

**Pure queries.** A decision's answer is a function of the book's snapshot (profiles and
ledgers as of the last observed hand), the public history and our hole cards, nothing else. A
query never changes the book, the ledger or any counter that a later answer reads. LBR6 asks X
about hypothetical states, in parallel; compare.py asks the same object again in its replays;
both see the same answers in any order and from any thread (a test). The hand's charges are
computed from its real history and committed only in `observe_hand` (5.4).

**Threads.** A decision reads `Arc` snapshots of the profiles it needs (F2's store: a reader never
waits for an update). The update after a hand (at most five opponents, F2's p99 4.4 ms each on
the heads-up blueprint) runs on the host's thread between hands in research, where a match must
repeat exactly; in the app it runs on a background thread, and a decision that starts before it
finishes uses the previous hand's snapshot.

**Caches.** `Search6` caches solves and ranges by public state and seat, which is all an S solve
depends on. X's solves, and X's own reference solves (5.4), also depend on the book and on our
actual range, so X's cache keys are (public state, seat, the book's generation, a 64-bit digest
of both players' input ranges): a solve can't be served for other inputs. The generation is a
process-wide counter that only grows (it never restarts at `new_stream`). X clears its caches at
every observed hand and at every `new_stream`. X keeps its own S machinery for the reference
solves; it never shares a cache with the S variant of a comparison (the saving isn't worth the
risk of a key that misses an input). S, a separate object, keeps its caches as today.

## 4. The model

### 4.1 F2 as built

π_θ(a | h, I) ∝ σ̃*(a | h, I) · exp(θ_c · φ(a, h)), σ̃* being σ* with a floor spread over the
actions (2% in F2 and every run so far; 1% in `PREREG_FC.md`'s Amendment 2, not run), φ six features (aggression, folding, bluffing, trapping, size, size tell), c the
situation's class (L0 the player to L5 board texture and size faced), θ_c pooled down the class
tree. Its read gives θ̂ and a confidence w = Σ τ_l² n_l / (n_l + 20) / Σ τ_l² (n / (n + 20) when
every level has seen n decisions). Details: `engine/crates/oppmodel/README.md`. Six-max classes are
built (`Format::SixMax`: four positions, two or three-plus players, 2,197 dense nodes).

### 4.2 Observer6: σ* in six-max

σ* is the searcher's own blueprint with its read rules (on the lab bot: `lab_n.bps` with
`never-all-in+near-all-in`), the strategy S itself assumes when it reads an opponent's action. For
each finished hand and each opponent seat j that acted:

- For each of j's decisions: the class (`observe::situation_of`, already six-max), and σ* at that
  public state **over every reading the blueprint's mapping gives, with its probability**
  (`TableBlueprint::decision_points_mapped`), not only the one reading a draw would pick: after
  an earlier action off the tree (a bot's overbet, an action a re-solve added, our own off-menu
  size) σ* is a mixture over readings, as S's range reading averages over the mapping. For each
  reading: the menu (`menu_at`), the menu action the real one is read as (on the menu exactly;
  off it, the mapping's two actions and their probabilities), and σ* for every bucket of the
  street (`TableBlueprint::strategy`), buckets in strength order (after the flop the tables'
  order, weakest first; before it the 169 classes by `PREFLOP_STRENGTH`, as F2). The likelihood
  averages over the readings with their probabilities.
- The "solid range" behind s(h) (the bluffing, trapping and size-tell features) is built the
  same way, over the mapped readings.
- Decisions the abstract game can't follow and decisions with one action are left out (F2's rule).
- The combos j could hold, with card removal by what we saw (our cards, the board), and the
  bucket of each on every street; the shown hand only at a forced showdown (hands shown at will
  count as hidden, F2's rule).
- The image features: whether we bet or raised, and whether our cards were shown after a bet.

The readings are the one structural change to `HandObs`: a decision may carry several (reading,
probability) entries, each with its σ* rows and the taken action as read there, instead of one
taken index. Heads-up F2 keeps one reading, so its results are unchanged (a test).

**What the lab bot changes.** lab_n uses 10 buckets a street after the flop (k10), so the
strength s(h) that the bluffing, trapping and size-tell features read takes 10 values. Coarse,
but the same for X and for σ*; the incumbent at scale has 200.

### 4.3 Identity: who a profile is about

A profile is keyed by an opaque id the host gives, namespaced by the environment: in the
simulator `sim:<bot name>` (the simulator's names follow a bot from seat to seat and table to
table, `station0` to `station4`, `nit1`, and so on, so the same bot meets its own profile at
another table), in the arena `arena:<agent name>#<place>`; in LBR6 runs the LBR6 seat is
`arena:lbr6-<grid>` and the five X instances are `arena:x#<place>` to each other (9). The book
refuses ids outside its environment's namespace (7.1). The ids are host strings: what they
guard against is a mix-up, not a deliberate mislabel (7.1).

### 4.4 Population, image, change detection

As F2: the population prior is the mean of the book's players' L0 numbers (those with 30
decisions or more), shrunk toward 0; the image coefficients are learned only from an opponent
who reacts; the change detector, on a declared change, keeps 30% of each node's information and
distance from its prior, so w falls and p with it. The safety ledger (5.4) is kept across a
change: gifts already measured are not taken back, but the lower w cuts what X risks next.

### 4.5 What decisions read

Only θ̂, w and the posterior's per-feature probability of the sign, mean and effective sample at
a class (F2's `read`, about 0.1 µs). The notes are for people; decisions never read them (F2's
rule).

### 4.6 Constants

F2's defaults (`ModelConfig::default`), unchanged unless the prototype's development on the
training tables shows a reason; L3's own constants (5.5) are set the same way. All are written to
`docs/research/runs/l3/l3.json` and frozen before any judged run. They are chosen on the
training tables (`TUNING_TABLES`), the arena's simple bots, B0, R, lab_t and LBR6-wide-T only;
never on a held-out table or any other development table in ROADMAP 2.6's sense (the tables the
gate judges on).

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

### 5.2 Ranges: the model's for j, the actual one for us

X builds the ranges at a round's start by replaying the hand from its start, as S does, with
three differences in what reads each action:

- **j's actions** (an opponent with a profile): each hand's weight is multiplied by the mixed
  likelihood
  L_t(h) = w_t · π_θ̂_t(a_t | b_t(h)) + (1 - w_t) · ℓ_t(a_t | h),
  with θ̂_t and w_t read at the class of j's t-th decision, b_t(h) the hand's bucket then, π_θ̂
  F2's tilt of the floored σ̃* (over the mapped readings, 4.2) and ℓ_t S's own reading of that
  action (the blueprint over its mapped readings, or the solve S read it by in a searched
  multiway round), unfloored. Where S reads j by the blueprint this is exactly F2's
  `adjust_range` (w π_θ̂ + (1 - w) σ*). Because π_θ̂ comes from the floored σ̃*, a hand that σ*
  never plays that way keeps weight w · π_θ̂ > 0: a station's calls with air and a maniac's
  raises with trash stay in its range once the model has learned them.
- **Our own actions**: the strategy we actually played (S's solve, the blueprint, or a mixed
  round's behavioural mixture, 5.4). S reads our actions by the solve it played them from; after
  a round where X mixed, that is no longer our range.
- **Card removal** as today, and S's pruning (0.1% of the largest weight) only after the replay,
  so a hand isn't dropped for good at an early zero.

With w = 0 at every class the replay gives S's range for j (a test, within rounding);
`ranges=sigma` (S's own reading for j, unchanged) is the mode the bit-for-bit properties use
(5.7). Version 1 uses the model ranges only in X's own solve; S's reference solve and the
best-response passes (5.4) use S's belief about j's range and our actual range.

### 5.3 The data-biased restricted opponent in the solve

In each X solve of a pot of two (flop, turn, river), at each node I where opponent j acts:

σ'_j(a | h, I) = p(I) · π_θ̂(a | b(h), I) + (1 - p(I)) · σ_free(a | h, I),

where π_θ̂ is the model's strategy for j at I's class (F2's `tilt_table`, by bucket), σ_free is the
strategy the solver is learning for j (regret matching, as today), and the rest as follows:

- **σ* at I** is the blueprint's strategy at I's public state over its mapped readings (4.2),
  its actions matched to the node's actions by `TableBlueprint::menu_at`. The two-player solves
  already use the blueprint's menus, so a node's actions are the blueprint's except an action
  added off the tree, which takes the floor's share.
- **s(h)**, the hand's strength in j's range, is F2's: the place of h's bucket in j's solid
  (σ*-based) range. In a solve it is computed once from S's range for j at the round's root, by
  the street's buckets, and not updated down the tree (an approximation of F2's "range along the
  line", trade-off T7; the update after the hand keeps F2's exact form).
- **Which nodes.** Version 1 restricts j only at the nodes of the solve's own street (T8): the
  flop solve's flop nodes (its leaves stay free, below), the turn solve's turn nodes (not the
  river under it, which uses a smaller menu and is solved again with the restriction when the
  river comes), the river solve's river nodes.

and

p(I) = p_max · w(I) · m(I).

w(I) is the model's confidence at I's class. m(I), the **materiality**, is the largest over the
six features f of

m_f = ramp(P_f; 0.95, 0.99) · ramp(|μ_f|; 0.25, 0.50) · [n_eff,f ≥ 10],

P_f the posterior probability of the sign of θ_f at the class, μ_f its mean, n_eff,f its
effective sample (counted through the class hierarchy since 16 Dec 2026: the class's own
decisions plus its ancestors' evidence from outside it, each level's worth at most n0; the free
check found the class's own count alone under 10 in 300-hand streams, `PREREG_FC.md`,
Amendment 1), ramp(x; a, b) = min(1, max(0, (x - a) / (b - a))). The sign ramp was 0.80 to 0.95,
the notes' "some evidence" bar, until 23 Dec 2026: against σ*'s own play it found material classes
in 24.9% of X's commits, by chance (`PREREG_FC.md`, FC-A). The new ramp is Amendment 2's and has
not been run (`PARKED.md`). So m is 0 below its
bars (0.95, an effective sample of 10, a deviation of 0.25) and rises smoothly to 1, which keeps a few hands from flipping X's play in a class (an adversary could trigger a
jump cheaply). m > 0 somewhere in a round's tree is also the switch for running X's solve at all
(5.4): a model that has learned "this player plays like σ*" with high confidence costs no second
solve. The rate at which m > 0 against equilibrium players (R, lab_t, a lab blueprint of another
abstraction) is measured as a function of hands in the free check (11).

This is Johanson and Bowling's data-biased response (2009): the opponent is restricted per
information set, in proportion to the evidence there, instead of once at the root (the restricted
Nash response of Johanson, Zinkevich and Bowling 2007). It is the game in which a chance node
before each of j's restricted nodes sends play, with probability p(I), to a copy of the node where
j follows π_θ̂ and, with probability 1 - p(I), to a copy where j plays freely; our information
doesn't see the chance node. The solver runs that game without building the copies:

- **j's regrets at I** are the counterfactual values of j's actions minus **σ_free's** value at
  I (the free copy's baseline), with j's reach in the free copy (a factor 1 - p(I), the same in
  every iteration of a solve, so regret matching and DCFR's per-node discounting are unchanged
  by it). Using σ'_j's value as the baseline instead would shift every action's regret at I by
  the same amount each iteration, which regret matching is not invariant to.
- **The value passed up from I** is p(I) · v(π_θ̂) + (1 - p(I)) · v(σ_free); **the reach passed
  down** for our counterfactual values uses σ'_j. Our nodes are unchanged.

So our average strategy converges to the counter-strategy of the restricted game.

**In code**: a `restricted_at(node) -> Option<(p, fixed rows)>` beside `frozen_at` in
`subgame::cfr` (turn and river), and `Problem::restricted` beside `Problem::frozen` in `flop.rs`.
The fixed rows are built once per solve (Phase 10's estimate: 15 to 25 µs a node, a turn tree's
600 to 1,000 opponent nodes in 10 to 25 ms on one thread at 200 buckets; less on k10). With p = 0
at every node the solvers take the old path, bit for bit (tests on the river, the turn and the
flop). Before the river, turn and flop versions, the restricted CFR is checked on Leduc in
`toygames` against the explicit construction (the chance node and the two copies built as
nodes): game values and our average strategy within a tolerance written in the test.

**Best responses ignore the restriction.** `subgame::exploit` follows a frozen node even for the
best-responding player ("a frozen node is part of the game"), and the restriction is not part of
the game: in the best-response passes (5.4) j's restricted nodes are free nodes. The restriction
is a separate flag from `frozen_at`, never folded into it, and the passes read only `frozen_at`
(a test: on a river spot with p = 1, the best response to X's strategy without the restriction
is strictly above X's value against the model).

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
value between us and one opponent, so the reference here is S. Per opponent j the book keeps a
ledger in big blinds:

B_j = ε0 · n_j + γ · G_j - R_j,

n_j the searched pots of two X has played against j, G_j the gifts measured (below), R_j the risk
charged, and γ the funding rule: γ = 1 funds the budget from the gifts as Ganzfried and Sandholm
do, γ = 0 from the allowance alone (K2, 17). B_j can go negative (the gifts are summed
unclipped); then λ = 0.

**Units.** D and the charges are in big blinds per hand reaching the round's root, given the
realized public history; a gift is in big blinds per hand reaching j's decision. Each is counted
once for each hand that reaches it.

A searched round in which p = 0 at every node of j's (no material class anywhere in the tree)
is S's: S's machinery's solve with our actual range, which is S's own solve exactly when no
earlier round of the hand was mixed. **Each searched round against j with p > 0 somewhere in the
tree:**

1. **The reference solve**: S's machinery from the round's root, unrestricted, with S's belief
   about j's range and **our actual range** (5.2): "S from here". When no earlier round of the
   hand was mixed this is exactly S's own solve of the round.
2. **X's solve**: the model's range for j and our actual range (5.2), the restriction p(I)
   (5.3), the same menus, iterations and leaves; j's combos those live under either range.
3. **Two best-response passes over the same ranges**: j's range S's belief (pruned as S prunes
   it), ours our actual range, in both. BR(reference strategy) on the reference game; BR(X's
   strategy) on X's game with j's combos outside S's live set at weight 0 and j's restricted
   nodes free (5.3). D = BR(X's strategy) - BR(reference strategy) is the most an unrestricted
   opponent holding what S believes could gain from X's play of the round over S's from here.
4. **The round's strategy: the behavioural mixture.** λ = 1 if D ≤ 0, else
   min(1, max(0, B'_j) / D), B'_j the budget in the book's snapshot less the provisional charges
   of the earlier rounds of this hand's history. At each of our decisions in the round, holding
   h, X answers
   P(a | h) = q(h) · P_X(a | h) + (1 - q(h)) · P_S(a | h),
   q(h) = λ Π_k P_X(a_k | h) / (λ Π_k P_X(a_k | h) + (1 - λ) Π_k P_S(a_k | h)),
   the product over our earlier actions a_k in the round (q = λ at our first decision). This is
   the behavioural form (Kuhn 1953) of "follow X's solve for the whole round with probability λ,
   else the reference's", the choice made independently of our cards: it plays exactly as that
   mixture, nothing is drawn by X (the host draws the action from the probabilities, as today),
   so a match repeats, and LBR6, the replays and the latency harness all query the strategy the
   bound is about. A best response's value is convex in our strategy (the opponent maximizes a
   function linear in the mixture), so the round is exploitable by at most λ · BR(X) + (1 - λ) ·
   BR(reference): the round's extra over S from here is at most λ · D ≤ B'_j. (A draw keyed on our
   hole cards would split our range into a fixed partition, whose exploitability this doesn't
   bound; it is never used.)
5. **Charge**: λ · max(D, 0), computed from the hand's real history as a provisional charge
   (later rounds of the hand read it through B'_j) and committed to R_j only in `observe_hand`.
6. **Re-solves.** An action off the tree starts a new commit from that point: both solves run
   again from the round's root with the action added, our earlier decisions in the round frozen
   to the mixture's probabilities in both (so both hold our actual range), D' is measured on the
   new trees, λ' = min(1, max(0, B''_j) / D') with B''_j the budget left after this round's
   earlier charge, and λ' · max(D', 0) is charged as well. Charging both overstates the risk (the
   first charge covered a continuation that is no longer played); that errs on the safe side. In
   the app, when the clock lets S's re-solve run but not X's, λ' = 0 and the rest of the round is
   the reference re-solve (counted, 8).

Our range after a mixed round is the mixture's (5.2): the later rounds' solves, their reference
solves and their passes all use it.

**After each hand, the gifts.** At each of j's decisions on the real path of a searched pot of
two, from that round's reference solve (its average strategy σ_S for both players, S's belief
about j's range):

u(I, a) = Σ_h r_j(h) σ̃_S(a | h) · [v_j(I, h) - v_j(I, a, h)] / Σ_h r_j(h) σ̃_S(a | h),
g = u(I, a) - Σ_b P(b) u(I, b),

r_j j's reach-weighted range at I, σ̃_S j's strategy in the reference solve with a 2% floor (`gift_floor`),
v_j(I, h) j's counterfactual value at I under σ_S, v_j(I, a, h) the value of the action j took.
The weights are the posterior over j's hands given the action, under σ_S; P(b) is the probability
that σ_S takes b at I. (The second term since 23 Dec 2026, `PREREG_FC.md`, Amendment 2; g was u.)

- **Zero for an opponent who plays σ_S**, at any floor: Σ_a P(a) g(I, a) = 0 by the second
  term. Without the floor that term is 0 itself, since if j plays σ_S then
  E[u] = Σ_a P(a) Σ_h [r_j(h) σ_S(a | h) / P(a)] [v_j(I, h) - v_j(I, a, h)]
  = Σ_h r_j(h) [v_j(I, h) - Σ_a σ_S(a | h) v_j(I, a, h)] = 0, since v_j(I, h) is that average.
  The floor puts hands in the posterior that never take the action, at their regret, so u credits
  a perfect opponent. This was called a small bias here; the free check measured it at 30% of the
  credit R got (+4.2 of +14.2 bb in 405 hands), and the second term takes it off.
- **What it credits.** For an action outside σ_S's support the floor makes the posterior the
  range average, and g = Σ_h r_j(h) [v_j(I, h) - v_j(I, a, h)] / Σ_h r_j(h), positive. For an
  action inside it, at an approximate equilibrium every hand that takes it is nearly indifferent,
  so g is near 0: frequency deviations inside the support (a station calling too often with
  hands S also calls with) earn almost no credit. Most of G_j comes from actions outside S's
  support, plus S's approximation error, which is two-sided and averages out when summed
  unclipped.
- **The previous formula was wrong.** The first version of this design weighted by r_j(h)
  alone. That credits an opponent who plays σ_S exactly with a positive gift on average (the
  review's river example: 2.0 chips a decision from a player who made no mistake), so the budget
  would have grown against anyone. The unit test of that example expects exactly 0 under the
  formula above.
- **Read from the reference solve** even in mixed rounds, where Ganzfried and Sandholm read the
  gift against the strategy actually played: an approximation, so the free check reports the
  gifts both ways (from the reference solve, and with our strategy replaced by the mixture
  played).
- **Manipulable by beliefs.** The gift is measured against S's belief about j's range. An
  opponent whose real range differs can earn credit with actions that only look like mistakes
  (an overbet S thinks is a bad bluff, made with the nuts). The bait-and-switch condition and
  the frozen-book runs (12) measure what that costs.
- **The fallback** (`gifts=support`, the review's answer to question 2): credit only actions
  outside σ_S's support, each with the smallest regret over j's live range there, and nothing
  otherwise. Used if the free check shows the budget growing against R or lab_t.

G_j += g, unclipped. Decisions outside searched pots of two give no credit (conservative).

**What it guarantees, and what it doesn't.** Per round, against an unrestricted opponent holding
the range S believes it holds, X's extra exploitability over S from that round's start (with our
actual range) is at most λ · D, which is at most the budget then. That is all. The rounds' bounds
don't add up to a bound on the whole hand: each D uses the leaves' values, later rounds may be
mixed too, and each round's reference is S from there, not S's play of the whole hand. It doesn't
bound an opponent whose real range differs from S's beliefs (S isn't bounded there either), and
an opponent can bait across streets. Over a session, the risk charged against j is at most
ε0 · n_j + γ · G_j:

- under **γ = 1** (Ganzfried and Sandholm's form), X may risk what j has given. S collects the
  same gifts without risking anything, so against an adversary X can finish below S by up to
  G_j + ε0 · n_j, and the bait-and-switch condition (G4, X - S read at z > -2.5) can fail with
  the budget working as designed;
- under **γ = 0**, X risks only the allowance, so X - S ≥ -ε0 · n_j per opponent within the
  round-level bound, which is what G4 reads; ε0 is then set from the no-worse margin (K2).

The gate's exploiter conditions, the frozen-book runs and the bait-and-switch condition (12)
measure what the bound leaves out.

**Cost.** Two solves and two best-response passes in every round where X exploits (a best
response is one tree walk, a small fraction of a solve's iterations). Against equilibrium
opponents the materiality keeps p at 0 and X runs only the reference solve. Decision speed is
reported, not gated; the free check measures the ratio.

**The cheaper option (trade-off T3, not the default).** Phase 10's form: one solve, p_max capped
before solving from a ratio κ (extra exploitability per unit of p and of the size of θ̂, by
street) calibrated on the training tables, the best-response pass logged to check κ. It saves
about half of the search time in exploited rounds at an unknown cost in safety; it is built as an
option and judged later on the no-worse bar with the exploiter and bait-and-switch conditions,
and goes to Kevin before it is adopted (safeguard 1: an unknown cost counts as over the line).

As built (11 Dec 2026, K4: built and off): the predicted D is κ[street] times the commit's largest
`p × |θ̂|` over j's material nodes (|θ̂| the class's largest posterior mean), λ is the measured
form's `min(1, B / D)`, and the one solve holds j with `λ p` at each node, so λ = 0 is S's own
solve and λ = 1 the measured form's X solve (no mixture of two solves). The charge is λ D, the
gift table is the one solve's, and with λ > 0 the solve's unrestricted best response is logged.
κ is calibrated on measured commits of the training tables (every round report carries each
commit's `p × |θ̂|` beside its D): each street's 0.95 quantile of D / (`p × |θ̂|`), so κ's D covers
the measured D in 95% of commits (`tools/l3_kappa.py`; proposed, Kevin's with T3).

### 5.5 L3's constants (set on the training tables, frozen in `l3.json`)

| Constant | Meaning | Starting value (proposed) |
| --- | --- | --- |
| p_max | the most the opponent is held to the model at full confidence | 0.8 |
| materiality | the ramps of 5.3: sign probability, size, effective sample | 0.95 to 0.99 (Amendment 2, not run; 0.80 to 0.95 in every run so far), 0.25 to 0.50, at least 10 |
| ε0 | the allowance per searched pot of two against j, in big blinds | 0.05 under γ = 1; under γ = 0, from the no-worse margin (K2) |
| γ | the funding rule (5.4) | 1 in the free check, its shadow ledger at γ = 0 reported beside it; the gate's value is K2 |
| gifts | `posterior` (5.4) or `support` (the fallback) | `posterior` |
| B_start | each new opponent's budget | 0 |
| safety | `measured` (5.4), `kappa`, or `off` (for tests only, refused in judged runs) | `measured` |
| ranges | `model` (5.2) or `sigma` (S's reading for j in X's solve) | `model` |

The **shadow ledger**: beside the ledger that plays, X keeps for each opponent the ledger the
other γ would have had (the same D each round, its own λ and charges). It costs nothing (D is
measured anyway) and shows how much each rule lets X exploit; it never changes play.

The development procedure on the training tables, its seeds and what it may change are written
in the prototype's pre-registration before it starts.

### 5.6 Confidence grows with hands

w per class rises as n / (n + 20) with the decisions seen there (pooled with the broader classes
above it); p rises with w and with the materiality, and only where something material was found;
the budget rises with the allowance and, under γ = 1, the measured gifts. A new opponent meets
S; a player who changes style loses most of its confidence at the change point. The free check
reports the learning curve: X - S by hands into the session, in blocks of 50.

### 5.7 Properties that are tests

1. An empty book: X plays S's probabilities at every decision, bit for bit.
2. `safety=measured` with B_j = 0, ε0 = 0: λ = 0 in every round with D > 0, X mixes only where
   D ≤ 0, and the ledger never goes below 0.
3. p = 0 everywhere, `ranges=sigma`, and no earlier mixed round in the hand: X's solve is S's
   solve, bit for bit. (After a mixed round our range is the mixture's, so S's own solve no
   longer applies; the property is stated and tested for the rounds it holds in.)
4. X's play before the flop, in multiway rounds and in fallbacks is S's at every book state.
5. X's answers are the behavioural mixture of its two solves and never depend on our hole cards
   through a branch choice; our range after a mixed round is the mixture's, in X's later solves,
   the reference solves and both passes.
6. Queries are pure: any number of queries, in any order, from any thread, leave the book bytes
   and the ledger unchanged and give the same answers.

## 6. The book: data format and persistence

**One file per book**, written only where rule 4 allows (7): today in the simulator's and the
arena's work folders, never in the repository, never in the app's data folder. Book files take
the extension `.psbook`; `.gitignore` lists it, and a repository test fails if any tracked file
starts with `PSOPBK1`.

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
  "generation": 1800,
  "hands": 1800,
  "players": [
    {"id": "sim:station0", "slot": 0, "hands": 1800, "searched_pots": 212,
     "gifts_bb": 3.1, "gifts_played_bb": 2.9, "risk_bb": 12.4, "budget_bb": 1.3,
     "shadow": {"gamma": 0, "risk_bb": 10.6, "budget_bb": 0.0}, "changes": 0}
  ]
}
```

**Rules.** Saved atomically (a temporary file, written, flushed, renamed over the old one), at the
end of a session and every 100 hands, so a crash loses at most 100 hands. Refused on load, with a
message that says why: a bad checksum, an unknown magic or version, an environment the caller
may not open (7.1: a `simulator` or `arena` book opens in either of those two, both ours; a
`live` book never opens, since no live environment is authorized), a σ* whose file sha256 or read
rules differ from the agent's (θ is a deviation from one σ*; a book built on another blueprint
means something else), or an id outside the book's namespace. Nothing else is in the file: no
timestamps of real play, no screen names, no cards except the showdowns F2 keeps for the notes.

**Size.** F2's estimate for six-max is at most 1.59 MB a player in memory with the spare copy, and
the file holds one copy; a table's five opponents, under 10 MB. Measured in the prototype (M2-6).

**Across tables and sessions.** A host that names a book (`book=PATH`) loads it at the start (or
starts it empty if the file doesn't exist) and saves it at the end. The same bot at another table
finds its own profile (4.3). In judged runs every stream starts from an empty book, as Phase 10
required ("never carried from tuning tables into a judged run"); carried books are measured in a
reported condition (12, warm start), and frozen books in the frozen-book runs (9, 12).

## 7. Safety

### 7.1 Rule 4: our own bots only, off by default, not possible against a live site

1. **Off by default, strictly parsed.** Adaptation runs only for a name with `adapt=on`. Every
   existing name, tool and default is unchanged. Unknown options and malformed values in an X
   name are errors, never a silent fallback to S.
2. **An environment is required, and only our own are accepted.** `oppmodel::env::Environment` is
   `Simulator`, `Arena` or `Live(name)`. A book, an `Observer6` and X can be made only with one.
   `Live(name)` is refused unless `name`, normalized (case and spaces), is in
   `AUTHORIZED_LIVE_ENVIRONMENTS`, a constant that is empty today. A test reads
   `AUTHORIZATION.md`'s table of environments authorized for opponent notes (added by this
   design's first code PR, empty, under the status table) and fails if the constant and the
   table differ, so neither changes without the other. The test **fails closed**: a missing
   heading, a missing table or a table it can't parse is a failure, never an empty list. The
   table's header says that an environment is listed only on written authorization that covers
   opponent notes or profiling specifically: the current platform record authorizes capture, OCR,
   the decision engine and their measurement on designated testing accounts, which doesn't
   include opponent profiling, and "material expansions of scope require additional written
   authorization" (`AUTHORIZATION.md`). The table changes only when Kevin records such an
   authorization there.
3. **The app has no path to it.** A test walks the import closure of the app's entry point
   (`app.main` and every module reachable from it, through `tools/` or the bindings, tests
   excluded) and fails if any of those modules mentions the adaptive names or calls (`adapt=`,
   `observe_hand`, `save_book`, `load_book`, `new_stream`, `Environment`). At run time, the
   binding refuses an `adapt=on` name in a process that has loaded any of the app's reader,
   capture, vision, recognition, interact or UI modules (`app.capture`, `app.recognition`,
   `app.vision`, `app.interact`, `app.ui`): a tripwire against a helper that slips past the scan.
   The app doesn't connect a Rust agent at all today (the app bridge is paused); when L5 connects
   one, it passes `Live(platform)`, which is refused.
4. **The environment is self-declared, and that is stated.** Nothing in code can stop a host from
   declaring `Simulator` while reading a live table, and ids are host strings (`sim:<anything>`
   passes the namespace check). Where it is cheap, the Rust constructors of `Simulator` and
   `Arena` are crate-private and reached only through the arena's and LBR6's runners and one
   binding entry used by `tools/simulate.py` and `tools/compare.py`; the tripwire (3) covers the
   app. The guards make an accidental or casual use impossible and a deliberate one visible in
   review; they can't stop a deliberate code change, and CLAUDE.md forbids loosening a test to
   make a check pass.
5. **Book files are tagged.** A book records its environment; `simulator` and `arena` books open
   only in those two environments, and ids must carry the environment's prefix (4.3).
6. **Notes.** The note page (`oppmodel::page`) is generated only from a book whose environment is
   `Simulator` or `Arena`.
7. **Book files never enter the repository**: the `.gitignore` pattern and the repository test
   (6).

### 7.2 Strategic safety: what keeps X from becoming exploitable

| Layer | Mechanism | Checked by |
| --- | --- | --- |
| The model | Partial pooling toward σ*, confidence w, forgetting, the change detector, the floor (F2) | M1-6, N1-6; θ̂ near 0 against R, lab_t and a blueprint of another abstraction (the free check) |
| The restriction | p = p_max · w · m: little data or nothing material, no restriction; m rises smoothly | the learning curve; the materiality rate against equilibrium fields; tests 5.7 |
| The budget | 5.4: per round, extra exploitability over S from there at most the budget, played as the behavioural mixture; funded by the allowance and (γ = 1) the measured gifts | the ledgers (played and shadow) in every report; G3, G3f and G4 |
| The scope | Version 1 changes only searched pots of two | test 5.7 (4) |
| The gate | The exploiter condition, the frozen-book exploiter runs, a bait-and-switch adversary and a non-σ* equilibrium field, against S as the anchor | G2b', G3, G3f, G4 (12) |

## 8. Decision time and the 10 s deadline

**Research (every match, every gate).** No clock: fixed iteration counts, so a match repeats
exactly. Speed is reported for X as for every major version (ROADMAP 2.12), never a gate.

**The app (L5's track, the mechanism built now).** X sits behind `arena::latency::Guarded` with a
10 s deadline and a margin (500 ms by default; set on the app's machine with L5): if X hasn't
answered by the guard time, the blueprint's move at that state answers, and a legal action comes
back before the deadline even when X is late, stuck, panics or answers illegally. Inside X, under
its clock guard (`Limit`, `--clock-ms`):

1. the blueprint's move is always available (the guard's fallback);
2. the reference solve runs first, under S's own clock rules, exactly as S would;
3. X's solve and the two best-response passes run only if, by the reference solve's time and the
   mean iteration time, they fit in what is left; otherwise λ = 0 for the round (counted as
   `l3_skipped_clock`);
4. a re-solve after an action off the tree (5.4, step 6): if S's re-solve fits but X's doesn't,
   λ' = 0 and the rest of the round is the reference re-solve (counted as
   `l3_skipped_clock_resolve`), accounted as step 6 says;
5. the update after a hand never blocks a decision (3, threads).

**`Guarded` and the end of a hand.** Today `Guarded::end_hand` skips the agent while a timed-out
decision is still pending (`with_agent`). An adaptive agent would then miss exactly the slow
hands, the big searched pots where it exploited, and their charges would be lost (not
conservative). The fix in this design's first code PR: `Guarded` keeps an owned copy of each
finished hand and delivers it, in order, once the agent is free; it never drops one. Stateless
agents are unaffected (a test that their rows are unchanged).

So the layer can only add time where it fits, and the deadline holds whatever happens. What can't
be promised here: S_pf itself on this container takes 16.0 s at p95, 28.9 s at p99 and 51.7 s at
worst on one thread (`../s1b/b_lab/results_pf/README.md`, "Speed"), so under a 10 s guard on this
machine S already falls back to the blueprint on more than 5% of decisions, and X's second solve
fits only where the reference took under about half the time. How often X exploits within 10 s
on Kevin's Mac depends on L5's agent and machine.

**What the latency harness measures** (the prototype, on the container, the registered set of
S_pf's speed run: 300 deals on seed 1,301,538, 800 decisions; and a set recorded at the training
tables' bots, so the opponents deviate):

| Run | Agent | Reported |
| --- | --- | --- |
| L-S | S_pf | p50, p95, p99, worst; by street and pot type |
| L-0 | X with an empty book | the same; its decisions must equal L-S's bit for bit and its times are the layer's fixed overhead |
| L-W | X with a frozen warm book (10,000 hands of the stations table, `frozen=1`, every opponent material, B_j large so X's solve always runs) | the same; the worst case for time |
| L-Wc | L-W with `--clock-ms 9500` behind `Guarded` at 10 s, on one thread **and at the thread count the app will have** (and on Kevin's Mac when convenient) | fallbacks by cause, `l3_skipped_clock` and `l3_skipped_clock_resolve`, deadline violations (must be 0), and the share of rounds with p > 0 where X's solve actually ran (the share of the gain the deadline keeps) |

Beside them: the layer's own time per decision, split (model reads and the range replay, building
the restricted rows, X's solve, the best-response passes, the gifts after the hand), and M2-6,
F2's micro-benchmark on six-max σ* (a read, a range factor, the update after a hand by players in
it, memory a player). The added time is X's time minus S's on the same decision, paired.

**Levers for the deployment track** (none needed in research, listed for L5): run the reference
and X's solves at once on half the threads each; warm-start X's solve from the reference's (the
same tree); start the reference solve at the street's card when the opponent acts first.

## 9. Hosts, sessions and no leakage

**The rule (Phase 10's O4).** X never learns from one replay of a deal before playing another
replay of the same deal: it would have seen cards it then plays against.

**compare.py, a session mode** (`--sessions M`, proposed): X must be the base variant (it plays
every hand and learns from its own hands); S is the other variant, asked at each of X's decisions
and replaying the hand when they part, as today. The hands are the duplicate method's hands,
reordered: a session is M decks; within it, stream r plays rotation r of the session's decks in
order, each stream starting from an empty book (or a named one, in warm-start runs), and the six
streams follow one another. The same decks, seats, keyed bot randomness and "replayed 6 times"
resampling. `--jobs` splits by session. With X as the base the report's difference is S - X; the
session mode prints it as X - S. In detail:

- **Hand numbers.** The simulator's switcher picks its style from the hand number
  (`phases[((number + 7j) // 30) % 2]`), and the duplicate method numbers hand k = 6d + r as
  k + 1, so in a stream (one rotation, decks in order) the numbers step by 6 and the switcher
  would change style every 5 of the stream's hands instead of every 30. The session mode numbers
  hands by their place in the session, number = s · M + d + 1 for deck d of session s (the same
  for the six rotations of a deck), so the held-out switcher, and any later bot whose play reads
  the hand number (Phase 10's drifter and counter), behaves in each stream as designed; G1 meets
  that switcher. The bots' random draws are keyed by deck and rotation (`rng_key`), not by the
  number, so nothing else changes.
- **When the book learns.** `observe_hand` runs once per hand, after every play of that hand
  (X's first play, S's replay and all the resample plays), with the first play's record only.
  The resample plays deal fresh cards from the split and must not meet a book that has seen the
  first play's showdown.
- **Streams.** `new_stream` resets the book (or loads the named one), the ledgers, the counters
  and the caches; the cache generation keeps growing (3). After `new_stream` the object is
  indistinguishable from a fresh one: book bytes, ledgers, caches and counters (a test, since
  `_STRATEGIES` keeps one object per name per process and a worker plays several sessions).
- **Not reused**: compare.py's `--profiles` ordering plays a deck's six rotations back to back
  with one profile store, the leakage O4 forbids (pre-existing, outside this work).
- **Session length** is part of what is measured (X's edge grows with hands seen): pre-registered
  with its reason for every reading (the free check 300 hands; G1 proposed 500, Phase 10's,
  after the free check's learning curve), and listed as trade-off T10.
- **Restarts.** A session is the restart unit: results are written per finished session, and a
  session killed midway (a reclaimed container) runs again from its start, which is
  deterministic. No mid-session resume.

**Standard errors.** Within a stream X's play at deck d depends on the decks before it, so hands
are not independent across decks: a session whose early hands mislead the model stays worse. The
judged SE takes the **session** as the unit (the sum over its decks and rotations); the deck-unit
SE is reported beside it, and their ratio says how much the learning correlates hands. With few
sessions a normal reference is anti-conservative, so any reading on fewer than 30 sessions uses
the t distribution with (sessions - 1) degrees of freedom at the same tail probability as the
written z (a cluster bootstrap instead, if a pre-registration says so). Sequential looks (G1) fall
only at session boundaries, the first after at least 30 sessions, the SE at each look formed from
the finished sessions so far.

**A check of the reordering**: with two stateless variants (S against R), the session mode's
results equal the duplicate method's exactly, hand for hand, at every table without a bot that
reads the hand number; at the tables with one, the duplicate method is given the session mode's
numbers (a test hook) and the equality is checked there too (a test, and a step of the free
check's equivalence).

**The arena** (`MatchConfig::fixed_rotation(r)`, proposed): plain play with every deal at rotation
r, on one thread in deal order; six runs make the duplicate set, their rows pair by deal and
rotation with an ordinary duplicate match's rows (the same hands). X's player keeps its book for
the run; `end_hand` gives it the hand (the view's `shown`, the ids of the places).

**LBR6** (`search lbr6 --against` an X name):

- **Five places, five X instances.** LBR6 seats one strategy object at every non-LBR place. For
  X, a wrapper holds five independent X instances, one per place, each with its own book,
  learning from its own seat (its own cards, what it saw), and dispatches each query to the
  instance at the acting place. Each instance models the LBR6 seat and the other four as it
  models anyone (ids, 4.3).
- **Learning runs** (G3, FC-E1): six fixed-rotation streams per shard (each rotation of the
  shard's deals in deal order), never LBR6's duplicate replays, which would replay a board to an
  X that has just learned from it. The six streams' sum for a deal pairs with S's per-deal sum
  over its six replays, the form S_pf's rows have.
- **Frozen-book runs** (G3f, FC-E2): X with `frozen=1` is stateless (its book and ledger never
  change), so these run in LBR6's ordinary duplicate mode and pair directly with S's rows. The
  bait profile is mapped to the LBR6 seat by `alias=<LBR6 id>=<book id>` (allowed only with
  `frozen=1`); the other places' profiles are empty.
- LBR6's questions to X ("what would you do with these cards here") read X's snapshot and never
  update it (pure queries, 3).
- **Equivalence**: X with `adapt=on` and an empty frozen book, in the six-stream mode, reproduces
  S's LBR6 rows on a shard bit for bit.

**The bindings.** `Strategy` with an X name holds the book; `new_stream(id, book=None)`,
`observe_hand(final_state, ids, shown)` (once per hand, after all its plays), `save_book(path)`,
`load_book(path)`, and `ledger()` for reports. `probabilities` is unchanged in form and pure.

## 10. Tests (the prototype)

Every new path gets unit tests and an integration test; the bit-for-bit properties are the
backbone. Tolerances for the statistical ones are written in the test before it first runs.

| Part | Tests |
| --- | --- |
| Observer6 | On constructed six-max hands: every opponent decision read, σ* rows sum to 1, the taken action's index right on the menu, the mapping's readings and their probabilities off it and after an earlier off-tree action (`decision_points_mapped`); classes as `situation_of`; shown cards only at forced showdowns; combos with card removal by what we saw; one action and off-tree decisions left out. Heads-up `Observer` results unchanged (F2's tests pass as they are). R's decisions after an off-tree bet of ours leave θ̂ near 0 and no class material |
| Model on six-max | Recovery: a synthetic six-max player playing σ* tilted by a known θ at two classes, θ recovered within the tolerance of F2's `recover.rs`; a seat playing σ* (R) leaves θ̂ near 0 (no material class after 2,000 hands) |
| Ranges | With w = 0 at every class the replay gives S's range for j (within rounding); a hand whose bucket σ* never plays that way keeps weight w · π_θ̂ after the action; pruning only after the replay; our range after a mixed round is the mixture's, in X's solve, the reference solve and both passes |
| Book | Round trip byte for byte; refusals (checksum, magic, version, environment, σ* sha256, read rules, id namespace), each with its message; an interrupted save leaves the old file readable; ids survive reordering of seats and tables |
| Rule 4 | Off by default (names without `adapt=on` give S's objects, bit for bit); unknown and malformed options refused; `Live(_)` refused, names normalized; the constant equals `AUTHORIZATION.md`'s table (empty), failing closed when the heading or table is missing or unparsable; the import-closure scan from `app.main`; the binding's tripwire with an app module loaded; notes refused for a `Live` book; no tracked file starts with `PSOPBK1` |
| Restriction (Leduc first, then river, turn, flop) | The restricted CFR equals the explicit chance-node construction on Leduc (`toygames`): values and our average strategy within the written tolerance; p = 0: bit for bit the old solve; p = 1 at every opponent node: our strategy is a best response to the fixed model (its value within tolerance of a direct best response against the fixed strategy); 0 < p < 1 on a set of spots: our value against the model rises and our exploitability (honest best response) rises with p; restricted and frozen nodes together; the best-response passes treat restricted nodes as free (with p = 1 on a river spot, BR(X) is strictly above X's value against the model) |
| Adapt (X) | 5.7's six properties; the behavioural mixture's probabilities equal the mixed strategy's realization weights on a hand-built round (Kuhn's form) and never depend on hole cards for the branch; caches keyed by generation and range digest (no stale solve after an update, no reference solve served for another own range); the gift on the review's pure-strategy river example is exactly 0 (2.0 under the old formula); gifts against σ_S's own play average 0 within the written tolerance; the out-of-support gift on a hand-built spot equals its hand computation; the ledger after a known sequence of rounds, in big blinds per hand reaching the root, against a hand computation on a river spot; λ = 0 when B is negative; the shadow ledger; `l3_skipped_clock` and `l3_skipped_clock_resolve` under a short clock |
| Pure queries | 10,000 random queries, in random order, from several threads leave the book bytes and the ledgers unchanged and give the same answers |
| Hosts | compare's session mode with S against R equals the duplicate method hand for hand (tables without hand-number bots; with them, given the same numbers); the switcher's phase in session mode changes every 30 stream hands; `observe_hand` called once per hand after all its plays, never from the resample plays; the generation grows across `new_stream`; a fresh-object equivalence after `new_stream`; the session SE and its t reference against a hand computation; the arena's fixed rotations give the duplicate match's rows; LBR6's six-stream mode with an empty frozen book reproduces S's rows; LBR6's queries leave the books unchanged; the five-instance wrapper dispatches by place |
| Deadline | `Guarded` over an X made slow by a test hook answers with the blueprint's move before the deadline; `Guarded` delivers every `end_hand` exactly once, in order, with a slow agent, and stateless agents' rows are unchanged; the update thread never blocks a decision (a test that holds the update and times a decision) |

Python tests go in `app/tests` or `tools/tests` as the suite has them, Rust tests in each crate's
`tests/`. CI's rule holds: nothing skipped; slow ones `#[ignore]` and run by `rust-slow.yml`.

## 11. The free check at lab scale (outline; registered in step 2)

Safeguard 2's small version, at $0 in the container, against every kind of opponent the gate uses
that exists in the training set: the training tables, bets off the agent's menu, and equilibrium
fields that are and aren't σ*. **X** is S_pf on lab_n with `adapt=on` (γ = 1, its shadow ledger at
γ = 0); **S** is S_pf. Fixed in `PREREG_FC.md` before any run, after a timing pilot that is never
pooled:

| | Measure | Size (proposed) | Reading |
| --- | --- | --- | --- |
| FC-T | X - S at each of the seven training tables, compare.py session mode, "replayed 6 times", luck-adjusted; pooled with the session as the unit | 10,800 hands a table: 6 sessions of 300 decks (streams of 300 hands) | **Stop** if pooled z < -2 (42 sessions, t with 41 degrees of freedom at the same tail probability) or any table z < -2.5 (per table on the deck-unit SE, flagged as approximate with six sessions; anti-conservative, which only makes stopping likelier) |
| FC-E1 | LBR6-wide-T against X minus against S_pf, X learning, six fixed-rotation streams a shard, paired by deal with S_pf's judged rows (seed 1,301,536; `../s1b/b_lab/results_pf`) | 2,400 deals (20 shards of 120) | **Stop** if Δ + 1.96 SE ≥ 20 (Te, provisional) |
| FC-E2 | The frozen-book runs: LBR6-wide-T against X with `frozen=1` and a bait book (the end book of one stream each at the stations, nits and maniacs tables, from FC-T; the bait bot's profile on the LBR6 seat), the ledger (a) at its end-of-bait value and (b) unlimited, minus against S_pf, duplicate mode, paired by deal with S_pf's rows | 1,200 deals for each of the six books and ledgers (10 shards) | **Stop** if (a)'s Δ + 1.96 SE ≥ 20 for any bait; (b) reported (what the restriction alone costs: the size κ would have to control) |
| FC-A | X at one seat among five R minus S_pf there, paired with (b)'s arena rows (seed 1,301,537), fixed-rotation sessions | 1,215 deals (3 shards) | Reported; **stop** if \|x\| > 2.5 SE or the book finds material classes against R in more than 5% of R's decisions (σ* is R, so the model should find nothing) |
| FC-A2 | The same among five **lab_t** (a sibling training of lab_n's own spec: equilibrium-trained, not σ*) and among five of a lab blueprint of **another abstraction** trained here at $0 (proposed lab_n's spec with 20 buckets, about an hour of training); X and S both played fresh, paired by deal and rotation | 1,215 deals each | **Stop** on FC-A's two rules for each field; the materiality rate against each field by hands into the session reported |
| FC-B | X - B0 and S - B0 at the training tables (ROADMAP section 8's B0 line for six-max free checks), X in session mode | 2 sessions of 300 decks a table | Reported |
| FC-M | M1-6 and N1-6 on the training bots from FC-T's streams: the model's log-loss on each stream's last 100 hands against σ* and against B0-like counts; confident notes against an oracle (200,000 hands of each style) | from FC-T | Reported (the judged M1-6 and N1-6 run on development bots before the gate) |
| FC-S | The latency runs of section 8, one thread and the app's thread count | 800 decisions | Reported |

**Before pairing with old rows** (FC-E and FC-A pair with rows made by an earlier build): one
shard of each is played again with the current build and must equal its old rows bit for bit,
for S_pf; otherwise the pairing waits for a fix. (L-0 shows that X with an empty book equals
today's S; this shows that today's S equals the rows.)

Also reported: the learning curve, X's decisions and differences by street and pot type, the share
of rounds exploited, λ's distribution under the played ledger and the shadow ledger, D by street,
the gifts by source (outside S's support or inside) and read both ways (5.4), the ledgers by bot,
the materiality rate against each equilibrium field by hands, `l3_skipped_clock`, the off-tree
share. **Any systematic problem** (a budget that only falls, gifts that grow against R or lab_t, a
detector that fires on stable bots, a θ̂ that drifts against R) stops the check and is reported
before anything is paid.

**Compute**: S_pf's T took 68.2 CPU-hours for 75,600 hands in this container type; FC-T asks both
X (every hand) and S (every decision, and replays) for about 2 to 3 times that, about 150 to 200
CPU-hours, about two days on 4 cores; FC-E1 about 25, FC-E2 about 75 (six runs of 1,200 deals),
FC-A about 10, FC-A2 about 40 with the training, FC-B about 30. In all about 330 to 380
CPU-hours, about four days on 4 cores. All $0. The pre-registration fixes the sizes after the
pilot's timing and may shrink FC-T's hands, or FC-E2's deals, with the reason written down.

**Seeds** (proposed): the L3 sub-block 1,311,001 to 1,312,000 of the roadmap's "later" range,
unallocated today, allocated in `docs/research/seeds.json` with the pre-registration (FC-E and
FC-A reuse S_pf's and (b)'s seeds 1,301,536 and 1,301,537 on purpose, to pair with their rows,
listed as such in the pre-registration).

**Files**: lab_n.bps, its leaf and pfleaf (sha256s in `../s1b/b_lab/PREREG_PF.md`), from the
encrypted branch or Kevin's Mac; lab_t.bps (sha256 `e6e842e9...`, `../s1b/b_lab/pf/tradeoffs/PREREG.md`,
Amendment 1), from its encrypted branch. The key reaches the worker by a channel the manager
names, never the repository.

## 12. The gate (ROADMAP 5.8; numbers proposed)

Run on the incumbent at the time (the searcher on S1b's blueprint), X against S on that
searcher, after the checks before it pass. Conditions:

| | Condition | Reading | Opponents and bet sizes (safeguard 3) |
| --- | --- | --- | --- |
| G1 | **Gains against imperfect bots**: X - S, the development tables pooled (the four held-out tables, and fresh development tables if built by then), compare.py session mode (sessions of a pre-registered length, proposed 500 hands), "replayed 6 times" | z ≥ 2.5, session-unit SE (t below 30 sessions); sequential looks allowed (case A, rule 1) at session boundaries, the first after 30 sessions | held-out bot families (overbets 1.1 to 1.8 pots, min-bets, a trapper, a mimic, switchers changing style every 30 hands of play, regulars, wildcards); their own sizes |
| G2a | **No worse against equilibrium agents, the incumbent's field**: X - S, each at one seat among five of the incumbent's blueprint, arena, fixed-rotation sessions, paired by deal | x - 2.5 SE > -2.0 bb/100 | the blueprint's menu only. The field is σ* itself, so this mainly checks that the model finds nothing where nothing differs |
| G2b | **No worse against PIR**: the same among five PIR-1 at the same blueprint and budget | x - 2.5 SE > -2.0 | PIR's search menus. **Blocked until PIR-1 is built** (ROADMAP section 6; a technical blocker); it stays in the gate as written |
| G2b' | **Interim stand-in (Kevin, 11 Dec 2026: 17, K1)**: the same among five of a strong equilibrium-trained blueprint that is not σ*, R0 (Mark 3's 1,024M file with the play-time fixes), with the share of that field's decisions in material classes reported | x - 2.5 SE > -2.0 | that blueprint's menu (its off-tree rule and purification, for R0). A stated exception: both are in the training set (ROADMAP 2.6), like the equilibrium board's. When PIR-1 is built, G2b runs as written and G2b' is reported |
| G3 | **The exploiter condition** (ROADMAP 2.2): for each e in D (LBR6, LBR6-wide-H; ABR6 if built), Δe = (e against X) - (e against S), paired by deal, X learning in six-stream sessions | Δe + 1.96 SE < Te (Kevin's Te); read once | LBR6's pot and all in; wide-H's held-out grid (0.35, 0.8, 1.4, 3 pots, opens 2.2x, 4x, 6x) |
| G3f | **The frozen-book exploiter measurement** (the review's finding 5): LBR6-wide-H against X with a frozen bait book (stations, nits, maniacs, built on the training tables) and the ledger at its end-of-bait value, minus against S, duplicate mode, paired by deal; the unlimited ledger reported | Δ + 1.96 SE < Te on each bait (proposed); judged (Kevin, 11 Dec 2026: 17, K3); read once | wide-H's held-out grid |
| G4 | **Bounded loss against a bait-and-switch adversary**: one seat plays a training style (station bait, then nit bait) for 200 hands and then LBR6-wide-H for 400, the other four the incumbent's blueprint; X - S session totals | z > -2.5 on each bait (Phase 10's E5, Kevin's weak reading). Under γ = 1 it can fail with the budget working as designed (5.4); that reading is part of K2 | the bait's sizes, then wide-H's grid |
| G5 | **Repeat**: G1 to G4 on fresh seeds | each by its own rule | |

Promotion: all judged conditions pass. X then replaces S as the searcher.

**Before the gate (pass or stop; read once, never used to change a constant)**: M1-6 on the
development bots (F2's bar: log-loss at least 5% below σ* and below the B0-like counts, paired
over sessions, z ≥ 2.5); N1-6 (confident notes' precision at least 0.90 pooled); the free check at
the incumbent's scale (training tables, LBR6-wide-T, the frozen-book runs, and the non-σ*
equilibrium fields, as section 11); the latency report; the independent review (safeguard 4) of
the paid plan.

**Reported, never judged**: the training tables per table; B0 head to head at the training and
development tables (the exploitative board); the learning curves; a warm-start condition (books
carried from earlier sessions of the same bots on other seeds); the ledgers (played and shadow);
decision speed; the model's checks.

**Power** (from Phase 10's heads-up figures, to be replaced by the free check's sd): X - S differs
in far more hands than S_pf - S did (exploitation changes play in most pots of two against a
modelled bot), so its sd is larger; G1's N comes from the pilot by the sizing rule (ROADMAP 2.1)
at an edge proposed after the free check. G4 can only catch a large loss (LBR's variance
dominates); G3f has LBR's usual paired power, and the budget is what bounds the loss in
principle.

**Cost**: ROADMAP 5.8's $50 to $150, central $80, re-estimated from the free check's measured
CPU per hand (with G3f and G2b' added) before any cap goes to Kevin.

## 13. Build order and versions

| Version | Contents | Cost | Ends with |
| --- | --- | --- | --- |
| **L3.0, the prototype** (step 2) | Observer6 over the mapped readings, the book, the guards, the restriction in both two-player solvers (checked on Leduc first), X version 1 with the measured budget as the behavioural mixture, the gifts (posterior form and the support fallback), the shadow ledger, `Guarded`'s end-of-hand queue, the hosts' session modes (compare.py, the arena, LBR6's five instances and six streams, frozen-book runs), the latency runs, the κ option built but off | $0 | the free check read once; a report to the manager |
| L3.1 | The restriction in the multiway solver (`multi`'s MCCFR, the same per-node mix) with its own measured budget; the flop's model lane; the bait-and-switch adversary (needs the simulator's styles in the arena, Phase 10 F1, from F2's port in `oppmodel`'s check binary, with O2's equivalence check: the same action frequencies within 4 SE over 100,000 decisions); M1-6 and N1-6 on development bots | $0 | a second free check |
| L3.2 | Preflop: the restricted opponent in the preflop search of pots of two; a number per menu size at L1 and L2 (F2's open item); then, only if L3.1 shows the value is there, multiway preflop (unbuilt in S) | $0 | a third free check |
| L3.3 | The gate (12) on the incumbent | $50 to $150, cap to Kevin | promotion or not |

Each version keeps every earlier test passing; each new place where X may differ from S gets its
own safety measurement before it is turned on.

## 14. Trade-offs (safeguard 1) and risks

**Trade-offs listed** (each a choice at a possible cost to play or a gain left out):

| | Choice | Cost to play against S | Measured by |
| --- | --- | --- | --- |
| T1 | Version 1 exploits only in searched pots of two | none against S (X is S elsewhere); a gain left out, unknown | X's differences by pot type (FC-T) |
| T2 | Free lanes at the flop's leaves | none against S; a gain left out | L3.1's model lane against version 1 |
| T3 | The κ option instead of the measured budget | unknown (counts as over 2 bb/100): **to Kevin before adoption** | G3, G3f, G4 on the option; FC-E2 (b) sizes it |
| T4 | Under the app's clock, X's solve (or re-solve) dropped when it doesn't fit | the gain in those rounds; never below S under the same clock | `l3_skipped_clock`, `l3_skipped_clock_resolve`, the share of wanted rounds where X ran |
| T5 | The free check's size (10,800 hands a table, six sessions) | none (a check, not a gate); low power per table | stated MDEs |
| T6 | k10 buckets on the lab bot | prototype only | the gate runs on the incumbent's buckets |
| T7 | s(h) read once at the round's root, not updated down the tree | a gain left out, unknown (wrong exactly after raises, where the bluffing and trapping features matter); bounded against S by the budget | a later build updating s(h) at raises, against version 1 on the training tables |
| T8 | The restriction only at the solve's own street | a gain left out, unknown; bounded by the budget | the share of j's decisions in a hand that are restricted; T2's lane |
| T9 | The materiality bar and its ramp (0.95 to 0.99 in Amendment 2, not run; 0.25 to 0.50, n_eff 10) | a gain left out where the evidence is real but under the bar; bounded by the budget | the materiality rate against equilibrium fields and against the training bots, by hands |
| T10 | The session length (300 hands in the free check, 500 proposed for G1) | none to play; shorter sessions give more units for the same hands but understate the gain | the learning curve; the session length is pre-registered with the estimand |
| T11 | X's caches cleared at every observed hand | time only, no play | the layer's time split (8) |
| T12 | Gifts read from the reference solve, not the mixture played; the posterior form credits little for frequency deviations inside S's support | under γ = 1, a budget smaller (or larger) than Ganzfried and Sandholm's accounting; a gain left out where gifts are under-credited | the gifts both ways and by source (11); the shadow ledger |
| T13 | Re-solves charged twice (step 6) | a gain left out where re-solves are frequent; never a risk | the share of mixed rounds with a re-solve, and their charges |

**Risks.**

1. **The model's family is too narrow** for some bots (F2's risk 4): a bot whose deviation the six
   features can't express is predicted no better than σ*. M1-6 per bot shows where.
2. **σ* is a lab blueprint** whose own errors look like deviations. Against R the model must find
   nothing (FC-A); against lab_t and another abstraction, little (FC-A2).
3. **Ranges built from a wrong model** can mislead every later solve in the hand. The budget
   measures the cost against S's beliefs; G3, G3f and G4 measure the rest.
4. **Sessions correlate hands**; the session unit fixes the SE at the price of fewer units, and
   the t reference covers the few-session readings.
5. **Speed**: the second solve roughly doubles the time of exploited rounds. Reported; T3 is the
   lever if it matters for strength per dollar.
6. **The opponents are bots, not people.** Held-out bots judge; nothing in the model is
   bot-specific.
7. **The gifts depend on S's beliefs** and can be earned by actions that only look like mistakes
   (5.4). Under γ = 1 an adversary can fund X's risk that way; G4 and G3f measure it, and γ = 0
   removes it (K2).
8. **The budget may bind too hard to gain**: under the posterior gifts most credit comes from
   actions outside S's support, so against bots whose mistakes are frequencies inside it X may
   exploit little. The shadow ledger and λ's distribution show it in the free check, before
   anything is paid.

The design's six questions for the review are answered in `review_238.md` ("Answers to the
design's six questions"); section 16 says what changed here for each.

## 15. Sources (paraphrased; no code read or copied)

- M. Johanson, M. Zinkevich, M. Bowling, "Computing Robust Counter-Strategies", NIPS 2007
  (restricted Nash response).
- M. Johanson, M. Bowling, "Data Biased Robust Counter Strategies", AISTATS 2009 (the
  restriction per information set, by the data there).
- S. Ganzfried, T. Sandholm, "Safe Opponent Exploitation", ACM Transactions on Economics and
  Computation 2015 (risk only what the opponent has given; gifts in expectation).
- H. W. Kuhn, "Extensive Games and the Problem of Information", 1953 (a mixture of strategies
  played as an equivalent behavioural strategy under perfect recall).
- D. Milec, O. Kubíček, V. Lisý, continual depth-limited responses (restricted responses in
  depth-limited search), as cited in Phase 10's plan [CD].
- F. Southey et al., "Bayes' Bluff", UAI 2005 (hidden hands in the likelihood).
- R. Adams, D. MacKay, "Bayesian Online Changepoint Detection", 2007.
- Phase 10's plan, section 1.6, has the rest of the list this design inherits.

## 16. Answers to the independent review (`review_238.md`, PR #239)

Every finding, what changed and where. Findings 1 to 6 are fixed in this revision, before any
prototype commit, as the manager asked; the mediums and lows are fixed too, except where a choice
belongs to Kevin (17).

| # | Severity | Finding (short) | Answer | Where |
| --- | --- | --- | --- | --- |
| 1 | Critical | The gift formula credits gifts to an opponent who plays S's solve exactly | **Fixed.** Posterior weights r_j(h) σ̃_S(a \| h) with F2's floor; the zero-mean proof written out; what it credits (mostly actions outside S's support) and the manipulability by beliefs stated; the support-only fallback kept as `gifts=support`; gifts reported both ways (reference solve, mixture played); the pure-strategy river example a unit test (exactly 0) | 5.4 "the gifts"; 10; 11; T12; risks 7, 8 |
| 2 | High | No seed reaches X for the round's draw; the ledger must not change during a query | **Fixed.** X answers the behavioural (Kuhn) form of the mixture, nothing drawn, never keyed on hole cards; queries are pure functions of (snapshot, public history, hole cards); charges provisional from the real history and committed only in `observe_hand`; the 10,000-query purity test | 3 "pure queries"; 5.4 steps 4, 5; 5.7 (5), (6); 10 |
| 3 | High | Which range is "ours" in X's solve, the reference and the passes is inconsistent; the reference cache could serve stale solves | **Fixed.** Our actual range (the mixture's after a mixed round) in X's solve, the reference solve ("S from here") and both passes; caches keyed by public state, seat, generation and a digest of both input ranges; 5.7 (3) stated for the rounds it holds in | 3 "caches"; 5.2; 5.4 steps 1 to 3, 6; 5.7 (3), (5) |
| 4 | High | Model ranges multiply S's pruned weights, so hands σ* never plays that way stay at 0 | **Fixed.** j's range rebuilt by replaying the hand with F2's mixed likelihood (`adjust_range`'s form, S's own reading as the unfloored part), pruned afterwards; `ranges=sigma` the bit-for-bit mode; a test that such a hand keeps weight w · π_θ̂ | 5.2; 10 |
| 5 | High | Nothing measures how exploitable X's exploiting policy is with LBR's power; LBR6's one object at five places and its duplicate replays | **Fixed** in the design: frozen-book runs (bait books from the training tables; ledger at its end-of-bait value and unlimited), paired with S, in the free check (FC-E2) and proposed for the gate (G3f; judged or reported is K3); five X instances at the five places, one book each; six fixed-rotation streams for learning runs; frozen-book runs in duplicate mode; the empty-frozen-book equivalence test | 9 "LBR6"; 11 FC-E1, FC-E2; 12 G3, G3f; 17 K3 |
| 6 | High | "No worse against equilibrium agents" is only tested against σ* itself, and PIR is blocked | **Fixed** in the free check: FC-A2, X among five lab_t (a sibling training, not σ*) and among five of a lab blueprint of another abstraction, with FC-A's stop rules and the materiality rate. **Proposed to Kevin**: an interim stand-in G2b' (among five R0, or Mark 3's 4,096M file), G2b kept as written | 11 FC-A2; 12 G2b'; 17 K1 |
| 7 | Medium | The session mode turns the held-out switcher into a 5-hand switcher | **Fixed**: hands numbered by their place in the session (the same for a deck's six rotations), so the switcher changes style every 30 hands of a stream as designed; the bots' randomness is keyed by deck and rotation, so nothing else changes; the equivalence test covers the switcher tables through a numbering hook | 9 "hand numbers"; 10; 12 G1 |
| 8 | Medium | `observe_hand` before the resample plays; generations restarting across streams; the process cache | **Fixed**: `observe_hand` once per hand after all its plays; a process-wide growing generation; caches cleared at `new_stream`; a fresh-object equivalence test; no cache shared between the X and S variants; `--profiles`' ordering noted as pre-existing and not reused | 3 "caches"; 9 "when the book learns", "streams"; 10 |
| 9 | Medium | Observer6 reads σ* at one translation-seeded reading | **Fixed**: σ* and the solid range over `decision_points_mapped`, every reading with its probability; a test against R after our off-tree bet | 4.2; 5.3; 10 |
| 10 | Medium | Best responses must ignore the restriction; the regret baseline must be σ_free's value | **Fixed**: the restriction is a separate flag the passes don't follow; j's regrets use σ_free's value with the free copy's reach; checked on Leduc against the explicit chance-node construction before the poker solvers | 5.3; 10 |
| 11 | Medium | `Guarded` drops `end_hand` while a late decision is pending | **Fixed**: `Guarded` queues an owned copy of each finished hand and delivers it in order once the agent is free; a test with a slow agent; stateless agents' rows unchanged | 8; 10 |
| 12 | Medium | What the budget promises (S minus gifts) is not what G4 tests; per-round bounds don't add up | **Answered; the choice goes to Kevin (K2).** The guarantee rewritten to say exactly what holds (per round, S's beliefs, not a hand bound) under both funding rules; γ = 1 (gifts) and γ = 0 (allowance only, ε0 from the no-worse margin) both built, the free check plays γ = 1 and reports γ = 0's shadow ledger | 0; 5.4 "what it guarantees"; 5.5; 12 G4; 17 K2 |
| 13 | Medium | Few clusters; session length is part of the estimand; pairing with old rows; seeds | **Fixed**: t reference (or a pre-registered cluster bootstrap) below 30 sessions; looks only at session boundaries, the first after 30 sessions; session length pre-registered (T10); one shard of the old rows reproduced bit for bit before pairing; the seed reuse listed in the pre-registration | 9 "standard errors"; 11; 12 G1; T10 |
| 14 | Medium | Speed: L-Wc at the app's thread count; the share of the gain the deadline keeps; re-solves under the clock; levers | **Fixed**: L-Wc on one thread and at the app's count; the share of rounds with p > 0 where X ran; a re-solve that doesn't fit gives λ' = 0 for the rest of the round (counted); the levers listed for L5 | 8 |
| 15 | Low to Medium | Rule 4 guards a careless change could slip past | **Fixed**: the authorization test fails closed; the import-closure scan from `app.main`; the binding's run-time tripwire; the environment stated as self-declared and its constructors kept to the hosts where cheap; strict option parsing and normalized live names; `.psbook` in `.gitignore` and the repository test; the table's header requires authorization specific to opponent notes | 7.1; 6; 10 |
| 16 | Low | Trade-offs missing from safeguard 1's table | **Fixed**: T7 to T13 added (the Observer6 reading is fixed, so it isn't a trade-off) | 14 |
| 17 | Low | Materiality drops the effective-sample condition; noise rate; a jump to p_max · w | **Fixed**: the effective sample of 10 restored; m ramps smoothly on the sign probability and the size; the materiality rate against R, lab_t and another abstraction measured by hands | 5.3; 5.5; 11 FC-A2; T9 |
| 18 | Low | B0 line; resuming; units; a negative budget | **Fixed**: FC-B (X and S against B0 at the training tables, reported); a session is the restart unit, rerun from its start; units pinned (big blinds per hand reaching the root, or j's decision); B_j may go negative and then λ = 0 | 11 FC-B; 9 "restarts"; 5.4 "units"; 5.4 ledger |

The review's 14 additional tests are in section 10's table (rows Observer6, Ranges, Rule 4,
Restriction, Adapt, Pure queries, Hosts, Deadline).

## 17. Decisions for Kevin

Each is a choice the review or this design says is Kevin's, with the worker's recommendation. None
blocks the prototype (step 2): L3.0 builds every option and the free check reports what each
choice needs.

**Kevin's decisions (11 Dec 2026, through the manager): the recommendations accepted.** K1: (a),
G2b' among five R0 is the interim stand-in. K2: decided after the free check, which plays γ = 1
and reports γ = 0's shadow ledger. K3: (a), G3f is judged. K4: the κ option is built and off,
adopted only after G3, G3f and G4 on it.

| | Decision | Options | Recommendation |
| --- | --- | --- | --- |
| K1 | **An interim stand-in for G2b** (no worse against PIR) while PIR-1 isn't built (review finding 6) | (a) G2b': X - S each at one seat among five **R0** (Mark 3's 1,024M file with the play-time fixes: the off-tree rule and purification), arena, fixed-rotation sessions, paired by deal, x - 2.5 SE > -2.0 bb/100, the share of R0's decisions in material classes reported; (b) the same among five of Mark 3's 4,096M file (a sibling of the incumbent's game, so a weaker test); (c) no stand-in: wait for PIR-1 | (a): R0 differs most from σ* while being equilibrium-trained, and it is already measured. Both (a) and (b) are in the training set (ROADMAP 2.6), so this is a stated exception like the equilibrium board's. G2b stays in the gate as written and runs when PIR-1 exists; G2b' is then reported |
| K2 | **How the safety budget is funded, and how G4 is read** (review finding 12) | (a) γ = 1, Ganzfried and Sandholm's form: risk what the opponent has given (measured gifts) plus ε0 = 0.05 bb a searched pot; G4 read as written (z > -2.5), knowing it can fail with the budget working as designed; (b) γ = 0, allowance only: X - S ≥ -ε0 · n_j per opponent within the round-level bound, ε0 set so that ε0 times the measured rate of searched pots of two per 100 hands is 1.0 bb/100 (half the no-worse margin); G4 read as written | Decide after the free check, which plays (a) and reports (b)'s shadow ledger, λ under each, and the gifts by source. (a) is the method named in the requirements; (b) matches G4's reading and the priority on resistance to exploitation and can't be funded by an adversary's fake mistakes. The worker leans to (b) if the free check shows most of (a)'s budget coming from actions outside S's support at the tables with off-menu sizes |
| K3 | **The frozen-book exploiter measurement at the gate** (review finding 5: "Kevin decides whether it is judged") | (a) judged: G3f, Δ + 1.96 SE < Te on each bait, ledger at its end-of-bait value; (b) reported only | (a): it is the only condition with LBR's power on the risk the safety layer exists for (a profile of a weak player taken advantage of by someone else) |
| K4 | **T3, the κ option** (already listed) | adopt only after G3, G3f and G4 on the option | built and off in L3.0; FC-E2 (b) measures what it would have to control |
