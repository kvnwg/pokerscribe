# Independent review: the bigger tree with 128 hands a deal

24 December 2026, on commit 5e5b9f6. $0 spent. "Measured" is my own run or sum, "estimated" says so.

**The job and the price are sound. The weak spots: when the speed is read, how far behind the exam really allows, and which rules tonight's free test has to pass.**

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

- So "L4096's training is enough" (24 to 49 minutes) is too kind, and 60 minutes instead of 90 can cost much of the chance, not only "0.16 to 0.28".
- The looks allow 2.0 and 1.25 behind, and **no rule reads the last file**. A file 1.0 behind R4 ends as "trained", and $3.25 buys an exam it can't pass.
- **Fix:** one rule in `LAUNCH.md` before step 7: if the longest file reads 0.6 or more behind R4 (error about 0.15), no exam before the owner has seen that figure. Correct the two sentences in `PLAN.md`.

**3. Tonight's free test has looser rules than those in force.**
- `../../big_tree/PLAN.md` (lines 61 to 68) has rules in force since 11:51 UTC: #302's three files at 256 million first, and "any other outcome: this tree isn't trained". `../NEXT.md` has four others and
  doesn't name them. Missing here: behind by 3 errors at any single table, over 5% of decisions off the tree, ask from 0.1 behind among strangers, and a look at Route L's tree. **Fix:** write down which
  set holds, before the result is opened.
- Rule 4 will probably send it to the owner (estimated): this tree was 29.6 ± 1.0 behind against bots that always raise the pot, with today's trainer. Tell the owner that this is likely.
- In its favour: it compares at equal time, where this tree has a third of the training a situation. The paid file gets about 0.8 of R4's. So a pass says more than it seems.
- **It ran out of memory, and the author found it before me** (97da634: a swap file, and 24.9 million rounds instead of a time). My own run agrees: 3.15 times the memory of today's tree, so about 20 GB. The
  count of rounds is fair (0.887 of the speed test, as today's tree had). One gap: after 4 hours the program writes the file however few rounds it has, and the reader doesn't look. **Fix:** check that it
  says 24.89 million before reading the rules.

**4. A Spot stop can cost $2.00, not $1.17.** The plan counts 30 minutes of training and 15 of building. But a 99 GB checkpoint takes 22 minutes to upload at 75 MB/s and can't go up in the two minutes'
notice, so the newest one in the bucket is up to an hour old. One of the ten paid runs I found in the records had a stop. My timeline of the job, one stop at every possible minute (estimated):

| Upload speed | Extra minutes: mean, worst | Stops after which $6 no longer reaches the longest file |
| --- | --- | --- |
| 150 MB/s | 37, 65 | 14% |
| **75 (measured once)** | **43, 76** | **31%** |
| 50 | 52, 89 | 60% |

- Then only the third file exists, and it doesn't sit the exam: $6 for no file. Saving every 15 minutes makes it worse (45%), because the uploads queue.
- **Fix:** put these figures in `PLAN.md` and `LAUNCH.md`, and ask the owner for a cap of $7 in the same question: with it one stop never costs the longest file, even at 50 MB/s (same timeline).

**5. "3.5 to 7 times less computing" holds only at its lower end.** The new trainer's lead shrinks with length: at its later speed it is 7.3, 5.8, 5.2 and 4.2 times at 4.5, 9, 18 and 36 million rounds (measured
from the paid run's points). `../NEXT.md` says so and then stops applying it. Carried on to 90 minutes, this file gets about 0.8 of R4's training a situation (0.7 to 1.0), so by training alone about
-0.2 to 0.0 against R4, not up to +0.16. The decision survives: at 3 times it is still 1.6 times L4096's training. **Fix:** make the table's range 3 to 4.5.

**6. `off6` was promised and is gone.** With half-pot and two-pot raises an attacker wins 2.52 ± 0.61 more from this tree than from today's in flops of three or more, and 5.31 ± 0.30 in limped pots. The first
plan answered that with `off6` on the finished file, reported only. Neither this plan nor `exam/next/` runs it, so nobody sees that hole. **Fix:** put it back as a step at $0, or say that
it was dropped. The first review also asked that the owner is told this: against the outside bot such a file is probably about 1 behind R4 (L4096: 1.41). This plan's first table leaves it out.

## Checked and right

- `length.py` gives every figure of the plan: 163 minutes, $4.24, $1.559 an hour, $2.26 for a stop at a third.
- The tree's size: 3,856,120,284 situations, 8,250,834,215 slots, 99.0 GB a checkpoint (measured with `blueprint size`). The 520 GB disk fits.
- The card tables built here from nothing have the config's three sha256s.
- No number should be cut off: 14 to 17% of the top at this length (estimated from the paid run's four points), 27% at worst.
- All tests of `tools/hands_file` and `tools/big_tree` pass. A checkpoint keeps the 128 hands, and a restart keeps the lengths once they are written.
- Many threads lose no update: each is under its group's lock.
- One training each is enough for the ten tables together: at 200 groups second trainings agreed within 0.2 (`../../big_tree/free_check/README.md`). At a single table it isn't (1 to 4).
- The next exam takes this run's file by itself (`exam/next/prepare.py` knows this kind of run).
- The first review's other findings are answered: the late small files, the lost line, the margin of 30 minutes, the third file, the chance of 0.5 to 0.8. Two aren't (finding 6).

**Launch after these fixes (1 to 4 before the launch, 5 and 6 on paper), and only if tonight's test passes:** the job itself is sound, but a slow start could set all four lengths wrong, and nothing keeps
a file that is clearly behind out of the exam.
