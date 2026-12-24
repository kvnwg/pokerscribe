# One full-size training of the bigger tree (cap $12)

Draft of 24 December 2026, before the run. Step 4.3 of the audit's plan. The file it makes is the base that search
and the council are built on, if it passes the new exam. The job adopts nothing.

**What is trained.** `six-mwi`, the tree the lab picked (`../tree_choice/PLAN.md`): today's tree, plus limps from
every seat, a pot-size raise in pots of three or more, and raises that grow with the limpers. 200 card groups, the
new trainer, one seed. In the lab it was +3.66 ± 0.33 better than today's tree over ten weaker tables, level among
strangers (+0.09 ± 0.12) and no easier to attack. **Expect less than +3.66 against real people:** at the four tables learned from
recorded hands the gain was +1.4 ± 0.4 (`../tree_choice/RESULTS.md`, #335). The largest gains came from invented players.

## Three blanks, from tonight's test on today's tree (run fast64)

If that test fails, this run doesn't happen.

| Blank | Value | How it changes this plan |
| --- | --- | --- |
| V, iterations a second on 64 cores | ____ | Sets the four saving points. If V x 0.71 x 4 hours is over 3 billion, the number scale below is chosen again |
| M, memory above the plain arrays (35.3 GB there) | ____ | Up to 14 GB: this machine. More: c4a-standard-64 (256 GB, $1.71 an hour instead of $1.45), about $1.40 more in all |
| F, how many times less computing for equal strength | ____ | Doesn't change the length (below). It says how far past R4 the file ends |

## How long: 4 hours of training, saved at 30, 60, 120 and 240 minutes

**The rule.** The job measures the speed for one minute, multiplies it by 0.9, turns the four times into iterations
(rounded to 250,000) and writes them down before training starts. A restart never changes them. **The longest file
sits the exam.** The other three only draw the curve.

**R4's strength on this tree.** R4 took 106 core hours, counted on today's memory layout. The new trainer needs F
times less, and this tree has 2.81 times the situations. That's 4.7 / F hours on 64 cores. More likely too long than too
short: in the lab the two trees were level among strangers after the same 40 minutes, not after 2.81 times as many.

**What more buys.** With today's trainer, going from 256M to 1,024M gave +3.45, and each further step of 4 times
gave about 2.4 times less. In the lab the bigger tree gained 0.5 to 1.0 a doubling between 13 and 40 minutes, against
0.3 to 0.5 for today's, so it has more left to learn. An hour costs $1.56. The project's line is 0.025 bb/100 a
dollar (`ROADMAP.md`, 2.10). `length.py` has the sums.

| If F is | R4's strength after | 4 hours are | Gain past R4 | Last doubling, a dollar | One more doubling (to 8 hours), a dollar |
| --- | --- | --- | --- | --- | --- |
| 23 (the lab) | 12 min | 20 times that | +0.9 | 0.028 | 0.009 |
| 8 | 35 min | 7 times | +0.7 | 0.054 | 0.018 |
| 4 (the pass mark) | 70 min | 3.4 times | +0.5 | 0.084 | 0.027 |

So the fourth hour still pays in every case and the eighth almost never does. The other $13 of the money buys 0.1 to
0.2 at most, and stays unspent. All gains are estimates, among files of one kind.

## The machine

c4a-highcpu-64, Spot: 64 cores, 134.8 GB as the system counts it.

| | Size |
| --- | --- |
| Numbers in memory while training | 99.0 GB (8.25 billion slots, 12 bytes each) |
| The whole process | about 102 GB (guess, until M is known) |
| While writing a file | the same. Files are written in blocks (new setting `streamed_export`). In memory it would be 47 GB more, too much for this machine |
| A strategy file | 16.5 GB, four of them |
| A checkpoint | 99 GB, 1.7 minutes to write at the disk's 1,000 MB/s |
| Disk | 500 GB, by `tools/cloud`'s own rule: four checkpoints (one uploading, a newer one, one being written), the files and 30 GB spare |

**Checkpoints every 30 minutes**, about 5% of the time. Copying one to the bucket takes about 22 minutes (117.8 GB took
26). So a Spot stop costs 25 to 55 minutes of work and 15 minutes of start, at most about $1.80. An ordinary
machine would cost $5.00 more for sure ($2.42 an hour). Spot is cheaper unless it stops three times.

## Do the numbers still fit? Not with today's scale

A regret is a whole number that stops at a largest value. On today's tree the highest stood at 4.5% of it after 20
million iterations and grew 1.5 times a doubling (`../fast_trainer/full_size/ceiling/README.md`). At 120,000
iterations a second this run makes about 1.2 billion. That puts the highest at 50 to 58%, past the half that calls
for a smaller scale. **So the scale goes from 100 units a big blind to 25**, which leaves room for four times more: 13 to
15%, and 69% even if it grew in a straight line.

A smaller scale also rounds small changes away. The lab tests this first (`free_check/README.md`): the same tree at 100, at
25 and at 1.25. The last is 20 times harsher, because a card group has 20 times more hands at 10 groups than at
200. The owner's rule for how a strategy is stored applies, so wide-T and BR6 are part of the test. If 25 fails, that page
lists what would do instead and what it costs in memory. RESULT: ____

## Can search stand on this file? (phase 6)

| Search in | Tables it needs | Building them | Playing |
| --- | --- | --- | --- |
| Pots of two | 118,590 tables, 303.6 GB (R+: 45,999 and 117.8 GB). Half that when held in half-size numbers | 640 core hours, 10 to 12 hours, about $20 on c4a-highcpu-64, by R4's estimate. Half the deals: about $10 | c4a-standard-64 ($1.71 an hour) with half-size numbers, else c4a-highmem-64 ($2.25) |
| All pots | The same. Pots of three or more use no tables: they are played out with the file itself | Nothing more | The same |

Tables for the 99,031 starts with three or more players would take 2 GB each at three players, so they are out of the question.
The search code already knows trees where limped pots share their later streets. FREE CHECK: ____ (tables built on
the lab file, then played).

## How it is judged

By the new exam (`tools/exam`), a job of its own with its own cap: strong players with strangers among them, three kinds of
weaker players, and fcpa6 and wide-T against R+. **BR6 can't be compared across trees**, so the exam's config
says so, as it already does for L4096. Without the exam nothing is adopted.

This job itself checks only that training did what it should: each of the four files against R+, both ways round, 1
million deals (an error of about 0.4). It stops nothing and adopts nothing.

## The four safeguards

**1. Trade-offs.**

| Choice | Possible cost, bb/100 | Who would see it |
| --- | --- | --- |
| 4 hours, not 16 | 0.1 to 0.2 | The curve of the four files |
| The number scale of 25 | ____ (lab) | The lab test, then the exam |
| MWI, not MW (MW is a quarter bigger) | 1.65 ± 0.34 at the ten weaker tables, against a gain of 0.50 ± 0.08 among strangers, which decided by the rule | The lab, done |
| Limped pots forget who limped in which order | Inside the lab's comparison: both lab trees with limps merge those pots, and MWI still came out ahead. Its share alone wasn't measured | The exam's weaker tables |
| No small re-raises before the flop: wide-T wins about 80 less from trees that have them, but those lost 2 to 25 at loose tables | Known, chosen against | wide-T |
| One training seed | About 0.1 among strangers (four lab seeds of each tree), 1 to 4 at one weaker table (`../tree_choice/PLAN.md`) | Nobody: the exam sees the file, not the luck |
| 200 card groups, as R+ and R4 | The trees were compared at 10 groups. **That the gain holds at 200 is a guess** | The exam: weaker kinds and strangers |

An unknown cost counts as over the line of 2. What the record shows: the owner approved choosing a better tree and training
it once at full size, within $30 for the whole step (audit, decision 2). The manager's word of 24 December is that this was
approved knowing about the limped pots and the 200 groups; the record itself doesn't name them. Two rows are newer than that
approval and go to the owner with the launch: no small re-raises, and the number scale if the lab finds a cost.

**2. The free check:** `free_check/README.md`. RESULT: ____

**3. Coverage.**

| Test | Who sits there | Bets off this tree? |
| --- | --- | --- |
| The job's own matches | R+ | Few |
| The exam, strong players | Files with the same and with other card groups | Few |
| The exam, weaker players | `formula`, `amateur`, `learned` | Yes, most of theirs |
| fcpa6, wide-T | One attacker | Yes |
| Nobody | Strong real people, and search on this file | Phase 6, the outside bot |

**4. The independent review** is started by the manager: this run costs more than $10 at its cap.

## Time and money

| Part | Minutes |
| --- | --- |
| Start and builds | 15 |
| Speed, one minute at 64 cores and the memory's first fill | 5 |
| Training | 240 |
| 8 checkpoints | 14 |
| Four files | 10 |
| Matches | 8 |
| Last uploads | 15 |
| **Together** | **about 5.1 hours, $7.95** |

**Cap $12**: 7.7 hours, room for two Spot stops. The machine deletes itself at the end or at the cap. The checkpoint
($2 a month in the bucket) is kept until the exam is read, in case more training is wanted, then deleted.

Seeds 1,317,201 to 1,317,260 (`docs/research/seeds.json`, "audit-big-tree"): training 1,317,230, matches 1,317,231 to
1,317,238.
