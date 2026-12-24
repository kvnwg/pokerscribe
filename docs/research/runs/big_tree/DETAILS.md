# The bigger tree's plan: the sums and the reasons

What stands behind `PLAN.md`. `length.py` prints the sums on length and price.

## What was known before the free check

**The first real exam** (24 December, `../exam/first/RESULTS.md`). In bb/100 more than R+, same seat, same cards:

| Against | R4, today's tree: **adopted** | L4096, with limps: **refused** |
| --- | --- | --- |
| Strong files, all four | +1.11 ± 0.11 | +0.85 ± 0.13 |
| Strangers only | +1.00 ± 0.12 | +0.68 ± 0.16 |
| Of them the outside bot | +0.84 ± 0.25 | -0.57 ± 0.32 |
| All weak tables | +0.75 ± 0.11 | **+4.09 ± 0.15** |
| Weak players learned from recorded hands | -0.51 ± 0.20 | +0.96 ± 0.27 |
| What fcpa6 wins more | -2.58 ± 2.50 | **+8.04 ± 1.51** (the limit is 10, error included) |
| What wide-T wins more | +3.54 ± 4.97 | -8.54 ± 9.27 |

L4096 minus R4 on the same cards: -0.25 ± 0.12 among strong files, +3.33 ± 0.15 at the weak tables. It was fcpa6's third
reading of L4096: +9.27 ± 3.38, +0.42 ± 3.01, +8.04 ± 1.51. BR6, which only knows a tree's own bets, finds nothing in L4096 (-1.15 ± 0.43). So its hole is
probably in bets that Route L's tree doesn't have, and this tree has two more.

**What this tree has that Route L's hasn't:** the two extra raises. It is 13% bigger. **In the lab they bought safety and cost winnings:**

