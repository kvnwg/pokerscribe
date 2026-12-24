# One full-size training of the bigger tree (cap $10)

Draft of 24 December 2026, before the run. Step 4.3 of the audit's plan. The file it makes is the base that search
and the council are built on, if it passes the new exam. The job adopts nothing.

**What is trained.** `six-mwi`, the tree the lab picked (`../tree_choice/PLAN.md`): today's tree, plus limps from
every seat, a pot-size raise in pots of three or more, and raises that grow with the limpers. 200 card groups, the
new trainer, one seed. In the lab it was +3.66 ± 0.33 better than today's tree over ten weaker tables, level among
strangers (+0.09 ± 0.12) and no easier to attack. **Expect less than +3.66 against real people:** at the four tables learned from
recorded hands the gain was +1.4 ± 0.4 (`../tree_choice/RESULTS.md`, #335). The largest gains came from invented players.

## What tonight's test on today's tree decides (run fast64)

If that test fails, this run doesn't happen.

| Figure | Value | How it changes this plan |
| --- | --- | --- |
| V, rounds of training a second | **about 80,000, on 64 threads and on 32** | 64 threads made 41,392 while the memory was touched for the first time (4.5 million rounds), then 85,089 and 77,161. 32 threads made 80,442 in one minute. So half the cores do the same work: this run takes 32, at a bit more than half the price |
| M, memory above the plain arrays (35.3 GB there) | ____ | Up to 14 GB: this machine. More: c4a-highmem-32 (256 GB, $1.13 an hour instead of $0.86), about $2.00 more in all |
| N, the fewest rounds that tie R+ | ____ | Picks 4, 6 or 8 hours by the rule below. 6 hours is planned |

## How long: 6 hours of training, saved at 45, 90, 180 and 360 minutes

**The saving points.** The job trains for 20 minutes, saves and stops. It reads the speed over the second 10 minutes, because the
first ones are slow while the memory is new. It multiplies that speed by 0.9, turns the four times into rounds (to the nearest
250,000), writes them down and trains on from where it stopped. A restart never changes them. A speed under a quarter of the
planned one stops the job before the rest is spent. **The longest file sits the exam.** The other three only draw the curve.

**The length, by a rule fixed now.** The project's line is 0.025 bb/100 a dollar (`ROADMAP.md`, 2.10), and an hour costs $0.97.
Of 4, 6 and 8 hours, take the longest whose last hour still buys that much:

| If N is | R4's strength after | Past R4 after 6 hours | Last hour, a dollar: 4 hours | 6 hours | 8 hours | So train |
| --- | --- | --- | --- | --- | --- | --- |
| 4.6 million | 18 min | +0.9 | 0.040 | 0.019 | 0.012 | 4 hours |
| 9.2 million | 35 min | +0.8 | 0.063 | 0.030 | 0.018 | 6 hours |
| 13 million (what the lab's factor of 23 means here) | 49 min | +0.7 | 0.078 | 0.037 | 0.022 | 6 hours |
| 18.4 million (the pass mark's file) | 70 min | +0.7 | 0.097 | 0.046 | 0.028 | 8 hours |

**Where the sums come from** (`length.py`). With today's trainer, going from 256M to 1,024M gave +3.45, and each further step of 4
times gave about 2.4 times less. R4 is 4 times R+'s training, and this tree has 2.81 times the situations. More likely too long
than too short: in the lab the two trees were level among strangers after the same 40 minutes, not after 2.81 times as many. The
bigger tree also still gained 0.5 to 1.0 a doubling between 13 and 40 minutes there, against 0.3 to 0.5 for today's. All gains
are estimates, among files of one kind.

**Speed.** The lab ran this tree at 0.71 of today's speed: about 55,000 rounds a second, and 1.1 billion in 6 hours. A real 32-core
machine may differ from half of a 64-core one. That changes the number of rounds, not the hours or the money.

## The machine

c4a-standard-32, Spot: 32 cores and 128 GB, about 134.8 GB as the system counts it. $0.857 an hour (Google's price page, 24
December), $0.97 with its disk.

| | Size |
| --- | --- |
| Numbers in memory while training | 99.0 GB (8.25 billion slots, 12 bytes each) |
| The whole process | about 102 GB (guess, until M is known). All of it is in use from the second start on, so a machine that is too small fails in the first hour |
| While writing a file | the same. Files are written in blocks (new setting `streamed_export`). In memory it would be 47 GB more, too much for this machine |
| A strategy file | 16.5 GB, four of them |
| A checkpoint | 99 GB, 1.7 minutes to write at the disk's 1,000 MB/s |
| Disk | 500 GB, by `tools/cloud`'s own rule: four checkpoints (one uploading, a newer one, one being written), the files and 30 GB spare |

**Checkpoints every 30 minutes**, about 5% of the time. Copying one to the bucket took about 22 minutes on the bigger machine. So a
Spot stop costs 25 to 55 minutes of work and 15 minutes of start, at most about $1.15. An ordinary machine would
cost $4.35 more for sure ($1.44 an hour). Spot is cheaper unless it stops four times.

## Do the numbers still fit? Not with today's scale

A regret is a whole number that stops at a largest value. On today's tree the highest stood at 4.5% of it after 20
million iterations and grew 1.5 times a doubling (`../fast_trainer/full_size/ceiling/README.md`). This run
makes about 1.1 billion in 6 hours and 1.4 billion in 8. That puts the highest at 46 to 53%, or 54 to 64%, at or past the half
that calls for a smaller scale. **So the scale goes from 100 units a big blind to 25**, which leaves room for four times more: 12
to 16%, and 79% even if it grew in a straight line for 8 hours.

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
| 6 hours, not 24 | 0.1 to 0.2 | The curve of the four files |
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

**4. The independent review** is started by the manager: the cap may have to be $12, and the choice of the base file is worth a second look at any price.

## Time and money

| Part | Minutes |
| --- | --- |
| Start and builds | 18 |
| The stop and start that fix the four lengths | 6 |
| Training | 360 |
| 12 checkpoints | 20 |
| Four files | 10 |
| Matches | 16 |
| Last uploads | 15 |
| **Together** | **about 7.4 hours, $7.20** |

**Cap $10**: 10.3 hours, room for two Spot stops at their worst. With 8 hours of training: $9.30, and the cap is $12. The machine
deletes itself at the end or at the cap. The checkpoint ($2 a month in the bucket) is kept until the exam is read, in case
more training is wanted, then deleted.

Seeds 1,317,201 to 1,317,260 (`docs/research/seeds.json`, "audit-big-tree"): training 1,317,230, matches 1,317,231 to
1,317,238.
