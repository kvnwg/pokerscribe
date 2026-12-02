# Phase 10: opponents, stack depths, rake, cash or tournament, the plan

**Approved by Kevin, 1 Dec 2026** (relayed by Manager Fred; "Decisions (Kevin, 1 Dec 2026)",
after section 6). Caps are approved step by step when each run is ready; none is approved yet.
Pre-registered 30 Nov 2026, before anything here is built or run. Written by a worker session
for Manager Fred. Docs only: nothing has been built, launched or spent. B0, the rules in
`docs/research/README.md` and every gate already set are unchanged. Every cap below stays a
proposal until Kevin approves it for its run.

Kevin decided on 30 Nov 2026 (relayed by Manager Fred) to plan four features for the trained
agents (the heads-up search agent of Phase 7, the six-max blueprint of Phase 8 and its Phase 8b
search):

1. **Opponent notes and exploitation**, done the way a strong human does it.
2. **Stack depths**: play well at any depth from short to 200 big blinds, and with uneven stacks.
3. **Rake**: a percentage with a cap, and no flop no drop, as a table setting.
4. **Cash or tournament**: one setting, and a tournament layer that plays for prize money.

Coaching features are out of scope.

## In short

- **Where it runs.** Every build, check and gate here plays in our own simulator and
  arena, against our own agents and bots. Notes on real players, and play that exploits them,
  only in environments that explicitly authorize it, whatever the currency. Nothing here adds
  auto-play, clicks in other programs or detection evasion (section 0).
- **Part 1, opponents.** A Bayesian model of each opponent as a *deviation from our own solid
  strategy*, conditioned on the situation (street, what they face, pot type, players, position,
  depth, board texture, bet size) with partial pooling, so a note about a narrow spot needs
  evidence of its own and otherwise leans on the broader one. Showdowns enter the likelihood
  with the hand known, so they count for more without a hand-set weight; folds hide hands and
  the likelihood accounts for that. Old evidence fades, and a change detector catches players
  who switch. A note page per player is generated from the model's state. In play: the
  opponent's ranges come from the model, and in each search the opponent is held to the model
  only in proportion to the evidence (a data-biased restricted response inside our solves),
  under a safety budget that risks only what was won from that player. Heads-up first, on the
  search agent; six-max first as a portfolio of restricted-response blueprints, then inside
  Phase 8b's search. The agent reads a compact numeric model per player held in memory (about
  0.2 to 0.6 MB a player, at most 7.4 MB), updated after each hand in under 5 ms; a read takes
  under a microsecond and a range adjustment under 0.1 ms, and a bench before any match holds
  the whole feature to 5% of search's decision time. The note page is generated from that model
  for people; decisions never read it.
- **Part 2, stack depths.** Recommended: (a) heads-up blueprints at 20, 50 and 100 big blinds
  beside today's 200, the one nearest the effective stack playing preflop and giving the flop's
  leaf values, and search at the real stacks as today. Measured here: those games have 2.8M,
  14.1M and 40.1M information sets and 1.3, 5.5 and 12.7 GB of leaf tables (200bb: 97.2M and
  22.2 GB). (b) Value networks across depths (Phase 9 with the stack behind as an input) come
  after Phase 9's Stage 2, only if it promotes its network. Heads-up uneven stacks are exactly
  the effective stack's game; six-max uneven stacks get a selection rule now and Phase 8b's
  search at real stacks later.
- **Part 3, rake.** One setting (percentage, cap, no flop no drop), raked payoffs from `nlhe` up
  to the arena. A raked game is not zero-sum, so solves report NashConv. Search alone cannot
  change preflop play, where no flop no drop moves most of the value; a raked heads-up blueprint
  costs about $4, so both are tested, the cheap blueprint-level comparison first.
- **Part 4, tournaments.** A `format` setting (cash with its rake, or tournament with payouts,
  structure and the field), carried to every agent with each hand. Chips become prize equity
  by ICM (exact for small fields), with its known flaws named and future-game simulation as a
  measured variant. Layers: an ICM jam-or-fold equilibrium at 12 big blinds or less, an
  all-in check in prize equity at any depth, prize-equity payoffs in search, and the chip
  blueprint at the nearest depth (with antes) for the rest. Gate in prize equity over
  duplicate six-max sit-and-gos, luck-adjusted without bias.
- **The app.** A cash or tournament switch in Settings, and what connecting a trained agent
  needs (a bridge from the reader's table to the engine's action history, what fits Kevin's 8
  GB Mac, a fallback to B0). B0 itself is frozen and plays as it does.
- **Gates** in the roadmap's shape: 2.5 SE, LBR (or BR6) not winning more, repeated on fresh
  seeds; Kevin's no-worse bar where a part must not lose strength.
- **Money**: about $240 central ($150 to $360) for everything judged here, with repeats, in 13
  capped steps (section 5); the builds are $0 and can start now beside the Phase 8 gate, Phase 9 and
  the Slumbot match.

## 0. Ground rules, names and measured speeds

**Where it runs.** All development, checks and gates here run offline: the Python simulator
(`tools/simulate.py`), the Rust arena, our agents and our bots. The opponent model is a tool
for our own matches. Keeping notes on real players, or exploiting them, is allowed only in
environments that explicitly authorize that assistance, whatever the currency; this plan names
no such environment, and Kevin decides before any real player's notes are kept. Notes about
real players are personal data: stored only on Kevin's Mac (the app's data folder), never in
this public repository, never sent to an AI provider (as `app/poker/profiles.py` already
does for names), and removable per player. `app/interact` stays limited to our own programs.

**Held-out opponents.** The simulator's held-out tables (`HELD_OUT_TABLES`) and any new
held-out bot below are never used to tune anything in this phase and judge every promotion.
New bots (Part 1) are written, split into tuning and held-out, and frozen by hash in one PR
before any tuning starts.

**The agents.**

| Name | What |
| --- | --- |
| B | The heads-up 200bb blueprint `it512M` (Phase 6, `rich` menu, 200 buckets, 503 MB file) |
| S | The promoted heads-up agent: today Phase 7's gate agent (search on B, both players choosing at the leaves, each solve's average, flop 1% or 400 iterations, turn 2% or 300, river 0.5% or 1,000, prune 0.001, f32, preflop search off). If Phase 9 promotes V first, see the notes in Parts 1 and 2 |
| P | Phase 8's certified six-max blueprint, `six-lean` at 100bb, the 1,024M file (5.9 GB) |
| P8b | Phase 8b's six-max search, when it exists |
| B0 | The frozen rule engine (unchanged; it refuses tables with antes) |

**Measured speeds this plan uses** (machine: c4a-highcpu-64 Spot, 64 Axion cores, 128 GB,
$1.4459 an hour for the machine and $1.48 to $1.54 with disk and IP; costed here at **$1.50 an
hour**):