| In the lab, against today's tree | Route L's tree | This tree |
| --- | --- | --- |
| fcpa6 wins (one training each) | +6.4 ± 1.1 | 0.0 ± 1.1 |
| wide-T wins (two each, today's trainer) | -13.7 ± 5.3 | -28.2 ± 5.2 |
| Six weaker tables, on average (one each) | +9.4 | +4.0 |
| Among strong files of one kind (one each) | +1.2 ± 0.2 | +0.2 ± 0.2 |
| Among strong strangers (four each) | never played | +0.09 ± 0.12 |
| Ten weaker tables (four each) | never played | +3.66 ± 0.33 |

The lab's +6.4 for Route L's tree came true at full size (+8.0). Whether its 0.0 for this tree does is the question of this run. The free check repeats both on new
trainings, and plays the two trees among strangers for the first time (questions 5 and 7 of `free_check/README.md`).

**What the two raises may cost.** At the weak tables 5.4 less than Route L's tree in the lab. Limps gave 3.3 at full size where the lab said 9.4, so in that measure it is about 1.9. Among strong
files 1.0 ± 0.3 less. That one is unsure: such figures among files of one kind also put another tree above this one, and strangers turned it round.

## How long: 5 hours of training, saved at 37.5, 75, 150 and 300 minutes

**What 5 hours give.** Our second stranger, trained on this machine on 24 December, made 646,750 iterations a second in its first half and 636,694 in its
second, on today's tree (`../exam/strangers/second/RESULTS.md`). The bigger tree runs at 0.71 of that (`free_check/README.md`, "Speed"): about 452,000. In 5 hours
that is 8.1 billion iterations: 1.8 times L4096's training for each situation, and 0.7 times R4's.

**Does it need R4's training a situation?** Not to win at weak tables: L4096 had 0.4 times that, and wins there by far. Among strong files L4096 is 0.25 behind R4.
If only training a situation counted, it would be 0.62 behind. If only iterations counted, level. So the truth lies in between, and `length.py` works out both. All of it is
estimated, among files of one kind. The project's line is 0.025 bb/100 a dollar (`ROADMAP.md`, 2.10).

| Hours of training | More than L4096 among strong files | What the last hour buys, a dollar | The whole run |
| --- | --- | --- | --- |
| 3 | about +0.1 | 0.13 to 0.28 | $6.50 |
| 4 | +0.2 to +0.3 | 0.07 to 0.15 | $8.10 |
| **5** | **+0.25 to +0.45** | **0.04 to 0.10** | **$9.70** |
| 6 | +0.3 to +0.55 | 0.03 to 0.07 | $11.30, no room for a Spot stop under $12 |
| 8 | +0.35 to +0.7 | 0.02 to 0.04 | $14.60 |

**So 5 hours stays:** the longest that fits the cap with a Spot stop. The last checkpoint is kept until the exam is read, so
more hours can be bought later, from where this run stopped, if the four files still rise.

**The saving points.** The job trains for 20 minutes, saves and stops. It reads the speed over the second 10 minutes, turns the four times
into iterations with a factor of 1.0 for the later speed, writes them down and trains on from where it stopped. A restart never changes them. A speed
under about 245,000 (54% of the planned) stops the job before the rest is spent: the third file would lie wholly inside the discounts. The factor is 1.0 because the second stranger's training held its speed, and so did
the lab's.
**The longest file sits the exam.** The other three
only draw the curve.

## The trainer's settings

| Setting | Here | Why |
| --- | --- | --- |
| When the discounts end (early rounds count less until then) | At 2.2 billion iterations, 27% of the training, in 40 steps | R+ and R4 both stopped at 280 million: 27% of R+'s training, 7% of R4's. #345 tested the two shares at 200 groups, on the new trainer: 27% was a little better and cost nothing. The free check tests them on today's trainer. The fallback, 800 million, is what R4 had for each situation (`DISCOUNTS` in `tools/big_tree/make_config.py`). If the machine is slower than planned, the share grows: 34% at 80% of the speed |
| Number scale | 100 units a big blind, as R+ and R4 | Today's trainer adds one hand to a number at a time, not a whole group's, so its numbers grow slowly. The highest in the lab was 38,123, 0.2% of the 21.5 million that fit. The full run gives a situation about five times the lab's training. So they can stay as they are |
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
| Disk | 520 GB, by `tools/cloud`'s own rule: four checkpoints (one uploading, a newer one, one being written), the files, R4 and 30 GB spare |

**Checkpoints every 30 minutes**, about 5% of the time. Copying one to the bucket takes about 22 minutes. So a
Spot stop costs 25 to 55 minutes of work and 15 minutes of start, at most about $1.80. An ordinary machine would
cost $6 more for sure ($2.42 an hour).

## Can search stand on this file? (phase 6)

| Search in | Tables it needs | Building them | Playing |
| --- | --- | --- | --- |
| Pots of two | 118,590 tables, 303.6 GB (R+: 45,999 and 117.8 GB). Half that when held in half-size numbers | 640 core hours, 10 to 12 hours, about $20 on c4a-highcpu-64, by R4's estimate. Half the deals: about $10 | c4a-standard-64 ($1.71 an hour) with half-size numbers, else c4a-highmem-64 ($2.25) |
| All pots | The same. Pots of three or more use no tables: they are played out with the file itself | Nothing more | The same |

Tables for the 99,031 starts with three or more players would take 2 GB each at three players, so they are out of the question.
The search code already knows trees where limped pots share their later streets. The free check builds tables on the lab
file and plays with them (`PLAN.md`).

## Coverage

| Test | Who sits there | Bets off this tree? |
| --- | --- | --- |
| The job's own matches | R4, whose tree has no limps | Some: five of R4 never limp, and the file's limps are off R4's tree |
| The exam, strong players | R+ and three strangers, one of them the outside bot | The outside bot's |
| The exam, weaker players | `formula`, `amateur`, `learned` | Yes, most of theirs |
| fcpa6, wide-T | One attacker | Yes |
| Nobody | Strong real people, and search on this file | Phase 6, the outside bot |

## Time and money

| Part | Minutes |
| --- | --- |
| Start and builds | 15 |
| The stop and start that fix the four lengths | 6 |
| Training | 300 |
| 10 checkpoints | 17 |
| Four files | 10 |
| Matches against R4 | 10 |
| Last uploads | 15 |
| **Together** | **about 6.2 hours, $9.70** |

**The last uploads can take longer.** The last checkpoint and file are 116 GB: 26 minutes at the 75 MB/s that was measured once, 10 of them beside the matches. The machine now waits up to twice 30 minutes for
them (`FINAL_UPLOAD_SECONDS=1800`), not twice 10. At 50 MB/s that is 14 minutes more than planned, $0.36. At the very worst it is 45 minutes, $1.17, and the run costs $10.90.

The budget's stop comes 30 minutes before the cap is spent, at about minute 432. One Spot stop at its worst (70 minutes) puts the last file at about minute 420.

The checkpoint costs $2 a month in the bucket and is deleted once the exam is read, unless more training is wanted.

**Option B, the new trainer, is out:** neither repair of its average passed its rule (`../trainer_average/RESULTS.md`, #345).

**Option C, training Route L's file L4096 further, is out** (independent review, finding 2). What fcpa6 wins extra from that tree in flops of three or more fell from
7.59 to 6.73 to 6.42 at 64, 128 and 256 million iterations: 1.17 ± 0.32 over two doublings (#297, four trainings, preliminary). It would need about 2 for each. One
thing stays useful: today's trainer goes on from Route L's checkpoint exactly, tested byte for byte at 10 groups (`free_check/option_c.sh`).
