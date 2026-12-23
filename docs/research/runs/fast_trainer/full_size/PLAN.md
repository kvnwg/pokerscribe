# The faster trainer at full size: one run (cap $5)

Written on 23 December 2026, before the run. It is steps 1.3 and 1.4 of the audit's plan
(`../../audit_2026_12_23/APPENDIX.md`, section 13).

**The question.** Does the new trainer, on today's tree with all 200 card groups and 64 cores, make a file
as good as R+ (Mark 3's 1,024M file) with at least 4 times less computing? And is that file no easier to
attack?

**What runs**, as one job on one rented machine (c4a-highcpu-64, Spot):

1. One minute of training at 1, 8, 32 and 64 cores, and one of today's trainer at 64 (reported only).
2. One training, seed 1,316,530, that saves a file at four points. The third point, p3, is the one the
   pass mark reads: a quarter of R+'s computing at the speed just measured, less a quarter of that in
   case the long run is slower (the audit's lab runs slowed by about 6%). p1 and p2 are a quarter and
   half of p3, p4 is twice p3. The points are fixed before training starts. A restart never changes
   them.
3. Each file against R+, both ways round: the file alone among five of R+, and R+ alone among five of
   the file. 3 million deals a way for p3 and p4, 1 million for p1 and p2.
4. Only if p3 passes: fcpa6 (100,000 deals), wide-T (22,000) and BR6 (the budgets Mark 3's file had,
   1 million hands a seat) against p3's file and against R+, on the same deals.

**What R+ cost.** Its own log says 3,725 seconds on 64 cores, 60 of them writing checkpoints. That leaves
65.2 core hours. It was trained with the older layout; the dense one was measured 1.92 times as fast. So
it counts as 33.9 core hours. A quarter is 8.5 core hours, 477 seconds here. Everything the new trainer
does while training counts against it: its log's counting and its checkpoints too. Only writing the
strategy files is left out. If its log has a hole, the job refuses to count.

**How it is read, fixed now** (`tools/fast_trainer/read.py`):

| Result | What it means |
|---|---|
| p3 isn't behind R+ by more than 2 standard errors in either seating, and cost at least 4 times less | It passes step 3 and the attackers run |
| The same is true only of a file that cost between 2 and 4 times less | Lab use only |
| Neither | Stop |
| fcpa6 wins under 10 more from p3's file than from R+, wide-T under 20, BR6 at most 5 (upper ends of the 95% ranges, bb/100) | The new trainer passes |

"Ties" is read as "not behind": a file that is ahead passes too. The job reports how many times less
computing gave a tie, between the points, and how much today's trainer with its new speed-ups would need
for R+'s 1,024M iterations at the speed it shows in the same run. Those two decide nothing. The second leans
towards the new trainer: today's trainer speeds up as it goes, and one minute only sees its start.

**How sure it is.** One standard error is about 0.23 bb/100 at p3 and p4 (measured: 2.78 on 20,000 deals)
and 0.4 at p1 and p2. A file exactly level with R+ passes 95 times in 100. One that is 0.5 worse both
ways passes about 20 times in 100, one that is 1 worse almost never.

**Trade-offs, and what they could cost.**

| Choice | Possible cost to play | Who would see it |
|---|---|---|
| Fewer passes than R+ over rare situations | Not known. The attackers leaned against the new file in the audit's lab test (+1.3 ± 1.0 and +10.0 ± 6.3) | Step 4, against R+ |
| Rows shared by 64 threads | None lost: an update holds a lock while it adds. The time spent waiting is logged | Step 1's speeds |
| p3 trains a quarter shorter than the pass mark allows | About 0.1 bb/100 against the new file (a doubling is worth about 0.4 in the lab), so the test is a little harder than the mark | Step 3's p4 |
| One training seed | Luck between trainings, not measured at this size | Nobody here. The lab repeat has two more seeds |
| Whole-number regrets with a largest value | None expected: the highest should reach about 10% of it | `result`, for every file |
| Discounts end at 27% of p1, so late files are weighted the same way as the lab's | Not known, small in the lab | Steps 3 and 4 |

An unknown cost counts as over the 2 bb/100 line. The owner approved the method knowing this
(decision 2), and this run is the test of it. It adopts no version.

**What it meets, and what it doesn't.** R+ shares the new file's tree and card groups, so step 3 can't
see a weakness against strangers. fcpa6 and wide-T bet sizes that are off the tree. Weaker players and
strangers wait for the new exam: until then a tie here is "as good as R+ among its own kind".

**The free check before paying** is the lab repeat (`../../trainer_repeat/PLAN.md`): two new seeds against
an old file, with fcpa6 and wide-T. This run waits until that is read. If one of its factors is under 4,
this run waits until the reason is known. The dry run is in `dry_run/README.md`.

**Memory** is measured and reported at 64 threads: the rows, the whole process, and its highest point. I
expect about 40 GB while training and 60 GB while a file is written, on a machine with 128 GB.

**Do the numbers fit?** Yes, by a wide margin. The new trainer adds a whole card group's hands to one stored
number, which could be cut off at a largest value. Measured at $0 on this tree (`ceiling/README.md`): the
highest is at 4.5% of it after 20 million iterations, and should be near 7% at p3 and 10% at p4. The run
counts them again in every file, and `result` prints it.

**One minute of speed.** The new trainer starts fast, slows by about 40% over its first 2 million iterations,
and then stays level (same measurement). The minute at 64 cores should run well past that point. The ones at
1 and 8 cores won't, so they will read a little too fast.

**Time and money.** About 1.5 to 2 hours, $2.30 to $3.00:

| Part | Minutes |
|---|---|
| Start and builds | 10 |
| The five speeds | 8 |
| Training with four files and its checkpoints | 20 |
| Matches | 6 |
| fcpa6 and wide-T, both files | 6 |
| BR6, both files | 35 to 60 |

The machine stops itself before $5. A Spot stop loses little: training goes on from its last checkpoint
(every 10 minutes), the rest from the last finished part. If the money ends during BR6, the seats already
done are kept and the outcome stays open.

Seeds 1,316,530 to 1,316,548 (`docs/research/seeds.json`, "fast-trainer"): training 530, matches 531 to
538, fcpa6 539, wide-T 540, BR6 541 to 547, the free measurement above 548. The held-out tables and LBR6-wide-H are never used.
