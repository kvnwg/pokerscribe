# S0.3: the spot bank grown and the three abstraction errors (stage 1 read 23 Dec 2026, $0)

**In plain words** (stage 1, 198 spots). Paused there on 23 Dec 2026 by Kevin's decision, stage 2
unread; how to go on: `../SPOT_BANK_PARKED.md`.

- On the turn and river, reading an opponent's odd bet size as a size the agent knows costs the
  most: **0.97 ± 0.26 bb/100**. Too few bet sizes of its own costs 0.50 ± 0.14, and grouping
  similar hands into buckets 0.38 ± 0.09.
- By the rule written down beforehand, **the first two are not separated** over all spots (0.47 ±
  0.24 apart, 1.9 standard errors; the bar is 2). Bet reading does lead on the river, in 3-bet pots
  and on decisions facing an odd size. Buckets are behind bet reading (2.1 standard errors) and not
  separated from the menu.
- Most of the bet reading's cost (0.75 of the 0.97) is one mistake: **a bet that isn't all in is
  read as an all-in**, because all in is the only size the menu has left at that point. In one spot
  a bet of 1 bb into a 135 bb pot is read as a 49 bb all-in.
- Nearly all of the cost comes from the two tables with a bot of odd sizes (the minimum-raise bot
  and the random one).
- All three are small: together under 2 bb/100, on the 82% of turn and river decisions measured.
  The flop, the play before it and multiway turns are not measured here.
- **For the next paid training run**: don't buy more buckets for the turn and river, and don't
  train to repair bet reading before trying the free repairs (a reading rule for this case, or
  solving the real size at play time).

Pre-registered in `PREREG.md` (committed at cf19d8f, before any error of the sample was
measured). Everything ran in one container (4 cores, 15 GB); no cloud spend.

## What was measured

Three abstractions of the six-max blueprints after the flop, each as the EV loss at the
decision of a "student" solve that changes that one abstraction from the reference, everything
else held fixed (`ROADMAP.md`, S0.3; `PREREG.md`, section 7; `engine/crates/bank/src/errors.rs`):

- **Card buckets**: the hands of both players tied by their k200 bucket (Route L's tables, byte
  for byte) at every decision of the current street; later rounds exact.
- **Bet menu**: the street solved with `six-lean` at every decision, exact hands.
- **Off-tree translation**: where the hero faces a bet off `six-lean`, the hand solved again with
  the bet replaced by the menu size(s) the blueprint reads it as, the answer moved back to the
  real bet; Route L's reading rule (`never-all-in+near-all-in`) and Mark 3's.

Each is scored against the bank's reference for the spot (exact `subgame` on two-player turns
and rivers, the multiway solver on three-way rivers, rich menus), which states its own teacher
error and value drift: a loss under the larger of the teacher error and twice the drift is "not
resolved".

The spots: a lab blueprint of Route L's game (six-lean, merged limps, 100bb, lab buckets: Route
L's files are not reachable here) played the training set's bots in S0's five lineups, 200,000
hands each; one in ten of its turn and river decisions became candidates, and every decision was
counted by stratum (street, players, pot type before the flop, on or off the menu). The lab file
only decides which spots and which ranges; the errors use Route L's own tables, menu and reading
rules.

## Results, stage 1 (198 spots, ended 23 Dec, 14:38 UTC)

Files: `results-stage1.jsonl` (every spot), `summary-stage1.txt` (every stratum),
`groups-stage1.md` (the decision rule by group), `remarks-stage1.md` (by table, bet faced and
reading).

**The totals** (bb/100 of the stand-in's hands, mean ± SE; translation by Route L's rule, Mark 3's
0.98 ± 0.26). "Resolved" is the spots whose loss is over their own floor, with the share of the
total they carry:

| Error | bb/100 | Resolved spots | Share of the total they carry |
| --- | ---: | ---: | ---: |
| Off-tree translation | 0.97 ± 0.26 | 34 of 98 | 95% |
| Bet menu | 0.50 ± 0.14 | 30 of 198 | 75% |
| Card buckets | 0.38 ± 0.09 | 49 of 198 | 63% |

Paired: translation minus menu +0.47 ± 0.24 (z 1.9), translation minus buckets +0.58 ± 0.28 (z
2.1), buckets minus menu -0.12 ± 0.16. **By the rule: translation and the bet menu are not
separated; card buckets are behind translation.**

**Where** (Route L's rule; every group and Mark 3's in `groups-stage1.md`):

