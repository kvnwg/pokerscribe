Working report of one lane of the audit (23 December 2026), as it was handed in. Later results may have
overruled parts of it: `../REPORT.md` and `../APPENDIX.md` are the final word. Paths starting with `A/` were
the audit's working folder.

# Real-time search: independent audit (23 Dec 2026)

Lane: the `search` crate, its multiway solver and its opponent adaptation. Nothing in the repo was edited, no money was spent, no held-out bot was run. Labels: **M** measured (by the project, or by me here), **E** estimated, **U** unknown. Figures are bb/100 with one standard error (SE) unless they say otherwise. `six.rs`, `table.rs` and so on are in `engine/crates/search/src`. `phase8b/` is in `docs/research/runs`, `b_lab/` and `r0_search/` in `docs/research/runs/s1b`.

Names: R+ is the 1,024M six-max blueprint, R4 the 4,096M one, B0 the rule bot. S is the searcher that was judged on 13 Dec. S_off searches pots of two only. S_fix is S with the multiway fix. S_pf adds the preflop search in pots of two. X is L3's adapting agent.

## 0. Bottom line

1. **Search as built is worth +8.72 ± 1.23 over R+ at the bot tables and nothing measurable among copies of its own blueprint** (M). It still loses to B0 there by 5.91 ± 1.55 (M).
2. **It works where the loss is not.** R+'s deficit to B0 is -14.63, and -12.87 ± 0.95 of it is in hands that first differ before the flop (M). S never searches before the flop.
3. **It reads weak opponents worse than not reading them at all** (M, new). At stations, fish247, maniacs and the mixed table, the range that S gives an opponent puts less weight on the real hand than a uniform range does, on every street (mean log weight). At lags the same holds on the turn and river, at tags on the river. At stations the real hand is out of the solve in 9%, 20% and 31% of pots of two (flop, turn, river). My reader is a weak lab file, so R+ may do better (U).
4. **The multiway river runs at an unmeasured minimum of 4,096 iterations** (M, new). On real three-way rivers at the stations table, old S loses 62 ± 17% of the pot a round against a converged solve. The weak lab blueprint it replaces loses 25 ± 6%, S_fix 12.6 ± 5.3%, and S_fix with 8 times the iterations 3.6 ± 1.1%, for 0.4 s instead of 0.05 s. The project's own plans asked for a budgets study first. I found no record of one (section 1). The running paid test uses the small setting, and reads S_fix only among copies, where flops of three or more are 7 to 9 times rarer than at stations and fish247.
5. **The bot tables hold hundreds of bb/100 that no current agent touches** (M, new). A prototype that models the opponents and values its actions by rollouts (965 lines with its bots and harness) wins +429 to +812 at the mixed and stations tables, where B0 won +33 and +78 in the judged run. It costs 8 to 15 ms a decision and plays exactly the blueprint against blueprints.
6. **That result is only as good as the model's form.** Against players built from hand categories, a form my library did not have, the same agent was no better than its blueprint and probably worse (-17 ± 87 and -124 ± 77). A guard gave +26 ± 44 and -55 ± 41 there. The lead's more general library, with the same gate and no guard, wins both: +296 ± 63 and +252 ± 43. It was written after this failure by the author of those bots, so it is not yet a test on an unseen form.
7. **L3 as built cannot get there.** It acts only in pots of two after the flop. Its measured gain is +0.92 ± 0.33.

## 1. What the searcher does

| Decision | Solver and budget | Cards inside | Leaves | Opponents' range | Played |
|---|---|---|---|---|---|
| Preflop | None: the blueprint. S_pf only: DCFR in pots of two after an off-menu action (`table_preflop.rs` header) | 169 classes | Flop-start tables | Blueprint | Blueprint row, or the solve's average |
| Flop, two players | DCFR (1.5, 0, 2; `flop.rs:45-47`), to 1% of the pot or 400 iterations | All 1,326 hands | Turn card. Each player picks one of 4 continuations of the blueprint, values from tables over 200 x 200 buckets | Blueprint's reading (`six.rs:1052-1060`) | Average, sampled |
| Turn, two players | DCFR, 2% or 300, all 48 rivers, river bets 0.75 pot or all in | All hands | None | same | same |
| River, two players | DCFR, 0.5% or 1,000 | All hands | None | same | same |
| Flop, three or more | External-sampling Linear MCCFR, 6,976 iterations, one hand a seat each | Exact hand this round (S); real hand plus pooled buckets (S_fix) | Turn card or after the second raise, one blueprint rollout each | Last multiway solve of the round, else blueprint (`six.rs:1021-1035`) | Average, sampled |
| Turn, three or more | Same, 33,984 | Buckets on the river | None with 3 or 4 players, river card with 5 or 6 | same | same |
| River, three or more | Same, **4,096** | Exact hand / buckets | None | same | same |

