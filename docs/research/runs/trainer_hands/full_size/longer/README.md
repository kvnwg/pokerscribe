# Going on after 1.6 billion rounds: the lab ($0, 25 December 2026)

What `../LONGER.md` builds on. **Written before any file was read** (the first legs were training, 05:50 UTC).

## The questions

The full-size training ends after about 1.6 billion rounds, with discounts (early rounds count less) made for that length. If it goes on to 4.8 billion:

1. **Room.** Its regrets are whole numbers that stop at a largest value, 21.5 million big blinds at 100 units a big blind. Can it go on at 25 units, which leaves four times the room, and lose nothing?
2. **Discounts.** Is it as good as a training planned for 4.8 billion from the start, whose discounts would end at 1.3 billion rounds, not at 0.45?

## The trainings

`lab.sh`, `read.sh`, `read.py`. Three players, today's tree, all 200 card groups, 128 hands a deal, one thread each, two seeds. The table is small (5.4 million situations), so it gets as far as a full-size file does with six players: `../../RESULTS.md` used it for the same reason. 27 million
rounds stand for 4.8 billion, 9 million for 1.6.

| Name | Up to 9 million rounds | From there to 27 million |
| --- | --- | --- |
| `planned` | Discounts for 27 million: they end at 7.3 | |
| `same` | Discounts for 9 million: they end at 2.4 | Goes on as it is |
| `quarter` | The same checkpoint as `same` | At 25 units a big blind, the floor still 3.1 million big blinds below zero |
| `again` | The same checkpoint | At 25 units, and discounts start again until 13.1 million rounds. The first 9 million then weigh as much as in `planned` |

**Changed at 06:20 UTC, with no file read yet: `again` isn't trained, and three other trainings are.** The toy game had just shown (last table below) that the floor costs strength once the largest regrets grow past it. The floor is the value that no regret falls below, 3.1 million
big blinds below zero. In the lab the largest regrets are a twentieth of that, so the trainings above can't see it. In the full-size run they were expected to pass it (4.5 to 9 million at the end of the first run, 9 to 17 after this one). So the same is asked with a floor as close as that: 90,000
big blinds, about half of the largest regret after 9 million rounds.

| Name | Up to 9 million rounds | From there to 27 million |
| --- | --- | --- |
| `low` | As `same`, with the floor at 90,000 | |
| `kept` | The checkpoint of `low` | At 25 units, the floor stays at 90,000 |
| `lowered` | The checkpoint of `low` | At 25 units, the floor goes down out of reach (3.1 million) |

**Added at 07:25 UTC, after `low` and `short` were read:** the running full-size training turned out to have far smaller regrets (2.5% of the top after 409 million rounds, not 10% or more). Its floor will be 2 to 2.6 times as far down as the largest regret when it ends, and 0.9 to 1.3 times after this run, not a half. So `near`, two more
trainings of 9 million rounds with the floor at 190,000, 1.1 times the largest regret, says what a floor costs that is as near as that. It has no rule and changes nothing in the kit.

Files at 9, 13.5, 18, 22.5 and 27 million rounds: one, two, three and four hours of the real run.

**The reading** is the audit's exact evaluator with two sets of card tables (`../../programs/two_tables.patch`): every file alone among two strangers and one stranger among two of it, the same deals for all. The stranger sorts cards by strength alone, on tables of its own.
Direct matches between our own files are reported beside it and decide nothing.

## The rule

The measure is **what the last doubling brings**: `quarter` after 27 million rounds against `quarter` after 13.5 million, the mean of the two trainings. Call it D. Three players' bb/100 aren't six players', so a loss is judged by this and not by itself.

1. **25 units lose nothing** if `quarter` isn't behind `same` by more than a quarter of D, and not by 2.5 errors.
2. **Going on is as good as planning it** if `quarter` isn't behind `planned` by more than a quarter of D, and not by 2.5 errors.
3. **Discounts don't start again in the kit**: the simpler way. `again` was meant to ask, and the toy game sees no gain.
4. **The kit lowers the floor** (added at 06:20 UTC, before any file was read) unless `lowered` is behind `kept` after 27 million rounds by 2.5 errors. What the floor has cost by then is `kept` against `quarter`, what lowering it leaves of that is `lowered` against `quarter`, and what the first run's own
   file loses is `low` against `short` after 9 million.

