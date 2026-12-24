# One full-size training of the bigger tree (cap $12)

Draft of 24 December 2026, before the run. Step 4.3 of the audit's plan. The file it makes is the base that search
and the council are built on, if it passes the new exam. The job adopts nothing.

**What is trained.** `six-mwi`, the tree the lab picked (`../tree_choice/RESULTS.md`): today's tree, plus limps from
every seat, a pot-size raise in pots of three or more, and raises that grow with the limpers. 200 card groups, one seed.

**Does a tree with limps pay at full size? Yes.** The exam's trial (24 December, its page is still to come) played L4096, Route L's file: today's tree plus
the limps, 4.1 billion iterations. In bb/100 more than R+, same seat, same cards:

| Against | R4, today's tree | L4096, with limps |
| --- | --- | --- |
| Strong files | +1.23 ± 0.11 | **+1.78 ± 0.14** |
| All weak tables | +0.78 ± 0.11 | **+4.26 ± 0.15** |
| Weak players learned from recorded hands | -0.65 ± 0.20 | +1.33 ± 0.27 |
| What fcpa6 wins more | -1.27 ± 2.55 | +0.42 ± 3.01 |
| What wide-T wins more | +10.51 ± 3.45 | -14.83 ± 9.17 |

So **L4096 is the file to beat**, though it isn't adopted: at its own gate on 17 December both attackers won too much from it (fcpa6 +9.27 ± 3.38, wide-T +11.89 ± 8.64).

**What this tree has that Route L's hasn't:** the two extra raises. It is 13% bigger. **In the lab they bought safety, not winnings:**

