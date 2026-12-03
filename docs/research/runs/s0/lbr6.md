# S0.2: LBR6 and LBR6-wide, built and measured on lab files (2 Dec 2026)

Written by worker session S0 - 2 for Manager Fred. ROADMAP S0-min item 3 (PR #118's
`docs/research/ROADMAP.md`, sections 2.2, 3, 4.0). Everything here ran at $0 in this container
(4 cores, Xeon 2.1 GHz): no cloud, no launch, no download. B0, the rules and every gate are
unchanged. The code is `engine/crates/lbr6` (its README has the user's view); the reports of
every run below are in `lbr6/` next to this file.

## What was built

- **LBR6**: Lisy and Bowling's local best response (arXiv 1612.07547) at a table of 2 to 6
  players, as Phase 8b's design describes it (`runs/phase8b/README.md`, 3.2, step S6). Its
  default setting `fcpa6` plays a given strategy before the flop (Mark 3 in the design) and
  weighs fold, check or call, pot and all in on the flop, turn and river.
- **LBR6-wide**, the same tool with a grid as a setting: `wide-t` (LBR6-wide-T, the training
  grid of ROADMAP 2.6: 0.2, 0.5, 1.1 and 2 pots, min-raises, limps, opens to 2, 3.5 and 5 big
  blinds, with pot and all in, local on every street) and `wide-h` (LBR6-wide-H, the held-out
  grid: 0.35, 0.8, 1.4 and 3 pots, opens to 2.2, 4 and 6, with pot and all in). The grids share
  only pot and all in. **wide-H was never run**: its only test checks the grid.
- **A6** of `IDEAS.md` (all-hands averaging), as a second figure in every report.
- **Any agent**: anything with an `lbr::Strategy` (table blueprints, real or lab; search agents
  through theirs), and any arena agent through its agent interface alone (`AgentStrategy`).
- **Reports** as the arena's: duplicate deals with seat rotation, all-in equity, bb/100 with
  its SE over deals; beside it the real chips, A6 and A6 minus all-in equity, LBR6 by seat and
  by players who saw the flop, illegal actions, decisions and their cost, hands a second.
- `lbr6` (the command line) and `examples/speed.rs` (speed with the cost of real bucket tables).

## The design

The rule, step by step (`src/player.rs`):

1. **Ranges.** One per opponent over the 1,326 hands, uniform at the start (less LBR6's
   cards), updated by Bayes' rule after each of that opponent's actions with its strategy's
   chance of the action for each hand. On streets LBR6 plays by a strategy (fcpa6's preflop) it
   still tracks the ranges. An action no hand of the range explains leaves the range as it was
   and is counted (`unexplained`: 0 in every run here).
2. **Options.** Fold (worth 0), check or call, and the street's bets as legal amounts (moved up
   to the minimum raise or down to all in; equal amounts weighed once). Preflop "limps" are the
   call; the opens apply when nobody has raised.
3. **Answers.** The players still to answer a bet do so in turn: each folds with its
   strategy's fold chance averaged over its range, else calls (a raise counts as a call, as in
   `lbr` and the paper), and its range narrows to the hands that call. Each pattern of folds and
   calls is a branch: up to 2^k branches and 2^k - 1 questions to the strategies with k players
   to answer. A branch ends when the round would close, when the next player may check (the
   hand is then checked down, nobody bets again) or when all others have folded.
4. **Values.** A branch is worth LBR6's expected chips from the pots, side pots and the rake
   formed as the rules engine forms them (`nlhe::rake`), against the ranges still in, less what
   LBR6 put in since the decision. Showdowns: exact on the turn and river, and on the flop with
   one opponent; with more on the flop every turn and river pair (or a sample, a setting);
   before the flop 300 boards drawn from LBR6's own seed for the decision. Multiway showdowns
   use per-board sums of wins, ties and possible hands per opponent, ties shared by the count of
   players tied.
5. **Choice.** The best option if worth more than 0, else fold (check when free). Ties go to
   check or call, then smaller bets.