| Group | Spots | Card buckets | Bet menu | Translation | By the rule |
| --- | ---: | ---: | ---: | ---: | --- |
| turn (two players) | 36 | 0.22 ± 0.08 | 0.30 ± 0.06 | 0.39 ± 0.19 | not separated |
| river | 162 | 0.17 ± 0.02 | 0.20 ± 0.13 | 0.57 ± 0.18 | **translation dominates** |
| river, two players | 132 | 0.14 ± 0.02 | 0.05 ± 0.01 | 0.38 ± 0.11 | **translation dominates** |
| river, three players | 30 | 0.02 ± 0.00 | 0.15 ± 0.12 | 0.19 ± 0.14 | not separated |
| limped pots | 66 | 0.09 ± 0.02 | 0.20 ± 0.13 | 0.18 ± 0.13 | not separated |
| raised pots | 66 | 0.18 ± 0.08 | 0.17 ± 0.04 | 0.13 ± 0.06 | not separated |
| 3-bet pots | 66 | 0.11 ± 0.02 | 0.13 ± 0.04 | 0.66 ± 0.22 | **translation dominates** |
| facing no bet, or one on the menu | 99 | 0.20 ± 0.03 | 0.12 ± 0.03 | | not separated |
| facing a bet off the menu | 99 | 0.18 ± 0.08 | 0.38 ± 0.14 | 0.97 ± 0.26 | **translation dominates** |

The groups overlap and there are thirteen of them at 2 SE each, so one false "dominates" among them
would not be surprising. Stage 2's new spots would test the three (`PREREG.md`, section 15).

**By stratum**, only three means are resolved (mean minus 2 SE over the floor): translation in
3-bet pots, off the menu, on the river (1.03 ± 0.24% of the pot) and the turn (1.10 ± 0.47%), and
the menu on the turn in raised pots, off the menu (0.53 ± 0.12%). Every other stratum's mean is
**not resolved**: in particular no error on a three-way river, whose floors are 4% to 32% of the pot.

**Remarks, found after the reading** (no part of the rule; not tested yet, stage 2's new spots
would):

- **Who sits at the table decides the translation error.** The table with the random bot gives 0.52
  of the 0.97, the one with the minimum-raise bot 0.42; the three others under 0.03
  together, though 31 of the 98 off-menu spots are theirs.
- **Most of it is a bet read as an all-in that isn't one**: 14 of the 98 spots, 0.75 ± 0.27
  of the 0.97.
  There the all-in is the menu's only size (half the pot is already more than the stack, or the
  menu allows only an all-in raise), so both rules read any bet as the all-in: Route L's
  `never-all-in` applies only "where the menu has another raise" (`table_play.rs`, `ReadRules`).
  Examples, with the pot after the bet: a bet of 1 bb (pot 136) read as 49 bb; one of 4.4 bb (pot
  116) read as 49 bb; a raise to 22 bb (pot 46) read as 94 bb.
- **Bets under a quarter of the pot carry 0.61 ± 0.22** (46 spots): 0.44 of it in 7 of those
  all-in readings, the rest in tiny bets read as the menu's smallest size.
- **No choice between the menu's sizes repairs it**: the better of the two neighbours in each spot
  would still lose 0.96, and in most spots there is only one (71 of 98).
- **A few spots weigh a lot**: the five largest are 58% of translation's total and 52% of the
  menu's. One three-way limped river (a 130 bb pot) is 0.13 of each, so the menu's lead over
  buckets rests on it.

## What it implies for the next paid training run

1. **Not more card buckets for the turn and river.** They cost the least here, and least of all in
   three-way river pots (0.02, unresolved), where trade-off T1 (one-opponent buckets in multiway
   pots) was feared. T1 on multiway turns and on the flop stays unknown.
2. **Not a training run to repair bet reading, yet.** Its cost is concentrated in one case, and
   two repairs need no training: a reading rule for bets that aren't all in where the all-in is
   the menu's only size, and a search that puts the real size in its tree. Both can be tried at $0
   on these same spots, then at lab scale. If neither holds, the next training's menu could keep
   one small size beside the all-in at those points.
3. **If sizes are bought for the turn and river, the turn first** (0.30 ± 0.06, against 0.05 ± 0.01
   on two-player rivers).
4. **None of the three is large.** The sum is 1.85 bb/100, a loss against a balanced opponent at
   these decisions; an opponent who aims at the hole could win more. What this study doesn't cover
   (before the flop, the flop, multiway turns) may matter more: S0 found three quarters of
   LBR6-wide-T's gain from off-menu sizes before the flop (`runs/s0/menu_error.md`).

## What the figures cover, and don't

- **Measured**: two-player turns that started with two, two- and three-player rivers: 82% of the
  stand-in's turn and river decisions, against the training set's five tables only.
- **Not measured**: multiway turns (15.4%), turns that started with three or more and are now
  two-player (1.3%, weighted as if like the others), rivers with four or more (0.9%), the flop and
  everything before it.
- **Stand-in ranges**: a lab blueprint of Route L's game chose the spots and the ranges.
- **Lower bounds**: buckets only on the current street, translation with the real pot, the menu
  against a finite rich menu (`PREREG.md`, section 10).
- **Caps** (amendment 1): 19 of the 36 turn references stopped at 2,000 iterations (their teacher
  error is still at most 0.24% of the pot), and all 30 three-way rivers at 32M.
- One off-menu spot of the 99 has no translation figure (a two-player river that only the multiway
  solver could solve); its stratum's mean is over the other 21.

## What the real files would add, sized for Kevin (not launched)

