# Is the new trainer really that much faster? The repeat ($0)

Written on 23 December 2026, before the runs. An outside reviewer rightly said that the "24 times" rests on one lab
run (`docs/research/runs/audit_2026_12_23/OUTSIDE_REVIEW.md`). So it's done again before anybody relies on it: two new training
seeds, against another old file, on another machine.

**What is compared.** Today's tree with 10 card groups. Old: S_3, trained by today's trainer (256M and 512M iterations). The first
test used S_4. New: two trainings with the fast trainer (seeds 2 and 3; the first test used 1), saved after 300, 820,
1,800 and 3,600 seconds on 4 threads. 820 seconds is where the first test found equal strength.

| Step | Size |
| --- | --- |
| Every new file against the two old ones, both ways round | 200,000 deals a pair, exact over hands |
| The 820 second files against the 512M file, the project's own evaluator | 800,000 deals each way |
| fcpa6 and wide-T against the two 820 second files and the 512M file | 100,000 and 6,000 deals, the same for all |

**How it is read, fixed now.**

1. For each seed, find the time at which the new file ties the 512M file, between the two saved files around it (on a
   logarithmic scale of time). **Factor = the old file's training time / that time**, in processor seconds on both sides, so that
   another program running beside the old training can't flatter the new one. Wall time is shown too.
2. **It repeats if both factors are 4 or more.** That was the line for building it, written before the first test.
3. The number to quote from then on is the geometric mean of the three seeds, with the lowest and the highest beside it. Never the 24 alone.
4. If one factor is under 4, building goes on, but the full-size run (step 1.3) waits until the reason is known.
5. The attackers leaned against the new file in the first test (+1.3 ± 1.0 and +10.0 ± 6.3). All three seeds are pooled. If the lean is 2
   errors or more, the full-size attackers' test (step 1.4) comes before any other use of a file from the new trainer.
6. Memory of the whole process is reported for every training.

**What this can't show:** 200 card groups, 64 threads and a full-size file. Step 1.3 does.

Seeds: 1,317,101 to 1,317,110 (`docs/research/seeds.json`, "audit-trainer-repeat"): the pairs 1,317,101, the evaluator 1,317,102,
fcpa6 1,317,103, wide-T 1,317,104. `repeat.sh` runs it all, `read_repeat.py` applies the reading.
