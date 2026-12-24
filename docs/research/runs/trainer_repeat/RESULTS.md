# Is the new trainer really that much faster? Yes: about 23 times ($0)

23 December 2026. `PLAN.md` was written before the runs. Two new training seeds against another old file (S_3), alone on a free
machine with 4 cores. ± is one standard error.

**Verdict by the plan's rule: it repeats.** Both factors had to be 4 or more.

| Training seed | Ties the old 512M file after | Factor, processor time | Factor, clock |
| --- | --- | --- | --- |
| 1 (the audit's, against S_4) | 820 s | 23.5 | 24.2 |
| 2 | 802 s | 22.7 (18.6 to 25.8 for one error) | 24.7 |
| 3 | 807 s | 22.6 (18.7 to 25.4) | 24.5 |
| **All three (geometric mean)** | | **22.9 (lowest 22.6, highest 23.5)** | 24.5 |

**The number to quote is 22.9, with the lowest and the highest beside it.** It says: at lab size, with 10 card groups and 4 threads, the
new trainer needs about one 23rd of the computing for a file that is as strong.

| New file minus the old 512M file (half the difference of both seatings) | 300 s | 820 s | 1,800 s | 3,600 s |
| --- | --- | --- | --- | --- |
| Seed 2 | -0.88 | +0.02 | +0.43 | +0.63 |
| Seed 3 | -0.95 | +0.01 | +0.46 | +0.65 |

Each ± 0.11. The project's own evaluator agrees for the 820 second files: +0.06 ± 0.22 and +0.13 ± 0.22.

**Attackers.** What they win from the 820 second files, minus what they win from the old one:

| | Seed 2 | Seed 3 | With the first test |
| --- | --- | --- | --- |
| fcpa6 | -0.8 ± 1.0 | -0.1 ± 1.0 | +0.2 ± 0.7 |
| wide-T | +7.4 ± 6.2 | +4.9 ± 6.1 | **+7.4 ± 4.6** |

fcpa6's lean from the first test is gone. wide-T leans against the new file for the third time, by 1.6 errors together. That's under the 2
errors at which the plan would act, so it isn't shown. It isn't ruled out either: the full-size run plays both attackers (step 1.4).

**Memory** of the whole process: 0.9 to 1.0 GB in every training.

## Limits

- Lab size. 200 card groups, 64 threads and a full-size file are step 1.3 (`../fast_trainer/full_size/`).
- Part of the old file's processor time is an estimate: 16,966 of 71,598 seconds. A container restart cut that part of its log. It was
  estimated from the part before it, before the comparison was read. The clock's factor doesn't use it.

## Files

`results/`: every raw file, `steps.txt` with the times. The verdict comes from:

```
python3 -I docs/research/runs/trainer_repeat/read_repeat.py docs/research/runs/trainer_repeat/results 71598 19798
```
