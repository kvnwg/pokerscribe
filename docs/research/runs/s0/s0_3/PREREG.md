# S0.3: the spot bank grown and the three abstraction errors, pre-registered (18 Dec 2026)

Brief (the manager session): find which of the blueprint's three abstractions costs the most,
so the next paid training run spends where it matters: card buckets, the bet menu, or off-tree
translation. `ROADMAP.md`, S0.3, is the spec. $0: everything runs in this container; a paid part
is sized and written down for Kevin, never launched. Written and committed before any error of
the sample is measured. What ran before it: the lab file's training, the five harvests (the
sampling frame: they count decisions by stratum and measure no error), and the timing pilot on
its own seeds (section 9: its seconds were read, never its errors).

## 1. The question, and what it feeds

The six-max blueprints (Mark 3, Route L) abstract three things after the flop:

- **Card buckets**: k200 (200 buckets a street, from equity against one opponent, used in
  multiway pots too: trade-off T1). Measured: the same spot solved with the hands tied by
  their k200 bucket in the current round, scored in the exact game.
- **Bet menu**: `six-lean` after the flop (heads-up a first bet of 0.5, 1 or 1.5 pots or all
  in, a raise of 0.75 pots or all in, then all in; multiway 0.66 pots or all in, then all in).
  Measured: the spot solved with that menu at every decision of both players, against the rich
  reference menu.
- **Off-tree translation**: a bet or raise off the menu is read as a menu size by the
  pseudo-harmonic mapping (Mark 3: over the menu's raises, all in among them; Route L:
  `never-all-in+near-all-in`). Measured: where the hero faces a bet off the menu, its answer
  from a solve with the bet replaced by the size the blueprint reads it as, translated back to
  the real bet, against a solve with the real size.

Each is an EV loss at the decision (`ROADMAP.md`, S0.3: best action value minus the expected
value of the student's play, in big blinds and as a share of the pot, against the reference's
values), holding everything else fixed. The answer says which abstraction to widen in the next
paid training run (more or better buckets, a wider menu, or better translation and search), with
where it bites: street, players in the pot, pot type, on or off the menu.

## 2. The agent the spots come from