**The approximation** (in every report, `APPROXIMATION` in `src/runner.rs`): in pots of three or
more, LBR6 takes the opponents' answers to a bet, and their hands at a showdown, as independent
given the public actions. Their hands' shared cards are ignored, and a folded hand's cards stay
in the deck. Heads-up it is `lbr`'s rule exactly. The approximation touches only LBR6's choices:
LBR6 is still a legal strategy that sees no hidden card, so what it wins is still a lower bound
on what a best response wins against the same opponents, possibly a looser one than an exact
rule would give.

**Its size, measured.** Against players who check or call everything, LBR6 checking or calling
to the river and then weighing fold, call, pot and all in (`fcpa-river`), every opponent's
range is the whole deck, so LBR6's values are exact up to the approximation and A6 scores what
it really gets without bias. On 3,000 deals a table size (seed 5; seeds 11 to 13 for 2 to 4
players):

| Players | LBR6's values (bb/100) | What it got (A6) | Gap |
| --- | ---: | ---: | ---: |
| 2 | 2,659.4 | 2,659.4 ± 42.9 | 0 (exact; also on seeds 11 to 13) |
| 3 | 4,091.6 | 3,964.6 ± 42.0 | 3.1% (0.9 to 1.7% on seeds 11 to 13) |
| 4 | 5,016.6 | 4,833.9 ± 43.0 | 3.6% (2.4 to 2.9% on seeds 11 to 13) |
| 5 | 5,730.5 | 5,497.9 ± 40.9 | 4.1% |
| 6 | 6,220.1 | 5,938.3 ± 40.1 | 4.5% |