5. **The attacker** (added at 07:33 UTC, before it played any of these files). Another session found that fcpa6 wins far more from a file that was trained on: +18.0 ± 1.2 after 1.5 million further rounds, +9.6 ± 1.2 after 4.5 million (`claude/trainer-average-1`, `trainer_hands/train_on/README.md`).
   That way isn't ours: it scaled old numbers by 14 and let the old average count a thousandth, and ours keeps both. Its author expects no harm here. That is a guess, so it's asked: fcpa6 plays two copies of each file at three players, 300,000 deals a file, the same deals for all (`attack.sh`, `attack.py`, seed 1,317,831).
   - A. Files that went on (`quarter` and `lowered` after 27 million, together) against `planned` after 27 million: what going on itself does.
   - B. The same files against `short` after 9 million, the file before: what the exam would see.
   - C. `quarter` after 13.5 million against `short` after 9: the other session's harm was largest soon after going on, and the run may stop after an hour.

   Each is **a price** if fcpa6 wins more by 2.5 errors, **no price** if it doesn't and the difference plus 2.5 errors is also under 2 bb/100 (the owner's line), and **not known** otherwise. A price or a not known goes to the owner with its size. If only C has one, a run that stops after its first hour sends no file to the exam.

If 1 or 2 fails, that goes to the owner with its size, before anything else.

**6. Is a match beside R4 blind?** (Added at 08:28 UTC, before `old` was trained.) The first run's files gained nothing visible beside R4 after 818 million rounds. R4 sorts cards as they do. Perhaps strangers would still see a gain. So the files that went on, after 9 to 27 million rounds, also play two of `old` on the same deals: a
   file of our old trainer (one hand a deal) with the same card groups and R4's 3 rounds a situation, seed 1,317,829 (`lab.sh old`, `BESIDE=old read.sh`, `blind.py`). The share is what the training brings from 9 to 27 million rounds beside `old`, over what it brings among strangers.
   - **0.75 or more:** such a match sees it, so the curve beside R4 counts in full.
   - **Under 0.5:** it hides half or more, and that curve says little.
   - In between, it counts for half.

**What it can't show:** six players, 62 threads, the bigger tree, or regrets that really come near the largest value (here they reach about 1% of it). Two trainings a way are few.

Seeds: trainings 1,317,827 and 1,317,828, the stranger's 1,317,829, its card tables 1,317,830, the matches 1,317,832, the attacker's 1,317,831 (`docs/research/seeds.json`, "many-cores").

## Read: rules 1, 2 and 4 (09:23 UTC)

400,000 deals a file, all on the same deals, the mean of the two trainings (`read.py`):

| | bb/100 | The two trainings | The rule |
| --- | --- | --- | --- |
| D: `quarter` after 27 million rounds against 13.5 | +0.606 ± 0.022 | | A quarter of it is 0.15 |
| **1.** `quarter` against `same` | **+0.005 ± 0.019** | -0.03, +0.04 | **Holds: 25 units lose nothing** |
| **2.** `quarter` against `planned` | **-0.025 ± 0.023** | -0.03, -0.02 | **Holds: going on is as good as planning it** |
| **4.** `lowered` against `kept` | **+0.224 ± 0.020** | +0.22, +0.23 | **The kit lowers the floor** |
| What a near floor costs: `low` against `short`, after 9 million | -0.327 ± 0.027 | -0.34, -0.32 | |
| The same after 27 million: `kept` against `quarter` | -0.327 ± 0.024 | -0.33, -0.33 | It doesn't fade |
| What is left if it goes down after 9 million: `lowered` against `quarter` | -0.102 ± 0.023 | -0.11, -0.10 | Two thirds are won back |

Each file among the strangers, over a stranger's own result: `short` after 9 million -0.34, `quarter` after 13.5 +0.22, and after 27 million `planned` +0.85, `quarter` +0.83, `same` +0.82, `lowered` +0.73, `kept` +0.50 (all ± 0.05, on the same deals). 7% of `low`'s regrets sat at the floor in the end.