- Defaults: `solve.rs:300-323`. Menus for three or more come from a ladder, at most 2,000 decision points (`multi/ladder.rs:27`).
- No thresholding or purification: any action with a probability above zero can be played (`agent.rs:931-957`).
- **Fallbacks to the blueprint** (`six.rs:1702-1758`): the hand was pruned from its own range, its row was never visited, the flop went past the solve's leaves, the solve failed, or a time or work bound stopped it. All are counted by cause. In the lab they are rare: 25 of S_fix's 11,216 searched decisions, 161 of S's 10,595. The judged run did not count them.

**Documents against code.** I found no place where the README describes a different algorithm from the code. The mismatches are between the plan and what was run:

- The plan's multiway budget is 262,144 iterations a street "until C1" (`six.rs:181`). The lab replaced it by 6,976 / 33,984 / 4,096 to take about 1 s a solve. `b_lab/PREREG.md:57` says "the river's 4,096 is the minimum, unmeasured (no multiway river in 360 deals)", and the turn was scaled from 6 solves. Both went into the paid judged run and into way B. The plans disclosed it as unmeasured (`b_lab/PREREG.md:298`, `r0_search/PLAN.md:562`), and nobody measured it.
- The project had planned the check. `phase8b/README.md:545` (P2) asked for a median river NashConv of at most 2% of the pot, or else search in pots of two only. Its bench found 23% at 262,144 iterations and about 6M needed (`phase8b/README.md:799`). My smaller tree reads 21.7% there. `ROADMAP.md` 4.5 replaced that plan on 2 Dec. It still asks for a budgets study, with up to 140 core-seconds for the slowest kind of decision. I found no record of either study, and S spends about 1 core-second.
- Range floors are described as an option. For six-max they exist only as a primitive. `Search6` has no switch for them.

**Correctness risks, most important first**

| Risk | Evidence |
|---|---|
| Opponents' ranges come from the wrong model | Section 6, table B (M) |
| Multiway solves far from converged | Section 6, table A (M), and the known defect: hands with a searched multiway round cost S -391 ± 68 bb per 100 such hands among copies with limps (M) |
| Limps are read as 2.5bb raises (`blueprint/src/table_play.rs:906-954`), so limpers get raising ranges | Limped pots are 67% of R+'s loss at stations (M) |
| An action no hand explains leaves the range as it was (`table.rs:273-299`) | 0 to 1.5% of opponents' actions at the tuning tables (M): real but small |
| Unsafe re-solving, no gadget | Raised NashConv on all 10 seats of the two strongest toy blueprints (M, S0.4). But LBR6-wide-T wins 170 ± 7 less against S in the lab (M) |
| Stale caches | None found. Keys hold stacks, blinds, button, board, every action and, with the fix, the hand |

## 2. What search has been worth

