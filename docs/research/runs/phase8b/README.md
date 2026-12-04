# Phase 8b: six-max search on Mark 3 (Pluribus), the plan

Pre-registered 1 Dec 2026, before anything here is built or run. Written by a worker session
for Manager Fred. Planning only: nothing is built, launched or spent; no engine code changed.
B0, the rules in `docs/research/README.md` and every gate already set are unchanged. **Kevin
approved the plan, the gate and the caps on 1 Dec 2026** (section 7, his decisions).

**Names** (the manager session's): **Mark 3** is Phase 8's certified six-max blueprint,
`six-lean` at 100 big blinds: the 1,024M-iteration file (5.9 GB), or the 2,048M or 4,096M
file if Phase 8's check of more iterations (#96) passes first. Every build here takes the file
as a parameter, and C1's leaf tables are built on the file that is Mark 3 when C1 launches.
Mark 3 is promoted only when Phase 8's gate part 2 (G4, against B0) passes; part 1 passed on 30
Nov 2026, and **part 2 failed on 1 Dec 2026** (#97), so Mark 3 is not promoted and this plan's
cloud steps are on hold while Phase 8's worker finds out whether the loss is the simulator's
seat or real. The $0 builds go on; nothing specific to the 1,024M file is built until then.
**Mark 4** is Mark 3 with this plan's search: the agent the gate below judges.

**Replaced by `ROADMAP.md` section 4.5** (Kevin, 2 Dec 2026; section 10 there): six-max search
now runs on the S1b blueprint, at the 30 s benchmark on 28 cores and the proposed 5 s gate
budget (a fixed iteration count, question 35), with V1 (two-player search only) as the
fallback if the bench shows multiway solves no better than the blueprint on the bank's EV loss
or leave-one-out removes multiway search. Section 4.5 is the source of truth for the agent, its
budgets and its gate. This plan's hard 10 s limit (2.3 and section 7, item 9) is replaced for
research and moves to the deployment track, L5 (`ROADMAP.md` 5.10). Decision speed is reported,
never a gate (Kevin, 3 Dec 2026; `ROADMAP.md` 2.12). The text below is the plan as approved on
1 Dec 2026, kept as the record; its solver, measurements and cost model are still what 4.5
builds on.

**Rule 4.** Everything here runs offline, in our arena and simulator, against our own agents
and bots. Nothing in this plan plays on a site or adds auto-play, clicks or evasion.

## In short

- **The design is Pluribus's** [PS], with Phase 7's heads-up search where only two players are
  in the pot. Before the flop Mark 4 plays Mark 3. After it, it searches every decision from
  the start of the current betting round:
  - **two players in the pot**: Phase 7's search as it is (the flop to its end with 16-lane leaf
    tables and both players choosing a continuation; turn and river to the end of the hand over
    exact hands), adapted to the folded seats' dead chips and to positions by seat. New leaf
    tables for `six-lean`'s 8,510 two-player turn starts: 21.8 GB.
  - **three or more**: a new solver, Linear Monte Carlo CFR over the subgame. On the flop the
    subgame ends at the turn's card or right after the second raise, whichever comes first;
    there every player still in picks one of four continuations (the blueprint, or it biased
    toward folding, calling or raising), valued by rollouts of the rest of the hand. Turn and
    river go to the end of the hand (a turn with five or six players ends at the river's
    card), with search menus chosen from a fixed ladder so a subgame has at most 2,000
    decision points (Pluribus's upper figure).
  - Off-tree actions are added and the round solved again from its start, the searcher's own
    earlier actions in the round frozen. In multiway rounds ranges are updated with the
    strategy each player was solved to play (Pluribus), in two-player rounds by Phase 7's rule.
    Unsafe search, as Pluribus and Phase 7.
- **Hooks for Phase 10** are built in from the start, each a no-op by default (Mark 4 bit for
  bit): a per-opponent model in range updates and inside the multiway solve, a payoff function
  (chips, rake, prize equity), real per-seat stacks with a set of blueprints, a hand context,
  antes, and NashConv out of every solve.
- **Memory**: about 29 GB to search one hand at a time (the file 5.9, the leaf tables 21.8),
  45 to 60 GB in a match with 64 deals in play: one c4a-highcpu-64 (128 GB). **Not Kevin's
  8 GB Mac**: Mark 4 won't run there, and there is no Mac version now; it is planned with
  Mark 5 (Phase 9's value networks, which replace the leaf tables), section 2.5.
- **Speed**: **every decision takes at most 10 s** of wall-clock time on 16 threads, one
  decision at a time: a hard limit on the slowest decision, not a 95th percentile (Kevin, 1
  Dec 2026), and Mark 4 is judged with it on. The search is anytime: each solve stops at a cap
  set to end it by 8.5 s and plays what it has; a solve cut before a minimum leaves the
  decision to Mark 3, counted (2.3). Two-player pots cost about what Phase 7's search did
  (about 9 to 19 thread-seconds a hand that reaches the flop). Multiway searches have iteration
  budgets set by a pre-registered study under the cap. The cost a deal (6 hands) is estimated
  at 31 thread-seconds (13 to 107); the first cloud step measures it. **The limit's cost,
  plainly**: measured on three-way rivers, multiway search meets its convergence rule within
  10 s only if the solver scales near-linearly on 16 threads (as built it doesn't; a $0 fix
  comes first) and ranges are near 200 hands, not 400. Otherwise the registered rule makes
  Mark 4 two-player search only (V1), whose edge is smaller (section 6, items 1 and 3).
- **The gate** (section 3), in the shape of rules 1 to 3: Mark 4 among five Mark 3 in six-max
  duplicate beats them by 2.5 SE (sized for an edge of 5 bb/100 at 80% power, 20,000 to 60,000
  deals); Mark 4 minus Mark 3 in the app's seat on the four held-out tables, z ≥ 2.5; LBR6,
  a new six-max local best response, wins less against Mark 4 than against Mark 3 (the paired
  estimate below 0, rule 1's words; BR6 can't measure a search agent); each repeated on fresh
  seeds. Read on the plain figure,
  since Phase 8's AIVAT agreement check failed, unless a fix passes first.
- **Builds at $0** (section 4), the bulk being the multiway solver; a dry run here on a small
  six-max blueprint before any cloud step.
- **Cloud, three steps** (section 5): C1 build and bench (about $7, cap $15), C2 the gate
  (about $30, cap $45), C3 the repeat (about $24, cap $40): **about $61 central, $100 in
  caps, approved** (the 10 s limit's checks add about $2; no cap changes). C2's and C3's caps
  are confirmed, or lowered, from C1's measured speed before launch, and never raised without
  Kevin. No cloud step starts before Phase 8's gate part 2 passes and Mark 3 is promoted.
- **Kevin's decisions** (1 Dec 2026, section 7): the builds start now at $0; the gate as
  written, with "LBR6 wins less"; sized for 5 bb/100; the caps; preflop search built but off;
  the fallback to two-player search only; no Mac version until Mark 5; every decision at most
  10 s on 16 threads, a hard limit (corrected the same day from 15 s at p95).

## 0. Where we start

### Mark 3, measured (Phase 8, `experiments.md`)

- `six-lean`, 100bb, six seats, blinds 0.5 and 1, no ante: 1.385B information sets, 2.94B
  slots, 169 buckets preflop and 200 a street after (the k200 tables). Street starts
  (`runs/phase8/sizing.jsonl`): 1,713 flops, 11,406 turns (8,510 with two players, 2,216 with
  three, 680 with four or more), 28,991 rivers.
- Menus: two players after the flop, flop 0.33, 0.75 or 1.5 of the pot, turn and river 0.5, 1
  or 1.5, then 0.75, then all in; three or more, flop 0.5, turn and river 0.66, then all in,
  no third raise. Limps by any seat but the small blind are off its tree (read as the smallest
  open).
- Gate part 1 (30 Nov 2026): the last stage beat the first by +21.90 ± 1.16 bb/100; the last
  doubling (1,024M among five 256M) still gained +3.45 ± 0.99; BR6 wins 6.09 ± 0.49 bb/100
  against it (115.74 against the 16M file). The plain figure's sd a deal was about 360 bb/100
  (AIVAT's 256), and the AIVAT agreement check failed (AIVAT minus plain -2.33 ± 1.10), so
  that gate read the plain figure.
- Blueprint matches run at 245,000 hands a second on the c4a-highcpu-64.

### What heads-up search did (Phase 7, 200bb)

- +20.88 ± 3.94 bb/100 over its blueprint on AIVAT (z +5.30), repeat +21.02 ± 4.14; LBR won
  about 185 bb/100 less against it.
- The variants were no better: Pluribus's final iteration -6.37 ± 8.66 against the gate agent,
  Modicum's (only the opponent chooses at leaves) -11.63 ± 8.87, unpaired.
- Preflop search of off-menu raises was built; its LBR check gave -60.8 ± 39.9 (z -1.52),
  short of -2.5, so it stays off.
- Cost: 3.44 hands a second on 64 threads in the gate match (about 18.6 thread-seconds a hand,
  nearly every hand reaching the flop); decisions on 4 threads p95 1.93 s on the flop (after
  the layout change), 13.5 s on the turn, 0.42 s on the river; 22.2 GB of leaf tables, 40.3 GB
  at the peak of a match.

### Pluribus's search, in its supplement's words [PS]

- **When**: always on the second, third and fourth rounds. On the first, only when an
  opponent's raise is "more than $100" (one big blind) "off from any raise size in the
  blueprint" and "no more than four players" remain; otherwise the pseudo-harmonic mapping and
  the blueprint.
- **Root**: the start of the current betting round. Beliefs over 1,326 hands for every
  player, updated "using Bayes' rule based on strategy profile σ, where σ is the blueprint if
  real-time search has not yet been conducted; otherwise σ is the output of the
  previously-run search".
- **Depth**: on the first round, to its end. On the second round "and there were more than two
  players at the start of the round", leaves "at the chance nodes at the start of the third
  betting round or immediately after the second raise action, whichever is earlier". "In all
  other cases, the subgame extends to the end of the game" (a two-player flop included).
- **Leaves**: "each player still in the hand simultaneously chooses one of four different
  continuation strategies": the blueprint, and the blueprint with the probability of folding,
  of calling, or of every raise "multiplied by 5" and renormalized; the choice is the same at
  every leaf in one information set. Continuations are stored compressed (one sampled action
  an abstract information set). A leaf off the blueprint's tree is mapped to the nearest node
  by the deterministic pseudo-harmonic mapping.
- **Solver**: "Monte Carlo Linear CFR" when "the subgame is relatively large or it is early in
  the game"; otherwise "an optimized vector-based form of Linear CFR" that samples one board
  per thread.
- **Abstraction in search**: lossless for the current round; later rounds "500 buckets per
  round", made for each flop. Raise sizes in search "between one and six" ("typically no more
  than five"); "between 100 and 2,000" action sequences in a subgame.
- **Off-tree**: the action is added and "the subgame is searched again from the root". Only
  the searcher's own actions are frozen, "only ... for its actual hand".
- **Play**: "the strategy on the final iteration rather than the weighted average", while σ
  (the beliefs) uses the weighted average.
- **Unsafe**, and "faster by about a factor of four" since most hands have zero probability.
- **Time and machine** [P]: 1 to 33 s a search, about 20 s a hand against copies of itself,
  two 14-core CPUs, under 128 GB.

## 1. The search design

### 1.1 When Mark 4 searches

- **Every decision after the flop.**
- **Before the flop: never in the gate agent.** It plays Mark 3, with its mapping of off-menu
  raises and limps. Pluribus's preflop rule (a raise more than one big blind off every menu
  size, four or fewer players left) is built as an option, off, and judged later on its own
  (section 7, item 6), as in Phase 7. Two reasons: in the arena Mark 3's seats raise only on
  the menu, so the gate's main match can't see it; and in Phase 7 it didn't pass its check.

### 1.2 The subgame, by round and players

| Round | Players at the round's start | Root | Ends | Solver |
| --- | --- | --- | --- | --- |
| Flop | 2 | the flop's start | the flop's end (leaf tables) | Phase 7's flop DCFR, both choosing (1.3) |
| Flop | 3 to 6 | the flop's start | the turn's card or right after the second raise, whichever first; leaves by rollouts | multiway MCCFR (1.4) |
| Turn | 2 | the turn's start | the end of the hand | Phase 7's turn solve (`subgame`), exact hands |
| Turn | 3 or 4 | the turn's start | the end of the hand | multiway MCCFR |
| Turn | 5 or 6 | the turn's start | the river's card; leaves by rollouts | multiway MCCFR |
| River | 2 | the river's start | the end | Phase 7's river solve |
| River | 3 to 6 | the river's start | the end | multiway MCCFR |

The player count is the round's at its start: a three-way flop that becomes two-way stays a
multiway subgame until the turn, which then starts a two-player one. One change from Pluribus:
a two-player flop ends at the flop with leaf tables (Phase 7's validated design), not at the
end of the hand. Five or six players on the turn end at the river's card because no menu on the
ladder (1.4) fits 2,000 decision points there; such pots are rare.

### 1.3 Two players in the pot: Phase 7's search, adapted

Everything in `engine/crates/search` as Phase 7's gate agent runs it (`--leaf-choice both
--play average --flop-iterations 400 --turn-iterations 300 --river-iterations 1000 --prune
0.001`, f32, preflop off), with four changes:

1. **Dead chips.** The folded seats' chips are in the pot and belong to neither player. The
   solves take the real pot, stacks and bets, so this is a constant in every payoff; a test
   checks a pot with dead chips solves as the same pot without them plus that constant.
2. **Positions by seat.** The first to act after the flop is out of position, whoever they are;
   a heads-up pot between the blinds is exactly Phase 7's case (a test: the same solves bit for
   bit on the same state, ranges and tables).
3. **Leaf tables for Mark 3.** Built as Phase 7's (`search leaf`, parts of 256 turn starts,
   16 lanes, 16M deals, seed 7): for each of `six-lean`'s 8,510 two-player turn starts, the
   share of the pot of the player out of position, by the two hands' flop buckets, for every
   pair of the four continuations. The walk is in the table game, with the folded seats out.
   8,510 x 200 x 200 x 16 x 4 bytes = **21.8 GB** (10.9 in f16, which Phase 7 left unjudged;
   not used).
4. **Ranges.** Phase 7's rule inside the round (the opponent's actions by Mark 3's
   probabilities, the searcher's own by what it played). At the round's start, the ranges are
   the ones the multiway rule (1.5) left, so a pot that was multiway on the flop starts its
   two-player turn from the multiway solve's strategy.

### 1.4 Three or more: the multiway solver (new)

A `cfr::Game` for a subgame of the table (`search::multi`), solved with the `cfr` crate's
external-sampling MCCFR (already n-player: Kuhn for 2 to 8 players is in `toygames`), with
Linear weighting and no pruning.

- **One iteration**: one traversal for each player in the hand. Every player's private hand is
  drawn from their range at the root (one after another, without shared cards); the
  traverser's actions are all explored, everyone else's drawn from their current strategy; the
  later rounds' cards are drawn as reached.
- **Information sets**: in the current round, the action sequence and the exact hand (one of
  1,326, lossless, as Pluribus); in later rounds, the sequence (with its cards) and the hand's
  k200 bucket for that street. Pluribus's 500 buckets a round per flop are a later step, as in
  Phase 7. Regrets and sums are allocated only for information sets met.
- **Leaves** (the multiway flop, and the turn with 5 or 6 players): each player still in
  chooses one of four continuations at their leaf information set (the leaf's public node and
  their hand), as one more action of the game: explored by the traverser, drawn for the
  others. The pair, triple or more of choices is then valued by a **rollout**: the rest of the
  hand drawn once, cards and every player's actions, from Mark 3's probabilities biased by
  each player's choice (fold, call or raise times 5, renormalized), to the end. The leaf's
  real line is mapped to Mark 3's nearest node by the deterministic pseudo-harmonic mapping
  [PS]. A three-way leaf table would need about 4.5 TB (Phase 8's plan, section 3), so tables
  are out; rollouts also give any payoff function (1.9) for free.
- **Terminals** are general-sum: each player's chips won or lost (a payoff hook, 1.9). Six-max
  is not zero-sum, and no guarantee follows; NashConv is reported where it can be computed.
- **Unsafe, with zero-probability hands left out**: hands under 0.1% of a range's largest
  weight are never drawn (Phase 7's prune), the saving Pluribus puts at a factor of four.
- **Search menus**, from a fixed ladder, the widest with at most 2,000 decision points
  (counted by the engine on the real state; the counts below are `subgame_sizes.txt`'s, at
  typical pots):

  | Round | Ladder, widest first | Fits, by players in the round |
  | --- | --- | --- |
  | Flop | F1: bets 0.33, 0.5, 1 of the pot or all in; raises 0.75 or all in; a leaf right after the raise | 3: 39, 4: 116, 5: 305, 6: 750 decision points: always F1 |
  | Turn, to the end | T1: 0.33, 0.66, 1, all in / 0.75, all in / all in, river 0.75, all in / all in. T2: turn 0.33, 0.66, 1, all in / all in, river as T1. T3: turn 0.66, all in / all in, river as T1. T4: turn as T3, river all in only | 3 players T2 (1,278 per river card); 4 players T4 (1,112); 5 or 6: none (T4 6,810), so the subgame ends at the river's card, turn list T3 (730) |
  | River | R1: 0.33, 0.66, 1, all in / 0.75, all in / all in. R2: 0.66, 1, all in / all in. R3: 0.66, all in / all in | 3: R1 (168); 4: R1 (688); 5: R2 (1,380); 6: R3 (2,724, none fits: the narrowest) |

  Every list holds Mark 3's own multiway sizes (flop 0.5, turn and river 0.66), so its bets
  stay on the tree. Each real off-menu action is added where it was made.
- **A fixed budget of iterations under a work cap, not seconds.** A solve depends only on its
  public state, its settings and a seed made from them, so a match repeats exactly and solves
  can be cached (Phase 7's property). The budgets, one per street, are set in C1 by the study in
  3.1; every solve also stops at the work cap that keeps a decision under 10 s (2.3), counted
  in work, not read from the clock, so the cap doesn't break this property.
- **The same answer on any threads.** Iterations run in batches of a fixed size; within a
  batch every thread reads the regrets as they were at its start and keeps its own changes,
  merged in iteration order at its end; each iteration's random draws come from the solve's
  seed and its number. A small delay against plain MCCFR, checked for convergence on Kuhn
  (three players) and the check spots (3.1).
- **What it plays**: the average strategy of the last solve (Phase 7's choice; Pluribus played
  the final iteration, reported as variant V2).

### 1.5 Ranges (beliefs)

Every player has a range over 1,326 hands, starting uniform, with the board's cards removed.

- **Before the flop**: Mark 3's probabilities of each real action (mapped, for an off-menu
  raise or a limp, as Mark 3 reads it, averaged over the mapping's draw), for every player,
  the searcher included.
- **In a multiway round** (Pluribus): the next round's root ranges are the current root's
  times the last solve's average strategy at every action taken, for every player; the
  searcher's earlier decisions in a round are frozen in later solves, so its own range follows
  what it played.
- **In a two-player round**: Phase 7's rule (1.3).
- **Folded players**: their cards are unknown and removed from nobody's range, as Pluribus.
- **Zero weight**: a player can reach a line its modelled strategy never takes. The range is
  then kept as it was (Phase 7's rule). How often an opponent's real hand had weight 0 at a
  searched decision is counted in every match (the arena knows the cards) and reported.

### 1.6 Off-tree actions and re-solving

An opponent's action that is not in the round's tree is added at its node, for every node of
that public state, and the round solved again from its start; the searcher's own actions so
far in the round are frozen to the strategy it played them with, for every hand (Phase 7's
choice; Pluribus froze only its actual hand). The root moves only when a round ends. An action
in the tree reuses the solve.

### 1.7 Which strategy is played

The average (Phase 7's gate agent, whose `final` variant was not better). Pluribus's final
iteration in multiway pots is variant V2, reported (3.3).

### 1.8 What changes from our heads-up search

| | Phase 7 (heads-up, 200bb) | Mark 4 (six-max, 100bb) |
| --- | --- | --- |
| Before the flop | the blueprint (preflop search built, off) | Mark 3 (Pluribus's preflop rule built later, off) |
| Two-player flop | to its end, 16-lane leaf tables, both choose | the same; new tables for Mark 3's 8,510 two-player turn starts; dead chips; positions by seat |
| Two-player turn and river | to the end, exact hands, `subgame` DCFR | the same |
| Multiway flop | none | new: MCCFR, leaves at the turn's card or after the second raise, four continuations each, rollouts |
| Multiway turn and river | none | new: MCCFR to the end (leaves at the river for 5 or 6 players), menus from a ladder under 2,000 decision points |
| Ranges | the opponent's by the blueprint; the searcher's by what it played | the same in two-player rounds; Pluribus's (the last solve's average) in multiway ones |
| Hands in the current round | exact | exact |
| Later rounds | leaf tables by the 200 buckets | the same; rollouts and later streets by the 200 buckets |
| A solve stops at | a target exploitability or an iteration cap | the same in two-player pots; a fixed iteration budget in multiway ones (no exploitability with 3 or more); in both, a work cap that keeps every decision under 10 s (2.3) |
| Same play on any threads | yes | yes (batched MCCFR) |
| Zero-sum | yes | no: general-sum payoffs, NashConv where computable |
| Exploiter | LBR (`fcpa14`, `b56_14`) | LBR6, new (3.2); BR6 can't measure search |

### 1.9 Hooks for Phase 10 (and Phase 9)

Phase 10 (`runs/phase10/README.md`) plans opponent exploitation "inside 8b's search", six-max
uneven stacks searched "at the real stacks", and tournaments' search level "with P8b". Each
hook is built now as an interface whose default changes nothing (a fingerprint test, as Phase
9's `tests/phase9.rs`):

| | Hook | Default | Phase 10 uses it for |
| --- | --- | --- | --- |
| H1 | Per-seat opponent model: an optional model in each seat's range update, and an optional restricted policy at that seat's nodes in the multiway solve, played with probability p(I), the solver's own strategy otherwise; a "model lane" weight over the four continuations at leaves | none (p = 0) | 1.4's restricted response, one model per opponent in the pot |
| H2 | Payoff: a function of the final stacks for every terminal and rollout end | chips | rake K1 (3.2) and prize equity by ICM (4.3, L3) |
| H3 | Stacks and blueprints: every solve at the real per-seat stacks; ranges and rollouts read a set of blueprints, the nearest by Phase 10's rule | one file, Mark 3 | the depth set (D2) and uneven stacks |
| H4 | A hand context at the hand's start (format, every stack, players left, level) | ignored | cash or tournament |
| H5 | Antes in the real state and the mapping | none | the tournament's ante files |
| H6 | Each solve's NashConv (and each seat's best-response gain where exact) | logged | the safety budget's calibration and rake's NashConv checks |
| H7 | A leaf source for two-player flops: `tables` or `rollout` (1.4's), beside Phase 9's `fnet` and `tnet` | `tables` | any payoff that isn't chips (tables are chip shares) |

A two-player pot in a tournament can't use chip-share tables, so H2 with a non-chip payoff
turns H7 to `rollout` there.

## 2. Memory and speed

### 2.1 Sizes measured here (1 Dec 2026)

- **Subgame sizes**: `subgame_count.py` here (standard library), its output
  `subgame_sizes.txt`. A two-player flop with Mark 3's list has 28 decision points to its end
  (36 with one off-menu bet), in line with Phase 7's 81 nodes a flop solve (decisions,
  leaves and terminals). The multiway counts are in 1.4's ladder.
- **Leaf tables**: 21.8 GB in f32 at 16 lanes (8,510 starts); Phase 7's build at 200bb planned
  1.76 h on 64 threads for 8,669 starts, so 1 to 2.5 h here (the table game's walks are
  shallower at 100bb but carry six seats).

  **Correction (3 Dec 2026, the S4/S5 worker; the figures above are kept as written).**
  - The 8,510 starts are `blueprint size`'s *distinct* two-player turn-start states: the
    street, who folded, and the chips in.
  - The leaf build (`search::table_leaf`, S2) makes one table per *node of the table tree*. A
    start state reached by different betting lines is a different node, with its own strategy
    below it.
  - Mark 3's tree has 45,999 two-player turn-start nodes, counted by the lab R0's build (`search leaf` on PR #167's `p_lab` file, whose tree is Mark 3's: the same 75,470,624 information sets at k10).
  - At k200 in f32: 45,999 x 200 x 200 x 16 x 4 bytes = **117.8 GB** at 16 lanes. That is
    51.5 GB at 7 lanes, or 58.9 GB in f16.
  - The build walks 5.4 times the starts planned.
  - The choices (per-node tables, fewer lanes, f16, one table per start state, or rollouts)
    go to Kevin, with a $0 measurement on the lab R0 (`leaf_starts/`, its own PR).
- **The rest is measured by Phase 7 and Phase 8** (section 0).

### 2.2 Memory on the c4a-highcpu-64 (128 GB)

| Part | Size |
| --- | ---: |
| Mark 3's strategy file (one copy a process, shared by every seat) | 5.9 GB |
| Two-player leaf tables, 16 lanes, f32 | 21.8 GB |
| Bucket tables | 0.14 GB |
| A two-player solve (Phase 7: about 0.23 GB a deal in play, 0.1 more with both choosing) | 0.33 GB |
| A multiway solve: regrets and sums for the information sets met (at most 2,000 decision points x 1,326 hands x about 3 actions x 8 bytes in the current round, 64 MB; later rounds by bucket, met only; worst case about 0.4 GB) | 0.05 to 0.4 GB |
| **Searching one hand at a time** (the bench) | **about 29 GB** |
| **A match, 64 deals in play** | **about 45 GB, 60 at worst** (Phase 7's heads-up match peaked at 40.3) |
| The held-out tables: 64 simulator workers forked after loading, sharing the file and tables | about 60 GB |
| The leaf build, in parts | 2.65 GB at the peak (Phase 7) |

Disk: 100 GB (the file, the leaf parts and the table file, results).

**Correction (3 Dec 2026; the table is kept as written).**
- The leaf tables' row rests on the miscount in 2.1: per tree node, they are 117.8 GB at 16
  lanes in f32.
- With the strategy file and up to about 21 GB of a match's solves, that is about 145 GB. It
  doesn't fit this machine's 128 GB.
- At 7 lanes (51.5 GB, about 78 GB in all) or in f16 (58.9 GB, about 86 GB) it fits.
- The disk needs about 240 GB for the parts and the table file.

### 2.3 Decision time

**The limit** (registered; Kevin, 1 Dec 2026, section 7, item 9): **every decision Mark 4
makes takes at most 10 s** of wall-clock time on 16 threads with the decision to itself, from
the moment it is asked to the action it returns: the range updates, the solve or an off-tree
re-solve, and the pick. A hard limit on the slowest decision, not a percentile. Mark 4 is
judged with it on in every step of the gate, so the gate measures the agent Kevin would use.
Pluribus took 1 to 33 s a search on 28 cores.

**What the measurements so far say**

- **Two-player pots**: Phase 7's 200bb benches on 4 threads gave the flop p95 1.93 s (slowest
  3.89 s in Phase 9's bench), the turn p95 13.5 s (a 7-lane bench: p95 18.3 s, slowest 21.3
  s), the river p95 0.42 s. A turn solve is 8% serial (3.0 to 3.3 times faster on 4 threads
  than 1), so by Amdahl's law 16 threads are about 2.25 times faster than 4: the turn's p95
  about 6 s and its slowest about 9.5 s at 200bb, at the limit. At 100bb the trees are smaller
  (fewer raises before all in), so most two-player turns should fit; the cap cuts any that
  don't, counted. Not measured on 16 threads.
- **Multiway rivers, measured here** (2 Dec 2026, S3's solver, this container's 4 vCPU at 2.1
  GHz, `runs/phase8b/river_rate.md`): a three-way river at 100bb (a pot of 9 big blinds, R1,
  300 decision points, exact hands, random ranges) runs 97,000 iterations a second on one
  thread with 200 hands a player. **The solver as built scales poorly**: 4 threads are 2.0
  times one with batches of 1,024 iterations (1.2 times with the default 64), because one
  thread applies every batch's changes (about 32% of the work), so 16 threads would be about
  2.7 times one. That is fixable at $0 (S3e, section 4). **S3e (PR #112, 2 Dec 2026)**: 3.1
  times one thread on 4 on the same river (about 78% efficiency), every answer the same to the
  bit; 16 threads are unmeasured until S7's bench on the cloud machine.
- **Convergence on those rivers** (linear weighting, exact NashConv as a share of the pot, at
  1M, 4.2M and 16.8M iterations): 7.4%, 2.7%, 0.95% and 6.8%, 2.5%, 1.0% with 200 hands (two
  seeds); 11.7%, 3.5%, 1.35% with 400. **2% needs about 6M iterations with 200 hands and 9.5M
  with 400**: about 6 s and 12 s of 16 threads at 80% efficiency, against 8 s; as built, about
  23 s and 44 s. Narrower menus converge faster in iterations and run faster: R3 (42 decision
  points) 2.5% at 1M and 1.1% at 4.2M, R2 (72) 3.9% and 1.6%.
- **Multiway turns, measured here** (2 Dec 2026, `runs/phase8b/turn_rate.md`, with the exact
  walk extended to the turn): a three-way turn at 100bb played to the end of the hand (the
  river by exact hands) learns far slower than a river, since each river card has information
  sets of its own. On T1 (1,776 decision points), NashConv is 207% of the pot at 1M
  iterations, 36% at 16.8M and 13.6% at 67M (200 hands; a second seed the same; 400 hands about
  1.45 times as high); on T3 (258), 151%, 17% and 6.3%. Extrapolated, **5% of the pot needs
  about 275M iterations on T1 and 91M on T3, 2% about 1.0B and 318M**: on 16 threads, 89 and
  15 times what the machine can do in 8 s. In 8 s, 16 threads reach about 117% (T1) and 40%
  (T3), 32 threads 73% and 24%, against 1.3% (R1) and 0.33% (R3) on rivers. So a three-way
  turn searched to the end of the hand doesn't fit the limit on any rung; the levers (V1, a
  leaf at the river's card as for five and six players, river sets shared across cards) are
  in that file, their costs unknown.
- **Multiway turns stopped at the river's card, measured** (lever (2), 2 Dec 2026,
  `runs/phase8b/turn_limited.md`; the exact walk of a depth-limited game): the same turn, its
  leaves valued by four continuations and rollouts through a small stand-in table blueprint.
  NashConv **in the depth-limited game** (not in the game played to the end, so the cost of
  the leaves isn't in it) is 12.2% of the pot at 1M iterations on T1 (300 decision points, 91
  leaves) and 5.4% on T3 (42, 10), then falls about 0.65 and 0.67 a doubling. An iteration is
  3.7 (T1) and 4.7 (T3) times slower for the rollouts (6,547 and 10,017 a second on one
  thread). On 30 s of 28 threads (Kevin's research benchmark of 2 Dec), 4.2% on T1 and 1.7%
  on T3 (played to the end, 33% and 9.8%); on 8 s of 16 threads, 16% and 5.1%. Its effect on
  strength in the full game is unmeasured; four-way turns aren't measured.
- **Multiway flops**: not measured (the flop's rollouts through Mark 3); a flop subgame stops
  at the turn's card, so its size is near a turn's round, but every leaf is a rollout. S10's
  dry run measures them.

**How Mark 4 keeps it**

1. **Every solve is anytime.** The two-player solves (`subgame`'s DCFR) and the multiway
   solver (batched MCCFR) can stop after any iteration (a batch, for MCCFR) and play the
   average strategy they have.
2. **The cap is counted in work, not read from the clock.** Each solve counts its work as it
   goes (solver nodes times live hands for the two-player solves, Phase 7's cost model; states
   visited, rollouts included, for MCCFR) and stops when it reaches the cap W for its solver.
   W is set in C1 (P3, 3.1) so that W's work takes at most 8 s on 16 threads at the slowest
   rate the calibration sees. A capped solve still depends only on its public state, settings
   and seed, so matches repeat exactly with the cap on, and a match running many deals at once
   (one thread a decision) plays exactly as a decision with 16 threads to itself would.
3. **A clock guard** as well wherever a decision has 16 threads to itself (the bench, the
   replays, an app): the solve stops at 8.5 s after the decision started, whichever comes
   first. The 1.5 s left covers the steps the work count doesn't (range updates, the tree,
   equity tables, the batch running at the deadline, the pick).
4. **Fallback**: a solve stopped before its minimum (32 iterations for a two-player solve,
   whose solves reach their targets at a mean of 46 to 71; 4,096 for a multiway one, P2's
   smallest budget) is not played: Mark 3 plays that decision, and the searcher's own range
   follows Mark 3's probabilities there. Safer than acting on a solve that has barely started.
   Counted.
5. **One solve a decision at most.** A round's solves are kept until the hand ends, so a later
   decision never runs an earlier decision's solve again.
6. Faster solves being built separately (f32 and SIMD, DCFR+ and PCFR+, warm starts) are
   switches; Mark 4 uses one only if it has passed its own bar before C1 starts (written to
   `phase8b.json`). Nothing here waits for them.

**The check** (3.1 and 3.2): the bench's every decision at most 9.5 s by the clock; every
judged step reports its decisions, the ones searched, the ones the cap stopped, the ones Mark
3 played by the fallback, and its heaviest decision; and the 100 heaviest decisions (by work)
of the pilot and of each judged step are played again on 16 threads one at a time, **every
one at most 10 s**. The 4-thread figures are reported beside them.

### 2.4 Match cost, the main unknown

A deal is six hands with Mark 4 in each seat once. Thread-seconds a deal:

> 6 x f x ((1 - m) x c2 + m x cm)

with f the share of Mark 4's hands that reach the flop with it, m the share of those that are
multiway, c2 and cm the thread-seconds of a postflop hand in a two-player and a multiway pot.

| | f | m | c2 | cm | Thread-seconds a deal |
| --- | ---: | ---: | ---: | ---: | ---: |
| Low | 0.20 | 0.2 | 9 | 20 | 13 |
| Central | 0.25 | 0.3 | 12 | 40 | 31 |
| High | 0.30 | 0.4 | 19 | 120 | 107 |

c2 comes from Phase 7's 18.6 thread-seconds a hand at 200bb, less at 100bb; cm from 2.3. C1's
census measures f and m on Mark 3 against itself and its pilot the whole figure. On 64
threads the central figure is about 7,400 deals an hour.

The 10 s limit (2.3) leaves this table as it was. It bounds a decision's work at about 100 to
130 thread-seconds (8 s on 16 threads), which only the slowest decisions reach, while the costs
above come from typical ones; the high case's 120 thread-seconds a multiway hand is one or two
such decisions. If P2 sends Mark 4 to V1, multiway hands cost what Mark 3's do and the
cost a deal falls (central about 13 thread-seconds, from 31).

Two more figures the costs use, by the same reasoning: on the held-out tables the loose bots
take Mark 4 to more flops and more multiway pots, about 9 thread-seconds a hand (4 to 25); and
LBR6 at a table of five Mark 4 makes the searchers answer its bets at nodes off their trees,
about 40 thread-seconds a hand (20 to 100; Phase 7's LBR against search took about 15 a hand
heads-up).

### 2.5 Kevin's Mac, honestly

Mark 4 as planned needs about 29 GB to search one hand and many cores; Kevin's MacBook Air has
8 GB and 8 cores (4 fast). **It won't run there**, and nothing in this plan changes that.
Phase 10 already put the heads-up blueprint in the app first and left a smaller six-max file
unplanned. A Mac version of Mark 4 would need, each measured before it is promised:

- no leaf tables: rollouts in two-player pots too (H7), as Pluribus had no tables;
- a much smaller Mark 3: the strategy file memory-mapped (Phase 8's B2 remainder), or only the
  information sets play reaches at 8 bits, or Pluribus's compression (one sampled action an
  abstract information set for each continuation);
- weaker decisions: 4 fast cores do about a quarter of 16 threads' work in the same 10 s, so
  the cap would cut far more solves. Reviewing hands after a session, without the limit, is
  plausible.

**Kevin's decision (1 Dec 2026): no Mac version now.** It is planned with Mark 5 (Phase 9's
value networks), which replace the leaf tables, the largest part of the memory above
(section 7, item 8).

## 3. The gate (pre-registered)

**Promotion**: Mark 4 replaces Mark 3 as the six-max agent only if G1, G2 and G3 pass in C2 and
again on fresh seeds in C3. If Phase 8's G4 fails, Mark 3 isn't promoted and this plan's cloud
steps wait and come back to Kevin.

### 3.1 Checks before any judged match (pass, or stop and look)

Here, at $0, on the dry-run blueprint (4.2, S10):

| | Check |
| --- | --- |
| Q1 | **Two players**: the multiway solver given a two-player river answer-key spot (the 30 of Phase 4) agrees with `subgame`: EV within 1% of the pot, and exploitability (by `subgame`'s exact best response) falling as iterations double and under 1% of the pot by 1M iterations, on at least 27 of 30 |
| Q2 | **Three players**: 3-player Kuhn through the batched MCCFR, NashConv under 0.001; on 20 three-way river spots (answer-key boards, a third range), exact NashConv (each player's exact best response) falls as iterations double and is under 2% of the pot by 1M iterations, median |
| Q3 | **Rollouts**: at 200 leaves, the mean of 10,000 rollouts for each choice of continuations equals the exact walk (the leaf build's) within 3 SE at 97% or more of them |
| Q4 | **Repeatable and consistent**: the same answer on 1, 4 and 16 threads; the same public state, the same answer; legal actions only; the real hand always in its own range and in the solve; two copies on shared randomness give 0 deal by deal |
| Q5 | **Two-player path**: a blinds-only two-player pot solves bit for bit as Phase 7's agent on the same state, ranges and tables; dead chips change payoffs by a constant only |
| Q6 | **Hooks**: every hook at its default, every decision the same bit for bit as without them (a recorded fingerprint) |

In C1, on Mark 3, before any judged match:

| | Check | Rule |
| --- | --- | --- |
| P1 | Census: Mark 3 among five of itself, 20,000 deals (seed 12002) | Reported: the share of hands reaching each street with 2, 3, 4, 5 and 6 players; f and m (2.4) |
| P3a | **The cap** (calibration, before P2): the searched decisions of the bench's first 100 hands (seed 12001), each solve run without the cap (two-player: Phase 7's stop rules; multiway: 4,096 x 2^6 iterations), 16 threads, one at a time, timed with its work | For each solver (two-player flop, turn, river; multiway), seconds per unit of work at the 99th percentile over solves of 1 s or more, times 1.1; W = 8 s over it. Written to `phase8b.json` |
| P2 | **The budgets** (study): 300 multiway roots (100 flop, 100 turn, 100 river) from Mark 3's self-play (seed 12011), each solved at 4,096 x 2^k iterations, k = 0 to 8, **with the cap W on** (so the larger budgets stop at W on the bigger roots), on 16 threads | Each street's budget is the smallest at which (a) the median change of the average strategy to the next doubling is at most 0.08 (the blueprint stop rule's measure and threshold) on that street's roots, and (b) on the river roots, the median exact NashConv is at most 2% of the pot, each measured on the solves as Mark 4 would play them (a solve the cap stopped counts at the iterations it reached). **If (a) or (b) isn't met at any budget on some street, the gate agent is V1** (two-player search only, Mark 3 in multiway pots), written to `phase8b.json` before the pilot |
| P3 | **The limit**: the bench, 400 hands with Mark 4 in a seat drawn per hand among five Mark 3, 16 threads, one decision at a time (seed 12001), the cap and the clock guard on | **Every decision at most 9.5 s** by the clock, and the clock guard never the first to stop a solve. Otherwise W is scaled down by the worst ratio and the bench run once more; a second miss stops the job. Reported: p50, p95 and slowest by street and pot type, the cap's and the fallback's counts |
| P4 | **The pilot**: Mark 4 among five Mark 3, 2,000 deals (seed 12003), never pooled | No illegal action; no unexplained AIVAT decision; the real hand in its range and solve at every searched decision; **its 100 heaviest decisions played again on 16 threads one at a time, every one at most 10 s**. Gives the sd a deal, so N, and the thread-seconds a deal |

### 3.2 The conditions

| | Condition | Exactly |
| --- | --- | --- |
| **G1** | **Mark 4 beats Mark 3** in the arena | `[Mark 4, Mark 3 x 5]`, six-max duplicate (every deal six times, Mark 4 in each seat in turn; with Mark 3 in every seat a deal comes out at exactly 0, so this is paired), all-in equity. N = (3.34 x sd / 5)², sd the pilot's sd a deal on the deciding figure: the deals for an 80% chance to pass at an edge of 5 bb/100, rounded up to 2,000, at least 20,000, at most 60,000 (at the cap, the edge seen with 80% power is 3.34 x sd / sqrt(60,000)). Chunks of 2,000, chunk k on seed 12100 + k. **Passes at z ≥ 2.5** |
| **G2** | **Mark 4 beats Mark 3 on the held-out tables** | `tools/compare.py search6:F --base blueprint:F`, Mark 4 and Mark 3 in the app's seat on the same seeds, at `heldout`, `regulars`, `switchers` and `wildcards`, 100bb, pooled with equal weight on the "replayed 6 times" figure. A pilot of 2,000 hands a table (seed 12301, never pooled) gives the pooled sd a hand; hands a table = (3.34 x sd / 5)² / 4, rounded up to 2,000 (whole decks), at least 20,000, at most 40,000; seed 12311. **Passes at z ≥ 2.5** |
| **G3** | **LBR6 wins less against Mark 4** (rule 1's words; Kevin, 1 Dec 2026) | LBR6 (`fcpa6`, below) at one seat among five Mark 4, and among five Mark 3, on the same seeds: 20 runs of 1,000 hands, seeds 12401 to 12420, LBR6's seat moving one place a hand; the difference (LBR6's bb/100 against Mark 4 minus against Mark 3) paired hand by hand, pooled with equal weights over the runs. **Passes when the difference is below 0** (the estimate against Mark 4 below the one against Mark 3). Its SE and z are reported beside it, not judged |
| **Repeat** | C3, only after C2 passes all three | G1 on seeds 12200 + k, same N; G2 on seed 12311 replaced by 12321, same hands; G3 on seeds 12421 to 12440. Each read alone, by the same rule |

**The limit in every judged step** (Kevin, 1 Dec 2026). Mark 4 plays every judged match with
the cap on (2.3). Each step (G1, G2, G3, in C2 and C3) reports Mark 4's decisions, the ones
searched, the ones the cap stopped, the ones Mark 3 played by the fallback, and its heaviest
decision in 16-thread seconds by P3a's rates. After the step its 100 heaviest decisions (by
work) are played again on 16 threads one at a time: **every one must take at most 10 s**. A
miss means the agent judged broke the limit: that step's result doesn't count for Mark 4, and
it comes back to Kevin before anything else runs (a fix is a new agent, played again from the
bench, 3.5).

**LBR6** (new, S6): before the flop it plays Mark 3; after it, at each of its decisions, it
picks among fold, check or call, a pot-sized bet and all in by local values: each opponent
still in answers a bet by its own strategy for every hand in its range (Mark 3's, or the
search agent's solve for that node, re-solved when the size is new), the answers taken as
independent; a called hand is valued by LBR6's equity against the continuing ranges, checked
down to the end. A lower bound on how far an agent can be beaten, like LBR, and approximate in
multiway pots (independent answers). **BR6** (Phase 8) trains a response against a strategy
file at every abstract information set; Mark 4's play exists only where it searches, so BR6
can't measure it.

### 3.3 Reported, not judged

In C2, after the judged steps, so a cap stop loses these first:

| | What | Size | Seeds |
| --- | --- | --- | --- |
| V1 | Two-player search only (Mark 3 in multiway pots) among five Mark 3: what the multiway solver adds | 8,000 deals | 12501 to 12504 |
| V2 | Pluribus's final iteration in multiway pots, among five Mark 3 | 8,000 deals | 12511 to 12514 |
| Reversed | One Mark 3 among five Mark 4 | 2,000 deals | 12521 |
| Tuning tables | `stations` and `mixed` in the app's seat (the limp check of Phase 8) | 10,000 hands each | 12531 |
| Always | Decision times by street and pot type; memory at each step's peak; re-solves; the census on the held-out tables; opponents' real hands at weight 0 | | |

V1 and V2 are compared with G1 unpaired (about ±10 bb/100 at 8,000 deals). A variant that
looks better is not swapped in: it would be a new agent with its own plan. If G1 fails, C2
plays V1 and V2 (cheap, and they say why) and stops.

Not in this plan: Mark 4 against B0 (one Mark 4 among five B0 needs 16 Python processes each
holding the file and the tables, about 450 GB, until the memory-mapped file and tables exist;
Mark 3 against B0 is Phase 8's G4).

### 3.4 Which figure decides

Phase 8's AIVAT agreement check failed (-2.33 ± 1.10), so **the plain figure decides** (duplicate
deals, all-in equity), AIVAT reported beside it. Only if a six-max AIVAT fix is merged before
C2 launches, and passes both of Phase 8's checks again on the same files and seeds (8601 and
8651; minutes on a machine, about $1), and AIVAT minus plain is within 2 SE of 0 on this plan's
pilot, does AIVAT decide G1, with N from the pilot's AIVAT sd. Settled and written to
`phase8b.json` before C2. At Phase 8's sds, N is about 58,000 deals on the plain figure and
30,000 on AIVAT.

### 3.5 Fixed once C1 starts

The seeds, the sizing rules, the edge (5 bb/100), the 10 s limit and the cap's rule (P3a), the
budgets' rule, the ladder, the
deciding figure's rule, the pass rules. A result that misses is not run again with more deals
or other seeds; a new test is a new pre-registration in `experiments.md`. If the search has to
change (a bug), the steps are played again from the bench with the same seeds, and both
versions are logged.

### 3.6 Seeds

Every seed from 12001 to 12999 was unused in the repository's plans, configs and logs (checked
1 Dec 2026; the 12,000s that appear are hand counts). Chunk k of a match runs on its base plus k.

| Seeds | Use |
| --- | --- |
| 7 | the leaf tables' build (Phase 7's, as a build, not a test) |
| 12001 | P3, the bench |
| 12002 | P1, the census |
| 12003 | P4, the pilot |
| 12011 | P2, the roots for the budgets' study (development, never a gate seed) |
| 12100 + k, 12200 + k | G1 chunks; repeat |
| 12301; 12311; 12321 | G2 pilot; G2; repeat |
| 12401 to 12420; 12421 to 12440 | G3 runs; repeat |
| 12501 to 12504; 12511 to 12514; 12521 | V1; V2; reversed |
| 12531 | the tuning tables |
| 12601 to 12699 | the dry run here |

## 4. What to build ($0)

Engine work at xhigh effort, the rest at high (CLAUDE.md). Each piece with its tests, and Q1 to
Q6 before any cloud step.

| | What | Where |
| --- | --- | --- |
| S1 | Six-max real state for search: per-seat ranges and their updates (1.5), positions, dead chips, the round's root, the census counters | `search` (`search::table`) |
| S2 | Two-player pots: Phase 7's flop, turn and river on a two-player state of the table (1.3); the leaf build on a table file (`search leaf` for `TableBlueprint`, the two-player turn starts, parts, the cloud job) | `search`, `blueprint` |
| S3 | **The multiway solver** (1.4): the subgame as a `cfr::Game`, hand draws from ranges, the depth rule, the ladder, continuation choices and rollouts through Mark 3, batched deterministic Linear MCCFR, frozen own actions, re-solving, NashConv on river spots | `search::multi`, `cfr` |
| S4 | The agent `search6`: Mark 3 before the flop, S2 or S3 after by 1.2, the `lbr::Strategy` and arena seat reporting its chances for AIVAT; V1 and V2 as settings; the 10 s limit (2.3): every solve anytime, the work count and cap, the clock guard, the fallback to Mark 3, one solve a decision, the counts. The strategy file a parameter (built 3 Dec, `search::six`: S4a and S4c in pots of two; S4b's multiway search is `Multiway::Search`, off by default until C1 sets its budgets, named `search6:F?multi=average`, V2 `multi=final`, T5's turn depth a switch; the multiway records for S7's timing report not yet) | `search`, `subgame`, `cfr`, `arena` |
| S5 | `search6:<file>?tables=<dir>&leaf=<file>` in `pokerscribe_engine` and `blueprint table-match`; `tools/compare.py` already takes `--base blueprint:F` (built 3 Dec, `search::seat6`: the table match is `search table-match`, as `blueprint` can't depend on `search`, and `search lbr6` reads it; options `read=`, `iters=`, `work=`, `min=` too) | `py`, `blueprint`, `search`, `lbr6` |
| S6 | LBR6 (3.2) | `lbr` or `search` |
| S7 | The cap's calibration (P3a), the bench (P3), the budgets' study (P2) and the replay of a step's heaviest decisions as commands | `search` |
| S8 | The plan as one `tools/cloud` job per step (C1, C2, C3), `phase8b.json`, and a checker that reads every decision again from the raw results (`tools/phase8b_gate/`), as Phase 7's `gate.py` and Phase 8's jobs do | `search`, `tools/` |
| S9 | Hooks H1 to H7 (1.9), defaults bit for bit | `search`, `search::multi`, `subgame` |
| S10 | A dry run here: a `six-test` blueprint at 100bb trained in minutes on 4 cores, every step at small sizes, SIGTERM and resume, seeds 12601 on | here |
| S11 | Later, off in Mark 4: Pluribus's preflop search (1.1) | `search` |

S3 is most of the work. S2 is mostly Phase 7's code with a new state underneath. **S3e**
(added 2 Dec 2026): make the batched MCCFR scale on 16 threads (each iteration records the
table slots it read, so the batch's changes apply without hash lookups and in parallel by
slot, still in iteration order and so bit for bit the same on any threads; threads kept
across batches), measured on the river spots of 2.3.

## 5. Cloud steps, estimates and caps

One c4a-highcpu-64 Spot machine at a time (the quota holds one beside the Slumbot run's 8
CPUs), at about **$1.52 an hour** with a 100 GB disk. Each step is its own `tools/cloud` run with
its own `BUDGET_USD`, launched by Kevin from his Mac; a cap stops a run and keeps every result
written. Estimates below are low / **central** / high, from 2.4's figures.

| Step | What | Hours | Cost | Cap (approved 1 Dec 2026) |
| --- | --- | ---: | ---: | ---: |
| **C1, build and bench** | Boot, build, Mark 3 and the bucket tables (0.4 h); the leaf tables (1 to 2.5 h); census P1 (minutes); the cap P3a (0.1 to 0.3 h); budgets P2 (0.5 to 2 h); bench P3 (0.5 to 1 h); pilot P4 and its replay (0.2 to 1.2 h) | 2.8 / **4.7** / 7.5 | $4.30 / **$7** / $11.40 | **$15** |
| **C2, the gate** | G1 at N (1.2 / 7.8 / 27.9 h); G2 pilot and tables (1.7 / 3.8 / 18.2 h); G3, LBR6 against both (1.7 / 3.5 / 8.7 h); the three steps' replays (0.3 to 0.9 h); reported V1, V2, reversed, tuning tables (1.7 / 3.7 / 11.2 h); boot (0.4 h) | 6.8 / **19.8** / 67.4 | $10 / **$30** / $102 | **$45** |
| **C3, the repeat** | G1, G2, G3 on fresh seeds and their replays (no pilot, nothing reported) | 4.9 / **15.8** / 54.9 | $7.50 / **$24** / $83 | **$40** |
| **In all** | | 14.5 / **40.3** / 129.8 | $22 / **$61** / $197 | **$100** |
| Bucket | The leaf tables kept (21.8 GB; the parts deleted once the table file checks) | | about $0.45 a month | |

**Correction (3 Dec 2026; the estimates and caps above are kept as written, and no cap
changes).** C1's leaf-table hours and the bucket line rest on the miscount in 2.1:
- 45,999 tables, 117.8 GB at 16 lanes in f32, about $2.40 a month in the bucket;
- 5.4 times the walks planned.
At the plan's cost a walk, the build would take 5.4 to 13.5 h on its own. The lab R0's build
(0.77 thread-microseconds a node and deal at k10, 177 s on 4 threads) suggests it may be less,
but that isn't measured at k200. Until a table choice is made (2.1's correction), C1's hours
and cost aren't known.

- **C2's and C3's caps are confirmed, or lowered, from C1's measured thread-seconds a deal and
  N, before they launch**, as Phase 8's gate costs were redone from its calibration. If C1 says
  the central case is over a cap, the step comes back to Kevin first; a cap is never raised
  without him.
- The high column is the worst of every unknown at once; a run that heads there stops at its
  cap and comes back.
- **The 10 s limit** adds the cap's calibration and the replays of the heaviest decisions:
  about $0.60 to C1 and $0.90 each to C2 and C3 at the central case, inside every cap. **No
  cap changes, and the sizing for 5 bb/100 stays.** What the limit may cost is strength, not
  money (section 6, items 1 and 3); if it makes Mark 4 V1, every step gets cheaper (2.4).
- Cheaper, if Kevin prefers: an AIVAT fix that passes (3.4) roughly halves G1's N; sizing at an
  edge of 7 bb/100 instead of 5 halves N again; dropping the reported reversed lineup saves
  about $2.

## 6. Risks

1. **Multiway convergence within the 10 s limit** is the biggest unknown, and the limit makes
   it worse: under 15 s at p95 the slowest roots could have run longer; under a hard 10 s they
   can't. Measured on three-way rivers (2.3): P2's river rule (median NashConv at most 2% of
   the pot) needs about 6M iterations with 200-hand ranges and 9.5M with 400. **With the solver
   scaling near-linearly on 16 threads, 200-hand ranges fit in 8 s and 400-hand ones don't; as
   built (one thread applying every batch), neither does.** S3e (PR #112) measured 78%
   efficiency on 4 threads; 16 threads are unmeasured until S7's cloud bench; the 200-hand
   three-way river fitting in 8 s on 16 threads is a hope, not a measurement. So multiway
   search passes P2 only if S3e makes the solver scale on 16 threads, Mark 3's real river
   ranges are nearer 200 hands than 400, and the turn and the flop (not measured yet) converge
   in time. Otherwise the registered
   rule makes the gate agent V1, two-player search only (what that costs: item 3). Ways to
   more room, each Kevin's call and none in the plan: 32 threads instead of 16; narrower
   river menus (R2 and R3 reach 2% in a half to a third of R1's iterations); warm starts from
   Mark 3 (Speed - 1's work). S3e and S10 measure all of this at $0 before any cloud step; if
   (b) clearly can't be met, that comes back to Kevin then, not after C1.
2. **The cost a deal** spans 13 to 107 thread-seconds; C1 measures it before C2's cap is
   confirmed.
3. **The edge may be small.** Phase 7 gained +20.9 bb/100 heads-up, where nearly every hand
   reaches the flop and stacks were 200bb. In six-max a seat reaches the flop in about a
   quarter of its hands, at 100bb, so the same per-hand gain would be about a quarter as large.
   Against that, Mark 3's multiway menu is coarse (one size a street), which search can
   improve. Our guess: +3 to +10 bb/100, so roughly even odds to pass at an edge sized for 5.
   **If Mark 4 is V1** (item 1), only two-player pots are searched, about 70% of the flops it
   sees: about +2 to +4 bb/100 (Phase 7's gain a hand that reaches the flop times about 17.5%
   of hands, less at 100bb). At G1's N sized for 5 (about 58,000 deals at Phase 8's sd), the
   chance to pass G1 is then about 12% at +2 and 57% at +4, not 80%. The sizing stays 5 bb/100
   (Kevin's decision 4) unless he changes it; sizing for 3 would need about 160,000 deals,
   over the 60,000 cap and about three times G1's cost.
4. **AIVAT's six-max bias** (Phase 8's agreement check) leaves the plain figure, so twice the
   deals.
5. **LBR6 is new and approximate** in multiway pots (independent answers). "Wins less" reads
   the point estimate: heads-up, LBR won 35.8 ± 5.7 bb/100 less against search (Phase 7's
   groundwork), far from the line, but if Mark 4 is about as exploitable as Mark 3, G3 is
   close to a coin toss either way, and a pass is weak evidence of safety. Unsafe search
   carries no guarantee, as Pluribus's didn't.
6. **Not zero-sum**: with three or more players there is no equilibrium guarantee for search
   either; Pluribus's results are the practical evidence.
7. **Ranges from a model of play**: an opponent off its modelled strategy (the simulator's bots,
   limps) can put its real hand at weight 0; counted and reported. A range floor is a later
   option (`STATE_OF_THE_ART.md`, item 7).
8. **Folded players' cards** are ignored in ranges and rollouts, as Pluribus.
9. **Memory** with 64 searches in play is estimated, not measured: 45 to 60 GB of 128.
10. **Kevin's Mac**: Mark 4 won't run there (2.5); a Mac version waits for Mark 5.
11. **Rollouts versus tables in two-player pots**: kept as tables (validated); H7 makes rollouts
    possible there later, judged on its own.
12. **Ordering**: C1 to C3 need a 64-core slot after Phase 8's G4 and beside Phase 9 Stage 1 and
    Phase 10's cloud steps; the manager orders them.

## 7. Kevin's decisions (1 Dec 2026)

Decided by Kevin on 1 Dec 2026, through the manager session. The proposals they answer are in
this file's first version (PR #84's first commit).

1. **Go ahead**: yes. The builds start now at $0 (section 4), one PR per coherent piece. The
   cloud steps start only after Phase 8's gate part 2 passes and Mark 3 is promoted.
2. **The gate as written**: yes. G1, G2 and G3, each repeated on fresh seeds (section 3).
3. **The exploiter check**: rule 1's exact words, **"LBR6 wins less"**: the paired estimate
   against Mark 4 below the one against Mark 3 (G3). Not "doesn't win more".
4. **The edge**: the gate is sized for 5 bb/100 at 80% power.
5. **The caps**: approved, C1 $15, C2 $45, C3 $40, $100 in all. C2's and C3's are confirmed from
   C1's measurements before they launch and never raised without Kevin.
6. **Preflop search**: yes, built (S11) but off in Mark 4, and checked later on its own.
7. **The fallback**: yes. If multiway search fails its checks or its time limit, Mark 4 is
   two-player search only (V1), judged by the same gate.
8. **The Mac**: no Mac version now. It is planned with Mark 5 (Phase 9's value networks), which
   replace the leaf tables.
9. **The time limit per decision** (corrected by Kevin the same day; it replaces the first
   answer, 15 s at the 95th percentile on 16 threads): **every decision at most 10 s** of
   wall-clock time on 16 threads, one decision at a time, a hard limit on the maximum. The
   search is anytime: it stops at a cap with a safety margin (setup and off-tree re-solves
   included) and plays the strategy it has; when even a minimal solve doesn't fit, Mark 3's
   action is played, counted. 16 threads stay the budget. Mark 4 is judged with the limit on,
   and every judged step checks that no decision took over 10 s, with the counts (2.3, 3.1,
   3.2). The cost, plainly: multiway search passes its iteration-budget rule only if the
   solver scales near-linearly on 16 threads and real ranges are small enough (measured on
   three-way rivers, 2.3); otherwise Mark 4 is V1, with a smaller edge and a lower chance to
   pass G1 (section 6, items 1 and 3). The caps and the 5 bb/100 sizing don't change.

## 8. Kevin's quality safeguards (added 2 Dec 2026)

Kevin's rule of 1 Dec 2026 (CLAUDE.md, "Quality safeguards"; relayed by Manager Fred on 2 Dec):
C1 to C3 lead to certifying Mark 4, so all four safeguards hold before C1 launches, and the
manager checks them. Added after the pre-registration; sections 1 to 7 don't change.

**1. Trade-offs.** Each choice below saves time or memory at a possible cost to play. An
unknown cost counts as over Kevin's 2 bb/100 line, so each row Kevin hasn't decided goes to him
before C1. The gate measures Mark 4 with every row on against Mark 3, so their sum is inside G1
to G3; no gate measures one row alone.

| Trade-off | Saves | Estimated cost | Measured by | Status |
| --- | --- | --- | --- | --- |
| The 10 s limit, 16 threads (2.3) | time | unknown; at worst it makes Mark 4 V1 (next row) | P2, P3; every step counts the cap's stops and the fallbacks | Kevin decided (7, item 9) |
| V1 (two-player search only) if P2 fails | time | Mark 4 guessed at +3 to +10 bb/100, V1 at +2 to +4: about 1 to 6 bb/100 (6, item 3) | V1 reported beside G1 in C2, unpaired (about ±10) | Kevin decided (item 7) |
| Mark 3 plays a decision whose solve stops under its minimum (2.3, item 4) | time | unknown: the share of such decisions times search's gain there | counted in every step | part of item 9 |
| No preflop search (1.1) | time | unknown; heads-up, Phase 7's preflop search lost in its LBR check (-60.8 ± 39.9), so off is the safer side | S11, later, on its own | Kevin decided (item 6) |
| Search menus from the ladder, at most 2,000 decision points, so bigger subgames get fewer sizes (1.4) | time, memory | unknown | no gate alone | to Kevin |
| The multiway flop stops at the turn's card or after the second raise, its leaves valued by rollouts of four continuations (1.4) | time | unknown (Pluribus's design) | no gate alone | to Kevin |
| Later rounds of a multiway subgame by the 200 buckets, not exact hands (Pluribus had 500); five or six players on the turn stop at the river's card (1.2, 1.4) | time, memory | unknown | no gate alone | to Kevin |
| P2's budget rule on turns and flops is only (a), the strategy's change between doublings at most 0.08; rivers also need (b), NashConv at most 2% of the pot (3.1) | time | unknown, possibly large: on a three-way river (R1, 200 hands) (a) is met at 262,144 iterations, where NashConv is still 23% of the pot, and (b) needs about 6M; on three-way turns (T1) (a) is met at 131,072 to 262,144 iterations (2 to 4 s on 4 threads here), so turn and flop solves may be played far from converged | the turns' exact NashConv by doubling, measured (2 Dec 2026, `turn_rate.md`): on T1, (a) holds where NashConv is 473% to 628% of the pot, and 5% would need about 275M iterations (89 times what 16 threads do in 8 s) | to Kevin |
| Smaller ones: hands under 0.001 of a range's top weight left out (Phase 7's rule, part of its +20.9); folded players' cards ignored (Pluribus) | time | unmeasured, believed under 1 bb/100 | no gate alone | to Kevin |

**2. The free small version.** Before C1, here at $0, on S10's dry-run files: the small
blueprint at 100bb stands in for Mark 3, and Mark 4 on it with its own leaf tables for Mark 4.
Mark 4 needs about 29 GB, so Mark 3 itself can't run here; Phase 8's free version also used
small files. Never on the held-out tables.

- **Tuning tables**: Mark 4 against Mark 3 in the app's seat on all seven (`TUNING_TABLES`:
  `mixed`, `stations`, `nits`, `tags`, `lags`, `maniacs`, `fish247`), the held-out comparison's
  way (duplicate deals, 6 replays, 100bb), at least 1,000 hands a table, seed 12611. Their bots
  bet off the menu and limp.
- **G1's shape**: Mark 4 among five Mark 3, 2,000 deals, seed 12612.
- **G3's shape**: LBR6 against five Mark 4 and five Mark 3, 2 runs of 500 hands, seeds 12613
  and 12614. LBR6's pot bets are off the multiway menus.
- All with the cap and the clock guard on, at this machine's rates. The sizes are fixed from
  S10's measured speed and written here before it runs.
- **Reported**:
  - Mark 4 minus Mark 3, by table and pooled (bb/100, SE, z);
  - the share of Mark 4's decisions facing an action off Mark 3's tree, by street, and how each
    was answered: search with the action added, or Mark 3's mapping (preflop, and in
    fallbacks);
  - the share of preflop raises read as all in, G4's finding, which Mark 4 inherits before the
    flop;
  - the cap's, the clock guard's and the fallback's counts;
  - anything systematic.
- **Stop and report before C1** if Mark 4 loses clearly (pooled z below -2 on the tuning
  tables, or below -2.5 on any one) or shows a systematic problem.

**3. Coverage.** In every condition Mark 4 and Mark 3 meet the same opponents on the same deals.

| Condition | Opponents | Bets off Mark 3's menu | Not covered |
| --- | --- | --- | --- |
| P1 to P4 (C1) | Mark 3 | none from the opponents | anything but Mark 3 |
| G1 | five Mark 3 | none from the opponents; Mark 4's own searched sizes are off their tree, so G1 tests Mark 3 facing search, not Mark 4 facing off-menu bets | off-menu bets against Mark 4; other styles |
| G2 | the four held-out tables (Phase 8's `CHECKS.md`, coverage: nine styles, overbets of 1.1 to 1.8 pots, minbets, limps) | the most (12.6% to 25.8% of a blueprint's decisions off its tree in G4's diagnosis) | bots that adapt; people; B0 |
| G3 | LBR6 at one seat among five Mark 4, and among five Mark 3 | the pot and all in: the pot is on the menu only as a two-player turn or river bet | other sizes; LBR6 plays Mark 3 before the flop, so preflop off-menu raises and limps go untested |
| Reported (3.3) | Mark 3 (V1, V2, reversed); `stations` and `mixed` | the tuning tables' | not judged |

C1's steps and G1 meet only Mark 3's menu. Other play is met first in the free small version
(item 2), before any money is spent, then by G2 and G3. **Not covered by any condition**:
exploitation by an opponent that searches for the best off-menu sizes against Mark 4 (LBR6
tries only the pot and all in); B0, the six-max agent today (Mark 3 against B0 is Phase 8's G4);
people.

**4. Independent review.** The plan leads to more than $10 (C1's cap is $15, $100 in all), so
before C1 launches the manager starts a fresh session with only this file and the code, no chat
history, asked to look for quality risks. Its findings and our answers are added to this
section, and C1 waits until every finding is answered. One review covers C1 to C3. If C1 changes the
plan for C2 or C3 (a lever from section 6, V1, the caps), the change gets its own review before
that step.

## Reproduce

```bash
python3 docs/research/runs/phase8b/subgame_count.py > docs/research/runs/phase8b/subgame_sizes.txt
```

The leaf tables' size: 8,510 two-player turn starts x 200 x 200 cells x 16 lanes x 4 bytes. The
turn starts by players are `six-lean`'s `street_starts` and the counts in
`runs/phase8/README.md`, section 3; the other figures are Phase 7's and Phase 8's results
(`runs/phase7/results/`, `runs/phase8/results/`).

## Sources

- [P] Brown and Sandholm, "Superhuman AI for multiplayer poker", Science 365 (2019).
- [PS] Its supplementary materials: "Further details of the real-time search algorithm",
  "Structure of imperfect-information subgames", "Abstraction and off-tree actions in
  subgames", "Leaf node values". Quoted here; no code read or copied.
- `docs/research/STATE_OF_THE_ART.md`; `experiments.md`, Phases 7 and 8;
  `runs/phase7/README.md`; `runs/phase8/README.md`; `runs/phase10/README.md`;
  `engine/crates/search/README.md`.