## Read: rule 5, the attacker (11:13 UTC): no price

What fcpa6 wins, bb/100, three players, 300,000 deals a file, the same deals for all (`attack.py`):

| File | Million rounds | Training 1 | Training 2 |
| --- | --- | --- | --- |
| `short` | 9 | +68.22 ± 1.13 | +70.39 ± 1.14 |
| `quarter` | 13.5 | +69.46 ± 1.14 | +69.22 ± 1.14 |
| `lowered` | 27 | +67.10 ± 1.14 | +68.01 ± 1.15 |
| `quarter` | 27 | +68.29 ± 1.15 | +70.27 ± 1.14 |
| `planned` | 27 | +69.48 ± 1.15 | +72.15 ± 1.14 |

| fcpa6 wins more from | bb/100 | The two trainings | The rule |
| --- | --- | --- | --- |
| **A.** files that went on than from one planned that long | **-2.40 ± 0.73** | -1.78, -3.01 | **No price** |
| **B.** files that went on than from the file before | **-0.89 ± 0.74** | -0.53, -1.26 | **No price** |
| **C.** a file soon after going on than from the file before | **+0.03 ± 0.66** | +1.24, -1.17 | **No price** |

A says that fcpa6 even wins less from files that went on. Don't build on that: the errors are those of the deals, and with two trainings a way their luck isn't in them. The other session's harm (+9.6 and +18.0) isn't seen here at any point. So it came from its way of going on.

Not read yet: question 6 and the curve over the hours. They stopped to leave the machine to another test.

## The toy game (measured)

Two-player Leduc, where the distance to perfect play can be computed (NashConv, 0 is perfect). 16 seeds a way, one thread, the same plan as above (`engine/crates/cfr/examples/going_on.rs`):

| Rounds in all | A third of them alone | Planned that long | Went on | At a quarter of the units | And discounts again to 48.5% | To 70% | To the end |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 300,000 | 0.0860 | 0.0563 ± 0.0005 | -0.0014 ± 0.0006 | -0.0015 ± 0.0009 | -0.0012 ± 0.0007 | -0.0006 ± 0.0009 | +0.0004 ± 0.0008 |
| 1.2 million | 0.0505 | 0.0317 ± 0.0003 | -0.0003 ± 0.0004 | -0.0003 ± 0.0004 | -0.0004 ± 0.0004 | +0.0008 ± 0.0005 | +0.0014 ± 0.0005 |
| 4.8 million | 0.0282 | 0.0174 ± 0.0002 | -0.0003 ± 0.0002 | -0.0003 ± 0.0002 | -0.0003 ± 0.0002 | +0.0005 ± 0.0002 | +0.0005 ± 0.0002 |

The last five columns are the distance to the one planned that long, seed by seed: below zero is better. **Going on is as good as planning it, and a quarter of the units costs nothing.** Discounts that run much longer are worse here.

**The floor, in the same toy game** (`engine/crates/cfr/examples/floor.rs`, 16 seeds a way, 1.2 million rounds, measured). The floor is given as a share of the largest regret at the end, and the table shows how much further from perfect play a training ends than one without a floor (0.0230 ± 0.0004):

| Floor, as a share of the largest regret | All the way | For the first third only, then none |
| --- | --- | --- |
| 10 times | -0.0004 ± 0.0005 | -0.0003 ± 0.0005 |
| 3 times | -0.0004 ± 0.0005 | +0.0006 ± 0.0007 |
| The same | **+0.0023 ± 0.0005** | +0.0005 ± 0.0005 |
| Half | **+0.0043 ± 0.0004** | +0.0009 ± 0.0005 |
| A quarter | **+0.0065 ± 0.0006** | +0.0020 ± 0.0006 |

**A floor three times as far down as the largest regret costs nothing. One at a quarter of it makes play 28% worse here, about what 0.7 of a doubling of the training is worth, and that doesn't fade with length** (20% at 300,000 rounds). Lowering it after a third of the training mends most of it. The full-size
run's old floor stood at 1.9 times its largest regret when that run ended (measured), and would be at 0.6 to 1.0 times after this one.
