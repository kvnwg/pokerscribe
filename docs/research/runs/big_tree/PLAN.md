# One full-size training of a bigger tree (cap $12)

Draft of 24 December 2026, before the run. Step 4.3 of the audit's plan. The file it makes is the base that search and the council are
built on, if it passes the new exam. The job adopts nothing. The sums and the reasons are in `DETAILS.md`.

**What is trained.** `six-mwi`, the tree the lab picked (`../tree_choice/RESULTS.md`): today's tree, plus limps from every seat, a
pot-size raise in pots of three or more, and raises that grow with the limpers. 200 card groups, one seed, from nothing.

**The file to beat is L4096**, Route L's file: today's tree plus the limps. In the exam's trial (24 December) it won more than R4, our
strongest file on today's tree, against strong files (+1.78 ± 0.14 to +1.23 ± 0.11) and far more at the weak tables (+4.26 ± 0.15 to +0.78 ± 0.11).
So limps pay at full size. It isn't adopted: at its own gate both attackers won too much from it.

**What this tree has that Route L's hasn't:** the two extra raises. In the lab they made both attackers win less (fcpa6 by 6, wide-T by
15), and won nothing more from weaker players. Among strong strangers the two trees never met. The free check does it now: ____

## Three ways to do it

| | **A: this tree, today's trainer** | B: this tree, the new trainer | C: train L4096 further |
| --- | --- | --- | --- |
| Training | 5 hours, 9.6 to 13 billion iterations | 4 hours, about 1.1 billion rounds | 4 hours, about 7.8 billion iterations on top of its 4.1 |
| The whole run | 6.2 hours, $9.70 | 5.2 hours, $8.00 | 5.3 hours, $8.30 |
| More than L4096, from training alone (estimate) | +0.3 to +0.7 | Unknown | +0.4 to +0.7 |
| The two extra raises | Yes | Yes | No |
| Against it | Known from the lab only | The trainer failed its full-size test on 24 December, and no attacker has played its files | Both attackers won too much from L4096, and its last doubling gave +0.18 ± 0.47 at the tuning tables |
| Before it can run | The free check | Its repair has to pass, then two free tests | Its checkpoint copied to the new run, a small change in the job, a dry run. The checkpoint is kept until 16 January |

Same machine and same cap for all three. A and B are one setting apart in the job. C is tested as far as $0 goes: today's program went
on from the old program's checkpoint, and the result was the same, byte for byte, as a run that never stopped.

**Which one (written before the free check's results):**

1. **B** only if its repair passes its own test, and `free_check/OPTION_B.md` has run.
2. **C instead of A** if Route L's tree is ahead of this one by 2 errors, among strangers or over the ten weaker tables, and fcpa6 doesn't win more
   from it by 2 errors. Also if this tree fails the free check.
3. **Otherwise A.** C is $1.40 cheaper and carries less risk, for about the same gain from training. A is worth it only for what the
   lab showed: the two raises make the attackers win less. If the free check doesn't show that again, the review should look hard at C.

The rest of this page is option A.

## The run

- **Length: 5 hours**, with files saved at 37.5, 75, 150 and 300 minutes. That is 2.1 to 2.8 times L4096's training for each situation. The last hour buys
  0.03 to 0.09 bb/100 a dollar (the project's line is 0.025), and more hours leave no room for a Spot stop under the cap. The job
  measures the speed for 20 minutes, then fixes the four points. A speed under a third of the planned stops it, for about $1.20.
- **Discounts** (early rounds count less) end at 800 million iterations, 6 to 8% of the training, as R4's did. The lab tests it against R+'s 27%: ____
- **Machine:** c4a-highcpu-64, Spot, 520 GB of disk, $1.56 an hour. The training takes about 100 of its 134.8 GB. It is 64 of the project's 72 cores,
  so nothing else over 8 can run.
- **Cap $12:** 7.7 hours. A Spot stop costs at most $1.80, so there is room for one. The machine deletes itself at the end or at the cap. The files so
  far and the last checkpoint are then in the bucket.
- **Search on this file (phase 6)** is possible: 304 GB of tables for pots of two, about $20 to build. Free check: ____

## How it is judged

By the new exam, a job of its own with its own cap: strong players, three kinds of weaker players, fcpa6 and wide-T against R+. BR6
can't be compared across trees. This job itself only plays its four files against L4096, both ways round, 1 million deals. Both sort cards
the same way, so a gain there isn't called strength.

## The four safeguards

**1. Trade-offs.**

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| 5 hours, not 10 | 0.1 to 0.3 (estimate) | The curve of the four files |
| The two extra raises on top of Route L's tree | ____ (lab, question 7) | The lab, then the exam: L4096 sits among its strong files |
| The discounts' end | ____ (lab) | The lab, then the exam |
| MWI, not MW (MW is a quarter bigger) | 1.65 ± 0.34 at the ten weaker tables, against a gain of 0.50 ± 0.08 among strangers, which decided by the rule | The lab, done |
| The tree was picked with the new trainer. Today's may need more time before the bigger tree pays | Small for the limps (L4096, above). ____ (lab, among strangers) | The lab, then the exam |
| Limped pots forget who limped in which order | Inside the lab's comparison: both lab trees with limps merge those pots, and MWI still came out ahead. Its share alone wasn't measured | The exam's weaker tables |
| No small re-raises before the flop: wide-T wins about 80 less from trees that have them, but those lost 2 to 25 at loose tables | Known, chosen against | wide-T |
| One training seed | About 0.1 among strangers (four lab seeds of each tree), 1 to 4 at one weaker table (`../tree_choice/PLAN.md`) | Nobody: the exam sees the file, not the luck |
| 200 card groups, as R+ and R4 | For the limps the gain holds there: measured, above. For the two extra raises it is still a guess | The exam: weaker kinds and strangers |

An unknown cost counts as over the line of 2. The owner approved choosing a better tree and training it once at full size, within $30 for
the whole step (audit, decision 2). Two things are newer than that and go to the owner with the launch: **the change of trainer, and no small
re-raises.** The record also doesn't name the merged limped pots or the 200 groups. The manager's word is that they were known.

**2. The free check:** `free_check/README.md`, on files made by today's trainer. RESULT: ____

**3. Coverage:** nobody in the job's own matches bets much off this tree. The exam's weaker players and both attackers do. Strong
real people and search on this file are tested by nothing yet. The table is in `DETAILS.md`.

**4. The independent review** is needed (over $10). The manager starts it.

Seeds 1,317,201 to 1,317,260 (`docs/research/seeds.json`, "audit-big-tree"): training 1,317,230, matches 1,317,231 to 1,317,238.
