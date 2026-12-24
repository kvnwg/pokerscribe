# Independent review: the bigger tree with 128 hands a deal

24 December 2026, on commit 5e5b9f6. $0 spent. "Measured" is my own run or sum, "estimated" says so. Finding 4 and the best length were written again after the manager's two questions.

**The job and the price are sound. The weak spots: when the speed is read, how far behind the exam really allows, and what a Spot stop costs.**

## Findings, worst first

**1. The four lengths are fixed from minutes 6 to 12, when this trainer may still be slow.** The only run of it on 64 threads made 41,000, 85,000 and 77,000 rounds a second in its first 280 seconds, then
139,000 (`../../fast_trainer/full_size/results/speeds.json`). Why is "not tested". The new tree is 2.8 times as big, so a slow start may last longer.
- How it goes wrong: a start at half speed reads about 78,000, which is exactly the stop bar. Just under it, a good run is stopped. Just over it, the "90-minute" file gets half its rounds and nobody
  notices. Half the rounds cost about 0.3 to 0.7 among strong files (`length.py`), and finding 2 says what that does.
- How sure: the slow start is measured, once. That it comes back is a guess: on 4 threads the speed falls from the start instead (13,600 to about 11,000), and today's trainer on 64 threads was steady.
- **Fix:** set the third and fourth length again from the speed between the first and the second file (from the clock only, never from a result). At minute 12 stop only under 40,000, and apply the
  78,000 at the second file.
- A stop for speed costs about $1.40, not $0.90: the supervisor counts it as a crash, restarts it three times, then uploads a 99 GB checkpoint (22 minutes).

**2. At 0.45 behind the chance to pass is even. The plan reasons with 0.75.** It is the lower end of the error that must stay above -0.75, among all strong files and among the
strangers alone (`tools/exam/read.py`). Measured with `../../exam/next/chances.py`, 3,000 exams a cell, the file's strength lowered at every table:

| Lowered by | 0 | 0.2 | 0.4 | 0.6 | 0.8 |
| --- | --- | --- | --- | --- | --- |
| Adopted, case 1 (as in the lab) | 1.00 | 0.98 | 0.75 | 0.22 | 0.02 |
| Adopted, case 2 (half of the gains) | 0.91 | 0.73 | 0.25 | 0.02 | 0.00 |

- So "L4096's training is enough" (24 to 49 minutes) is too kind, and 60 minutes instead of 90 can cost much of the chance, not only "0.16 to 0.28" (table below).
- The looks allow 2.0 and 1.25 behind, and **no rule reads the last file**. A file 1.0 behind R4 ends as "trained", and $3.25 buys an exam it can't pass.
- **Fix:** one rule in `LAUNCH.md` before step 7: if the longest file reads 0.6 or more behind R4 (error about 0.15), no exam before the owner has seen that figure. Correct the two sentences in `PLAN.md`.

**3. Tonight's free test had looser rules than those in force.**
- `../../big_tree/PLAN.md` (lines 61 to 68) has rules in force since 11:51 UTC, and `../NEXT.md` has four looser ones and doesn't name them. **Settled by the manager before any result:** both sets hold,
  with two trainings of each tree and the luck of a training in every error. `../NEXT.md` should say so before the result is opened.
- Rule 4 will probably send it to the owner (estimated): this tree was 29.6 ± 1.0 behind against bots that always raise the pot, with today's trainer. Tell the owner that this is likely.
- In its favour: it compares at equal time, where this tree has a third of the training a situation. The paid file gets about 0.8 of R4's.
- **It ran out of memory; the author found it before me** (97da634: a swap file, and 24.9 million rounds instead of a time). My own run agrees: about 20 GB. The count of rounds is fair. One gap: after 4 hours
  the program writes the file however few rounds it has, and the reader doesn't look. **Fix:** check for 24.89 million first.

**4. A Spot stop can cost $2.00, not $1.17, because the settings delete the disk. Another setting fixes it.** `TERMINATION_ACTION=DELETE` removes the machine and its disk, so a new one starts from the bucket. A 99 GB
checkpoint takes 22 minutes to upload at 75 MB/s, so the newest one there is up to an hour old. With `STOP`, the tool's own default, the disk stays and `recover` starts the same machine again. That has
worked once in a paid run (`../../s1b/searcher_check/RESULTS_RPLUS.md`, back after 2 minutes). One of the ten paid runs I found had a stop. My timeline, one stop at every possible minute, 75 MB/s (estimated):

| After a Spot stop | Extra minutes: mean, worst | Stops after which $6 no longer reaches the 90-minute file |
| --- | --- | --- |
| Disk deleted (as set now) | 43, 76 | 31% (at 50 MB/s 60%, with a $7 cap 0%) |
| Disk kept, the save in the two minutes' notice is cut off | 16, 40 | 0% |
| Disk kept, that save is made (it needs 100 to 118 seconds) | 6, 8 | 0% |