| Where | Gain over its blueprint |
|---|---|
| Heads-up, 200bb, AIVAT | +20.88 ± 3.94, repeat +21.02 ± 4.14 |
| Heads-up, 20bb | -2.51 ± 4.56 |
| Slumbot | +12.51 ± 8.39 (the agent's result, not a gain) |
| Six-max lab (64M, 10 buckets), 7 bot tables | S +13.44 ± 2.14 |
| Same file, one seat among five copies | S +0.07 ± 3.67 |
| Same file, LBR6-wide-T's winnings | S -170.4 ± 7.1, S_pf a further -85.1 ± 6.9 |
| **Full scale on R+, 7 bot tables (210,000 hands)** | **S +8.72 ± 1.23**, S_pf - S -0.75 ± 0.56 |
| Lab with limps, bot tables | S +13.68 ± 4.45, S_off +4.34 ± 2.44 (other deals) |
| Lab with limps, among copies | S -24.9 ± 7.4: -30.8 from hands with a searched multiway round, +5.9 from pots of two |
| Lab, among copies, after the fix | S_off +10.0 ± 5.5, S_fix +10.5 ± 6.5, **S_fix - S_off +0.5 ± 3.9** |
| 22 Dec free check, bot tables | S_off +7.5 ± 6.7, S_fix - S_off +10.3 ± 6.7 |

Where in the hand S's +8.72 comes from is U. The judged run kept results, not actions, and only R+'s actions were recovered since (`r0_search/DIAGNOSIS.md`).

Full scale by table (S - R+, then S - B0):

| | mixed | stations | nits | tags | lags | maniacs | fish247 |
|---|---|---|---|---|---|---|---|
| S - R+ | +1.95 ± 3.02 | +6.36 ± 6.15 | +9.54 ± 1.72 | +9.49 ± 1.59 | +9.01 ± 2.26 | +17.20 ± 3.37 | +7.51 ± 2.26 |
| S - B0 | -8.88 | **-51.25 ± 7.13** | +18.80 | +16.22 | +0.94 | -8.36 | -8.85 |

**Why 21 heads-up and 9 at six-max, "only against bots"?**

- **Frequency explains most of it** (M for the counts, E for the conclusion). Among copies of a lab file, the hero starts 12.3 two-player flops and 1.9 larger ones per 100 hands. Heads-up, nearly every hand is a pot of two, and at twice the depth. The project's own arithmetic (Phase 7's gain per flop reached, times how often a six-max seat gets there) gave +2 to +4 for pots of two (`runs/phase8b/README.md:724`).
- **The tests among copies could not see that.** Their SEs are 3.7 to 6.5. "Nothing among copies" is a statement about the test (U), not about search.
- **The multiway defect hid part of it.** Pots of two read about +5 to +10 in three small samples.
- **At the bot tables multiway pots are common**: 17.5 larger flops per 100 hands at stations against 6.1 of two players (M). That is where S differs most from S_off.

## 3. An opponent model in search

### What exists

- **Pots of two after the flop: built.** The solver can hold an opponent's nodes to given rows with a weight (`Extras.restrict`, `solve.rs`), which is a restricted Nash response at play time. It also returns best responses and gift values.
- **Before the flop, and with three or more players: nothing.** X equals S there (`adapt.rs:1-60`).
- **Size:** 2,508 lines of `adapt*.rs`, 8,901 lines of `oppmodel`, a 1,049-line design.

**Is it over-engineered? For what it can reach, yes.** The first run changed 0 of 10,800 hands. After an amendment X - S is +0.92 ± 0.33 over the tuning tables, +1.95 ± 1.73 at stations, for 248 CPU-hours. It stopped on its own bar: 24.9% of commits restricted against the blueprint itself (bar 5%). The statistics are careful. The scope is wrong: my split of an exploiter's gain shows pots of two after the flop hold 9% of it at stations and 21% at the mixed table.

**What it would take inside S:**

| Piece | State |
|---|---|
| Ranges from a model | Small change. `compute_ranges` already takes any `ActionModel` a seat (`six.rs:1052`) and always passes the blueprint for opponents |
| Opponents' actions in a solve of two | Exists: `Extras.restrict` |
| The same with three or more | Missing. In the sampled solver an opponent would play the model's row with probability p and its own otherwise (E: a small change, untested) |
| Before the flop | Missing, and no solve exists to restrict. Rollouts are the cheap way |

The model's quality decides the result, not the solver. That is why I tested the simplest version of the whole idea first: no solve at all.

### The simplest version, built and measured

`audit/search/engine_copy/crates/search/examples/exploit_bp.rs`. For each opponent it keeps a posterior over 200 random styles plus one more type, the blueprint itself. If every live opponent is at least 95% likely to be a weak style, it tries each action, plays the hand out 24 to 192 times with hands drawn from the posterior, and takes the best. Otherwise it plays the blueprint. It covers every street and any number of players.

