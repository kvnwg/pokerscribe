# One full-size file: the bigger tree, 128 hands a deal (second start, cap $6.15)

**All three free tests have passed, so the answer is: train.** The owner said yes on 24 December 2026, 23:35 UTC. **The first start stopped itself on 25 December after 12 minutes and $0.84: 37,329 rounds a second instead of 155,000** (`RESULTS.md`). **The kit for the second start is built** (what changed: the next table). The speed test on 64 real cores has passed (`../../many_cores/RESULTS.md`). The little that the repair costs in a short training fades in a longer one, by the rule fixed beforehand and narrowly (0.10 ± 0.06 left, the line was 0.12; `../../many_cores/README.md`). **Launched on 25 December 2026, 05:25 UTC, from commit `d5c49f3a`** (all 12 checks green, the same tree as #387 but for #388's pages). The three tests, all of that day: **B**, the bigger tree at 60 card groups, six pairs of trainings (`../pairs/README.md`); **A**, the older rules of
`../../big_tree/PLAN.md` on #302's files; **C**, the bigger tree still ahead at the weak kinds with the safer council on both files (`../pairs/COUNCIL.md`). **B holds** (read once, 21:42 UTC). **A holds by its rules as written**, with a loss against Route L's tree that a finer test sees. **C holds** (read once, 22:29 UTC): +3.03 ± 0.45 at the three weak kinds with the council on both files, ahead in all six pairs. So the other purchase below isn't needed. The three-player table is read, and the lead lasts: 128 hands are +3.83 ± 0.05 ahead of today's trainer after 90 minutes, and need more than 4 times
less computing for the same strength (`../RESULTS.md`).

Reviewed by a fresh session (`REVIEW.md`). What came of each finding is at the end.

## The second start: what changed

| | First start | Second start |
| --- | --- | --- |
| How the threads share rows | One copy of each, a lock around it | Each thread has its own copies of the 250 to 350 busiest and merges them every 64, 16 or 8 rounds, whichever the speed test says, and the locks are patient. No update is lost (`../../many_cores/README.md`) |
| Threads | 64 | What the speed test says, 32 to 64. The matches still use all cores |
| Memory | Touched as the training gets there | Written before the first round, if the speed test says that it is faster |
| The speed that the discounts count with | 155,000 | What the speed test says |
| The stop at minute 12 | 40,000 | **78,000**, as after the second file. A slower run would end there anyway, $1.84 later |
| Name and cap | `hands-file-1`, $7 | `hands-file-2`, **$6.15**. With the $0.84 spent, that is the owner's $7. Settings files and a results folder of its own, so the old name and cap can't come back |

**The speed test has passed (25 December 2026, `../../many_cores/RESULTS.md`), and its four numbers are in, written by `prepare.py numbers`:** 62 threads that merge every 64 rounds, the memory written first, 230,000 rounds a second for the discounts. The 62 threads themselves did 224,600. So two hours give about 1.6 billion rounds in place of 1.1 billion, as much as 174 minutes at the planned speed: 1.0 to 1.85 times R4's training a situation in place of 0.7 to 1.3 (estimated, `length.py`). Lengths, matches, looks, seeds, price and the way to the exam are unchanged.

**Regrets near their largest value:** the review expected 14 to 27% of it after 90 minutes at the planned speed. By the growth measured in `../../fast_trainer/full_size/ceiling/` (1.5 times for a doubling) that is about 21 to 42% at the end of this run. Every file counts them, and `result` prints it.

## What the money buys

**More wins against weaker players, not strength against strong ones.** The tree is `six-mwi`: today's tree, plus limps from every seat, a pot-size raise in pots of three or more, and raises that grow
with the limpers. The bigger tree's first plan (`../../big_tree/PLAN.md`) was stopped because today's trainer learns this tree too slowly: 5 hours, $9.70. The new trainer with 128 hands a deal needs two.

| Against R4, today's best (estimated) | This file | Why |
| --- | --- | --- |
| Strong files | -0.2 to +0.1 by its training, less what limps cost (L4096: -0.25 ± 0.12, measured) | `length.py` |
| **The outside bot alone** | **Probably about 1 behind** | L4096, the other file with limps, was 1.41 behind R4 there (measured) |
| The exam's weak tables | +1.4 to +3.3 | Limps gave L4096 +3.33 ± 0.15. The two raises may cost up to 1.9 of it. The six pairs: +1.85 ± 0.30 over today's tree (measured, 60 groups) |
| fcpa6 wins more than from R+ (limit 10, error included) | About +1 to +5 | The lab. L4096 had +8.04 ± 1.51 and was refused. Better in the six pairs: 2.84 ± 0.50 less than from today's tree (measured, 60 groups). The guess stays |
| Bots that always raise the pot | **Nobody knows: it is the luck of the training.** Six pairs with this trainer: +33 ± 23, from 64 behind to 99 ahead (measured). Before: 29.6 behind and 64.3 ahead, one training each | Not part of the exam. For the owner to see |

## How long: 120 minutes, files at 30, 60, 90 and 120

`python3 length.py`, estimated. The range is how much less computing 128 hands need than today's trainer: 2.5 to 4.5 times. (Two minutes into a training it is 7, but the lead shrinks with length.)

| Minutes | Training a situation, against R4's | Against L4096's | Among strong files, against R4, by training alone |
| --- | --- | --- | --- |
| 30 | 0.18 to 0.32 | 0.4 to 0.8 | -1.72 to -0.87 |
| 60 | 0.35 to 0.64 | 0.9 to 1.6 | -0.75 to -0.25 |
| 90 | 0.53 to 0.95 | 1.3 to 2.4 | -0.38 to -0.02 |
| **120** | **0.71 to 1.27** | **1.8 to 3.2** | **-0.19 to +0.10** |
| 150 | 0.88 to 1.59 | 2.2 to 4.0 | -0.06 to +0.18 |

**How far behind may it be? The exam's limit is 0.75, but that is the lower end of its error.** With the exam's own reader (the review's sums, 3,000 made-up exams a cell):

| The file is weaker than the lab says by | 0 | 0.2 | 0.4 | 0.6 | 0.8 |
| --- | --- | --- | --- | --- | --- |
| Adopted, if the two raises work as in the lab | 1.00 | 0.98 | 0.75 | 0.22 | 0.02 |
| Adopted, if they bring half of it | 0.91 | 0.73 | 0.25 | 0.02 | 0.00 |

So L4096's training is not enough, as an earlier version of this page said. The review weighed the cases, with training as in my range (0.55, 0.8 or 0.95 of R4's after 90 minutes) and a loss among strong files that
nobody has seen yet of 0, 0.3 or 0.5:

| Minutes | Price, training only | Chance of adoption: no hidden loss, 0.3, 0.5 | On average | Training and exam, for each file adopted |
| --- | --- | --- | --- | --- |
| 60 | $3.44 | 0.78, 0.43, 0.13 | 0.45 | $15.00 |
| 90 | $4.26 | 0.81, 0.62, 0.29 | 0.57 | $13.10 |
| **120** | **$5.08** | 0.82, 0.69, 0.40 | **0.63** | **$13.00** |
| 150 | $5.91 | 0.81, 0.72, 0.47 | 0.67 | $13.50 |

**120 minutes are the best buy**, though 90 to 150 are nearly level. The weights are a judgement: trust the steps between the rows, not the chances themselves.

## If the machine is slower than planned

**Rounds decide the strength, not minutes. So the speed matters far more than the length:** $6.15 leaves only 145 minutes of training at the very most, against 120 planned. All estimated (`python3 length.py`, last table).

| Rounds a second | Minutes | Rounds | Price | Training a situation, R4's = 1 | As good as this many minutes in the table above | Chance of adoption, on average | Training and exam, for each file adopted |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 80,000 | 120 | 576M | $5.08 | 0.36 to 0.66 | 62 | 0.46 | $18 |
| | 130 | 624M | $5.36 | 0.40 to 0.71 | 67 | 0.48 | $18 |
| 100,000 | 120 | 720M | $5.08 | 0.46 to 0.82 | 77 | 0.52 | $16 |
| | 130 | 780M | $5.36 | 0.49 to 0.89 | 84 | 0.55 | $16 |
| 125,000 | 120 | 900M | $5.08 | 0.57 to 1.03 | 97 | 0.58 | $14 |
| | 130 | 975M | $5.36 | 0.62 to 1.11 | 105 | 0.60 | $14 |
| 150,000 | 120 | 1,080M | $5.08 | 0.68 to 1.23 | 116 | 0.62 | $13 |
| | 130 | 1,170M | $5.36 | 0.74 to 1.33 | 126 | 0.64 | $13 |

**Which length?** The last uploads have their own 30 minutes in every row. What a longer training takes away is the room for a Spot stop, which loses 6 to 8 minutes if the machine still saves, and up to 40 if it doesn't.

| Minutes of training | 107 | 120 | **130** | 137 | 145 |
| --- | --- | --- | --- | --- | --- |
| Minutes that may be lost before the longest file is | 40 | 26 | **15** | 8 | 0 |

- **130 minutes are the most I would take, at every speed:** 8% more rounds than 120 for $0.28, about 0.02 more chance, and room for a stop that saves. One of ten paid runs so far had a stop.
- **The kit still says 120.** The gain is small and the owner's yes was for 120. It is one line (`minutes` in `tools/hands_file/make_config.py`, for example 32.5, 65, 97.5, 130).
- **At 80,000 to 100,000 the file is worth about what the 60 to 80 minutes above were:** even odds, a fifth to a third more money for each file adopted. The exam's rule for a file 0.6 or more behind R4 (below) would then come into play more often, and saves the exam's $3.30.
- The chances are for the file alone, by the review's weights, read off between its rows. Trust the steps, not the numbers themselves. With the council on top the exam asks a second question that isn't in here.

## The other purchase: the same job on today's tree

| | The bigger tree | Today's tree |
| --- | --- | --- |
| Training, the whole run, price | 120 minutes, 196, **$5.08** (cap $6.15) | 107 minutes (R4's time with today's trainer), 160, **$4.16** (cap $6) |
| Gain over R4 | None among strong files. +1.4 to +3.3 at the weak tables, and in the lab the council takes none of it away (part C: +3.03 ± 0.45 with it, +1.81 ± 0.09 without) | Among strong files **+0.3 to +0.4** by the range of 2.5 to 4.5. +0.4 to +0.8 if the lab's lead is carried on instead, but endless training is worth only about +0.6 to +1.0 |
| Chance that the exam adopts it | 0.63 | **0.1 to 0.3** by the range, 0.7 if the gain is +0.55 (by the strong question alone, its error 0.16 in each of the two tests) |

All estimated (`length.py`, last lines). **So today's tree is a smaller and less certain gain than "about +0.5" sounds:** the review's range for the trainer lowers it. The kit would differ in one word, `TREE = "today"` in `prepare.py` (lengths, stops and seeds 1,317,441 to 1,317,449 are
there), and in the settings file: a run name of its own, `CHECKPOINT_GB` 35.3, `ARTIFACTS_GB` 30, a smaller disk, `BUDGET_USD` 6.

## When it stops by itself

| When | It stops if | Costs about |
| --- | --- | --- |
| Minute 12 of the training | Under 78,000 rounds a second | $1.27 at most. The first start ended here, for $0.84 |
| After the second file | Under 78,000 rounds a second between the first two files | $3.11 |
| After the first file | It is clearly more than 2.0 bb/100 behind R4 (both seatings, 2 million deals each, error about 0.15) | $2.02 |
| After the second file | It is clearly more than 1.25 behind | $3.11 |

**The third and fourth length are set again after the second file**, from the clock between the first two: so a slow start costs the longest file nothing. Only the clock is used for it, never a result. A stop
is a normal end: the machine deletes itself and nothing starts again. R4 sorts cards as this file does, so the looks are a check for something broken, never a proof of strength.

**If the longest file reads 0.6 or more behind R4, there is no exam before the owner has seen that figure** (`LAUNCH.md`, step 6; `result` says it).

## The run

| | |
| --- | --- |
| Machine | c4a-highcpu-64, Spot, 500 GB of disk, $1.56 an hour. 64 of the project's 72 cores |
| Training | From nothing, one seed (1,317,451, the first start's: it made no file), up to 64 threads, 128 hands a deal, 200 card groups. Discounts in 40 steps over the first 27% of the rounds expected |
| Speed | The speed test's. 155,000 rounds a second until then (estimated: this trainer's speed on 4 threads against today's, and the bigger tree's 0.71. The first start showed how far such an estimate can be off) |
| Memory | 99 GB reserved for the numbers, as with today's trainer. The machine has 134.8 GB. In use less at first (the first start: 22 GB after 12 minutes, measured), or about 101 GB from the start if the memory is written first |
| Can the reservation fail, as it did on the free machines? | **No, by arithmetic.** Linux refuses a single request larger than the machine's memory. The arrays come in pieces that double: for 8.25 billion slots the largest is 34.4 GB (4.3 billion slots of 8 bytes), and all pieces together are 103 GB of address space. The machine has 134.8 GB. On the free machines the largest piece was 17.2 GB and the memory 16.9. The paid run of the same trainer on today's tree asked for that same 17.2 GB piece on this kind of machine, and got it (`../../fast_trainer/full_size/`) |
| Time | 196 minutes: 15 to build, 6 for the speed, 120 of training, 8 for the two looks, 7 of checkpoints, 14 for four files, 11 of matches, 15 of uploads |
| **Price** | **about $5.08. Cap $6.15**: the training is stopped 30 minutes before it, for the last uploads, and that leaves 26 minutes to lose. A Spot stop at its worst takes 40: then the longest file is missing |
| A Spot stop | Keeps the disk, and the same machine starts again: 6 to 40 minutes. If it can't start 30 times in a row, a new machine takes the bucket's checkpoint |
| The exam after it | `../../exam/next/`, ready for this file: about $3.30, cap $4 |

**Both together: about $8.40 expected, caps $10.15, and $0.84 for the first start.** Inside the audit's $30 for the trainer and $18 for the exam.

## The four safeguards

**1. Trade-offs.** Those of the bigger tree's plan stand (`../../big_tree/PLAN.md`: the two extra raises, one raise size in the attacker, merged limped pots, 200 groups, one seed). New here:

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| A trainer that has never made a file for real use | **Unknown at this length.** All hands at a quarter of R+'s computing were 0.5 behind R+ (measured). Attackers have only seen short trainings: fcpa6 +0.85 ± 1.28 more from 128 hands than from today's trainer | The two free tests, the looks, then the exam's strangers and attackers |
| The threads work on copies that lack up to 4,096 rounds of the others' work | **At most about 0.02** (estimated). Measured in runs 220 times shorter, where it is 0.19 ± 0.06, and at longer lags: 0.57 and 1.44 (± 0.17). It fades as the run gets longer. With 16 times as many changes 0.10 ± 0.06 was left: under the line of 0.12 fixed beforehand, but narrowly. If that much stays for good, the cost is about 0.1 | `../../many_cores/README.md`, "What a lag costs" |
| Less room for a Spot stop than the review asked for | No strength. About 1 run in 60 would lose its longest file (one stop in ten runs, half of them without a save, a third of those over 26 minutes) | `recover`'s log |
| 128 hands, not 32 or all | 32 and 128 are level at six players. 128 is 1.3 ahead of all at four, 0.5 at six | The lab, done |
| 120 minutes, not 150 | About 0.1 (estimated) | The curve of the four files |
| Raises of half the pot and two pots aren't in the tree | An attacker with them (`off6`) wins 2.52 ± 0.61 more from this tree than from today's in flops of three or more, 5.31 ± 0.30 in limped pots (measured in the lab) | `off6` on the finished file, on the exam's machine, reported only |
| Numbers that could be cut off at their largest value | None expected: 14 to 27% of it after 90 minutes (the review, estimated) | Counted in every file, `result` prints it |

**2. The free check:** the bigger tree's test, at 60 card groups because 200 don't fit in a free machine's memory (`../pairs/README.md`), with six players and every kind of table the exam uses: strangers, the exam's three
weak kinds on tuning seeds, the seven old tuning tables, bets off the menu, fcpa6, and the share of decisions off its tree. **It holds** (`../pairs/README.md`, part B): +3.31 ± 0.24 over ten weaker tables, +1.85 ± 0.30 at the exam's three weak kinds,
+0.11 ± 0.07 among strangers, fcpa6 wins 2.84 ± 0.50 less.

**3. Coverage:** the job itself only meets R4. Bets off the menu and weak players are met in the free check and in the exam. No strong file anywhere here limps, and no real people play.

**4. The independent review** is done, with the exam it comes to more than $10 in caps.

## The review's findings

| Finding | What came of it |
| --- | --- |
| 1. A slow start could set all four lengths wrong | **Done.** Lengths three and four set again from the clock, 40,000 and 78,000 as the stops, and a stop is no crash |
| 2. At 0.45 behind the chance is even, and no rule reads the last file | **Done.** The table above, the rule at 0.6, the two sentences put right |
| 3. The free test had looser rules than those in force | **Done** before any result: both sets hold (`../NEXT.md`), with six pairs instead of two. The always-raising bots' figure goes to the owner in any case |
| 4. A Spot stop costs up to $2.00 with the disk deleted | **Done.** The disk is kept, 30 starts before another zone. The price: a disk could go on billing, so `LAUNCH.md` asks for `leftovers` the same day |
| 5. "3.5 to 7 times" holds only at its lower end | **Done differently:** 2.5 to 4.5, not 3 to 4.5, the safer lower end (the manager's word) |
| 6. `off6` was promised and gone, and the owner wasn't told about the outside bot | **Done.** `off6` is the exam's last step but one, reported only: its machine has all three files already. The outside bot is in the first table |
| The best length | **Done:** 120 minutes, cap $7 |

**The dry run found one more fault:** the engine refuses a training that ends at the first file when it is asked for in the job's words. The paid run would have failed after 12 minutes. It is put right and has a test
(`dry_run/README.md`).

Seeds 1,317,441 to 1,317,460 (`docs/research/seeds.json`, "hands-file"). The held-out tables and LBR6-wide-H are never used.