- **Fix:** `TERMINATION_ACTION=STOP`, and `RECREATE_AFTER_FAILED_STARTS=30`: after 3 failed starts, the default, `recover` deletes the disk after all and goes to another zone. The test that expects `DELETE` changes too.
- The price of it: if the machine is stopped by its time limit, or `recover` isn't running, the disk bills about $2.65 a day until somebody deletes it. A normal end still deletes everything
  (`DELETE_WHEN_FINISHED`). So `LAUNCH.md` has to say that `leftovers` must find nothing, the same day.

**5. "3.5 to 7 times less computing" holds only at its lower end.** The new trainer's lead shrinks with length: at its later speed it is 7.3, 5.8, 5.2 and 4.2 times at 4.5, 9, 18 and 36 million rounds (measured
from the paid run's points). `../NEXT.md` says so and then stops applying it. Carried on to 90 minutes, this file gets about 0.8 of R4's training a situation (0.7 to 1.0), so by training alone about
-0.2 to 0.0 against R4, not up to +0.16. The decision survives: at 3 times it is still 1.6 times L4096's training. **Fix:** make the table's range 3 to 4.5.

**6. `off6` was promised and is gone.** With half-pot and two-pot raises an attacker wins 2.52 ± 0.61 more from this tree than from today's in flops of three or more, and 5.31 ± 0.30 in limped pots. The first
plan answered that with `off6` on the finished file, reported only. Neither this plan nor `exam/next/` runs it, so nobody sees that hole. **Fix:** put it back as a step at $0, or say that
it was dropped. The first review also asked that the owner is told this: against the outside bot such a file is probably about 1 behind R4 (L4096: 1.41). This plan's first table leaves it out.

## The best length for the money

**120 minutes, with files at 30, 60, 90 and 120.** 90 to 150 are nearly level. Estimated with the exam's own reader: the three cases weighed 0.45, 0.35 and 0.20, this file's training a situation at 90 minutes
0.55, 0.8 or 0.95 of R4's, and a loss among strong files that nobody has seen yet of 0, 0.3 or 0.5. **Those weights are my judgement, so trust the steps between the rows, not the chances themselves.**

| Minutes | Price | Chance: no hidden loss, 0.3, 0.5 | On average | Training and exam, for each file adopted | Strength the last step adds, a dollar |
| --- | --- | --- | --- | --- | --- |
| 60 | $3.46 | 0.78, 0.43, 0.13 | 0.45 | $15.00 | 0.32 |
| 90 | $4.24 | 0.81, 0.62, 0.29 | 0.57 | $13.10 | 0.18 |
| **120** | **$5.01** | 0.82, 0.69, 0.40 | **0.63** | **$13.00** | 0.11 |
| 150 | $5.79 | 0.81, 0.72, 0.47 | 0.67 | $13.50 | 0.07 |

- More time only pays as insurance: without a hidden loss 60 minutes are nearly enough. The project's line of 0.025 a dollar would allow even four hours.
- The cap for 120 minutes: $7, with the disk kept (worst stop $1.10, margin $0.78). With the disk deleted, 24% of the stops would still cost the longest file.
- The 15-minute file goes: nothing is decided with it. The 90-minute file is then the third, and may sit the exam if a stop costs the last one (0.57 against 0.63).
- The looks move to the first two files, `{"p1": 2.0, "p2": 1.25}`, with p1's matches at 2 million deals. `check_config` accepts this (measured). The discounts' end and the largest number of rounds grow
  with the length, 27% and twice the plan's.

## Checked and right

- `length.py` gives every figure of the plan: 163 minutes, $4.24, $1.559 an hour, $2.26 for a stop at a third.
- The tree's size, 99.0 GB a checkpoint (measured with `blueprint size`), and the 520 GB disk. The card tables, built here from nothing, have the config's three sha256s.
- No number should be cut off: 14 to 17% of the top after 90 minutes (estimated from the paid run's four points), 27% at worst.
- All tests of `tools/hands_file` and `tools/big_tree` pass. A checkpoint keeps the 128 hands, a restart keeps the lengths, and many threads lose no update.
- One training each is enough for the ten tables together: at 200 groups second trainings agreed within 0.2 (`../../big_tree/free_check/README.md`). At a single table it isn't.
- The next exam takes this run's file by itself. The first review's other findings are answered here, all but the two in finding 6.

**Launch after these fixes (1 to 4 before the launch, 5 and 6 on paper), and only if tonight's test passes:** the job itself is sound, but a slow start could set all four lengths wrong, and nothing keeps
a file that is clearly behind out of the exam.