Mark 3's and Route L's files are in the project's cloud storage, not here, and no k200 blueprint
can be trained here (six-lean at k200 needs about 35 GB; this container has 15 GB). The stand-in
is a lab file of **Route L's game**: `six_max_lab train --menu spec:limp=merged --stages
1000000,4000000,16000000 --threads 3 --seed 1300831` (six-lean, merged limps, 100 big blinds, the
lab's coarse buckets: the 169 starting hands, then the hand's category, 9 a street), 16M
iterations, 1,265 s.

| File | sha256 |
| --- | --- |
| `strategy-16000000.bps` | `82e562fdd2df493cb9c4593f6e1357cd5e78041dcdd536d36355424b5cbf3928` |
| `lab.json` | `342434526b42f5b2ad542cfffcff3deea155629e5bc0a08f3a3a785b6d669a5a` |

What the stand-in decides, and what it doesn't:

- It decides **which spots are drawn and the ranges there**: how often each kind of decision
  comes up and what every seat holds (Bayes' rule over each player's own strategy, the bank's
  harvest). Its ranges are the lab's, not Route L's: coarse buckets play wider and more alike.
- It does **not** decide the errors. Every student solve uses Route L's own abstractions: the
  k200 tables, byte-identical to Route L's (built here with `abstraction-build build --buckets
  200`; flop `668e7275...`, turn `5fca9a89...`, river `2f5dad0a...`, the sha256s in
  `route_l/route-l.json`), the `six-lean` menu, and both reading rules. The lab file's own
  strategy plays no part in any error.

So the measure is Route L's abstraction errors on the spots and ranges a lab blueprint of its
game meets against the training set. Section 10 says when the real files could change it.

## 3. Where the spots come from: the harvest (already run, the sampling frame)

`bank harvest` (`engine/crates/bank/src/harvest.rs`) seats the stand-in among the training set's
bots only (ROADMAP 2.6: the arena's `random`, `minraise`, `raise`, `mixed`, `tag`), in S0's five
lineups (`runs/s0/spot_bank.md`), taking every seat in turn, 200,000 hands each:

| Lineup | Seed | Turn and river decisions | Kept |
| --- | ---: | ---: | ---: |
| tag, mixed, tag, mixed, random | 1,300,832 | 26,216 | 2,183 |
| mixed x 5 | 1,300,833 | 47,825 | 3,215 |
| tag, mixed, raise, tag, mixed | 1,300,834 | 14,974 | 1,295 |
| tag, mixed, minraise, tag, mixed | 1,300,835 | 21,311 | 2,018 |
| tag x 5 | 1,300,836 | 27,197 | 2,672 |

`--uniform 10` keeps one in ten of all the stand-in's turn and river decisions that a reference
can solve, whatever the agent did there (the bank's earlier harvests kept only known mistakes).
`--strata` counts every turn and river decision by stratum (section 4), solvable or not, for the
frequency weights. Never a development or sealed opponent, never a held-out table. Candidates are
not committed (1.2 GB); the strata files are (`harvest/`), and `run.sh` makes the candidates again.

## 4. The strata

A decision's stratum (`bank::errors::Attributes::stratum`): street (turn, river), players in the
hand at the decision, pot type before the flop (`limped`: no raise, `raised`: one, `3bet`: two or
more), and status: `on` when the hero faces no bet, or a bet within the reading's tolerance (1% of
the pot after calling, `search::street::tolerance`) of a `six-lean` size where it was made, all in
included; `off` otherwise. Status is read on the real state: holding everything else fixed, the
abstract pot is the real one.

**Measured (18 strata):** two-player turns (that started heads-up) and rivers, three-way rivers,
each by pot type and status. They hold 82.3% of the stand-in's turn and river decisions.

**Not measured, with their share:** multiway turns (15.5%: no reference with a small enough
teacher error, `runs/phase8b/turn_rate.md`: T3 about 6% of the pot), turns that started with
three or more and are now heads-up (1.3%), rivers with four or more players (0.9%). The flop and
preflop are outside S0.3's references entirely; S0's menu work found three quarters of
LBR6-wide-T's gain from sizes off the menu before the flop (`runs/s0/menu_error.md`), so this
study says nothing about translation there.

Frequencies (all five lineups, a hundred hands of the stand-in; `harvest/*.strata.json`):

| Stratum | a 100 hands | Stratum | a 100 hands | Stratum | a 100 hands |
| --- | ---: | --- | ---: | --- | ---: |
| t2-limped-on | 1.972 | r2-limped-on | 1.260 | r3-limped-on | 0.285 |
| t2-limped-off | 0.439 | r2-limped-off | 0.194 | r3-limped-off | 0.100 |
| t2-raised-on | 2.101 | r2-raised-on | 1.301 | r3-raised-on | 0.184 |
| t2-raised-off | 0.928 | r2-raised-off | 0.461 | r3-raised-off | 0.060 |
| t2-3bet-on | 0.857 | r2-3bet-on | 0.422 | r3-3bet-on | 0.058 |
| t2-3bet-off | 0.481 | r2-3bet-off | 0.356 | r3-3bet-off | 0.040 |

(The t2 figures count every turn decision with two players now, the 1.3% that started three-way
included; the bb/100 weights use them as they are, which treats those like the measured ones.)

## 5. The sample

One order over every candidate of the five harvests: a hash of each id with seed 1,300,837
(`bank::sample::by_seed`, the bank's key). Each stratum takes its first `per[stratum]` candidates
in that order that measure; a spot whose measurement fails is reported and the next takes its
place (`bank::sample::walk_order`). Because the harvests kept one in ten of every lineup's
decisions alike, each stratum's sample is uniform over the five lineups' decisions together.
Stages grow the quotas (section 9); a stage's spots stay in the next, its order unchanged.

## 6. The references (teacher error stated per spot)

The bank's references (`bank::reference`), as S0 built them, with `six-lean`'s sizes at the
decision added (`reference::solve_with`) so that each menu size is valued as itself:

| Kind | Solver | Menu | Precision | Teacher error |
| --- | --- | --- | --- | --- |
| two-player river | `subgame` DCFR | `RIVER_2P` (0.25 to 2 pots, all in; raises 0.5, 0.75, 1, all in; 0.75, all in; all in) and, at the decision, 0.33 to 2 pots of `DECISION_SIZES` and six-lean's | exploitability 5e-5 of the start pot, then halvings until the values settle (`loss_precision` 0.1% of the pot), at most 20,000 iterations | exact NashConv over the pot at the decision |
| two-player turn | `subgame` DCFR, every river card | `TURN_2P` then `RIVER_AFTER_TURN_2P`, the same additions | 1e-3, the same staging | exact NashConv |
| three-way river | `search::multi` (linear MCCFR, batch 1,024, seed 1) | `RIVER_MULTI` (R1), the same additions | NashConv 0.4% of the pot, stages 4M to 128M iterations | its NashConv |

Each also states its **value drift**: the chance-weighted mean largest change of an action's
value between its last two stages, the bank's error bar on any EV loss. A spot's **floor** is the
larger of its teacher error and twice its drift (`SpotErrors::floor`).

## 7. The three measurements, exactly (`bank::errors`)

Each **student** solves the same spot as the reference with one abstraction changed: the same
start (the street's start for two players, with the street's earlier actions frozen as played;
the decision for three), the same ranges, the same solver and settings, the reference's own
iteration count `N`. It is scored at `N / 2` and `N`: its EV loss at the decision is its play
(average strategy; current strategy where the hero alone still acts) valued by the reference's
action values, against the best of them (`bank::evloss::loss`); `change`, the difference between
the two, is its own convergence bar. A student's raise valued by the reference only at a size
further than the tolerance is read at the nearest and its chance reported (`mapped`).

1. **Card buckets** (`bucket`). Two players: the reference's tree and menu, with each player's
   hands tied by their k200 bucket on the decision's board at every decision of the current
   street (both players; `subgame::Ties`: the tied hands share regrets and predictions, a mean
   weighted by range weight, which is CFR on the bucketed information sets); later rounds exact.
   Three-way: the multiway solver with bucket keys at the root's round (`RootKeys::Bucket`,
   `BucketHands` over the k200 tables). The blueprint's later-round buckets are not applied
   (S0.3 asks for the current round; T7 is search's own later-round question).
2. **Bet menu** (`menu`). The spot solved with `six-lean` (`TableMenus`) at every decision of the
   street and of the river after a turn, both players, exact hands. Earlier actions on the street
   stay as played, off the menu or not.
3. **Off-tree translation** (`translation`), on `off` spots only. For each rule the menu raises
   the faced bet is read as, with their chances (`errors::reading`, `TableBlueprint::read` on the
   real state). Each such size is solved once: the hand with the faced bet replaced by it, the
   later actions of the street made legal again, the reference's rich menu, exact hands, the same
   ranges. The hero's answer there is moved to the real bet (`translate_action`: fold, check and
   call as they are, all in as all in, a raise as the same share of the pot after calling) and
   scored against the reference with the real bet; the rule's loss is its reading's mixture of
   the sizes' losses. Both rules from the same solves: `mark3` and `route-l`. Also reported: the
   smaller of the two sizes' losses (`translation-best`), what any reading between them could do.

Also from the reference alone, no solve, for comparison with S0 and S1b.0 (decision-local
bounds): the best play tied by bucket at the decision (`bucket_bound`), and the menu's gap at
the decision (`menu_bound`).

**Checks before any reading** (`engine/crates/bank/tests/errors.rs`, `engine/crates/subgame/tests/ties.rs`):
ties of one hand leave a solve as it was, bit for bit, river and turn, one thread and several;
tied hands play alike at tied decisions; a student that ties nothing is the reference (its loss
the reference's own to 2e-5 of the pot); facing an all-in, where the answer ends the hand, the
tied student's loss is the decision-local bound (within 2% two-player, 10% three-way, measured
0%), so the tie's weights are right; facing an all-in the menu student is the reference; the
readings of 0.75 pots, 2 pots, a committing bet and all in by both rules; an answer moved to the
real bet by its share of the pot.

## 8. What is reported, and the decision rule

By stratum: each error's mean over spots, as a share of the pot and in big blinds, with its SE
(spread over the root of the count); how many spots resolve it (loss over the spot's floor); the
floor's mean; the students' mean `change`; the decision-local bounds. **Not resolved**: a spot
whose loss is under its floor; a stratum's mean is resolved when its mean minus 2 SE is over its
floor's mean. Unresolved spots are kept in the means as measured (dropping them would bias the
means up).

**Weights.** A stratum's bb/100 is its decisions a hundred hands (section 4) times its mean loss
in big blinds a decision; totals add the strata (SEs in quadrature: strata are sampled apart).
Translation counts only in `off` strata (every `off` spot faces a bet off the menu), bucket and
menu in all.

**Paired comparisons** (the same spots): bucket minus menu on every spot; each translation rule
minus bucket and minus menu on `off` spots, and in strata where one is not measured its own mean
counts (`errors::PAIRS`, `totals`). **Decision rule**: an error **dominates** where its total
bb/100 exceeds each other's by more than 2 SE of the paired difference; otherwise the leaders are
**not separated** and both are named. The same rule by stratum group (turn and river; two and
three players; pot type; on and off) says where. The primary reading uses Route L's rule
(`translation-route-l`); Mark 3's is reported beside it.

## 9. Compute, stages and caps

The timing pilot (its own seeds: harvest 1,300,838, 40,000 hands of the first lineup; order
1,300,839; `pilot/times.txt`, seconds only, its spots never in the sample, its errors never
read): eleven spots measured by the time
this was written (the pilot stops when stage 1 starts), on 2 threads a process, two processes:

| Kind | Spots | Seconds a spot | Threads | Core-minutes a spot |
| --- | ---: | --- | ---: | --- |
| two-player river | 7 | 0.1 to 256 (limped pots the slowest) | 1 (`subgame` rivers run on one) | 0 to 4.3 |
| three-way river | 2 | 11 and 803 (the second at the 128M cap) | 2 | 0.4 and 27 |
| two-player turn | 3 | 0.5, 31 and 1,698 (a limped pot, 1,128 hands against 927, off the menu) | 2 | 0 to 57 |

The slow turn spot's parts: the reference 422 s (884 iterations), the bucket student 369 s,
the menu student 229 s, the translation's two sizes 678 s. A student costs about what the
reference does, the menu one less (fewer sizes). Turn spots cost about ten times river spots;
2,000 spots at the stages' mix below would take about 270 core-hours, about 67 hours of this
container: they do not fit here (section 10 sizes them as a paid run).

Quotas by stratum (every pot type and status alike within a kind), each stage's spots kept
in the next:

| Stage | t2 (6 strata) | r2 (6 strata) | r3 (6 strata) | Spots | Estimate |
| --- | ---: | ---: | ---: | ---: | --- |
| 1 | 6 | 22 | 5 | 198 | about 27 core-hours, 7 hours here |
| 2 | 15 | 55 | 12 | 492 | about 39 more core-hours, 10 hours here |

(Estimates from the pilot: a turn spot 25 core-minutes on average, a two-player river 3, a
three-way river 10.) More rivers than turns: a river spot costs a tenth of a turn spot, so the
rivers buy precision cheaply; the turn strata carry two thirds of the weight, and their few
spots are the main limit on the totals' SEs (section 10). Stage 2 runs if stage 1 ends with
time left in this session; anything past it is the paid run's (section 10 of the README).

**How a stage runs**: one process for the turn strata (2 threads), and the river strata in two
shards of one thread each (`--shard 0/2`, `1/2`), merged by a run without a shard that measures
only what takes a failed spot's place (`bank::sample`); every solve gives the same answer on any
number of threads, so the figures don't depend on the split. Each stage's results are committed
when it ends. No spot is skipped for its cost: a cap on seconds would favour narrow ranges.
**Stopping**: if the session must stop inside a stage, the spots measured so far are committed
and summarized as a partial stage, said so, and each stratum's count stated; nothing is chosen
by its figures.

## 10. Trade-offs and coverage (quality safeguard 1, though nothing here is paid)

Each choice that saves time at a possible cost to the answer, with its direction where known:

1. **The stand-in's ranges, not Route L's** (section 2). Unknown size and direction: coarse lab
   buckets play wider, more alike ranges, which may make card buckets look cheaper or dearer.
   Measured by the real-file version (README, "What the real files would add").
2. **Coverage**: multiway turns (15.5% of the turn and river decisions), turns that started
   three-way (1.3%), rivers with four or more (0.9%), and the flop and preflop are not measured.
   The translation error before the flop, where S0 found most of LBR6-wide-T's gain, is outside
   this study entirely. Unknown cost, not detected by any figure here; stated beside every
   conclusion.
3. **Buckets in the current round only**: the river's k200 buckets after a turn decision are not
   applied, so the turn's bucket error is understated (the spec's definition; T7).
4. **Translation with the real pot**: a real blueprint's abstract pot drifts from the real one
   after earlier translations; this holds the pot fixed, so it understates translation where
   off-menu bets come earlier in the hand.
5. **The reference menus are finite**: the menu error is measured against the bank's rich
   menus, not every size, so it is a lower bound.
6. **Students at the reference's iterations**: a student that has not converged carries extra
   loss; `change` and the reference's own loss (the same `N` on the exact game) are reported
   beside each error so it can be read.
7. **Few turn spots** (6, then 15 a stratum): the turn strata's means have wide SEs; the totals
   say how wide, and "not separated" is the answer where they are.

Coverage of the opponents: the five lineups of the training set's bots, which bet sizes off
`six-lean` often (the `off` strata), on every street; no development or sealed opponent.

## 11. Seeds (superseded by section 14: the block moved to 1,316,401 to 1,316,440)

`docs/research/seeds.json`, `s0-3-abstraction-errors`, 1,300,831 to 1,300,850: training 1,300,831;
harvests 1,300,832 to 1,300,836; the order 1,300,837; the pilot 1,300,838 (harvest) and 1,300,839
(order); 1,300,840 to 1,300,850 held. `python tools/seeds.py check 1300831 1300850 --use
s0-3-abstraction-errors` passes. The multiway solver's own seed is the bank's (1, fixed).

## 12. Reproduce

`run.sh` (this directory): the k200 tables, the lab file, the harvests, each stage's run and
summary. Each stage commits `results-stageN.jsonl` (every spot's `SpotErrors`), the summary
(`summary-stageN.txt`, `.json`) and its log; the solved spots with their references are kept
compressed where they fit (section 9).

## 13. Amendment 1 (18 Dec 2026, 21:05 UTC, before any error was read)

Stage 1's first hour showed the pilot's times were too low for the widest spots: a two-player
turn reference with full ranges (about 1,100 hands each, limped pots) can run to the bank's cap
of 20,000 iterations, several hours a spot before its three or four students, and a three-way
river at 128M iterations on one thread took over an hour. At that rate stage 1 alone would take
days. Only the seconds and iteration counts of stage 1's spots were looked at (`times.py`); no
loss of any spot has been read.

- **Turn references stop at 2,000 iterations** (`bank errors --turn-max-iterations 2000`; was
  20,000). DCFR on a turn subgame at 2,000 iterations is near its end for these menus (the pilot's
  limped turn settled at 884). The teacher error stays the exact NashConv of what was solved, so
  a spot where the cap binds states a larger floor, and its errors are read against it as
  before: the cap can only move spots from resolved to not resolved, never fake a resolution.
- **Three-way references stop at 32M iterations** (`--multi-stages 4000000,8000000,16000000,
  32000000`; was up to 128M). The same reasoning: their NashConv and drift are stated per spot.
  (S0's three-way references were mostly unsettled at 128M already: `runs/s0/menu_error.md`.)
- Two-player rivers unchanged. Students run the reference's own iteration count, as before.
- Spots of stage 1 measured before this with a reference past the new caps (one, a two-player
  river solved by the multiway solver at 128M) are measured again under them; the others are
  unchanged by the caps (their references stopped earlier), so they are kept.
- The turn strata run in two shards of 2 threads, like the rivers (`run.sh`), so the four cores
  stay busy; the figures don't depend on the split.
- Trade-off added to section 10: larger floors on the widest turns and on three-way rivers, so
  fewer of their errors resolve. Cost to the answer: none hidden (each spot states its floor);
  fewer resolved spots in exactly the strata that weigh most.

## 14. Amendment 2 (22 Dec 2026, before anything ran on the new seeds): the seed clash

**The clash.** This study's block, 1,300,831 to 1,300,850 (registered 18 Dec), overlaps
`s0-4-keep-or-revert`, 1,300,831 to 1,300,860, which S0.4 registered the same day and merged
first (#289). Both used 1,300,831 to 1,300,836: S0.4 for its small-game blueprints, this study
for the lab stand-in's training (1,300,831) and the five harvests (1,300,832 to 1,300,836). The
registry's tests found it once both entries met on this branch (six failures on #292); the
manager assigned the fresh block 1,316,401 to 1,316,440 (19 Dec). The tests are unchanged: the
fix is the new block.

**Set aside.** Every result produced on the old seeds is set aside, never read again or pooled:
the lab file trained on 1,300,831, the five harvests and their counts by stratum (section 4's
frequencies), the timing pilot (its spots came from the old lab file), and stage 1 as far as it
had run (about 110 river and 9 turn spots, never summarized; six turn spots' log lines were seen,
README, "Changes"). Their files are kept in `set_aside/` as the record, outside every reading.
What stays: the design (strata, quotas, references, the three measurements, the rule), the
pilot's seconds as the reason for amendment 1's caps and the stage quotas (design choices, not
results), and amendment 1 itself.

**The new seed map** (`docs/research/seeds.json`, `s0-3-abstraction-errors`, milestone `later`,
where the block lies): training 1,316,401; harvests 1,316,402 to 1,316,406 (one a lineup, in
section 3's order); the sample's order 1,316,407; 1,316,408 to 1,316,440 held (a pilot, if one
were run again, 1,316,408 and 1,316,409). `python tools/seeds.py check 1316401 1316440 --use
s0-3-abstraction-errors` passes.

**What runs again**, in one chain with nothing else changed (`run.sh train`, `harvest`,
`stage 1`, `summary 1`): the lab stand-in trained on the new seed (same game, stages and
threads), the five harvests (the frequencies of section 4 come from them now: the summary's
weights read their `harvest/L?.strata.json`), and stage 1 under amendment 1's caps. The k200
tables are Route L's, byte for byte, and are not seeded.

The rerun's lab file (22 Dec, 18:07 to 18:30 UTC): `strategy-16000000.bps` sha256
`b67ae0f152c2d56087b31c2212b08d25b8680f4c440ed9900d9870aa98ac3b21`, `lab.json`
`990a8b3d9ede18f2cf4afd359edfc8bef5aa9b6d0eefc4db33bc8fd490984f1d`; the five harvests in
`harvest/` (counts by stratum and logs); stage 1 started at 18:32 UTC.

## 15. Amendment 3 (23 Dec 2026, after stage 1 was read, before stage 2 ran)

Stage 1 ended on 23 Dec at 14:38 UTC with its 198 spots and was read by section 8's rule: over
all strata, translation and the bet menu are not separated. Stage 2 is section 9's, unchanged:
the same quotas (492 spots), order, seeds, caps, program and measurements; stage 1's spots stay in
it. Written down now, because stage 1's result is known:

- **The reading** is section 8's rule on all 492 spots, and it replaces stage 1's. Beside it, the
  same rule on the **294 new spots alone**: they were in no figure seen so far, so they say
  whether what stage 1 showed repeats.
- **What stage 1 said that the new spots test**: translation dominates on the river, in 3-bet
  pots and on decisions facing a bet off the menu (`groups-stage1.md`). Any other pattern found in
  stage 1's spots is a remark until the new spots show it too.
- **Two looks**: the rule at 2 SE is read twice on overlapping spots, and by thirteen groups that
  overlap, so the chance of a false "dominates" somewhere is above a single reading's 2 to 3%.
  It decides where to look next, not a promotion.
- **How it runs**: eight shares of each kind instead of two, taken in turn by the same number of
  processes (stage 1's last three hours waited for one half of the turns). The figures don't
  depend on the split.
- **Remarks from stage 1's spots, for the new spots to test** (added 23 Dec, about 15:00 UTC, with
  stage 2 running and none of its figures read; `remarks.py`, `remarks-stage1.md`): (a) nearly all
  of translation's bb/100 comes from the two tables with a bot of odd bet sizes (`random`,
  `minraise`: 0.94 of 0.97), next to none from the three without; (b) more than half of it comes
  from bets under a quarter of the pot (0.61 of 0.97); (c) most of it comes from bets that aren't
  all in but are read as the all-in, the menu's only size at that point (14 of 98 spots, 0.75 of
  0.97; added about 15:20 UTC, stage 2 still unread). Each repeats if the new spots alone put
  more than half of translation's bb/100 in that part. None is part of the decision rule.
- **Stopped** (23 Dec, 16:02 UTC): Kevin paused the spot bank with 60 of the 294 new spots measured.
  Section 9 would summarize them as a partial stage; they are left unread instead (`parked/`), so
  this section's reading still holds for whoever ends the stage. The choice was made without
  seeing a figure of theirs.