| What | Measured | Where |
| --- | --- | --- |
| Heads-up training, B's game | 183,096 iterations a second at 1.33B; the 512M stop stage in about an hour; $4.67 for the whole run | `experiments.md`, Phase 6 |
| Six-max training, `six-lean` 100bb | 360,000 iterations a second over the run, 462,000 in the last third (254M to 271M states a second); the 1,024M stop stage in under an hour; peak 32.6 GB (the plan's model said 70) | `runs/phase8/results/calibration/` |
| Six-max blueprint matches | 165,000 to 245,000 hands a second | same |
| BR6, one seat | 600 s of training, 24.6 GB, 5 s to measure | same |
| A searcher against a blueprint | about 0.6 s a deal (two hands) on 64 threads: a 2,000-deal chunk in about 19 minutes | Phase 7 gate run |
| Two searchers | 1.03 to 1.24 s a deal | Phase 7 checks run, f16 chunks |
| LBR against a searcher | 20 runs of 1,000 hands in about 1.3 h | Phase 7; Phase 9 plan, section 6 |
| S's leaf tables, 16 lanes, 200bb | 22.2 GB; planned 1.76 h to build on 64 threads | Phase 7 plan |
| S's decision time, 4 threads | p95 flop 1.93 s, turn 13.5 s, river 0.4 s; 24.2 GB in the bench, 40.3 GB in a match | Phase 7 |
| B0 six-max | 8.6 to 11 hands a second a process | Phase 8, G4 |
| The simulator with a blueprint in the app's seat | about 3.9 hands a second a worker | Phase 8, G4 estimate |
| A turn solve for value-network data | about 40 core-seconds; about $0.26 per 1,000 | Phase 9 plan |

**Sizes measured for this plan** (here, with the repo's tools; "Reproduce" at the end):

| Game | Information sets | Regret slots | Turn starts | Leaf tables, 16 lanes, f32 (f16) |
| --- | ---: | ---: | ---: | ---: |
| Heads-up `rich`, 20bb | 2.79M | 6.80M | 493 | 1.26 GB (0.63) |
| Heads-up `rich`, 50bb | 14.1M | 35.1M | 2,137 | 5.47 GB (2.74) |
| Heads-up `rich`, 100bb | 40.1M | 101.7M | 4,959 | 12.70 GB (6.35) |
| Heads-up `rich`, 200bb (B) | 97.2M | 251.7M | 8,669 | 22.19 GB (11.10) |
| Heads-up `rich`, 400bb (option) | 202.2M | 536.4M | 11,885 | 30.43 GB (15.21) |
| `six-lean`, 20bb | 84.0M | 171.5M | | |
| `six-lean`, 40bb | 282.8M | 590.4M | | |
| `six-lean`, 50bb | 380.6M | 800.1M | | |
| `six-lean`, 100bb (P) | 1.385B | 2.94B | | |
| `six-lean`, 200bb | 3.09B | 6.81B | | |

**The power rule** used for every match below, as in Phase 9: a pilot gives the sd a deal
(AIVAT where it applies); N = (3.34 x sd / edge)² deals, an 80% chance to pass at that edge,
rounded up to a multiple of 2,000, between a floor and a cap stated with each gate. A result
that misses is not run again with more deals or other seeds; a new test is a new
pre-registration in `experiments.md`. Each run is a `tools/cloud` job with its own cap,
launched by Kevin from his Mac; a cap stops a run and keeps every result written.

## 1. Opponent notes and exploitation

### 1.1 What a strong player does, and what we copy

A strong player doesn't conclude "he bluffed, so he is bluffing again". They start from what a
solid player would do in the spot, and move away from it only as far as the evidence carries:

- **Conditional.** "Folds too much" is about a spot: to a flop bet in a 3-bet pot out of
  position, at this depth, on this kind of board, against this size, heads-up or multiway,
  first to act or checked to. Broad tendencies ("plays too many hands") fill in where a narrow
  spot has little evidence.
- **Evidence-weighted.** A count of 4 says little; 80 says a lot. Hands seen at showdown say
  far more than frequencies: a river overbet shown with a missed draw tells what that line
  holds, not just how often it happens.
- **Aware that hands are hidden.** A player who folds is never shown, so the shown hands are
  not a fair sample of what they bet.
- **Recent.** Players change, tilt, or switch gears; recent hands weigh more, and a clear
  change resets what is believed.
- **Aware of image.** The opponent adjusts to what they have seen of us: after we are shown
  bluffing they call more, so we value-bet more.
- **Safe.** Deviate in proportion to the evidence, and never risk more than the opponent has
  given away, so a player who baits and then switches can't take much back.

### 1.2 The model (crate `oppmodel`, new)

**The prior is our own solid strategy.** For an opponent decision at information set I with
hand h, the solid strategy is σ*(a | h, I): the blueprint B heads-up (what S already assumes
when it updates ranges), P at six-max. The model is a tilt of it:

π_θ(a | h, I) ∝ σ*(a | h, I) · exp(θ_c · φ(a, h, I))

where c is the situation class of I and φ has six features, so θ_c has six numbers:

| Feature | Its number says |
| --- | --- |
| a bet or raise | aggression: more or fewer bets and raises than solid play |
| a fold when facing a bet | folding too much or too little |
| a bet or raise times (s(h) - 0.5) | bluffing: aggression that grows with weaker hands (positive) or only with strong ones (negative) |
| a bet or raise times (s(h) - 0.5)² | trapping: the strongest hands checking or calling more than solid play |
| the size's index among the sizes on offer | bigger or smaller sizes |
| the size index times (s(h) - 0.5) | a size tell: bigger sizes meaning stronger (or weaker) hands |

s(h) is the hand's place in the player's own range at I (0 the weakest, 1 the strongest, by the
street's bucket order, so hands in one bucket share it), so "bluffs too much" is relative to the
hands the player actually has there. θ = 0 is the solid strategy exactly. The same family
already plays in our search: the continuation strategies at the flop's leaves are this tilt
with fixed factors of 5 on folding, calling or raising.

**Situations, with partial pooling.** The class c of a decision is a path in a fixed tree, and
θ_c is the sum of the numbers along the path, each level with a prior N(0, τ_level²) around its
parent:

| Level | Splits by |
| --- | --- |
| L0 | the player (global tendencies) |
| L1 | street |
| L2 | what they face: first to act, checked to, facing a bet, facing a raise |
| L3 | pot type (limped, single-raised, 3-bet, 4-bet or more) and players in the pot (2, 3 or more) |
| L4 | position (in or out of position heads-up; early, middle, late or blinds six-max) and depth band (under 25, 25 to 60, 60 to 150, over 150 big blinds effective) |
| L5 | board texture (six classes: dry, paired, two-tone, monotone, connected, both) and the size faced (under 0.4, 0.4 to 0.8, 0.8 to 1.3, over 1.3 pots) |

With little data a narrow class inherits its parents' numbers; with enough it departs from
them. That is the "conditional and evidence-weighted" note, in one mechanism, and each number
comes with its posterior spread, so every note has a confidence.

**Evidence.** For one hand, the likelihood of what the player did is

- with the hand shown: the product over their decisions of π_θ(a_t | h_shown, I_t);
- with the hand hidden: the sum over the hands h they can hold (card removal with our hand and
  the board) of the prior weight of h times that product.

The product over a hand's decisions is the Bayesian range update itself, so the line as a whole
is judged, not each action alone. A shown hand pins h, so its likelihood is far sharper:
showdowns count for more with no hand-set weight. Hidden hands are summed over, never dropped,
which accounts for the hands folding hides (the censoring Southey et al. handle the same way
[BB], and which recent work studies directly [SC]). Hands shown at will (not forced at
showdown) are treated as hidden. Showdowns are also kept as a list (hand, line, board), for the
notes.

**The posterior**, per player, is a Gaussian per class node met (six means and a 6 by 6
precision; the rest stay at their prior), updated after each hand: the nodes on that hand's
decision paths are solved together by a few Newton steps on the hand's log-likelihood, then each
keeps its own block (online Laplace with assumed-density filtering). Each hand touches only
those nodes. The storage, the update's cost and what search reads: section 1.5.

**Recency and drift.** Before each hand, every number's variance grows by q (a random walk,
applied lazily, section 1.5), so old evidence fades with a half-life set by q. On top, a change
detector (Bayesian online change points [CP], hazard 1/H, on four signals a hand): when the
run-length posterior says the player changed, the numbers relax back toward the population's.
The simulator's held-out `switcher` (a station for 30 hands, a maniac for 30) is the test it was
made for.

**Population.** The root's prior mean is the average deviation of the opponents met so far in
the same run (empirical Bayes, learned online in that run only; never carried from tuning
tables into a judged run). A strong player's "players here call too much" is this layer.

**Image: their view of us.** For each opponent, features of what they have seen of us: our
share of hands played and raised in hands with them, and our hands shown at showdown after a bet
in the last 100 hands with them, split into strong and weak. Their numbers get a term linear in
these features, with a tight prior around 0, so it is learned only from an opponent who reacts.
When it is learned, the search sees it: an opponent who calls more after our bluffs gets more
value bets.

### 1.3 Notes a person can read

A note page per player, generated from the model's state by fixed templates (no language model,
so nothing about a player leaves the machine). Each note compares the player with what solid play
would do *with the same hands in the same spots* (computed from σ* over the spots seen), gives
the count, and a confidence word: **confident** (posterior probability of the direction at least
0.95 and an effective sample of at least 30), **some evidence** (at least 0.80 and 10), else no
note. An example of the format (not real data):

```
Seat 3: 412 hands seen, 23 shown down. Recent hands count most.
- Calls flop bets far too often in single-raised pots out of position: folds 18% where solid
  play folds 41% (88 times; confident).
- Bluffs the river too much after the turn checks through: of 9 river bets shown, 6 were missed
  draws, where solid play would show about 3 (some evidence).
- Big river bets mean strength: shown bets over 1.3 pots were all two pair or better (5 of 5;
  some evidence).
- Changed about 60 hands ago: plays more hands than before (about 48%, was 25%).
- Has seen us bluff twice in the last 50 hands, and calls our river bets more since (some
  evidence).
- Too few hands yet: 3-bet pots, turn play.
```

### 1.4 From the model to play

**Heads-up, on the search agent: X.** X is S with the model, changed in five places:

1. **Ranges.** The opponent's range at each public state is updated with π_θ̂ (the posterior
   mean) instead of σ*, blended with today's range by the class's confidence w = n_eff / (n_eff
   + n0). This also closes the gap the search README lists ("ranges against opponents that are
   not the blueprint: a hand the blueprint would never play that way gets weight 0").
2. **A restricted opponent in each solve.** In the turn and river solves (`subgame`) and the
   flop solve, at each opponent decision the opponent plays p(I) · π_θ̂ + (1 - p(I)) · σ_CFR,
   where σ_CFR is the regret-matching strategy the solver is computing and p(I) = p_max · w for
   I's class. This is the restricted Nash response [RNR] with the data-biased refinement of
   making the restriction per information set and in proportion to the evidence there [DBR],
   applied inside depth-limited search as the continual depth-limited restricted response does
   [CD]. With p = 0 everywhere it is S's solve exactly.
3. **The flop's leaves.** With probability p the opponent's continuation at a leaf is the
   "model lane": the mix of the four existing lanes (blueprint, fold-, call- and raise-biased)
   that best matches θ̂'s turn and river numbers. No new tables; otherwise the opponent chooses
   freely, as today.
4. **A safety budget.** Following safe opponent exploitation [SE] (risk only what the opponent
   has given away): per opponent, a budget B_t = ε0 · t + max(0, G_t), with G_t X's
   luck-adjusted winnings from that opponent so far (heads-up the game's value over a pair of
   seats is 0, so winnings above it are gifts). p_max for the next decision is capped so that
   the extra exploitability the solve adds fits the budget. The extra is read from a ratio κ by
   street (extra exploitability per unit of p and of the size of θ̂), calibrated in development
   on the tuning bots' spots by solving each with and without the restriction, so no second
   solve runs at decision time. Each solve's own convergence check also gives the opponent's
   unrestricted best response against X in the same pass (a max where the restricted one
   mixes), logged to check κ. Later work refines the same idea for search [SES], [OX], and
   chooses the restriction from confidence sequences [CS]; the registered version is the simple
   one above.
5. **Preflop**: X plays B preflop as S does. A variant X-2 adds the preflop search (built in
   Phase 7, off by default) with the restricted opponent; reported only in this phase.

With no observations (θ = 0, p = 0) X is S bit for bit: a test, and the property that makes
the comparisons below fair. The constants (τ per level, q, H, n0, p_max, ε0, κ) are set in
development on tuning bots only and fixed in `phase10.json` before any judged run.

**If Phase 9 promotes V first.** V's flop leaves come from a value network that assumes good
play after the leaf, so it has no lanes to mix. Part 1 then builds X on S as written (the gate
compares X with S), and reports X against V; leaf values under an opponent model are later work
[AD].

**Six-max, before Phase 8b: a portfolio.** Implicit modelling [IM]: K restricted-response
blueprints, each trained in the table game with the five other seats held, with probability
0.5, to P tilted by one profile (station, nit, maniac, overfolder, overbluffer, underbluffer;
profiles from the tuning bots only) and otherwise learning. Each is a full table run to the stop
rule (about an hour on the machine, as P's). In play, a pot with one opponent uses the member
whose value against that opponent's posterior (from fitted coefficients, section 1.5) is
highest, if the model is confident and the member's estimated edge over P is positive;
otherwise P. Pots of three or more use P.
**After Phase 8b**: the restricted opponent of item 2 inside 8b's search, one model per
opponent in the pot; planned with 8b.

### 1.5 Storage, update and lookup: what search reads, and how fast

Kevin's requirement (30 Nov 2026): the agent decides from a compact numeric model per player,
held in memory and updated after each hand. Reading the adjustment to an opponent's range and
strategy takes microseconds to a millisecond, so it adds nothing noticeable to search's time per
decision. The note page (section 1.3) is generated from that model for people; the agent never
reads it.

**Layout** (`oppmodel::Store`, one per agent, one entry per opponent):

| Part | Layout | Bytes |
| --- | --- | ---: |
| A class node, any level | six means; the upper triangle of the 6 by 6 precision (21 numbers); the effective count n_eff; decisions and showdowns seen; the hand it was last updated (for the lazy drift below); f32, padded to two cache lines | 128 |
| Levels L0 to L4 | a dense array per player, indexed directly by the class path: heads-up 1 + 4 + 16 + 128 + 1,024 = 1,173 nodes; six-max 2,197 (four positions) | 150 KB heads-up, 281 KB six-max |
| Level L5 | only the classes met: their nodes in one array, found through an open-addressing hash table keyed by a 32-bit class code, kept at most half full | 144 a class met (128 + 16) |
| Change detector | run lengths up to 500; four signals a hand (put money in voluntarily before the flop, raised before the flop, bet or raised after the flop, folded to a bet after the flop), each a Beta count per run length | 18 KB |
| Showdowns, for the notes | the last 1,000 hands shown: cards, board, line, hand number (older ones live on in the numbers) | 48 KB |
| Image | the last 100 hands with that player (our hands shown, our aggression) and running counts | under 1 KB |
| Population | the mean of the players' L0 numbers, one per store | 24 |

Per player: about 220 KB heads-up and 350 KB six-max before any L5 class, plus 144 bytes a class
met. At most 3.8 MB heads-up and 7.4 MB six-max if every class were met (24,576 and 49,152 L5
classes); play reaches far fewer, since preflop has no board and a player checked to faces no
size. With 2,000 classes met, about 0.5 MB heads-up and 0.64 MB six-max. The same layout is the
file format (a version header, then the arrays), written to disk only where Kevin has
approved keeping notes; in the arena a store lives in memory for one session (O4).

**The update, after each hand, off the decision path.** For each opponent in the hand:

1. σ* at each of their decisions, by bucket (blueprint reads S already makes for its range
   updates).
2. The hand's likelihood: one hand if shown; if hidden, the sum over up to 1,326 hands, computed
   by bucket a street, since s(h), and so π_θ, is a table by bucket.
3. Three Newton steps on the nodes on the hand's decision paths together (6 levels by about 5
   decisions: about 20 distinct nodes, 120 numbers), then each node keeps its own 6 by 6 block.
4. Drift, lazily: a node's variance grows by q times the hands since its last update, applied
   when it is next updated or read for a note, so a hand costs only the nodes it touches; n_eff
   decays by the matching factor.
5. The change detector (500 run lengths by 4 signals), the image counts, the population mean.

Estimated under 2 ms a player a hand on one core; the registered bound is 5 ms at p99 (M2,
section 1.8). Heads-up that is one player a hand; six-max at most five, under 25 ms, while the
next hand is dealt. An update builds the player's new entry beside the old one (a copy of 150 to
350 KB, about 20 µs) and swaps a pointer, so a decision reads a consistent snapshot and never
waits; in the app, if an update is late, the decision uses the previous hand's numbers.