The real blueprint (Mark 3's 4,096M file, S1b's base candidate, or Route L's) would replace the
stand-in's spots and ranges; the abstractions measured are the real ones already.

- **Would it change the answer?** For translation, probably not: it follows the bets the bots make,
  not the agent's ranges. It could change the order of buckets and the menu, which stage 1 can't
  separate anyway; at stage 1's figures that needs about 1,500 spots.
- **Work, from stage 1's seconds**: about 0.8 core-hours a turn spot, 0.025 a two-player river,
  0.17 a three-way river. The harvests take minutes.

| Size | Core-hours | On a 64-core Spot machine (about $1.54/h all in, plus $0.60 to start) | Proposed cap |
| --- | ---: | --- | ---: |
| 198 spots (stage 1's) | about 37 | about 2 h (the longest turn spots set it), about $3.70 | $5 |
| 492 spots (stage 2's) | about 92 | about 3 h, about $5 | $8 |
| 2,000 spots | about 375 | about 9 h, about $14 | $20, with an independent review first |

A turn spot held up to 6 GB here, so 128 GB takes about 20 at a time on 3 cores each. The hours
assume one core there is worth one here (not measured; 30% either way) and 70% of the
machine in use, as here. The pipeline would be new, so a dry run comes first.

- **Recommendation**: don't buy it now. Finishing stage 2 is free and may answer the open part
  (translation against the menu); the real file is worth its price only if the next training run's choice comes
  down to buckets against sizes on the turn and river, and then the 2,000-spot size is the one that
  can decide.

## Changes from the pre-registration

All but amendment 3 made before any error of the sample was read (only seconds and iteration
counts had been looked at), and recorded in the pre-registration or the commits:

- **Amendment 1** (`PREREG.md`, section 13, commit 0774760): turn references stop at 2,000
  iterations (was 20,000) and three-way rivers at 32M (was 128M). Stage 1's first hour showed
  full-range turns running for hours a spot. Each spot still states its exact teacher error, so
  the caps can only leave more spots unresolved, never fake a resolution. One spot measured
  before it with a reference past the new caps was measured again under them.
- **Reading the candidates** (commit 8adb376): the first launch ran out of memory (three
  processes each holding all 1.2 GB of candidates); the reader now keeps each stratum's first
  spots in the order as it streams. Checked: the pilot's spot list came out byte for byte the
  same.
- **Shards**: the turn strata run in two shards of 2 threads, like the rivers (amendment 1); the
  merge runs fill any failed spot's place. Every solve gives the same answer on any number of
  threads, so the figures don't depend on the split.
- **Seen early, first run**: at 23:36 UTC on 18 Dec, checking the turn shards' logs (which print
  each spot's losses as it ends), I saw the lines of six turn spots before the stage ended. That
  run is set aside (amendment 2); nothing in the design was changed after it.
- **Amendment 2** (`PREREG.md`, section 14): the seed clash with S0.4; the block moved to
  1,316,401 to 1,316,440 and the training, the harvests and stage 1 ran again on it.

- **Amendment 3** (`PREREG.md`, section 15): written after stage 1 was read and before any figure of
  stage 2: stage 2's reading, its new spots alone beside it, eight shares instead of two.

## How stage 1 ran

The first run's seeds clashed with S0.4's (`PREREG.md`, section 14): everything it produced is in
`set_aside/`, never read again. The lab training, the harvests and stage 1 ran again on 1,316,401
to 1,316,407.

**A gap**: stage 1 started on 22 Dec at 18:32 UTC, and the container was suspended about three
minutes later (last spot written 18:35:28; booted again 23 Dec, 03:12). Five of the 198 spots were
done. Cause: the session waited on a scheduled message with no background task open. The candidates,
the lab file and the tables were checked (line counts, sha256s) and the five spots kept; the
missing spots were started at 03:12 with the same command and seeds, which skips the spots done.
Each spot is solved on its own and none was cut short into a result, so the gap costs time, not
figures. It ended at **14:38 UTC on 23 Dec**: 11 h 26 min from the restart, no further gap (a
heartbeat every minute), no failed spot.

## Stage 2, stopped unread

It started on 23 Dec at 14:40 UTC and was stopped at 16:02 when Kevin paused the spot bank, with 60
of its 294 new spots measured (`parked/results-stage2-part.jsonl`: 47 two-player rivers, 9 three-way, 4 turns) and no
figure of theirs read. `run.sh unpark` puts the candidates and the finished spots back, and `stage 2`
goes on from them; checked on 23 Dec: the same 492 spots in the same order, the 258 done skipped.

## Reproduce

`run.sh` in this directory: `tables`, `train`, `harvest`, `pilot`, `stage N`, `summary N` (which
also writes `groups-stageN.md`); `python3 remarks.py results-stageN.jsonl` the remarks.
`results-stageN.jsonl` holds every spot's measurement (`bank::errors::SpotErrors`), `summary-stageN.txt`
and `.json` the summary, `stageN.log` the run's log; `harvest/` the five harvests' counts by
stratum; `set_aside/pilot/times.txt` the first pilot's seconds.