Base: a weak lab blueprint (2M iterations, 10 buckets). Differences are paired on the same deals. The bots' port matches `tools/simulate.py` on 9,600 of 9,600 move probabilities.

| Table | Blueprint alone | Exploiter, no guard | Difference | With guard (other deals) |
|---|---|---|---|---|
| stations | -38.4 ± 77.0 | +811.7 ± 112.0 | **+850.1 ± 111.2** | **+874.5 ± 96.5** |
| mixed | +32.2 ± 36.4 | +479.0 ± 50.3 | **+446.7 ± 50.9** | **+428.4 ± 47.6** |
| nits | +25.8 ± 15.0 | +304.6 ± 13.7 | **+278.8 ± 16.0** | **+252.9 ± 13.8** |
| tags | +0.5 ± 23.3 | +441.4 ± 23.3 | **+440.9 ± 26.1** | not run |
| five copies of the blueprint | | | 0.0, never switched on (4,097 decisions) | not run |
| five copies of another lab's file | | | 0.0, never switched on (4,744) | 0.0, never switched on (6,340) |
| **recs** (hand categories, the lead's) | -196.1 ± 59.5 | -213.2 ± 87.1 | **-17.2 ± 87.3** | +26.2 ± 44.0 |
| **recmix** (same, two kinds) | -141.8 ± 49.0 | -266.0 ± 75.1 | **-124.2 ± 76.6** | -54.7 ± 40.5 |

Without a blueprint (hero otherwise a TAG style, unpaired, raw): knowing the true style wins +1,085 ± 65 at stations, +1,057 ± 22 at fish247, +404 ± 17 at mixed, +437 ± 5 at nits, +487 ± 9 at tags, +317 ± 12 at lags. Learning it wins +923 ± 115, +952 ± 49, +453 ± 57, +335 ± 13, +476 ± 21 and +373 ± 34. So learning costs little when the form is right. For scale, the judged raw win rates at stations are B0 +77.7, S +36.8, R+ +14.9.

Where an oracle's gain comes from (exploiting only there, TAG elsewhere; TAG alone wins +22.6 at stations and -4.1 at mixed):

| | pots of two, postflop (L3's scope) | larger pots, postflop | all postflop | preflop only | everything |
|---|---|---|---|---|---|
| stations | +117 ± 7 | +274 ± 22 | +388 ± 28 | +10 ± 24 | +1,085 ± 65 |
| mixed | +83 ± 6 | +43 ± 5 | +141 ± 7 | -32 ± 15 | +404 ± 17 |

The whole is about three times the sum of its parts. Preflop play has to be chosen together with the later exploitation.

### What failed

- **A form the library lacks breaks it.** See recs and recmix above. At recs the exploiter's raw result in blocks of 50 hands was -327, -595, -496, -116, +199 and +140 (each ± 170 to 270). The gate only asks "blueprint or weak style", so a player who is neither passes as weak.
- **The first version hung on recs.** When two opponents' modelled hands always collide, the dealing loop never ended. Fixed with a cap of 200 tries.
- **A sensible player also costs it.** Against the arena's own `tag` bot, without the guard: -42.6 ± 13.0, exploiting 13% of decisions. The guard's final lines would have closed 1 of its 19 sessions, so the guard does not cure this. Not read again with the guard on.

**Which settings were chosen after which results**

Fixed before the first gated run (batch 3): 200 random styles, the best 6 in the rollouts, prior 50:50, the 0.95 line, 24 to 192 rollouts, sessions of 300 hands. The guard's three tests were coded before I saw recs and recmix. Its settings came later:

1. The blueprint plays the first 50 hands of a session. *Chosen after seeing that recs and recmix lost early. 50 is a compromise, not tuned. The final reading puts it in doubt: there the blueprint itself lost 355 ± 147 in those 50 hands at recs, so the early loss was not shown to come from exploiting.*
2. *Fit:* each opponent's actions are scored against the model's own forecast. Below -8 standard deviations, that opponent is no longer exploited this session. *Chosen on a development set* (arena bots, my random styles, stations, mixed, nits). The suggested line of -3 would have closed every mixed session.
3. *Value:* the luck-adjusted result of exploited hands is compared with what the rollouts promised. Below -2 standard deviations, with at least 10 hands, exploitation stops for the session. *Also from the development set.*
4. A test on the strength of shown hands told nothing apart and was dropped before the reading.

The rule was written down before recs and recmix were read again, on new deals and a new library, once. The value test closed 17 of the 22 sessions there, at hands 61 to 295. In 3 more only the fit test closed an opponent. Neither fired in the 43 sessions at stations, mixed and nits. It limits the damage and does not remove it: recmix is still -54.7 ± 40.5.

**The lead's runs with a general library** (soft thresholds on a hand's place among all hands on the board; same gate, no guard; `audit/x6/long-*.txt`): stations +833.0 ± 80.7, recs **+295.8 ± 63.0**, recmix **+251.6 ± 43.1**, mixed +155.2 ± 33.0, nits +103.8 ± 10.2, copies 0.0 in 13,668 hands. It wins less than my library where mine has the right form (mixed, nits) and wins where mine lost. So breadth of form is the work and the guard is the safety net.

**Adding the guard to a library of all three forms** (not built): give every type one function, "chance of fold, check, call, raise for this hand here". The gate, the fit score and the value test already need nothing else. Give each family a third of the prior mass, always keep the best two types of each family in the rollouts until one family leads by 20 to 1, and reset the fit and value lines on bots of a fourth form. Cost grows with the number of types (E: 3 to 4 times the learning step).

**Two warnings**

- My library draws its styles from ranges copied from the simulator's `wildcard` bots, which are **held out**. A promotable agent needs another generator, and results at that table would mean nothing with this one.
- These are seven-number bots. +850 says how soft the tables are. It is not a forecast for people or for good bots (U).

## 4. Cost, and cheaper evaluation

| | M |
|---|---|
| Decision time at full scale, one thread | median 0.28 s, p95 13.0 s, p99 32.5 s, worst 40.9 s. The tail is two-player turns (all 48 rivers) |
| Three or more players | median 1.37 s, p95 1.78 s |
| CPU a judged hand | S 2.25 s, S_pf 2.45 s, R+ against B0 0.145 s. S_off about 0.70 of S |
| Judged run | $11.18, 4.75 h on 64 cores, plus $6.7 to 9.9 of leaf tables for each blueprint |
| LBR6 against a searcher | 23 to 43 CPU-s a deal, 79% of it answering LBR6's range questions |
| My exploiter | 2 ms a decision with the style known, 8 to 15 ms when learning |
| Spread a deck of six hands, bb/100 | S - R+ 230, S_off - R+ 158, S_fix - S_off 159, S - B0 about 290 |

**Where the variance is** (M, judged rows): replaying each hand 6 times leaves 52,881 of 148,651 a deck. Of that, 36% is still luck inside the hand. So no control variate or decision-level estimate can save more than 1.57 times the hands. The hardest 1% of differing hands carry 22 to 50% of the sum of squares. Half of S's CPU goes on replaying the hands that differ.

**Cheapest ways to evaluate a searcher**

1. **Solve quality, not hands.** To catch a bad setting, compare the played row with a converged solve on real spots. Minutes on one core, no game noise. This would have caught the multiway defect and the river budget before the paid run (section 6).
2. **Decision-level estimate** (E, about 3 times cheaper than today): play S once, and at each of its decisions value the change of action by many cheap blueprint rollouts. No S replays (2 times) and less luck (up to 1.57 times). A two-player solve already holds the play of all 1,326 hands, so averaging over the hero's hand could save more (U).
3. **AIVAT in the arena**: 0.52 of the deals for a searcher, measured in the lab by the stats lane with no bias in 5 arms. It needs its own validation first.
4. **Exploiter readings are 89% of a searcher's gate CPU.** The stats lane prices stopping them early.

**Speedups, honest factors**

| Change | Factor | Status |
|---|---|---|
| DCFR+ with 32-bit floats | 1.23 turns, 1.20 rivers | M by the project, never adopted: its no-worse check costs over $100 as a match. As a solve-quality check it costs nothing |
| Warm starts | at most 1.12 | M |
| Vector form for three-way rivers (all hands updated each pass) | about 8 to 10 to reach 5% NashConv | M, my prototype: 4.8% at 1.05 s against 5.4% at 8.4 s (200 hands a seat); 3.9% at 6.0 s against 5.9% at 52.5 s (1,081 hands) |
| Same, for one hand's decision | none over S_fix | M: S_fix with 32,768 iterations does better in the same time. The vector form pays only when every hand's row is needed: ranges, LBR6's questions, decision-level evaluation |
| A lower cap on two-player turns | 3 at a cap of 20 | M by the project, but not free: solves stop on the 2% target after 55 to 60 iterations, so a lower cap plays a less solved strategy |

## 5. The next three things

First ranking, then the attack on it, then the revision.

**First ranking:** (A) an exploiting layer over every decision; (B) repair ranges and multiway budgets; (C) cheaper evaluation and solver speed.

**Attack on A**

- The wins depend on the form of the model. It won nothing at the first tables built by someone else, until the library was widened. A fourth form could do it again.
- It lost 42.6 ± 13.0 to a sensible rule player (arena `tag`) that is neither a blueprint nor weak.
- It adds nothing against strong opponents, where it switches itself off. A small script passes the bot-table board by hundreds of bb/100, so passing that board says little about strength. The other honest response is to change the gate.
- An opponent that plays badly for 50 hands and then changes is untested (U). The guard needed 61 to 295 hands to notice a misfit.
- It raises the variance: a standard deviation of 57 bb a hand at stations against 40 for the blueprint on the same deals.

**Attack on B**

- The river repair is small on average. It saves 0.36 bb a round, and rivers of three or more come 9 times per 100 hands at stations, 2.7 on average over the seven tables, 0.2 among copies. That is about +3, +1 and +0.1 bb/100 (E from M). The flop and turn come more often and are unmeasured.
- More iterations will not rescue the multiway turn. S solves it to the end of the hand with 33,984. The project's bench has it at 207% of the pot at 1M and needs about 275M for 5% (`phase8b/README.md:414`). The realistic choices are leaves at the river card (12% at 1M) or the blueprint. That NashConv is for whole ranges: what S_fix loses with the hand it holds is U.
- S_fix - S_off among copies is +0.5 ± 3.9, so a better multiway solver has little room there.
- Better ranges against weak bots still leave a best reply to a balanced opponent. L3 had good models in pots of two and gained 0.92.

**Revised.** Ranked by expected bb/100 per dollar and day. Start with number 2: its checks are nearly built and protect everything after them.

| # | Do | Expected, bb/100 | Effort | Kill test |
|---|---|---|---|---|
| 1 | **The exploiting layer, as its own agent with its own gate**, if winning at weak tables is a goal (the owner's call). A library of three forms from a generator that shares nothing with the held-out bots, the blueprint gate, the guard | +100 to +800 at weak tables its library covers, +50 to +300 at weak players of other forms, 0 against blueprints (E from M) | $0. The prototype, gate, guard and readings took about 65 minutes of this session. E: 3 to 6 times that in session time, plus 10 to 30 core-hours of matches | A fourth form of bot, written by someone who has not seen the library. Stop if the paired gain is not positive at 2.5 SE pooled, or any table is under -10 at 2 SE |
| 2 | **Solve-quality and range checks as a standing $0 gate for any searcher**, then repair what they show: river at 32,768 or more, turn leaves at the river card, a floor or population prior on opponents' ranges, limps read as limps | About +1 at the bot tables from the river alone (E from M). Ranges, flop and turn U. Stops paid runs of bad settings | $0. Both checks exist here. E: 2 to 4 hours of session time to cover flops and turns and wire the repairs | S_fix with 8 times the river iterations and a range floor against S_fix, at the lab's stations, fish247 and mixed tables (paired, SE about 3, E 15 to 30 core-hours, plus a lab file with leaf tables). If it is not ahead by 2 SE, leave larger pots to the blueprint |
| 3 | **Decision-level evaluation, plus DCFR+ in 32 bits** judged by solve quality | None directly. Searcher tests 2 to 4 times cheaper (E) | $0. A new estimator with its own validation. I have no basis for a time | On the lab file its estimate of S - R must agree with the known +13.44 ± 2.14 within 2 SE at a third of the CPU |

What changed after the attack: A keeps the first place on value but becomes a separate agent with a generator and a gate of its own, not an extension of L3 or of S. B lost its vector solver, which was in my first draft: I measured that S_fix with more iterations does better for the one hand being played.

**Stop doing:** extending L3 in its present scope; reading a flat S_fix in way B as "multiway search is worth nothing"; paying for a searcher run whose settings have no quality figure.

## 6. What I measured on the search itself

**A. River with three players: loss of the played strategy**

Loss of the whole river round against a best reply to a converged solve. Synthetic: 300 random hands a seat, 63 decision points, in a limped, a 3bb-raised and a 15bb-raised pot. Real: the lab blueprint among five stations, ranges as S reads them, S's own menu ladder (median 300 decision points, about 700 hands a seat). 15 spots, 6 hands each, mean pot 11.7 bb. A row the solve never met is played by the blueprint, as in `six.rs`.

| River play | Synthetic, % of the pot | Real, % of the pot | Real, bb a round | Seconds |
|---|---|---|---|---|
| Uniform random | 21.3, 15.7, 9.1 | | | |
| The lab blueprint's own | | 25.1 ± 5.7 | 2.56 ± 0.73 | 0 |
| **S, exact hands, 4,096** | 19.9, 13.7, 6.6 | **61.5 ± 17.4** | **3.61 ± 0.49** | 0.05 |
| **S_fix, 4,096** (way B's) | 8.5 ± 3.6, 7.6 ± 3.2, 1.2 ± 0.2 | **12.6 ± 5.3** | **0.61 ± 0.15** | 0.05 |
| **S_fix, 32,768** | 1.5 ± 0.5, 0.6 ± 0.2, 0.2 ± 0.1 | **3.6 ± 1.1** | **0.25 ± 0.07** | 0.4 |
| Vector form, 32 passes | 3.6, 1.3, 0.5 | | | 0.4 |
| Reference (512 passes; 128 on real spots) | 0.1, 0.0, 0.0 | 0.9 ± 0.2 | 0.06 ± 0.01 | 5 to 14 |

- S never met 57% of its rows in these trees. A first run on 18 spots, which played those rows at random instead, gave the same picture (63.0, 11.5 and 3.5%).
- Nearly all of S_fix's loss is after a bet. The played hand's own row is well trained (the lab counted 50 or more updates in 94% of them). Its opponents' answers are not.
- Among copies I have two spots only (a smoke run): the blueprint 15.7 ± 9.3% of the pot, S 82.8 ± 57.3, S_fix 9.4 ± 4.4 at 4,096, 5.6 ± 0.2 at 16,384, 4.7 ± 0.3 at 65,536. I stopped a longer run there, because such rivers come 0.2 times per 100 hands.
- The loss is against balanced opponents holding the ranges the blueprint reads, not against real stations. The real-spot reference has a NashConv of 5% of the pot.

**B. How S reads opponents** (lab file as reader, S's rules in pots of two and before the flop; the hero's live opponents at the start of each street)

Bits: the mean log2 of the real hand's weight against a uniform range (0 = as good as no information, negative = worse). A hand at weight zero counts as -10 bits. "Out of the solve": under 0.1% of the largest weight, which the solver drops. Streets: per 100 hands with the hero in, two players / more.

| Table | Out of the solve, pots of two, % (flop, turn, river) | Bits as S reads (flop, turn, river) | With 20% uniform mixed in | With 50% | Streets (flop, turn, river) |
|---|---|---|---|---|---|
| copies | 0, 0, 0.1 | +1.15, +1.47, +1.77 | +1.05, +1.34, +1.61 | +0.81, +1.04, +1.28 | 12.2/1.9, 7.2/0.6, 4.3/0.2 |
| nits | 1.8, 1.8, 8.4 | +0.95, +0.76, +0.07 | +1.03, +0.94, +0.65 | +0.84, +0.80, +0.65 | 10.1/1.1, 5.7/0.8, 3.8/0.5 |
| tags | 1.0, 2.4, 10.5 | +0.86, +0.54, **-0.21** | +0.97, +0.81, +0.51 | +0.82, +0.74, +0.59 | 10.6/1.5, 6.7/1.0, 4.3/0.6 |
| lags | 3.3, 9.6, 17.7 | -0.05, **-0.57, -1.20** | +0.45, +0.27, +0.06 | +0.50, +0.42, +0.32 | 9.6/2.9, 6.7/1.6, 4.4/0.8 |
| fish247 | 7.2, 14.8, 24.2 | **-0.80, -1.24, -1.72** | +0.01, -0.13, -0.29 | +0.21, +0.14, +0.06 | 9.1/13.6, 7.1/10.0, 5.7/6.7 |
| mixed | 7.8, 14.4, 23.0 | **-0.94, -1.32, -1.86** | +0.05, -0.05, -0.22 | +0.25, +0.21, +0.13 | 10.4/4.9, 7.3/2.1, 5.0/1.1 |
| stations | 9.3, 20.3, 31.2 | **-1.42, -1.87, -2.28** | -0.28, -0.40, -0.50 | +0.03, -0.02, -0.06 | 6.3/17.4, 6.1/12.5, 5.6/8.5 |
| maniacs | 11.9, 20.5, 24.7 | **-1.71, -2.13, -2.39** | -0.36, -0.43, -0.47 | +0.01, 0.00, -0.01 | 7.0/4.0, 3.7/0.6, 1.7/0.1 |

- The hands at weight zero (0.2 to 3.6%) do not drive this. A 1% uniform mix removes them, and stations, fish247, mixed and maniacs stay below zero on every street (stations -1.11, -1.43, -1.71).
- A 20% uniform mix improves the read at every bot table on every street and costs 0.10 to 0.16 bits among copies. What that is worth in bb/100 is U, and the project measured a floor's solve cost at 1.75 (turn) and 2.3 (river) times.
- At stations and maniacs even half uniform only gets back to no information. There, a read needs a model of the opponent.

**C. Cheapest sanity tests before any paid search run** (each $0, one core)

| Test | Time | Bar to propose | Would have caught |
|---|---|---|---|
| Loss of the played row against a converged solve on 20 or more real spots, for each street and pot size | 5 to 10 min a kind for rivers. A three-way turn has no cheap converged reference (U) | clearly under the blueprint's own loss on the same spots, and doubling the budget gains under 0.1 bb a round | S's multiway play, the 4,096 river |
| Share of played rows with under 50 regret updates (the counter exists: `row_updates`) | free with any match | under 10% | S: 94% of its multiway rows. S_fix passes with 6%, so this test alone misses the 4,096 river |
| Real hand's weight in the range, against uniform, at each tuning table | 15 s a table | better than uniform on every street | Section 6B |
| Share of all-ins by kind of decision, against the blueprint | free with any match | within 2 times | S all in at 25% of its multiway decisions |
| Searcher among copies, only the hands with a searched round of the kind changed | 3,000 deals, about 8 core-hours an arm | no loss at 2 SE | S's -391 a hundred such hands |

## 7. Not checked

- I did not run `Search6` itself: no lab file with leaf tables is on this machine. Everything about S's play comes from the project's records. The river and range checks call the same solver, menus, bucket keys and range code directly.
- My blueprint is a weak lab file. Range errors with R+ or R4 may be smaller (U), though the project measured 32 to 45% of real hands at weight 0 for the arena's `call` bot with its 64M lab file.
- The multiway flop and turn have no quality figure at S's budgets (U).
- The exploiter was not run at the held-out tables, against LBR6, or against opponents that change style.

## 8. Files (`audit/search/`)

- `exploit/` and `engine_copy/crates/search/examples/`: `exploit_bp.rs`, `vec_river.rs`, `river_spots.rs`, `range_miss.rs`.
- `batch*.sh` and `batch*.out`: the commands and raw outputs. `batch5.out` is the guard's development set, `batch6.out` its single final reading.
- `vardec.py`, `cost_reg.py`: the variance and CPU splits. `notes.txt`: working notes, with the guard's rule written before its reading.