| In the lab, against today's tree | Route L's tree | This tree |
| --- | --- | --- |
| fcpa6 wins (one training each) | +6.4 ± 1.1 | 0.0 ± 1.1 |
| wide-T wins (two each, today's trainer) | -13.7 ± 5.3 | -28.2 ± 5.2 |
| Weaker players (one each) | +7.2 ± 2.2 | +6.1 ± 2.0 |
| Among strong strangers | never played | +0.09 ± 0.12 |

Among copies Route L's tree was ahead by about 1, which never decides. The two were never played beside each other among strangers. The free check does it now
(question 7). RESULT: ____

**With today's trainer (option A).** The new trainer failed its full-size test on 24 December. It learned 4 times as fast as
today's at the longest length tried, 17 times at the shortest, and it was still behind R+ there: -0.59 and -0.42 (each ± 0.17). An earlier draft of this page used it.
That version is option B at the end, kept behind one setting of the same job. The change of trainer goes to the owner with the launch.

## How long: 5 hours of training, saved at 37.5, 75, 150 and 300 minutes

**What 5 hours give.** Today's trainer made 754,613 iterations a second on today's tree on this machine, in its first minute. The bigger tree
runs at 0.71 of that (`free_check/README.md`, "Speed"). That is 9.6 billion iterations, and up to 13 billion if it speeds up as R4's training did:
2.1 to 2.8 times L4096's training for each situation, and 0.8 to 1.1 times R4's.

**Does it still need R4's training a situation? No.** L4096 had 0.4 times that, and was ahead of R4 already. Its level takes this tree about 2 hours. What the
hours after that buy depends on what counts, so `length.py` works it out both ways: training for each situation, or simply iterations. All of it is estimated, among
files of one kind. The project's line is 0.025 bb/100 a dollar (`ROADMAP.md`, 2.10).

| Hours of training | More than L4096's training gives | What the last hour buys, a dollar | The whole run |
| --- | --- | --- | --- |
| 3 | +0.2 to +0.4 | 0.10 to 0.26 | $6.50 |
| 4 | +0.3 to +0.6 | 0.05 to 0.14 | $8.10 |
| **5** | **+0.3 to +0.7** | **0.03 to 0.09** | **$9.70** |
| 6 | +0.4 to +0.8 | 0.02 to 0.06 | $11.30, no room for a Spot stop under $12 |
| 8 | +0.4 to +0.9 | 0.01 to 0.04 | $14.60 |

**So 5 hours stays.** It is the longest that passes the line both ways, and the longest that fits the cap with a Spot stop. 4 hours would save $1.60 and cost
0.05 to 0.15. The last checkpoint is kept until the exam is read, so
more hours can be bought later, from where this run stopped, if the four files still rise.

**The saving points.** The job trains for 20 minutes, saves and stops. It reads the speed over the second 10 minutes, turns the four times
into iterations with a factor of ____ for the later speed, writes them down and trains on from where it stopped. A restart never changes them. A speed
under 180,000 (a third of the planned) stops the job before the rest is spent. **The longest file sits the exam.** The other three
only draw the curve.

## The trainer's settings

| Setting | Here | Why |
| --- | --- | --- |
| When the discounts end (early rounds count less until then) | At 800 million iterations, 6 to 8% of the training | R+ and R4 both stopped at 280 million: 27% of R+'s training, 7% of R4's. 800 million is the same for each situation of this tree. Nobody had tested the choice, so the lab does. RESULT: ____ |
| Number scale | 100 units a big blind, as R+ and R4 | Today's trainer adds one hand to a number at a time, not a whole group's, so its numbers grow slowly. HIGHEST IN THE LAB: ____. So the test of smaller numbers belongs to option B only |
| Skipping bad moves (pruning) | None | The owner's choice for the next file (3 December, `ROADMAP.md`, item 30). R4 had it. It saved about 7% of R4's work |
| Memory layout | Dense, as in the new test | It is what makes today's trainer three times as fast as in R4's run |

## The machine

c4a-highcpu-64, Spot: 64 cores and 128 GB, about 134.8 GB as the system counts it. $1.446 an hour (Google's price page, 24
December), $1.56 with its disk. It takes 64 of the project's 72 cores, so nothing else over 8 can run.

| | Size |
| --- | --- |
| Numbers in memory while training | 99.0 GB (8.25 billion slots, 12 bytes each) |
| The whole process | about 100 GB. In the lab, at 20 groups, it was 11.4 GB for 11.0 GB of numbers. It touches all of it within minutes, so a machine that is too small fails in the first hour, for about $1.20 |
| While writing a file | the same. Files are written in blocks (`streamed_export`, new in part 1). In memory it would be 47 GB more, too much for this machine |
| A strategy file | 16.5 GB, four of them |
| A checkpoint | 99 GB, 1.7 minutes to write at the disk's 1,000 MB/s |
| Disk | 520 GB, by `tools/cloud`'s own rule: four checkpoints (one uploading, a newer one, one being written), the files, L4096 and 30 GB spare |

**Checkpoints every 30 minutes**, about 5% of the time. Copying one to the bucket takes about 22 minutes. So a
Spot stop costs 25 to 55 minutes of work and 15 minutes of start, at most about $1.80. An ordinary machine would
cost $6 more for sure ($2.42 an hour).

## Can search stand on this file? (phase 6)

| Search in | Tables it needs | Building them | Playing |
| --- | --- | --- | --- |
| Pots of two | 118,590 tables, 303.6 GB (R+: 45,999 and 117.8 GB). Half that when held in half-size numbers | 640 core hours, 10 to 12 hours, about $20 on c4a-highcpu-64, by R4's estimate. Half the deals: about $10 | c4a-standard-64 ($1.71 an hour) with half-size numbers, else c4a-highmem-64 ($2.25) |
| All pots | The same. Pots of three or more use no tables: they are played out with the file itself | Nothing more | The same |

Tables for the 99,031 starts with three or more players would take 2 GB each at three players, so they are out of the question.
The search code already knows trees where limped pots share their later streets. FREE CHECK: ____ (tables built on
the lab file, then played).

## How it is judged

By the new exam (`tools/exam`), a job of its own with its own cap: strong players (L4096 and strangers among them), three kinds of
weaker players, and fcpa6 and wide-T against R+. **BR6 can't be compared across trees**, so the exam's config
says so, as it already does for L4096. Without the exam nothing is adopted.

This job itself checks only that training did what it should: each of the four files against **L4096**, both ways round, 1
million deals (an error of about 0.4). Not R+: that file reads a limp as a raise, so a tree with limps could win from it for the wrong reason, and the exam plays R+ anyway.
Both files sort cards the same way, so a gain here isn't called strength. It stops nothing and adopts nothing.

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

An unknown cost counts as over the line of 2. What the record shows: the owner approved choosing a better tree and training
it once at full size, within $30 for the whole step (audit, decision 2). The manager's word of 24 December is that this was
approved knowing about the limped pots and the 200 groups; the record itself doesn't name them. Two things are newer than that
approval and go to the owner with the launch: the change of trainer, and no small re-raises.

**2. The free check:** `free_check/README.md`, on files made by today's trainer. RESULT: ____

**3. Coverage.**

| Test | Who sits there | Bets off this tree? |
| --- | --- | --- |
| The job's own matches | L4096 | Few |
| The exam, strong players | Files with the same and with other card groups | Few |
| The exam, weaker players | `formula`, `amateur`, `learned` | Yes, most of theirs |
| fcpa6, wide-T | One attacker | Yes |
| Nobody | Strong real people, and search on this file | Phase 6, the outside bot |

**4. The independent review** is needed (over $10). The manager starts it.

## Time and money

| Part | Minutes |
| --- | --- |
| Start and builds | 15 |
| The stop and start that fix the four lengths | 6 |
| Training | 300 |
| 10 checkpoints | 17 |
| Four files | 10 |
| Matches against L4096 | 10 |
| Last uploads | 15 |
| **Together** | **about 6.2 hours, $9.70** |

**Cap $12**: 7.7 hours, room for one Spot stop at its worst. After a second one the machine may reach the cap before the last file.
Then the first three files and the last checkpoint are in the bucket, and finishing needs a new yes. The machine deletes itself at the end or at the cap. The
checkpoint costs $2 a month in the bucket and is deleted once the exam is read, unless more training is wanted.

## Option B: the new trainer, if its repair works

A separate session is testing a repair. Its likely fault: the average that becomes the file learns only from the one hand dealt to each
other player. If the repair reads well before the launch, one word changes in the job (`TRAINER` in `tools/big_tree/make_config.py`), and with it all of
this. The machine, the disk and the cap stay the same.

| | A, today's trainer | B, the new one |
| --- | --- | --- |
| Speed on this tree | About 540,000 iterations a second | About 89,000 rounds a second, once 18 million are done. On today's tree 64 threads went on at 121,000 to 139,000 there, and 32 made 80,000 in a fresh minute |
| Training | 5 hours | 4 hours, about 1.1 billion rounds. By the same rule, 3 if 9 million rounds of the repaired one tie R+, 5 if 37 million or more |
| **The same strength among relatives costs** | 1 | **About a third, even unrepaired. An estimate:** its trend says about 65 million rounds tie R+, 470 seconds against about 1,360 for today's trainer. The longest length tried, 36 million, didn't tie |
| Discounts end at | 800 million iterations | 40 million rounds |
| Number scale | 100 | 25. At 100 the highest number would pass half of the top. Not before `free_check/OPTION_B.md` has run (4 hours, $0) |
| Price | $9.70 | $8.00 |

So why not B now? Its files lost to R+ at every length tried, and no attacker has played them. B still needs: the repaired trainer's own test read and passed,
its files in the free check, and the number-scale test. Then the review looks at it again.

## Option C: train Route L's file further

L4096's last checkpoint (88 GB) is still in the bucket. It is due for deletion on 16 January. Today's trainer could go on from it.

| | A: this tree, from nothing | C: Route L's tree, from 4.1 billion |
| --- | --- | --- |
| Training | 5 hours, 9.6 to 13 billion iterations | 4 hours, about 7.8 billion more, 11.9 in all (estimate: Route L's speed at its end times 1.71) |
| Training a situation, against L4096's | 2.1 to 2.8 times | 2.9 times |
| More than L4096, from training alone (estimate) | +0.3 to +0.7 | +0.4 to +0.7 |
| The whole run | 6.2 hours, $9.70 | 5.3 hours, $8.30. For A's training a situation 2.3 to 3.8 hours would do |
| The two extra raises | Yes | No |
| What is known of it | The lab only | Strong and weak tables: the trial, above. At its own gate both attackers won too much, and its last doubling gave +0.18 ± 0.47 at the tuning tables |
| Memory, a checkpoint, a file | 99, 99 and 16.5 GB | 88, 88 and 14.7 GB |

**Does today's trainer read that checkpoint?** Yes, tested. Route L's own program trained its tree at 10 groups to
400,000 iterations and today's went on to 800,000. The checkpoint was the same, byte for byte, as one from Route L's program that never stopped (one
thread; `free_check/option_c.sh`).
**Is it the same training as a run that never stopped?** Yes. The discounts ended at 280 million, long before the checkpoint. Neither run
prunes. The checkpoint holds the state of every thread's random numbers, so it needs 64 threads again, which this machine has.
The new trainer (B) can't read it.

**What C still needs:** the checkpoint copied into the new run's folder (bucket to bucket, about $2 a month), Route L's settings and lengths
counted from 4.1 billion in the job, and one more dry run. No new seed: it goes on with its own.

## Which of the three (written before the free check's results)

1. **B** only if its repair passes its own test, and `free_check/OPTION_B.md` has run.
2. **C instead of A** if the free check's question 7 says so: Route L's tree is ahead of this one by 2 errors, among strangers or over the
   ten tables, and fcpa6 doesn't win more from it by 2 errors. Also if this tree fails the free check.
3. **Otherwise A.** C is the cheaper one and carries less risk, for about the same gain from training. A is worth its $1.40 more only for
   what the lab showed: the two raises make the attackers win less. If the free check doesn't show that again, the review should
   look hard at C.

Seeds 1,317,201 to 1,317,260 (`docs/research/seeds.json`, "audit-big-tree"): training 1,317,230, matches 1,317,231 to
1,317,238.