**What search reads at decision time**, and its cost (estimates, with M2's bounds in parentheses):

| Read | When | Work | Cost |
| --- | --- | --- | --- |
| θ̂ and w for a class | any time | five array loads, one hash probe, 36 additions | about 0.1 µs (1 µs at p99) |
| The range adjustment | each opponent action in the real hand | the tilt for 200 buckets by the actions on offer (S already reads σ* for its own range update), then 1,326 multiplies | 10 to 30 µs (100 µs at p99) |
| The restricted opponent's fixed part, p · π_θ̂ | the start of each solve | for each opponent node of the solve's tree: one class read (memoised; a solve meets at most a few dozen classes), σ* by bucket, s(h) from the model's own range carried once from the solve's root, the tilt; a table of nodes by 200 buckets by actions (a turn tree: about 3 MB). On the turn, the river's buckets for each river card (about 64,000 bucket reads) | 15 to 25 µs a node. A turn tree's 600 to 1,000 opponent nodes (the answer-key turn trees have 1,160 to 1,932 nodes): 10 to 25 ms on one thread, 3 to 8 ms on 4, against S's turn p50 of 2.2 s. The flop and river: under 2 ms |
| The mix, p · π_θ̂ + (1 - p) · σ_CFR | each iteration of a solve | one more read and multiply-add per opponent node, combo and action, inside the regret-matching pass | 1 to 4% of a solve (from the turn solve's 0.010 µs per node, iteration and combo; regret matching is a small part of it) |
| The model lane at the flop's leaves | the start of a flop solve | four mixing weights a turn start, from one class read | under 0.1 ms |
| The safety budget's p_max | each decision | one number per opponent, set after each hand, and κ | under 0.1 µs |
| The six-max portfolio's member | the start of each pot with one opponent | K = 6 dot products of the opponent's L0 to L2 numbers with each member's value coefficients (fitted in training against P tilted on a grid of θ) | under 1 µs |

So the notes themselves (store reads and range adjustments) add well under a millisecond a
decision. Using them inside a solve costs a few milliseconds to build the restricted opponent
and a few percent of the solve's iterations; that is the price of the exploitation itself, and
M2 holds it to 5% of S's decision time on every street. With an empty store (p = 0) X skips the
restricted path and is S bit for bit.

### 1.6 The literature, and what we take from it

| Work | What it does | Used here |
| --- | --- | --- |
| Johanson, Zinkevich, Bowling 2007 [RNR] | Restricted Nash response: the opponent plays the model with probability p, else best-responds; traces the best trade-off between exploiting and being exploitable | item 2 |
| Johanson, Bowling 2009 [DBR] | Data-biased response: the restriction per information set, by how much data there is, so sparse models don't overfit | p(I) from the evidence |
| Ponsen, de Jong, Lanctot 2011 [MC] | Restricted responses with Monte Carlo CFR | the six-max portfolio's training |
| Ganzfried, Sandholm 2011 [DB] | Deviation-based best response: a prior at equilibrium, observed frequencies move it | the prior is σ*, the model a deviation |
| Southey et al. 2005 [BB] | Bayesian opponent modelling in poker with hidden hands | the likelihood over hidden hands |
| Ganzfried, Sun 2016 to 2018 [BE] | An exact best response to a Bayesian posterior in a class of imperfect-information games | the posterior, not a point guess, is what play answers |
| Ganzfried, Sandholm 2015 [SE] | Safe exploitation: exploit only as far as the opponent's gifts allow, so expected payoff never falls below the game's value | the safety budget |
| Liu et al. 2022 [SES]; Ge et al. 2024 [OX] | Safe exploitation inside real-time search, with bounds on exploitability | the solve-level check of item 4 |
| Milec, Kubíček, Lisý 2021 to 2024 [CD]; Milec, Kovařík, Lisý 2025 [AD] | Restricted responses in depth-limited search; adapting beyond the depth limit | items 2 and 3; the V question |
| Bard, Johanson, Burch, Bowling 2013 [IM] | Implicit modelling: choose among a portfolio of precomputed responses by their estimated value | the six-max portfolio |
| Li, Huang 2026 [CS] | Restricted responses whose restriction is set from confidence sequences, with a certificate on the strategy deployed | a later refinement of p |
| Adams, MacKay 2007 [CP] | Bayesian online change-point detection | drift |

Paraphrased; no code from any of these is read or copied.

### 1.7 What to build

Engine work at xhigh effort, the rest at high (CLAUDE.md).

| | What | Where |
| --- | --- | --- |
| O1 | The model: classes, the tilt, the likelihood over hidden hands, online Laplace, drift and change points, population, image; the store (section 1.5) with its file format and micro-benches; notes from templates | `engine/crates/oppmodel` (new) |
| O2 | The simulator's bots in the arena: every style of `STYLES` and every held-out bot, as Rust agents that report their chances (so AIVAT corrects them), checked against the Python bots (the same action frequencies within 4 SE over 100,000 decisions each); one opponent kept for a whole session | `arena` (`simbots`) |
| O3 | New bots, frozen before tuning. Tuning: `drifter` (moves from station to lag over 500 hands), `imager` (calls more after seeing bluffs), `sizer` (big bets strong, small weak). Held-out: `drifter2` (another path and speed), `imager2` (reacts to our aggression, not our bluffs), `sizer2` (the reverse tell), `counter` (after 100 hands, adjusts against what it has seen us do) | `tools/simulate.py` and `arena`, the same definitions |
| O4 | Sessions in the arena: an opponent for M hands, the agent's model state kept within a session and never across the two replays of a duplicate deal (it would know the cards) | `arena` |
| O5 | X: ranges from the model, the restricted opponent in `subgame` and the flop solve (its fixed part a table by bucket, built at the start of each solve), the model lane at leaves, the safety budget; `--model off` is S bit for bit; `search bench` with a store (`--model-store`) | `search`, `subgame` |
| O6 | The bait-and-switch adversary: a bot profile for 200 hands, then LBR `fcpa14` for 400 | `search` (beside `search lbr`) |
| O7 | The restricted-response trainer for the six-max portfolio (BR6's machinery with restricted seats) and the portfolio agent | `blueprint` |
| O8 | `phase10.json` (seeds, sizes, constants) and a checker that reads every decision again from the results, as Phase 7's and 9's do | `docs/research/runs/phase10/`, `tools/phase10/` |
| O9 | A dry run at 20bb on the 20bb blueprint, here, $0: every step at small sizes | |

### 1.8 Checks before any match (pass or stop)

- **M1, the model predicts.** On sessions of 500 hands of B against each bot (tuning and
  held-out bots read apart), the model's log-loss on the opponent's actions in each session's
  last 100 hands (summed over hidden hands as in play) is lower than both σ* as a predictor and
  a count model like B0's profiles (frequencies by street and what is faced, the same prior
  strength), by at least 5% relative (the old Phase 3 bar), paired over sessions, z ≥ 2.5, on
  the held-out bots. Seeds 10461 (tuning), 10462 (held-out). Local, $0.
- **N1, the notes are right.** For each bot type, the oracle notes are the model's notes after
  200,000 hands of that bot. In 40 sessions of 300 hands per type, the "confident" notes agree
  in direction with the oracle's at a precision of at least 0.90, pooled. Recall, the
  switcher's change notes (a "changed" note within 40 hands of a switch), and false notes about
  the `tag` bots are reported. Seed 10471. Local, $0. N1 judges the notes feature, not a
  promotion.
- **M2, the notes are quick and small** (section 1.5).
  - (a) `oppmodel`'s micro-benches on one thread, on stores filled by 500, 10,000 and 100,000
    hands of each tuning bot (seed 10473): a read at most 1 µs at p99; a range adjustment at
    most 100 µs at p99; the update after a hand at most 5 ms a player at p99; memory per player
    reported, and at most the layout's bound (3.8 MB heads-up, 7.4 MB six-max). Local, $0.
  - (b) Decision time with notes on: Phase 7's bench (`search bench` with the gate agent's
    settings, 200 hands against B, 4 threads, seed 7581, reused on purpose so S's figure is
    comparable with Phase 7's), three ways on the same machine: S; X with an empty store,
    which must play S's actions to the last digit; X with a store from 10,000 hands of `station`
    (seed 10472), held fixed so every solve runs the restricted opponent near p_max, the worst
    case for time. Pass: the notes' own time outside the solves (store reads, range
    adjustments) under 1 ms a decision at p95, and X's p95 decision time at most 5% above S's
    on each street. Reported for all three: p50, p95, max, iterations, the time to build the
    restricted opponent, and peak memory, per street.
  - (b) runs first at 20bb in the dry run (O9, local), then at 200bb on the gate machine as
    E-a's first step; no match runs until it passes. If it fails, the levers in order: the
    fixed part in f16; the restriction only at each street's first two opponent decisions in a
    solve; then back to Kevin.

### 1.9 The gate (heads-up): X against S

Heads-up at 200bb in the arena, duplicate (each deal played again with the cards swapped, as a
separate session), AIVAT with the plain figure beside it, sessions of 500 hands, X and S in the
same seat on the same deals with the opponent on one random stream. Pre-registered:

| | Condition | N, floor to cap |
| --- | --- | --- |
| E1 | **Wins more against exploitable tables**: X minus S against the tuning tables' bots (stations, nits, tags, lags, maniacs, mixed, fish247 and the new tuning bots; a bot drawn per session), pooled: z ≥ 2.5 | edge 10 bb/100; 8,000 to 40,000 deals |
| E2 | **Wins more against held-out tables**: the same against the held-out bots (heldout, regulars, switchers, wildcards and the new held-out bots), pooled: z ≥ 2.5 | edge 6; 8,000 to 40,000 |
| E3a | **No loss against the blueprint**: (X against B) minus (S against B), paired, Kevin's no-worse bar: x - 2.5 SE > -2.0 bb/100 | edge 2 (the bar's); 8,000 to 40,000 |
| E3b | **No loss against the search agent**: X against S head to head, the same bar | 8,000 to 40,000 |
| E4 | **LBR doesn't win much more**: LBR `fcpa14` and `b56_14`, 10 runs of 1,000 hands each against X (each run one session, X modelling LBR as it plays) on seeds 7301 to 7310 and 7401 to 7410, paired with Phase 7's runs against S on the same seeds. Fails if LBR wins more against X at z ≥ +2.5 on either setting | |
| E5 | **Bounded loss against a switcher**: the bait-and-switch adversary (station bait, and nit bait), 50 sessions of 600 hands each, X's session total minus S's: z > -2.5 on each. Reported beside it: the switch phase alone, against the bait phase's gain | |
| E6 | **Repeat on fresh seeds**: E1 to E5 again, the same N, after all pass | |