So with every hand in every range, the independence assumption makes LBR6 expect 1 to 4.5% more
than it gets, growing with the players (most likely card removal: hands drawn from one deck
crowd each other out, so the chance that none of them beats LBR6 is below the product of the
single chances that independence uses). Blueprint ranges are narrower and the
effect on LBR6's choices is not measured; ROADMAP's risk line ("LBR6's independence
approximation understates multiway exploits") stands. `tests/arena.rs` keeps the gap under 6%
plus 3 SE with 3 to 6 players: a broken pot, side pot or tie share would miss by far more.

### Departures from Phase 8b's sketch, and why

- "A called hand is valued by LBR6's equity against the continuing ranges, checked down to the
  end": kept, with the pots formed exactly (side pots and rake), since a six-max call often
  leaves players all in at different levels.
- The answers are taken in turn, not all at once: a player facing a bet after another has
  folded or called sees the same pot as the arena would show it.
- The ranges are tracked through played streets too, so the postflop decisions start from the
  right ranges (Phase 8b's sketch implies it).

## A6: all-hands averaging

When LBR6 reaches a showdown (or an all-in run-out), for each opponent j still in, LBR6's
result is averaged over j's possible hands, each weighted by j's strategy's chance of the
hand's actions with it, every other card as dealt (other hands, folded ones included, and the
board face up); the figure is the mean over those opponents. The deal is uniform and j's
actions depend only on its own hand and the public actions, so the weights are the exact
chance of j's hand given everything else: each average has the real result's expectation,
**no bias and no approximation**. All-in run-outs use the arena's all-in equity per hand of j,
with the run-outs shared among j's hands. Hands ending in folds keep their result.

| Check | Result |
| --- | --- |
| Paired A6 minus all-in equity, lab 16M file, fcpa6, seeds 2, 3, 4 (8,000 deals each) | -1.5 ± 3.5, -2.2 ± 3.6, -2.0 ± 3.4 bb/100 |
| The same, lab 1M file | -1.7 ± 4.8, -0.8 ± 4.8, -1.6 ± 4.8 |
| The same against always-call, `fcpa-river`, 2 to 6 players on seed 5, 2 to 4 on seeds 11 to 13 (3,000 deals each) | 14 readings from -27.5 to +91.5, the largest 2.1 SE from 0, 10 of them positive |
| `tests/arena.rs`, `a6_has_no_bias` and the agent tests | within 3 SE |

All six lab readings came out slightly negative (pooled with seed 1's 4,000-deal run, -2.4 ± 1.5
bb/100, z -1.5), while the always-call readings lean positive; nothing here says A6 has a bias,
and each report keeps the paired difference in view. **What A6 buys**: its SE over all-in
equity's was 0.72 to 0.76 on the 16M lab file and 0.76 to 0.80 on the 1M and 4M files (fcpa6),
0.66 with wide-T: **36 to 57% fewer hands** for the same SE. Its cost is a few percent of the
time (1,114 against 1,082 hands a second, A6 off and on, within this machine's noise).

A6 needs the strategy the opponent really plays by, which is the one LBR6 is given (it is
seated by that same strategy in LBR6's matches). It would be biased against an agent whose
`Strategy` misdescribes its play: an arena agent read through `act` as a pure strategy while
it really randomizes without saying how (`AgentStrategy`'s second route) gets the all-in
equity figure only, as the decider.

## Any agent

- **Table blueprints**: `blueprint:FILE` opens Phase 8's real files with their bucket tables
  (`TableBlueprint::open`, memory-mapped by default, A4) and the lab's files with their
  `lab.json`. The blueprint's chances for one hand and for a whole range come from the same
  decoded numbers, so LBR6's model and the seated player agree exactly (checked: 0 unexplained
  actions, 0 illegal actions in every run).
- **Arena agents**: `AgentStrategy` rebuilds the public state with each hand of the range in the
  agent's seat (other cards made up, the board as it is) and asks `chances_at` (the `mixed`
  bots answer) or else `act`, taken as a pure strategy (exact for an agent whose action depends
  only on its view: the `tag` bots, B0). An illegal answer is replaced as the arena replaces it.
  Tested on `fold` (exactly +125 bb/100), `tag` (read through `act`) and `mixed` (through
  `chances_at`), three-handed: legal throughout, A6 within 3 SE of all-in equity.
- **B0** is an arena agent in Python (`tools/b0_arena.py`, `act` only). The adapter reads it the
  same way once the Python bindings hand a player over as an `AgentStrategy` (not built: the py
  crate needs an entry point that gives LBR6 a Python player as an opponent's strategy). The
  cost rules out a full reading for
  now: a question asks B0 once for each of up to 1,326 hands, at 22 to 70 ms an instruction
  (`experiments.md`, B0 in the arena), 30 to 90 s a question, and fcpa6 asks 3 to 4 questions
  a hand (the range updates included). A B0 reading needs a cache of B0's answers by public state
  and preflop class, or B0's rules in Rust, first. Next step, not built.
- **Search agents**: `search`'s heads-up agent already implements `lbr::Strategy`
  (`search/src/runs.rs`), so LBR6 reads it heads-up as `lbr` does. The six-max searcher (Phase
  8b, Mark 4) is not built; LBR6 reads it through the same trait once it exists (Phase 8b's G3).

## Tests

All in `engine/crates/lbr6`, `cargo test --release -p lbr6`, 21 tests in about 15 s after the
build. Two planted mistakes (the tie share, the side pots' weighting) were caught by
`tests/exact.rs` and reverted.

| ROADMAP's ask | Test | Result |
| --- | --- | --- |
| Exact BR agreement on small games where LBR's local choice is the true BR | `tests/exact.rs`: rivers (2 players last to act; 3 with side pots and ties; 4 facing a bet in the middle; 5 first to act) and turns checked down (2 players; 3 board by board), opponents who only fold or call facing a bet, ranges with no card in common (so independence holds) | every option's value equals brute force through the rules engine's payouts to 1e-9 of the stacks |
| Agreement with heads-up `lbr` in two-player spots | `tests/heads_up.rs`: 300 hands each, 100bb, and 23 against 61 big blinds with a rake (5%, capped) | values to 1e-9, the same actions, ranges to 1e-12 |
| Legality and hidden information | `tests/hidden.rs`: 40 four-player hands, wide grids, other hidden cards and other future boards; LBR6 seated as an arena agent in S0-min 1's shared test (`search/tests/hidden_info.rs`, `lbr6_sees_only_its_own_cards`: fcpa6 six- and three-handed, wide-T three-handed, against card-blind opponents); every arena test counts illegal actions | the same decisions, values and ranges bit for bit; LBR6's illegal actions 0 everywhere |
| Thread determinism | `a_match_repeats_exactly_on_any_number_of_threads` (wide grid, 3 players) | 1 and 4 threads give the same rows deal by deal |
| Known exploitable bots lose what theory says | always fold, six-max, three-handed, heads-up | exactly +125, +100, +75 bb/100 (SE 0); wide-T +125 |
| | always call, heads-up, LBR6 on the river (fcpa and the wide grid) | A6 equals what LBR6's values promised to 0.01 bb/100 |
| | always call, 3 to 6 players | within 6% plus 3 SE (the approximation, above) |
| | checking down against always call, six-max | exactly 0, never a fold when checking is free |
| | an overfolder (folds to any bet of 3/4 pot or more), six-max | exactly +500 bb/100 (5 of the 6 big blinds in the pot, every hand) |
| | a 60% overfolder, heads-up, pot bets on the river, 1,000 deals | A6 60.3 ± 2.8 against the 61.2 LBR6's values promise (all-in equity 55.6 ± 3.3) |
| S0.2's "exact values against always-fold and always-call agents within 3 SE" | the rows above | passed |
| Any arena agent through its interface | `any_arena_agent_through_its_agent_interface` | above |

## The lab files

Three files of the real `six-lean` tree at 100bb with the lab's coarse buckets (169 preflop
classes, then the category of the best hand: 9 a street), trained here with `blueprint`'s
`six_max_lab` example (seed 1, 3 threads): 1M iterations in 44 s, 4M in 209 s, 16M in 1,004 s
(peak 1.6 GB); each file 292 MB. The coarse buckets make these files far more exploitable than
Mark 3 is likely to be, and their betting tree, off-tree mapping and file format are Mark 3's,
so they serve for speed and for the shape of the numbers, not for Mark 3's values.

## Results on the lab files

LBR6 at one seat among five copies of the file, LBR6's preflop played by the same file (fcpa6),
six-max duplicate (every deal 6 times, LBR6 in each seat), all-in equity, 100bb, blinds 50/100.
sd is per deal (six hands) in bb/100, ROADMAP 3.1's unit.

| File, setting | Deals, seed | All-in equity, bb/100 (sd) | A6 (sd) | A6 minus all-in equity | Hands a second a thread |
| --- | --- | ---: | ---: | ---: | ---: |
| 16M, fcpa6 | 8,000, seed 2 | +55.3 ± 4.8 (431) | +53.8 ± 3.6 (322) | -1.5 ± 3.5 | 1,179 (4 threads) |
| 16M, fcpa6 | 8,000, seed 3 | +64.3 ± 4.8 (429) | +62.2 ± 3.5 (317) | -2.2 ± 3.6 | 1,202 |
| 16M, fcpa6 | 8,000, seed 4 | +61.5 ± 4.6 (412) | +59.5 ± 3.5 (315) | -2.0 ± 3.4 | 1,160 |
| 16M, fcpa6 | 4,000, seed 1 | +61.7 ± 6.8 (432) | +53.7 ± 4.9 (311) | -8.1 ± 4.9 | 1,123 |
| 4M, fcpa6 | 1,000, seed 1 | +63.6 ± 15.1 (477) | +57.4 ± 12.1 (383) | -6.2 ± 9.7 | 1,116 (1 thread) |
| 1M, fcpa6 | 8,000, seed 2 | +47.1 ± 6.4 (576) | +45.3 ± 5.2 (463) | -1.7 ± 4.8 | 962 (4 threads) |
| 1M, fcpa6 | 8,000, seed 3 | +49.9 ± 6.5 (582) | +49.0 ± 5.2 (463) | -0.8 ± 4.8 | 960 |
| 1M, fcpa6 | 8,000, seed 4 | +49.0 ± 6.4 (572) | +47.4 ± 5.0 (451) | -1.6 ± 4.8 | 994 |
| 16M, wide-T | 100, seed 1 | +321.0 ± 88.9 (889) | +308.1 ± 58.5 (585) | -12.9 ± 52.9 | 12.9 (1 thread) |

Illegal actions 0 (LBR6 and the files), unexplained actions 0, in every run. The real chips
(not judged) had 1.5 to 3 times all-in equity's SE.

**Where fcpa6's winnings come from** (16M, seed 2, 48,000 hands): hands that end before the
flop (63% of them) give -0.7 ± 0.4 bb/100 (LBR6 plays the file there); flops of two players
+46.3 ± 4.3 (140.6 bb/100 in those hands); three +9.2 ± 2.2; four +0.9 ± 1.1; five -0.4 ±
0.3. fcpa6 makes 0.19 local decisions a hand, 92% of them against one opponent.

**The 16M file reads as more exploitable than the 1M one to LBR6, and BR6 reads it the other
way** (LBR6: A6, seeds 2 to 4 pooled, +58.5 ± 2.0 against +47.2 ± 3.0). BR6 on the lab files
(`six_max_lab respond`, Reproduce below; reports `lbr6/br6_lab.jsonl`, `lbr6/wide_lab_*`):

| Exploiter (bb/100, ± SE) | 1M file | 16M file |
| --- | ---: | ---: |
| BR6, 16M iterations | 166.0 ± 4.1 | 14.7 ± 1.9 |
| BR6, 64M | 226.3 ± 4.3 | 38.1 ± 2.1 |
| BR6, 256M | 255.8 ± 4.5 | 57.2 ± 2.3 |
| BR6, 512M | **262.0 ± 4.6** | **59.2 ± 2.4** |
| LBR6 fcpa6, A6, seeds 2 to 4 (24,000 deals) | 47.2 ± 3.0 | 58.5 ± 2.0 |
| LBR6-wide-T, A6, seed 5 (600 deals) | 353.5 ± 32.3 | 339.7 ± 25.9 |

BR6 is Phase 8's exploiter (`blueprint::respond`): external-sampling MCCFR for one seat
(drawn each hand) against five copies of the file, valued on 1M hands (seed 8401; SE over
hands). 512M iterations took 1,754 s on the 1M file and 3,224 s on the 16M one (4 threads,
sharing the cores with other work), at most 2.4 GB. Its response is a strategy file of the
file's own game: it sees the file's buckets and plays the file's menu, so it is also a legal
way to play the real game, and against it the file never leaves its tree. So BR6's value is
a lower bound on how far the file can be beaten in the real game, as LBR6's is. (The first
version of this paragraph said BR6 measures inside the abstraction: true of what BR6 sees and
does, not of what its number bounds.) What the table says:

- **fcpa6 misses most of the 1M file's weakness.** The 1M file can be beaten by at least 262
  bb/100, over 5 times what fcpa6 finds (47); on the 16M file BR6 and fcpa6 find the same (59,
  58.5). fcpa6's reversed ranking comes from what it misses on the less trained file, not from
  the 16M file being easier to beat. Where the 1M file loses the rest is not measured: fcpa6
  plays the file's own strategy before the flop and only pot and all in after it, one step
  ahead; BR6 plays every menu action on every street and plans across streets.
- **LBR6-wide-T reads both files the same** (difference 13.8 ± 41.6) and takes more than BR6
  from both: with sizes off the files' menu it wins mostly through their answers off the tree,
  the same mapping in both files, which more training doesn't change.
- BR6 still rises at 512M (+6.2 and +2.0 since 256M): both its values are lower bounds.

**For S0.2's ranking check on Mark 3** (16M against 1,024M; BR6 115.7 against 6.1): the lab
pair shows the mechanism by which LBR6 could read that pair the wrong way too: fcpa6 can miss
most of what a less trained file gives away on its own menu, and wide-T's reading can be
dominated by off-tree answers both files share. Proposed, before that check is read: report
fcpa6's winnings by street and players beside the ranking (as for the 16M lab file above), so
a reversal can be traced; and read BR6 as the measure of weakness on the menu and LBR6-wide as
the measure off it, so that a reversal like the lab's counts as a finding about fcpa6's reach,
not about the files. The pass rule itself is the manager's and Kevin's.

## Speed

One thread of this container, 16M file, 2,000 deals (12,000 hands) unless said:

| Setting | Lab buckets | With the cost of real bucket tables | Where the time goes |
| --- | ---: | ---: | --- |
| fcpa6, A6 on | 1,236 hands/s | 1,082 | 84% in local decisions (seed 2's run): 2.3 ms with one opponent, 17.8 with two, 40 with three, 58 with four |
| fcpa6, A6 off | | 1,114 | A6 costs a few percent, inside this machine's noise |
| wide-T, A6 on (60 deals) | 12.6 | 12.4 | decisions with five opponents (before the flop, nobody out yet) 219 ms each and 54% of the time; with four, 95 ms |

Four threads give 1,120 to 1,200 hands a second a thread (fcpa6), so it scales with cores.

**Real bucket tables.** Mark 3's buckets come from tables indexed by the abstraction crate's
hand indexer (1.3M canonical hands on the flop, 14M on the turn, 123M on the river).
`examples/speed.rs --cost real` does that index and a read from a random table of that size
for every lookup beside the lab's own bucket (the play stays the same bit for bit). A lookup
then costs 86 to 138 ns (two runs) against the lab's 12 to 23; fcpa6 makes about 3,365
lookups a hand before the flop (the range updates), 514 on the flop, 130 on the turn and 40 on
the river, and runs 12% slower. wide-T makes about 102,000 a hand before the flop and runs 2% slower.

**Memory.** 0.37 GB resident with the lab file mapped, 0.50 GB with the stand-in tables.

## Projection: a reading of Mark 3's 1,024M file (not run)

**What changes on Mark 3.** (1) The buckets: measured above, about 12% slower. (2) The strategy
rows of a 5.9 GB map in place of a 0.29 GB one: a question reads at most 200 rows of one node
(a few KB), so a few cache misses a question while the pages are in memory, and one page read
from the SSD a question when they are not (macOS doesn't keep a mapped file's pages in its
cache the way Linux does; A4 measured cold decisions at 0.03 to 0.06 ms at p95 on its
stand-in). (3) More multiway flops would cost more: the 1M lab file, with 3.6 times the 16M
file's flops of three or more, ran 18% slower. (4) wide-T's time is preflop local decisions,
which read the small preflop part of the file, so Mark 3 changes it little. **Projected speed
a thread: fcpa6 about 800 hands a second (250 to 1,100); wide-T about 10 (6 to 12.4).** The
floor assumes a cold page read for every question and twice the multiway pots.

**The sd is the larger unknown.** The lab's per-deal sd is 412 to 439 (16M) and 572 to 582 (1M)
with fcpa6, 311 to 322 and 451 to 463 with A6; with wide-T 889 and 585 from only 100 deals.
ROADMAP 2.2 warns that against Mark 3 (which calls every bet off its tree) LBR6-wide is likely
to win a lot with a large sd, so the table also shows wide-T at twice the lab's sd.

**Sizes** (ROADMAP 2.2 and 3.1). An exploiter condition passes when Δe + 1.96 SE(Δe) < Te with
Te at least 3.6 SE(Δe) (four conditions under one 20% false-fail rate). For Kevin's example Te =
20 bb/100, SE(Δe) must be at most 5.6; for Te = 10, 2.8. Unpaired (the candidate's reading and
the incumbent's on their own), SE(Δe) = 1.41 sd / sqrt(deals a side), so deals a side = 2 (3.6
sd / Te)². Paired readings on the same seeds need fewer by a factor the pilot measures. The
hours below are for one condition in full: both sides and the repeat (four readings), at the
projected speeds.

| Exploiter, figure | sd a deal | Te = 20: hands a side | four readings: core-hours | Te = 10: hands a side | four readings: core-hours |
| --- | ---: | ---: | ---: | ---: | ---: |
| fcpa6, all-in equity | 430 to 575 | 72,000 to 129,000 | 0.07 to 0.6 | 288,000 to 514,000 | 0.3 to 2.3 |
| fcpa6, A6 | 315 to 455 | 39,000 to 80,000 | 0.04 to 0.4 | 154,000 to 322,000 | 0.2 to 1.4 |
| wide-T, all-in equity | 889 (lab) | 307,000 | 28 to 57 | 1,229,000 | 110 to 228 |
| wide-T, all-in equity | 1,800 (twice the lab) | 1,260,000 | 113 to 233 | 5,040,000 | 450 to 930 |
| wide-T, A6 | 585 (lab) | 133,000 | 12 to 25 | 532,000 | 48 to 99 |
| wide-T, A6 | 1,200 (twice the lab) | 560,000 | 50 to 104 | 2,240,000 | 200 to 415 |

**What it costs.** fcpa6 is cheap at any of these sizes: under an hour of one core even at the
floor's speed, $0 here or on Kevin's Mac (72,000 to 129,000 hands a side at Te = 20, against
the 230,000 a side of ROADMAP 2.2's heads-up illustration). wide-T is the cost: with A6 at the
lab's sd and Te = 20, 12 to 25 core-hours, 3 to 6 hours of this container or about $0.30 to
$0.60 of the 64-core machine plus its $0.60 boot; at twice the sd and Te = 10, 200 to 415
core-hours, about $5 to $10 on the 64-core machine ($11 to $22 on all-in equity alone).
Memory: Mark 3 mapped under 2 GB (A4) plus LBR6's 0.5 GB, so a reading fits Kevin's 8 GB Mac
and this container.

**Trade-offs not taken** (safeguard 1; each would make wide-T cheaper at a cost to the bound):
fewer preflop boards for LBR6's preflop values (300 now), the exact preflop table `lbr` builds
heads-up (multiway it doesn't exist), or local decisions only after the flop for wide-T (which
would drop its limps and opens, the off-menu sizes G4 showed matter). None is applied: the cost
to the bound is unknown, so each goes to Kevin first.

## Next steps (stated, not run)

1. **The exploiter-tolerance pilot** (ROADMAP 2.2, S0-min item 3's second half): each exploiter
   (fcpa6 and wide-T standing in for wide-H) plays the incumbent twice on separate pilot seeds
   (an A/A test) with Mark 3 memory-mapped, here or on Kevin's Mac; it measures the per-deal
   sd paired and unpaired, SE(Δe) at two or three hand counts, hands a second on the real file
   and the cost of each; then a proposed Te with its false-fail rate goes to Kevin. The file's
   download (about 6 GB, a few dollars of egress) is asked first.
2. **S0.2's ranking check**: LBR6 and LBR6-wide on Mark 3's 16M and 1,024M files, against
   BR6's 115.7 and 6.1 bb/100. BR6 on the lab files (done, above) ranks the lab pair the
   opposite way from fcpa6, because fcpa6 misses most of the 1M file's weakness on its menu;
   the proposal above says how to read a reversal on Mark 3.
3. **B0**: a cache of B0's answers (or B0 in Rust) and the bindings' player handed to
   `AgentStrategy`, then a cost measurement on a few hundred hands.
4. **The six-max searcher** (Phase 8b) gets read through its `Strategy` implementation once it
   is built; its per-question cost decides the reading's size.

## Reproduce

```bash
cd engine
cargo test --release -p lbr6
cargo run --release -p blueprint --example six_max_lab -- train --out LAB --stages 1000000,4000000 --threads 3
cargo run --release -p blueprint --example six_max_lab -- train --out LAB16 --stages 16000000 --threads 3
cargo build --release -p lbr6 --bin lbr6 --example speed
target/release/lbr6 --against blueprint:LAB16/strategy-16000000.bps --settings fcpa6 \
    --deals 8000 --seed 2 --threads 4 --out a6check_s2.json --deal-rows a6check_s2.csv
target/release/lbr6 --against blueprint:LAB16/strategy-16000000.bps --settings wide-t \
    --deals 100 --threads 1 --out wide_16M_t1.json
target/release/examples/speed --file LAB16/strategy-16000000.bps --settings fcpa6 \
    --deals 2000 --threads 1 --cost real --out sp_fcpa6_real.json
# BR6 on the lab files (br6_lab.jsonl: one line a stage, the 1M file's four then the 16M's)
cargo build --release -p blueprint --example six_max_lab
target/release/examples/six_max_lab respond --file LAB/strategy-1000000.bps \
    --stages 16000000,64000000,256000000,512000000 --threads 4 --value-hands 1000000 --value-seed 8401
target/release/examples/six_max_lab respond --file LAB16/strategy-16000000.bps \
    --stages 16000000,64000000,256000000,512000000 --threads 4 --value-hands 1000000 --value-seed 8401
target/release/lbr6 --against blueprint:LAB/strategy-1000000.bps --settings wide-t \
    --deals 600 --seed 5 --threads 2 --out wide_lab_1M_s5.json
```

The other runs change the file, the seed, `--deals`, `--threads`, `--a6 off` or `--cost lab`
(the reports in `lbr6/` record theirs; `LAB/` in them stands for this container's scratch
directory).
