# One full-size training of a bigger tree (cap $12)

Draft of 24 December 2026, before the run. Step 4.3 of the audit's plan. The job adopts nothing: the new exam decides, in a job of its own.
The sums and the reasons are in `DETAILS.md`.

**What is trained.** `six-mwi`, the tree the lab picked (`../tree_choice/RESULTS.md`): today's tree, plus limps from every seat, a
pot-size raise in pots of three or more, and raises that grow with the limpers. 200 card groups, one seed, from nothing.

**The file to beat is R4**, adopted on 24 December: today's tree, 4.1 billion iterations. That day's first real exam (`../exam/first/RESULTS.md`)
refused L4096, Route L's file: today's tree plus the limps.

| bb/100 over R+ | R4 | L4096 |
| --- | --- | --- |
| Strong files | +1.11 ± 0.11 | +0.85 ± 0.13 |
| Weak tables | +0.75 ± 0.11 | **+4.09 ± 0.15** |
| What fcpa6 wins more (at most 10, error included) | -2.58 ± 2.50 | **+8.04 ± 1.51: refused** |

On the same cards L4096 is 0.25 ± 0.12 behind R4 among strong files and 3.33 ± 0.15 ahead at the weak tables. So limps win a lot from weaker players at
full size, and they give an attacker too much.

**Why this tree.** It has Route L's limps and two raises that Route L's tree hasn't. In the lab, fcpa6 won 6.4 ± 1.1 more from Route L's tree than from today's,
and nothing more from this one (0.0 ± 1.1). The first half of that has now come true at full size. The free check measures both again: ____

## Two ways to do it

| | **A: this tree, from nothing** | C: train L4096 further |
| --- | --- | --- |
| Training | 5 hours, about 8.1 billion iterations | 4 hours, about 6.5 billion on top of its 4.1 |
| The whole run | 6.2 hours, $9.70 | 5.3 hours, $8.30 |
| More than L4096 among strong files, from training alone (estimate) | +0.25 to +0.45 | +0.3 to +0.65 |
| fcpa6 | The two raises are there against it | Nothing but more training is. Whether that helps is question 8 of the free check: ____ |
| Before it can run | The free check | Also: its checkpoint copied (kept until 16 January), a small change in the job, a dry run |

B, the new trainer, is out: its repair read "don't build" (`../trainer_average/RESULTS.md`, #345).

**Which one (written before any result of the free check was read):**

1. **C** only if Route L's tree beats this one by the free check's rule, and more training clearly makes fcpa6 win less from it (by 2 errors).
2. **Otherwise A**, if the free check finds nothing to stop for. One new reason to stop: fcpa6 doesn't win less from this tree than from Route L's again, by 2 errors.
3. **If neither passes, nothing is trained.**

The answer: ____. The rest of this page is option A.

## The chances: what $9.70 buys

4,000 made-up exams each, through the exam's own reader (`chances.py`). The guesses start from L4096's figures, add what training gives and what the lab says about the
two raises:

| The truth | Against R4: strong files, weak tables | fcpa6 | Adopted | Wins the strong question | Wins the weak one | What stops it |
| --- | --- | --- | --- | --- | --- | --- |
| 1. As in the lab | +0.1, +2.6 | +1.6 | **1.00** | 0.00 | 1.00 | nothing |
| 2. Half of the gains, all of the loss | -0.1, +2.4 | +4.8 | **0.90** | 0.00 | 1.00 | fcpa6 0.09, strangers 0.01 |
| 3. The two raises do nothing at full size | +0.1, +3.7 | +8.0 | **0.25** | 0.00 | 1.00 | fcpa6 0.75 |

**Probably adopted, and then only by the weak tables.** Among strong files it should be about level with R4. To win that question it would have to be about 0.6 ahead,
and nothing we know promises that. What can stop it is fcpa6.

## The run

- **Length: 5 hours**, with files saved at 37.5, 75, 150 and 300 minutes. That is about 1.8 times L4096's training for each situation. The last hour buys
  0.04 to 0.10 bb/100 a dollar (the project's line is 0.025). A sixth hour would pass too, but leaves no room for a Spot stop under the cap. The job
  measures the speed for 20 minutes, then fixes the four points. A speed under a third of the planned stops it, for about $1.20.
- **Discounts** (early rounds count less) end at 800 million iterations, 10% of the training. R4's ended at 7%. The lab tests 8% against R+'s 27%: ____
- **Machine:** c4a-highcpu-64, Spot, 520 GB of disk, $1.56 an hour. The training takes about 100 of its 134.8 GB. It is 64 of the project's 72 cores,
  so nothing else over 8 can run.
- **Cap $12:** 7.7 hours. A Spot stop costs at most $1.80, so there is room for one. The machine deletes itself at the end or at the cap. The files so
  far and the last checkpoint are then in the bucket.
- **Search on this file (phase 6)** is possible: 304 GB of tables for pots of two, about $20 to build. Free check: ____

**How it is judged.** By the new exam: strong players with three strangers among them, three kinds of weaker players, fcpa6 and wide-T. R4 is today's best there, R+
the fixed file. BR6 can't be compared across trees. This job itself only plays its four files against R4, both ways round, 1 million deals. Both sort
cards the same way, so a gain there isn't called strength.

## The four safeguards

**1. Trade-offs.**

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| 5 hours, not 10 | 0.15 to 0.35 (estimate) | The curve of the four files |
| The two extra raises on top of Route L's tree | ____ (lab, question 7) | The lab, then the exam |
| The discounts' end | ____ (lab) | The lab, then the exam |
| MWI, not MW (MW is a quarter bigger) | 1.65 ± 0.34 at the ten weaker tables, against a gain of 0.50 ± 0.08 among strangers, which decided by the rule | The lab, done |
| The tree was picked with the new trainer. Today's may need more time before the bigger tree pays | For the limps about 0.25 among strong files (L4096, above). ____ (lab, among strangers) | The lab, then the exam |
| Limped pots forget who limped in which order | Inside the lab's comparison: both lab trees with limps merge those pots, and MWI still came out ahead. Its share alone wasn't measured | The exam's weaker tables |
| No small re-raises before the flop: wide-T wins about 80 less from trees that have them, but those lost 2 to 25 at loose tables | Known, chosen against | wide-T |
| One training seed | About 0.1 among strangers (four lab seeds of each tree), 1 to 4 at one weaker table (`../tree_choice/PLAN.md`) | Nobody: the exam sees the file, not the luck |
| 200 card groups, as R+ and R4 | For the limps the gain and the harm both hold there: measured, above. For the two extra raises it is still a guess | The exam |

An unknown cost counts as over the line of 2. The owner approved choosing a better tree and training it once at full size, within $30 for
the whole step (audit, decision 2). Two things are newer than that and go to the owner with the launch: **the change of trainer, and no small
re-raises.** The record also doesn't name the merged limped pots or the 200 groups. The manager's word is that they were known.

**2. The free check:** `free_check/README.md`, on files made by today's trainer. RESULT: ____

**3. Coverage:** nobody in the job's own matches bets much off this tree. The exam's weaker players and both attackers do. Strong
real people and search on this file are tested by nothing yet. The table is in `DETAILS.md`.

**4. The independent review** is needed (over $10). The manager starts it.

Seeds 1,317,201 to 1,317,260 (`docs/research/seeds.json`, "audit-big-tree"): training 1,317,230, matches 1,317,231 to 1,317,238.