Promotion: E1 to E6 pass (and M1 before them). X then replaces S as the heads-up agent. Run
order: M1, N1, M2(a) and M2(b) at 20bb (local), M2(b) at 200bb on the gate machine, then E1
and E2 (stop if either fails), then E3 to E5, then E6. Reported, not judged: X-2 (preflop
search), learning curves within sessions, X against V if V exists, every table on its own, and
decision time per street for X and S in every match (p50, p95; matches run many games at once,
so these compare X with S but are not the bench's numbers).

Two notes on power, said now so a miss isn't read as more than it is. E5's sessions are
dominated by LBR's variance (about 34 bb a hand), so E5 can only catch a large loss; the safety
budget is what bounds it in principle. And E2's cap of 40,000 deals sees, at 2.5 SE, an edge of
about 2.5 x sd / 200 bb/100 (6 at an sd of 500).

**Six-max gate (before 8b), the portfolio X6 against P**, at the blueprint level in the
simulator (B8: the agent in the app's seat against the simulator's bots, compared with P in the
same seat on the same seeds, "replayed 6 times"): the tuning tables pooled z ≥ 2.5 and the
held-out tables pooled z ≥ 2.5 (20,004 hands a table); X6 among five P in the arena on Kevin's
no-worse bar; BR6 against the two members used most, reported beside BR6 against P (Phase 8's
numbers); all repeated on fresh seeds.

### 1.10 Time and cost

Heads-up (planning: 1.2 s a deal for X and S together against a bot or B, 1.1 s for X against
S, 0.27 s a hand with LBR):

| Step | Hours | Cost |
| --- | ---: | ---: |
| Builds O1 to O9, M1, N1, the 20bb dry run | sessions | $0 |
| **E-a**: start and S's tables from the bucket (0.4 h), M2(b) three ways (0.5 h), pilots for E1 and E2 (2,000 deals each, 1.3 h), E1 and E2 at N | 8 to 29 | $12 to $44; **cap $45** |
| **E-b**: start (0.4 h), pilots for E3a and E3b (1.3 h), E3a and E3b at N, LBR against X (1.3 h), E5 (120,000 hands, 9 h) | 17 to 38 | $26 to $56; **cap $55** |
| **E-c**: the repeat, with fresh LBR seeds against both X and S | 23 to 64 | $34 to $96; **cap $95** |
| **Six-max portfolio**: six restricted-response runs (about 1.2 h each), the simulator tables (about 1.5 h), the arena (minutes), BR6 on two members (2 h) | 11 to 13 | $17 to $20; **cap $25** |

Central (N about 20,000 throughout): about $60 for E-a and E-b, $55 for the repeat, $18 for
six-max.

### 1.11 Risks

1. **Overfitting with few hands.** Partial pooling, the confidence weights and the
   data-biased restriction keep small samples close to solid play; M1 and N1 check it.
2. **A player who baits and switches.** The safety budget, the change detector, E5.
3. **Hidden hands.** Getting the censored likelihood wrong biases every note; N1 checks the
   notes against oracle notes on bots whose play is known.
4. **The tilt family is too narrow** for some styles (a trapper's checks with the nuts are only
   one number). M1's per-bot log-loss shows where; a richer family is a later build.
5. **Bots are not people.** Held-out bots judge; the model has nothing bot-specific.
6. **Leakage in duplicate play.** O4: no state across the two replays of a deal.
7. **Our σ* is a 200-bucket blueprint**; its own errors show up as "deviations". Against B
   itself the model must find nothing (E3a, and a check that θ stays near 0 against B).
8. **V has no lanes** (section 1.4); X stays on S's tables unless leaf values under a model are
   built [AD].
9. **Six-max portfolio** matches pots, not tables: a mixed table uses one member a pot.
10. **Cost.** If the sd is near the cap's, E is about $190 with its repeat; the order stops it
    early if E1 or E2 fails.
11. **Speed.** The restricted opponent's arithmetic may cost more than estimated, most likely on
    the turn; M2 stops the matches until it fits, with the levers listed there.

## 2. Stack depths

### 2.1 What the agents do today at other depths

- B and S were built for 200bb. At another real depth the blueprint walks the real betting
  through its 200bb tree with sizes as shares of the pot (all in stays all in), so **preflop it
  plays its 200bb strategy at any depth**. S's turn and river solves use the real stacks
  (exact). The flop solve has the real stacks in its tree, but **its leaves are valued from
  200bb tables**, whose values assume a 200bb stack-to-pot ratio.
- **Heads-up, uneven stacks are the effective stack's game exactly**: chips beyond the shorter
  stack are never in play. So heads-up needs only depth.
- **Six-max, uneven stacks are not** (side pots, a different effective stack for each pair). P
  was trained at 100bb, equal stacks.
- The simulator already has the cases: `--stacks uneven` (bots 15 to 250bb, the app 100),
  `--stacks tourney` (8 to 150bb) and `--deep` (500bb, like 247's tables).

### 2.2 Option (a): blueprints at a few depths, and search at the real depth

- **Heads-up**: new `rich` blueprints at **20, 50 and 100bb** beside B (200bb); sizes and leaf
  tables in section 0's table. Each with its own 16-lane leaf tables.
- **Which plays** (registered): for effective stack E in big blinds, the blueprint whose depth d
  makes |ln(E / d)| smallest. So 20bb plays up to 31.6bb, 50bb to 70.7bb, 100bb to 141bb and B
  above. It plays preflop and gives the flop's leaf values; the turn and river are solved at the
  real stacks as now. Below 10bb the 20bb file still plays; the exact push-or-fold equilibrium
  (`abstract_game::GameConfig::push_fold`) is compared there, reported.
- **Memory**: one process playing every depth holds 41.6 GB of tables in f32 (20.8 in f16) and
  the four files; fine on the cloud machine, not on a Mac. Judged matches at one depth load one
  set.
- **400bb** (an option for deep tables such as 247's 500bb): 202M information sets, 30.4 GB of
  tables; not in the judged set unless Kevin asks.

### 2.3 Option (b): value networks across depths

DeepStack and Supremus played one starting depth (200bb) and their networks take the pot, so
they cover every stack-to-pot ratio reachable from 200bb [DS], [SU]. The subgame after a round
boundary depends only on the board, the two ranges, the pot and the stack behind, so a network
that also takes **the stack behind** serves every starting depth. What Phase 9 would change:

1. **Inputs**: the pot and the effective stack behind, each as a share of the chips in play
   (pot plus twice the stack behind), in place of "the pot as a share of 40,000".
2. **Data**: random flop-end states with the stack behind drawn log-uniform from 5 to 200bb, and
   harvested states from the agent of (a) at 20, 50, 100 and 200bb. Labels as now (`subgame` at
   the real stacks; the tree's all-in points follow the stack).
3. **More examples**: 2 to 3 times Stage 1's 42,000 (the inputs span more); shallow solves are
   cheap (1.2 s at a stack-to-pot ratio of 1.5 against 30 s at 23.6, Phase 9's measures).
4. **O1 by depth band**, and the gate at each registered depth.
5. **Preflop** still comes from (a)'s blueprints. Removing them needs flop and preflop networks
   (Phase 9's Stage 4: GPUs, roughly $300 to $1,000).

Cost: data $22 to $33, training $3 to $5, O1 about $1, the gate at three depths about $35 to $50
and its repeat $30 to $45: **about $90 to $130**. What it buys: one 14 to 80 MB network for
every depth in place of 1.3 to 22 GB of tables per depth (the Mac; six-max uneven stacks in one
process), and the network's own gain if Phase 9 finds one.

### 2.4 Recommendation

(a) now: it uses only what exists, costs under $10 to build, and fixes the two known errors
(200bb preflop and 200bb leaf values at other depths). (b) as Phase 9's own follow-on, only if
Stage 2 promotes V (if a 200bb network doesn't beat the tables, a network across depths is
unlikely to), pre-registered then.

### 2.5 Six-max and uneven stacks

- New `six-lean` files at **20, 50 and 200bb** beside P (84.0M, 380.6M and 3.09B information
  sets). Memory: P's run peaked at 32.6 GB; scaled by slots, 200bb is about 75 GB, inside the
  128 GB machine (a short bench checks it before the run; else a c4a-standard-64).
- **Which plays** (registered): for each decision, E is the smaller of the player's stack and the
  largest stack of the other players still in the hand; the nearest file by |ln(E / d)|.
  Postflop the same until Phase 8b searches at the real stacks.
- Uneven stacks with one equal-stack file is an approximation; it is measured on the simulator's
  `uneven` and `tourney` stacks. Training with stacks drawn per hand multiplies the tree and is
  later work.

### 2.6 What to build

| | What | Where |
| --- | --- | --- |
| D1 | Per-seat stacks in the arena (drawn per deal from the seed, as the simulator's `STACKS`) | `arena` |
| D2 | A depth set: several files and their tables, the selection rule, the agent that uses it (`search:depths=...`, `blueprint:depths=...`); with one file it is today's agent bit for bit | `search`, `blueprint`, `py` |
| D3 | The jobs: training at a depth (the existing trainer with `stack_bb`), leaf tables, the gate | `tools/cloud` configs, `tools/phase10/` |

### 2.7 The gate (heads-up): D against S

D is S with the depth set {20, 50, 100, 200}; S plays everything with B.

| | Condition |
| --- | --- |
| G-D1 | **Beats S across depths**: D against S head to head at 20, 50 and 100bb, duplicate, AIVAT; the three figures pooled with equal weights: z ≥ 2.5; no depth at z ≤ -2.5. Pilot 2,000 deals a depth; N the same at each depth from the pooled power rule at an edge of 8 bb/100, 8,000 to 20,000 a depth |
| G-D2 | **LBR wins less**: at each depth, `fcpa14` and `b56_14`, 5 runs of 1,000 hands each against D and against S on the same seeds; pooled over depths, D minus S below 0 on both settings, and not z ≥ +2.5 on either |
| G-D3 | **Unchanged at 200bb**: at 200bb D's decisions are S's, bit for bit |
| G-D4 | **Repeat** G-D1 and G-D2 on fresh seeds |

Reported: each depth on its own, B0 against D at 20 and 50bb, the 20bb file against push-or-fold
below 10bb. **Six-max** (blueprint level): each new file's last stage beats its first (Phase 8's
G1 shape at that depth, N from a sizing match) and beats P played at that depth by 2.5 SE; the
depth set P* against P in the app's seat on the held-out tables with `--stacks uneven` and
`tourney`, pooled, z ≥ 2.5; B0 at each depth reported; repeated on fresh seeds.

If Phase 9 promotes V before this gate, D is still built on S's tables (V's network is 200bb
only), and D against V is reported; (b) is the route for V.

### 2.8 Time and cost

| Step | Hours | Cost |
| --- | ---: | ---: |
| **D-train** (heads-up): start (0.25 h); training 20, 50 and 100bb to the stop rule (about 9, 22 and 38 minutes by the power law from B's hour, up to twice that for the stage rounding); leaf tables (about 0.1, 0.4 and 1.0 h, by turn starts from B's 1.76 h); upload | 2.5 to 4.5 | $4 to $7; **cap $12** |
| **D-gate**: start and the tables from the bucket (0.4 h), pilots (about 0.4, 0.7 and 0.9 s a deal: 1.1 h), G-D1 at N (4.4 to 11.1 h), LBR (60 runs, about 4 h) | 10 to 17 | $15 to $25; **cap $30** |
| **D-repeat** | 9 to 16 | $13 to $23; **cap $30** |
| **D6** (six-max, after Phase 8's gate): training 20, 50 and 200bb (about 11, 24 and 72 minutes to the stop rule by the same law, up to twice), stage matches (minutes), B0 at each depth (about 6 minutes each), simulator tables (about 25 minutes) | 4 to 7 | $6 to $11; **cap $20** |

### 2.9 Risks

1. **Boundaries.** The nearest-file rule switches abruptly at 31.6, 70.7 and 141bb; a variant
   that mixes the two nearest files is reported.
2. **Memory** of four table sets in one process (41.6 GB in f32); f16 halves it once f16 is
   judged.
3. **Six-max uneven stacks** are approximated until 8b.
4. **Deep tables** (247's 500bb) are past the judged set; the 400bb option.
5. **Short-stack rules**: incomplete all-in raises and their reopening are where the engine
   and the simulator have differed before (Phase 8, B8); tested at 20bb.

## 3. Rake

### 3.1 The setting

`Rake { percent, cap_bb, no_flop_no_drop }`: the house takes min(percent x pot, cap) from each
hand that saw a flop (from every hand if no flop no drop is off), from the called pot (an
uncalled bet goes back first). With side pots the rake comes from each pot in proportion to its
size, odd chips from the main pot; sites differ, so the setting fixes one rule (heads-up there is
one pot, so the rule doesn't matter there). **Registered structure K1: 5%, capped at 3 big
blinds, no flop no drop**, a typical online shape; the numbers are a setting. K0 (no rake) must
leave every agent exactly as today.

### 3.2 Payoffs, from the rules to the arena

| Where | Change |
| --- | --- |
| `nlhe` | raked payouts beside today's, tested by hand and against a brute force of the rule |
| `abstract_game` | terminal payoffs with rake (heads-up and table games) |
| `blueprint` | the spec's `rake`; the file's header records it, and a raked file is refused in an unraked match unless asked |
| `subgame` | after the flop every hand is raked, and the rake depends only on the terminal's pot, so each player's utility is their chips minus the rake they pay: a general-sum game. Solves report NashConv (the sum of both players' best-response gains) in place of exploitability |
| `search` | the flop's exact folds and all-in calls raked; leaf tables built with raked payoffs (their hash records the rake); turn and river through `subgame` |
| `lbr` | raked terminal values |
| `arena` | `--rake 5,3,nfnd`: results net of rake, rake paid per seat; AIVAT's values raked, and its two checks (identical agents near 0, agreement with the plain figure) run again under rake |

**Not zero-sum.** With rake both players prefer smaller pots a little, so CFR's average is not
guaranteed to reach an equilibrium. The game is close to zero-sum (at most 3bb a hand leaves the
table), and NashConv measures how close each solve gets: on the 40 answer-key spots with K1
added, raked solves must reach the same targets as unraked ones (river 0.5% of the pot, turn 2%),
or the raked search is not used. **The targets read against NashConv / 2 as a share of the pot,
never against the raw NashConv** (F0 note 2 below): a solve stops on half its NashConv, which
is the exploitability as before without a rake, and reports the raw NashConv, twice as large,
beside it. A target of 1% means NashConv / 2 at 1% (raw NashConv at 2%). The check is judged
with a big blind of 10 chips of the spot (the spots start with 100 in the pot), with 2 and 20
reported.

### 3.3 Search alone, or retrain the blueprint?

The search agent plays the blueprint before the flop and searches after it. With no flop no
drop the preflop pot is free, but everything after a call pays: calls and limps lose value,
3-bet-or-fold gains. **Search alone changes only postflop play** (and the flop's leaf values,
once the tables are rebuilt raked); preflop needs a raked blueprint, or the preflop search with
raked leaves. The prediction is that most of the gain is preflop. A raked heads-up blueprint
costs about $4, so both are tested:

- **K-a, blueprint level, cheap**: Bk (B's training run with K1) against B, in the raked game.
- **K-b, search level**: the candidate R* is Sk (search on Bk with raked tables) if K-a passes,
  else R1 (search on B with raked terminals and raked tables). One candidate is judged, so each
  run answers one question.

Six-max: P retrained with K1 and checked at the blueprint level as K-a, reported, after Phase
8's gate.

### 3.4 How the gain is measured

**In-seat replacement**: the candidate and today's agent each play the same deals, in the same
seat, against the same fixed opponent, sharing the opponent's random stream, and their nets after
rake are compared deal by deal (duplicate, AIVAT). The opponent is B (unraked): a fixed, strong
field. Head to head in a raked game the two sides don't sum to zero, so a head-to-head match
answers a muddier question; it is reported. Also reported: rake paid per 100 hands, the share
of hands that see a flop, and the same against B0.

### 3.5 The gate

| | Condition |
| --- | --- |
| K0 | With no rake, every decision of B and S is today's, bit for bit; NashConv check of 3.2 passes |
| K-a | Bk minus B in seat against B under K1: z ≥ 2.5. Sizing match 20,000 deals; N by the power rule at an edge of 1 bb/100, floor 40,000, cap 400,000 (blueprint matches are cheap). Repeat on fresh seeds. Decides whether R* is Sk or R1 |
| K-b1 | R* minus S in seat against B under K1, AIVAT: z ≥ 2.5. Pilot 2,000 deals; edge 2.5 bb/100; 8,000 to 40,000 deals |
| K-b2 | LBR (raked) `fcpa14` and `b56_14`, 10 runs each against R* and against S on the same seeds: fails if LBR wins more against R* at z ≥ +2.5 on either |
| K-b3 | Repeat K-b1 and K-b2 on fresh seeds |

### 3.6 Time and cost

| Step | Hours | Cost |
| --- | ---: | ---: |
| Builds, K0 | sessions | $0 |
| **K-a**: start, Bk to the stop rule (about 1 to 2 h), the matches (minutes) | 1.5 to 3 | $3 to $5; **cap $10** |
| **K-b**: start and raked leaf tables for R*'s blueprint (2.1 h), pilot (0.7 h), K-b1 at N (2.7 to 13.3 h), K-b2 (LBR against R* and S, 2.6 h) | 8 to 19 | $12 to $28; **cap $35** |
| **K-repeat** | 5 to 16 | $8 to $24; **cap $30** |

### 3.7 Risks

1. **General-sum solving** may not settle; NashConv is the check, and the game is near zero-sum.
2. **A small gain** (a few bb/100) may not reach 2.5 SE within 40,000 deals at search level;
   K-a, cheap and large, carries the preflop question.
3. **Sites differ** (caps by players, rounding, side pots); the setting is one rule, written down.
4. **AIVAT under rake** must pass its checks again before it is read.

## 4. Cash or tournament

### 4.1 One setting, and how it reaches the agent

A new crate `engine/crates/format`: `Format::Cash { rake }` or `Format::Tournament { payouts,
structure, field }`:

- `payouts`: the prize for each place, in buy-ins (for example 50/30/20 of the pool);
- `structure`: the blind and ante levels (the arena's schedule; in the app, the table shows the
  current blinds, which the reader reads);
- `field`: players left and, for a multi-table event, the chips not at this table (or their
  average).

It reaches the agent with each hand: the arena and the Python bindings give every agent a hand
context at the start of the hand (the format, every seat's stack, players left, payouts, the
level and the hands to the next one), and the agent's terminal utility comes from the format:
chips minus rake in cash, prize equity in a tournament. In the app, the format is a setting
(section 4.4) with the stacks from the reader.

### 4.2 Chips into prize equity: ICM, its flaws, the alternatives

**ICM** (the Malmuth-Harville model [ICM]): a player's chance of finishing first is their share
of the chips; given who finished first, the next place is drawn the same way among the rest. A
player's prize equity is the payouts weighted by those chances. Exact by a recursion over subsets
of players (fast for 10 or fewer); for larger fields, by sampling finishing orders. With two
players left it is linear in chips, so heads-up tournament play is chip play.

**Known flaws**: it ignores skill, position and the blinds to come (who is about to post), and
the chips' use in later hands. Its finishing-order chances are wrong from three players on
[GR], though its expected payouts are usually close; a 2025 study of over ten thousand
tournaments found it underrates big stacks and overrates short ones [EV].

**Alternatives**, and what we do with each:

| Alternative | What it does | Here |
| --- | --- | --- |
| Future game simulation (FGS), used by commercial ICM calculators; no peer-reviewed description found | plays a few hands ahead with push-or-fold strategies at the coming blinds, then applies ICM | variant FGS-k (k = 4 hands), measured beside ICM |
| The stochastic-game approach [SG] | equilibrium values of stack vectors over many hands, for small fields and push-or-fold | the reference for the 3-player checks of the jam-or-fold solver |
| The dependent chip model [DCM] | finishing chances from a recursive game model instead of chip shares | noted; not built |
| A learned value of stack vectors | fit to the finishing places of many simulated tournaments of our own agents | a later variant, if ICM's flaws show in the gate |

### 4.3 The tournament layer

T is the chip agent C plus four layers, by depth:

| Layer | When | What |
| --- | --- | --- |
| L1 | every player in the hand at 12bb or less (registered; 15bb reported) | an ICM jam-or-fold equilibrium over the 169 starting hands for the players still to act, with antes, solved by CFR (`cfr`) per spot, cached by stacks rounded to a tenth of a big blind |
| L2 | facing an all-in, or choosing an all-in, at any depth | call or jam only if prize equity says so: the equity of the hands against the all-in range (from the model or the blueprint), the stacks after each outcome, ICM; players behind with their blueprint calling ranges |
| L3 | after the flop, where the agent searches | search with prize-equity payoffs: utility = ICM after minus ICM before, the other players' stacks fixed. General-sum, through Part 3's `subgame` change |
| L4 | everything else | the chip blueprint at the nearest depth: with antes on, the ante files (20 and 40bb) up to 60bb effective and the no-ante depth set above; without antes, the depth set of Part 2 |

With two players left, or in cash mode, T is C bit for bit (tests). **Antes**: `abstract_game`
and `blueprint` get antes (everyone posts), so blueprints can be trained with them; `nlhe` and the
arena have them already. B0 refuses antes and stays as it is.

### 4.4 The app: the switch, and connecting a trained agent

**The switch.** Settings (`app/config/settings.py` and the Settings dialog) get `format` (cash
or tournament), the rake fields, the payouts (typed, for example "50/30/20") and players left
(typed; the app can't read the lobby). The main window shows the mode. **With B0 the switch
changes nothing in its play**: B0 is frozen; an ICM version of its push-or-fold charts would be a
`TUNING` option, off by default, and is not part of this plan. The switch matters once a trained
agent answers.

**What connecting a trained agent needs** (the app today uses only B0):

1. **A bridge** (`app/agent/`, new): the read table (`GameState`) and the hand tracker's betting
   record turned into the full `nlhe` action history from the hand's start, the replay B8 does
   in the simulator (`tools/compare.py`). The replay is checked against the read (pot, bets and
   every stack). If it doesn't fit (a missed action, a misread), B0 answers and the screen says
   why. Regression tests for each kind of mismatch.
2. **The agent in the app**: `pokerscribe_engine` in the worker thread (`app/ui/workers.py`),
   the hand context from the settings, its action turned into the app's one instruction.
3. **What fits Kevin's 8 GB Mac**: B (0.5 GB) and Part 2's heads-up depth files (smaller) do; S
   (24 to 40 GB) does not; V (about 2 to 3 GB, Phase 9) may; P (5.9 GB) does not beside the app,
   so six-max play in the app needs a smaller file (the information sets play reaches, 8-bit
   probabilities): Phase 8's risk 7, a separate decision.
4. **Settings**: `agent` (b0 by default; blueprint; later search), with the files' paths.
5. **Tests**: `tools/selftest.py` on our demo table with the agent, the simulator (B8), and
   saved reads from authorized environments only.
6. **Live use**: the app with a trained agent is used live only where the platform authorizes it;
   the app never acts for Kevin.

### 4.5 Tournaments in the arena, and the measure

- **A tournament runner** (`arena`): six seats, eliminations, the level schedule, payouts.
  Registered structure **SNG6**: 6 players, 5,000 chips each, blinds 50/100 rising every 10
  hands (50/100, 75/150, 100/200, 150/300, 200/400, 300/600, 400/800, 600/1,200, 800/1,600,
  1,000/2,000, then 1.5 times a level), everyone antes an eighth of the big blind from the third
  level, payouts 50/30/20 of a pool of 6 buy-ins, no fee. Reported: payouts 65/35.
- **Duplicate tournaments**: a deal is a seed; hand k deals from the seed and k; the agent
  under test plays from each of the six seats in turn (6 rotations), the field in the others. T
  and C play the same rotations with the field on the same random stream.
- **The measure**: prize per tournament in buy-ins, minus 1 (the return on a buy-in), T minus C
  deal by deal. **Luck adjustment without bias**: at every all-in before the river, the term
  ICM(stacks after the real runout) minus its average over the runouts is subtracted. Card luck
  doesn't depend on play, so the term has zero mean whatever the value function, and the
  estimate stays unbiased; ICM only decides how much variance it removes (the idea behind
  AIVAT [AV]). Checks before it is read, as for AIVAT: identical agents (C against five C,
  20,000 deals) within 2 SE of 0, and the gate's own deals agreeing with the plain figure within
  2 SE. If either fails, the plain figure is read.

### 4.6 The gate in prize equity

At the blueprint level, six-max: C is P's depth set (Part 2) with the ante files (20 and 40bb
with SNG6's ante); T is C with L1, L2 and L4 (no search yet, so no L3).

| | Condition |
| --- | --- |
| T1 | **Wins prize equity**: T minus C in SNG6 against two fields, (F1) five copies of C and (F3) the held-out bots (ported, O2), pooled with equal weights: z ≥ 2.5, and neither field at z ≤ -2.5. Pilot 1,000 deals a field; N by the power rule at an edge of 0.03 buy-ins (3% of a buy-in), 4,000 to 20,000 deals a field |
| T2 | **Same play where it should be**: in cash mode and with two players left, T's decisions are C's, bit for bit; L1 matches the stochastic-game reference [SG] on 3-player jam-or-fold spots (checks on small exact cases) |
| T3 | **Repeat** T1 on fresh seeds |

Reported: the tuning bots (F2), five B0 in SNG6 without antes (F4, B0 refuses them), FGS-4 in
place of ICM, payouts 65/35, each field alone. **Search level** (L3, with P8b, or heads-up pots
with S): a tournament gate with a searching seat costs hundreds of dollars at today's speeds
(about 15 thread-seconds of search a hand, from Phase 8's estimate), so it is planned with 8b,
with L3 first checked on fixed spots against exact prize-equity solves.

### 4.7 Time and cost

| Step | Hours | Cost |
| --- | ---: | ---: |
| Builds: `format`, ICM and FGS, L1 to L4, antes, the runner, the luck term, the app's switch and bridge | sessions | $0 |
| **T**: start; the ante files at 20 and 40bb (about 10 and 20 minutes to the stop rule, up to twice); the luck checks; T1 on two fields at blueprint speed (about 960 hands a deal for both agents; under 2 h at the cap); F4 with B0 (1,000 deals, about 1.5 h); T3 | 4 to 7 | $6 to $11; **cap $20** |

### 4.8 Risks

1. **ICM is wrong in known ways** (section 4.2); FGS-4 is measured beside it, and a learned
   value is the next step if the gate shows it.
2. **General-sum**: prize equity makes every pot general-sum; L1 and L3 report NashConv.
3. **Variance**: tournaments are noisy; duplicate seats and the luck term reduce it; N's cap
   bounds the cost and the smallest edge seen.
4. **Fields**: the simulator's bots were not made for tournaments; F1 (copies of C) is the
   strong field.
5. **Multi-table events**: off-table stacks are approximated by their average; ICM by sampling
   for big fields.
6. **The app**: payouts and players left are typed; a wrong entry changes play, so the screen
   shows them with every instruction.

## 5. Order, dependencies and money

**Builds, $0, can start now** (beside the Phase 8 gate, Phase 9's Stage 1 and the Slumbot match;
engine at xhigh, the rest at high):

1. F0: `format`, rake through `nlhe`, `abstract_game`, `subgame` (general-sum, NashConv),
   `search`, `lbr`, `arena`; antes in `abstract_game` and `blueprint`; per-seat stacks in the
   arena (D1).
2. F1: the simulator's bots in the arena and the new bots, frozen (O2, O3); sessions (O4).
3. F2: `oppmodel` and its store, M1, N1 and M2(a) (local).
4. F3: the depth set (D2).
5. F4: ICM, FGS, the jam-or-fold solver, the tournament runner and its luck term.
6. F5: X (O5, O6), the 20bb dry run with M2(b) at 20bb.
7. F6: the app's switch, then the bridge with B (section 4.4).

**Cloud, one 64-core machine at a time** (the quota holds one beside the Slumbot run's 8 CPUs),
each step its own cap, in this order:

| Step | Needs | Estimate | Proposed cap |
| --- | --- | --- | ---: |
| D-train (HU depths, tables) | F3 | $4 to $7 | $12 |
| K-a (raked HU blueprint) | F0 | $3 to $5 | $10 |
| D-gate | D-train | $15 to $25 | $30 |
| K-b | K-a | $12 to $28 | $35 |
| E-a (exploitation gain) | F1, F2, F5, M1, M2 | $12 to $44 | $45 |
| E-b (safety) | E-a passes | $26 to $56 | $55 |
| D-repeat, K-repeat, E-c | each passes | $54 to $142 | $30, $30, $95 |
| *After Phase 8's gate passes:* D6 (six-max depths) | Phase 8 gate | $6 to $11 | $20 |
| Six-max portfolio (X6) | F5, Phase 8 gate | $17 to $20 | $25 |
| T (tournaments, blueprint level) | D6, F4 | $6 to $11 | $20 |
| K6 (raked six-max, reported) | K-a | $3 to $6 | $10 |
| **In all** | | **about $150 to $360; central about $240** | **$417 if every step runs** |

Later, each its own plan: Part 2(b), value networks across depths (after Phase 9's Stage 2,
about $90 to $130); exploitation and tournaments inside Phase 8b's search; the smaller six-max
file for the app.

Why this order: the depth and rake steps are small, use only built machinery, and unblock
tournaments; the opponent model's builds take longest, so they start now and reach the cloud
third; six-max waits for Phase 8's gate.

## 6. For Kevin to decide

1. **The plan and its order** (section 5), and that the builds start now at $0.
2. **The caps**, step by step (section 5's table).
3. **Gate readings**: (a) "no loss against strong agents" (E3) read on the no-worse bar
   (x - 2.5 SE > -2.0 bb/100), as proposed, or as z > -2.5; (b) E5's weak reading (z > -2.5),
   since a stronger one is unaffordable; (c) whether E1 must pass on the tuning tables as well
   as E2 on the held-out ones (proposed: both, as you asked for both); (d) LBR readings as
   written; (e) the tournament gate at blueprint level now, search level with 8b; (f) M2's
   decision-time bar: notes on at most 5% above S's p95 on each street (proposed), or tighter.
4. **The rake structure** K1 (5%, cap 3bb, no flop no drop) and the side-pot rule.
5. **The tournament structure** SNG6 and payouts 50/30/20.
6. **Depths**: heads-up 20, 50, 100 (with today's 200); six-max 20, 50, 200 (with P's 100).
   Whether to add 400bb heads-up for deep tables.
7. **The app**: which agent first (proposed: the heads-up blueprint, the only one that fits
   the Mac today), and whether to plan the smaller six-max file.
8. **Real players' notes**: no environment is assumed to authorize notes on real players; you name one
   before any are kept.
9. **Optional**: the shelved HandHQ dataset as a second test of M1 (predicting what people do
   is an observation, not a label, so rule 3 allows it), only if you unshelve it.

## Decisions (Kevin, 1 Dec 2026)

Kevin approved the plan with these answers to section 6 (relayed by Manager Fred, 1 Dec 2026):

1. **Order**: as in section 5. The builds (F0 to F6) start at $0; the cloud steps follow in the
   table's order, the six-max ones after Phase 8's gate.
2. **Caps**: approved step by step, each when its run is ready. None is approved yet; section
   5's caps are proposals until then.
3. **Gate readings**:
   - (a) E3a and E3b on Kevin's no-worse bar: x - 2.5 SE > -2.0 bb/100.
   - (b) E5 on the weak reading, z > -2.5 on each adversary.
   - (c) E1 and E2 must both pass.
   - (d) The LBR readings as written (E4, G-D2, K-b2 and their repeats).
   - (e) The tournament gate at the blueprint level now (T1 to T3); the search level is
     planned with Phase 8b.
   - (f) M2's decision-time bar stands: with notes on, at most 5% above S's p95 on each street.
4. **Rake**: K1, 5% with a cap of 3bb and no flop no drop, with the side-pot rule of section 3.1.
5. **Tournaments**: SNG6 with payouts 50/30/20; 65/35 reported.
6. **Depths**: heads-up 20, 50 and 100bb beside today's 200; six-max 20, 50 and 200bb beside
   P's 100. No 400bb for now (its sizes in section 0 stay as a measurement only).
7. **The app**: the heads-up blueprint goes into the app first. A smaller six-max file is not
   planned now.
8. **Real players' notes**: notes on real players only once Kevin names an environment that authorizes it;
   until then the model, the notes and every test run in the simulator and the arena only.
9. **HandHQ stays shelved**: M1 runs on our bots only.

## F0 notes (Manager, 1 Dec 2026)

The manager's answers to the questions F0 raised, as built (`engine/crates/*/README.md` has the
details):

1. **Rounding**: the rake is `min(floor(called pot x rate), cap)` in whole chips, the cap
   rounded down to a whole chip. With side pots each pot pays in proportion to its size, each
   share rounded down, and the chips left over come from the main pot (`nlhe::rake`; worked
   examples in `engine/crates/nlhe/tests/rake.rs`).
2. **The solver's measure**: raked solves stop on NashConv / 2 as a share of the pot and report
   the raw NashConv beside it. Every NashConv target in this plan (section 3.2's 0.5% and 2%,
   and any set later for L1 and L3) reads against NashConv / 2, never against the raw
   NashConv.
3. **Section 3.2's check**: judged at a big blind of 10 chips of the spot, 2 and 20 reported, a
   release-mode test (`engine/crates/subgame/tests/rake.rs`). Passed 1 Dec 2026: the largest
   NashConv / 2 at a big blind of 10 is 0.191% of the pot on the river and 0.198% on the turn
   (raw NashConv 0.383% and 0.395%); the table is in `engine/crates/subgame/README.md`.
4. **Raked leaf tables** keep the expected rake's share per cell beside the shares, twice the
   values. A raked 200bb search run is estimated at about 62.5 to 69 GB with f32 tables and 40
   to 47 GB with f16 (Phase 7 peaked at 40.3 GB unraked), so f32 fits the 128 GB
   c4a-highcpu-64 and stays the default (`engine/crates/search/README.md`, "Rake"). Unraked
   files and results stay byte-identical, pinned by tests.
5. **The blueprint takes the rake in F0** (its spec's `rake`, recorded in the file; a raked file
   is refused at another rake unless asked). The preflop search and value-network leaves are
   refused under rake, with an error that says so. **Antes, for F4**: antes are whole chips
   everywhere today (`abstract_game`, `blueprint`, `format`'s levels). When a structure's ante
   is not a whole number of chips at the game's chip unit (a 12.5% ante with a big blind of
   100 chips), a finer chip unit is preferred over rounding; F4 decides.
6. **Stacks** in the arena: equal (the default), per seat, or drawn per deal from a list.
   Drawn stacks belong to the seats and come from the deal's seed alone, so every replay and
   seat rotation of a deal starts from the same stacks (tested, heads-up and at 3 and 6 seats).

**Open after F0**: the Python bindings (`engine/crates/py`) take no rake yet, so a match or a
blueprint run from Python is unraked; they are left for later (no raked strategy file exists
until a raked blueprint is trained).

## F2 notes (Manager, 1 Dec 2026)

The manager's answers to the questions F2 raised, as built (`engine/crates/oppmodel/README.md`;
the checks in `runs/phase10/f2/README.md`). Items 1 to 4 depart from sections 1.2 and 1.5.

1. **The class tree is exact Gaussian belief propagation.** Each node keeps A = (I + τ²J)⁻¹
   (21 numbers) and b = τ²Ah (6 numbers) for the information (J, h) of the hands in its
   subtree, instead of its own six means and 6 by 6 precision. Still 128 bytes; a read is one
   6 by 6 product a level; a node passes τ⁻²(I - A) and τ⁻²b up to its parent. Reason: with
   each node keeping its own block, every node on a decision's path took the full information
   of each hand, so a hand counted once a level. On the recovery test (8 seeds of 3,000 hands)
   the error was 1.8 times the tree's (0.25 against 0.14, RMS over the six numbers), and the
   tree matches the exact one-node reference.
2. **Forgetting is exponential, not a random walk** (section 1.5, item 4). The information
   beyond the prior decays by 2^(-1/1000) a hand (a half-life of 1,000 of the player's hands),
   applied lazily when a node is next updated; n_eff decays by the same factor. Reason: the
   same effect on a node's weight as the walk's q, it keeps every node's A and b exact under
   the tree, and it costs nothing at reads.
3. **The change detector** (section 1.5, item 5): hazard 1/1,000 hands, a 15-hand window,
   threshold 0.5. The four signals are chained (plays the hand; raises, given it plays; bets
   or raises first after the flop; folds, given it faced a bet there and did not raise) so
   they are independent given the rates. A change is declared once, and after a declaration
   only runs shorter than the window are kept. Reason: taken as they come, one streak counted
   twice, and at hazard 1/250 a steady player got 13 to 22 false changes in 3,000 hands, each
   pulling the numbers back toward the prior. The cost: a switcher of 30 hands a style is
   noted at 27% of its switches within 40 hands (N1).
4. **Counts for the notes**: 64 bytes a dense node beside the nodes (75 KB heads-up, 141 KB
   six-max), not in section 1.5's layout and not read by decisions. Reason: the notes quote
   the player's frequencies and showdowns beside what solid play would do, and a note is
   written only when what it quotes agrees with θ's direction.
5. **M1 is judged against B0's three categories**, as section 1.8 says ("a count model like
   B0's profiles"); counts that also bin raise sizes are reported, not judged.
6. **The update's bound stays in the checks binary**: `oppmodel bench` checks M2(a)'s bounds
   and exits with an error when one is exceeded, so F5 sees it at once. Grouping the hands
   that share every bucket (which would cut the update's tail) waits until it is needed.

**Open after F2**:

- M1 and N1 are provisional (stand-in bots, the 20bb blueprint as σ* and as B): both again on
  F1's bots and with B.
- M1's gap to the counts with sizes: 9.5% on the held-out bots, all in the small blind's opening
  size (every bot opens to 3 or 4 big blinds, the third of four menu sizes, and the tilt has one
  size number, the plan's risk 4). The fix is a number per menu size at L1 and L2, a later
  build.

## 7. Seeds

None of these appear in the repository's plans, configs or `experiments.md` (checked 30 Nov 2026:
every seed in use is under 10,000), except Phase 7's LBR seeds 7301 to 7310 and 7401 to 7410
and its bench seed 7581, reused on purpose so the runs against S are paired or comparable. Chunk
k of a match runs on its base plus k.

| Seeds | Use |
| --- | --- |
| 10100 + k, 10150 + k | E1 gate chunks; repeat |
| 10200 + k, 10250 + k | E2 gate chunks; repeat |
| 10300 + k, 10325 + k | E3a chunks; repeat |
| 10350 + k, 10375 + k | E3b chunks; repeat |
| 10401 to 10404 | pilots: E1, E2, E3a, E3b |
| 10411, 10412; 10421, 10422 | E5 sessions (station bait, nit bait); repeat |
| 10431 to 10440, 10441 to 10450 | E6 LBR, fresh: `fcpa14`, `b56_14` |
| 10461, 10462; 10471 | M1 (tuning, held-out); N1 |
| 10472, 10473; 7581 | M2: the `station` store for the bench; the micro-benches' stores; the bench itself (Phase 7's, reused on purpose) |
| 10501, 10511 | six-max portfolio, simulator tuning tables; repeat |
| 10551, 10561 | six-max portfolio, simulator held-out tables; repeat |
| 10521, 10571 | six-max portfolio, arena no-worse; repeat |
| 10581 to 10586 | portfolio training (one profile each) |
| 10601 to 10603 | depth pilots: 20, 50, 100bb |
| 10610 + k, 10620 + k, 10630 + k | G-D1 chunks: 20, 50, 100bb |
| 10640 + k, 10650 + k, 10660 + k | G-D1 repeat chunks |
| 10701 to 10730 | G-D2 LBR: for depth i (0, 1, 2 for 20, 50, 100bb), `fcpa14` on 10701 + 10i to 10705 + 10i and `b56_14` on 10706 + 10i to 10710 + 10i |
| 10731 to 10760 | G-D2 repeat, the same layout from 10731 |
| 10771 to 10779 | six-max depths: sizing, gate, repeat, three seeds a depth |
| 10781 to 10784 | six-max depth set in the simulator: uneven, tourney; repeat |
| 10801, 10802; 10811, 10812 | K-a: sizing, gate; repeat (sizing 10811, gate 10812) |
| 10821; 10830 + k; 10850 + k | K-b1: pilot; chunks; repeat chunks |
| 10871 to 10880, 10881 to 10890 | K-b2 LBR: `fcpa14`, `b56_14` |
| 10891 to 10900, 10901 to 10910 | K-b3 LBR repeat |
| 11001 to 11003 | T: luck checks (identical agents), pilot F1, pilot F3 |
| 11010 + k, 11040 + k | T1 chunks: F1, F3 (1,000 deals a chunk) |
| 11070 + k, 11100 + k | T3 repeat chunks: F1, F3 |
| 11131, 11132 | reported: F2, F4 |
| 1 | training seed of every new blueprint (as Phases 6 and 8) |

## Reproduce

The sizes in section 0, measured here (4 cores):

```bash
cd engine
cargo build --release -p blueprint -p search
for s in 20 50 100 200 400; do ./target/release/blueprint size --stack $s --menu rich --buckets 200; done
for s in 20 50 100 200 400; do ./target/release/search trees --stack-bb $s --menu rich; done
for s in 20 40 50; do ./target/release/blueprint size --players 6 --stack $s --menu six-lean --buckets 200; done
```

Outputs here: `sizing-hu.jsonl`, `leaf-sizes-hu.jsonl` (the turn starts and table bytes from
`search trees`) and `sizing-six.jsonl`. The six-max 100 and 200bb counts are Phase 8's
(`runs/phase8/sizing.jsonl`).

## Sources

Paraphrased; no code from these projects was read or copied.

- [RNR] Johanson, Zinkevich, Bowling. Computing Robust Counter-Strategies. NIPS 2007.
  https://proceedings.neurips.cc/paper/2007/hash/6e7b33fdea3adc80ebd648fffb665bb8-Abstract.html
- [DBR] Johanson, Bowling. Data Biased Robust Counter Strategies. AISTATS 2009, PMLR 5:264-271.
  https://proceedings.mlr.press/v5/johanson09a.html
- [MC] Ponsen, de Jong, Lanctot. Computing Approximate Nash Equilibria and Robust
  Best-Responses Using Sampling. JAIR 2011. https://arxiv.org/abs/1401.4591
- [DB] Ganzfried, Sandholm. Game Theory-Based Opponent Modeling in Large Imperfect-Information
  Games. AAMAS 2011.
- [BB] Southey, Bowling, Larson, Piccione, Burch, Billings, Rayner. Bayes' Bluff: Opponent
  Modelling in Poker. UAI 2005. https://arxiv.org/abs/1207.1411
- [BE] Ganzfried, Sun. Bayesian Opponent Exploitation in Imperfect-Information Games. arXiv
  1603.03491 (2016, last revised 2018). https://arxiv.org/abs/1603.03491
- [SE] Ganzfried, Sandholm. Safe Opponent Exploitation. ACM Transactions on Economics and
  Computation 3(2), 2015.
- [SES] Liu, Wu, Liu, Jing, Yang, Tang, Zhang. Safe Opponent-Exploitation Subgame Refinement.
  NeurIPS 2022.
  https://proceedings.neurips.cc/paper_files/paper/2022/hash/b12a1d1014e952e676f5d6931d03241a-Abstract.html
- [OX] Ge, Xu, Ding, Meng, An, Li, Gao. Safe and Robust Subgame Exploitation in Imperfect
  Information Games. ICML 2024, PMLR 235. https://proceedings.mlr.press/v235/ge24b.html
- [CD] Milec, Kubíček, Lisý. Continual Depth-limited Responses for Computing Counter-strategies
  in Sequential Games. arXiv 2112.12594 (2021); extended abstract at AAMAS 2024.
  https://arxiv.org/abs/2112.12594
- [AD] Milec, Kovařík, Lisý. Adapting Beyond the Depth Limit: Counter Strategies in Large
  Imperfect Information Games. arXiv 2501.10464 (2025). https://arxiv.org/abs/2501.10464
- [IM] Bard, Johanson, Burch, Bowling. Online Implicit Agent Modelling. AAMAS 2013, pp. 255-262.
  https://webdocs.cs.ualberta.ca/~bowling/publications/b2hd-13aamas-implicitmodelling.html
- [CS] Li, Huang. Agents That Certify Their Own Exploits: Confidence-Scheduled Restricted
  Responses for Safe Opponent Exploitation. arXiv 2607.28520 (2026; a preprint, not checked
  further). https://arxiv.org/abs/2607.28520
- [SC] Safe Observation Capacity for Opponent Exploitation under Showdown Censoring. arXiv
  2608.09954 (2026; a preprint, read only in summary). https://arxiv.org/abs/2608.09954
- [CP] Adams, MacKay. Bayesian Online Changepoint Detection. 2007.
  https://arxiv.org/abs/0710.3742
- [DS] Moravčík et al. DeepStack. Science 356, 2017. https://arxiv.org/abs/1701.01724
- [SU] Zarick, Pellegrino, Brown, Banister. Unlocking the Potential of Deep Counterfactual Value
  Networks (Supremus). 2020. https://arxiv.org/abs/2007.10442
- [AV] Burch, Schmid, Moravčík, Morrill, Bowling. AIVAT. AAAI 2018.
  https://arxiv.org/abs/1612.06915
- [ICM] The Independent Chip Model (Harville 1973 for horse racing; Malmuth for poker).
  https://en.wikipedia.org/wiki/Independent_Chip_Model
- [GR] Diaconis, Ethier. Gambler's Ruin and the ICM. arXiv 2011.07610 (2020).
  https://arxiv.org/abs/2011.07610
- [EV] Empirical Validation of the Independent Chip Model. arXiv 2506.00180 (2025).
  https://arxiv.org/abs/2506.00180
- [DCM] The Dependent Chip Model (DCM): a simple and more realistic alternative to the
  Independent Chip Model (ICM). arXiv 2102.07738 (2021). https://arxiv.org/abs/2102.07738
- [SG] Ganzfried, Sandholm. Computing Equilibria in Multiplayer Stochastic Games of Imperfect
  Information. IJCAI 2009, pp. 140-145 (and their 3-player jam/fold tournament paper, AAMAS
  2008). https://ijcai.org/proceedings/2009/34
- Our own: `experiments.md` (Phases 6 to 9), `runs/phase7/`, `runs/phase8/` (the calibration's
  results), `runs/phase9/README.md`, `STATE_OF_THE_ART.md`, the crate READMEs (`search`,
  `blueprint`, `arena`, `nlhe`, `abstract_game`), `tools/simulate.py`, `app/poker/profiles.py`.
