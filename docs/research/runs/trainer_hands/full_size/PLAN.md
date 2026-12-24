# One full-size file: the bigger tree, 128 hands a deal (cap $6)

**Not launched. Only worth launching if two free tests pass**, both on 24 December 2026: the bigger tree at 60 card groups, six pairs of trainings (`../pairs/README.md`, part B), and with it the older rules of `../../big_tree/PLAN.md` on #302's files (part A) and the three-player table
(`../PLAN.md`). **The three-player table: read, the lead lasts** (128 hands +3.83 ± 0.05 ahead of today's trainer after 90 minutes, and more than 4 times less computing for the same strength;
`../RESULTS.md`). **The bigger tree: RESULT open.** A draft, not yet reviewed by a fresh session.

## What the money buys

**More wins against weaker players, not strength against strong ones.** The tree is `six-mwi`: today's tree, plus limps from every seat, a pot-size raise in pots of three or more, and raises that grow
with the limpers. The bigger tree's first plan (`../../big_tree/PLAN.md`) was stopped because today's trainer learns this tree too slowly: 5 hours, $9.70. The new trainer with 128 hands a deal should give it
more training in an hour and a half.

| Against R4, today's best (estimated) | This file | Why |
| --- | --- | --- |
| Strong files | -0.2 to +0.2, less what limps cost (L4096: -0.25 ± 0.12, measured) | `length.py` |
| The exam's weak tables | +1.4 to +3.3 | Limps gave L4096 +3.33 ± 0.15. The two raises may cost up to 1.9 of it |
| fcpa6 wins more than from R+ (limit 10, error included) | About +1 to +5 | The lab. L4096 had +8.04 ± 1.51 and was refused |

**Chance that the exam adopts it: 0.5 to 0.8**, the first plan's figure (a judgement; `../../big_tree/chances.py`: 0.90 to 1.00 if the two raises work at full size as in the lab, 0.25 if they don't).

## How long: 90 minutes, files at 15, 30, 60 and 90

`python3 length.py`, estimated. The range is how much better the trainer is than today's: 3.5 to 7 times less computing.

| Minutes | Training a situation, against R4's | Against L4096's | Among strong files, against R4, by training alone |
| --- | --- | --- | --- |
| 30 | 0.25 to 0.49 | 0.6 to 1.2 | -1.18 to -0.44 |
| 60 | 0.49 to 0.99 | 1.2 to 2.5 | -0.44 to 0.00 |
| **90** | **0.74 to 1.48** | **1.8 to 3.7** | **-0.16 to +0.16** |
| 150 | 1.24 to 2.47 | 3.1 to 6.2 | +0.09 to +0.30 |

- **To be ahead of R4 at the weak tables** L4096's training is enough: 24 to 49 minutes. It won 3.33 there with 0.4 times R4's training a situation.
- **To be at most 0.75 behind R4 among strong files,** the same training is enough too (L4096 was 0.25 behind). 90 minutes leave a margin in case the trainer is only half as good as I think.
- The last 30 minutes should add 0.16 to 0.28 for $0.78. That is far above the project's line of 0.025 a dollar, and so would 60 more be. They don't fit the money below.

**It stops early if it is clearly behind.** At a third (30 minutes) if it is more than 2.0 bb/100 behind R4, at two thirds if more than 1.25, each by 2.5 errors (both seatings, 2 million deals each, error about 0.15).
What is left of the training should add 0.6 to 1.0 after a third and 0.15 to 0.3 after two thirds, and the exam allows 0.75. R4 sorts cards as this file does, so this look is a check for something
broken, never a proof of strength. Stopping at a third costs about $2.26 in all.

## The run

| | |
| --- | --- |
| Machine | c4a-highcpu-64, Spot, 520 GB of disk, $1.56 an hour. 64 of the project's 72 cores |
| Training | From nothing, one seed (1,317,451), 64 threads, 128 hands a deal, 200 card groups. Discounts in 40 steps over the first 27% of the rounds expected |
| Speed | 155,000 rounds a second expected (estimated: this trainer's speed on 4 threads against today's, and the bigger tree's 0.71). It is read over the first 12 minutes. Under 78,000 the job stops |
| Memory | 99 GB reserved for the numbers, as with today's trainer: 128 hands need no more. In use much less, since only situations that play reaches are touched. The machine has 134.8 GB |
| Time | 163 minutes: 15 to build, 6 for the speed, 90 of training, 8 for the two looks, 5 of checkpoints, 14 for four files, 10 of matches, 15 of uploads |
| **Price** | **about $4.24. Cap $6**: room for one Spot stop at its worst ($1.17) and for the last upload |
| The exam after it | `../../exam/next/`, ready for this file: about $3.25, cap $4. BR6 in this tree is part of it already, reported only |

**Both together: about $7.50 expected, caps $10.** To keep both caps within $8, train 60 minutes: about $3.40, cap $4.50, and the exam's cap at $3.50. That gives up 0.16 to 0.28 bb/100 and the room for a Spot stop in the exam.

## The four safeguards

**1. Trade-offs.** Those of the bigger tree's plan stand (`../../big_tree/PLAN.md`: the two extra raises, one raise size in the attacker, merged limped pots, 200 groups, one seed). New here:

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| A trainer that has never made a file for real use | **Unknown at this length.** All hands at a quarter of R+'s computing were 0.5 behind R+ (measured). Attackers have only seen short trainings: fcpa6 +0.85 ± 1.28 more from 128 hands than from today's trainer | The two free tests, the looks, then the exam's strangers and attackers |
| 128 hands, not 32 or all | 32 and 128 are level at six players. 128 is 1.3 ahead of all at four, 0.5 at six | The lab, done |
| 90 minutes, not 150 | 0.15 to 0.25 (estimated) | The curve of the four files |
| Numbers that could be cut off at their largest value | None expected: about 20% of it at R4's length on today's tree, less here (estimated from `../../fast_trainer/full_size/ceiling/`) | Counted in every file, `result` prints it |

**2. The free check:** the bigger tree's test, at 60 card groups because 200 don't fit in a free machine's memory (`../pairs/README.md`), with six players and every kind of table the exam uses (`../pairs/run.sh`): strangers, the exam's three weak kinds on tuning seeds, the
seven old tuning tables, bets off the menu, fcpa6, and the share of decisions off its tree. **RESULT: open.**

**3. Coverage:** the job itself only meets R4. Bets off the menu and weak players are met in the free check and in the exam. No strong file anywhere here limps, and no real people play.

**4. The independent review** isn't required below $10 for this run alone. With the exam it comes to $10 in caps, so I advise one, on this page and `tools/hands_file/`.

Seeds 1,317,441 to 1,317,460 (`docs/research/seeds.json`, "hands-file"). The held-out tables and LBR6-wide-H are never used.
