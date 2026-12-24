# The faster trainer at full size: it misses its mark (24 December 2026, $0.63)

**Answer: no.** With 6.8 times less computing than R+ the new trainer's file is 1.6 bb/100 behind R+. With
4.2 times less it is still 0.5 behind. The rule written before the run says stop, so the new trainer makes no
full-size file for real use as it is now. Nothing was adopted. (`PLAN.md`; read with `prepare.py result`.)

| File | Rounds | Computing, against R+ | Alone among five of R+ | In the other five seats | Reads |
|---|---|---|---|---|---|
| p1 | 4.5M | 17.5 times less | -5.62 ± 0.31 | -5.84 ± 0.32 | behind |
| p2 | 9M | 11.8 times less | -3.42 ± 0.31 | -3.46 ± 0.31 | behind |
| **p3** (the pass mark) | 18M | 6.8 times less | **-1.73 ± 0.17** | **-1.41 ± 0.17** | **behind** |
| p4 | 36M | 4.2 times less | -0.59 ± 0.17 | -0.42 ± 0.17 | behind |

All measured, in bb/100. The attackers didn't run, because p3 had to pass first.

## What it means for the plan

- **The next full-size files use today's trainer**, with the speed-ups of #326. In this same run it made 754,613
  iterations a second in its first minute. So a file like R+ takes about 23 minutes and $0.60, one like R4 about
  1.5 hours and $2.30 (estimated from that minute). The bigger tree and the second stranger go on that way.
- **In the lab the new trainer stays.** With 10 card groups it needs 22.9 times less computing
  (`../../trainer_repeat/RESULTS.md`), and that result stands.
- **The plan's total hardly changes:** a full-size training costs a few dollars more than hoped.

## Why did the lab's 22.9 times shrink?

**The most likely reason, not yet tested:** the exported file is the average of the strategies played during
training. The new trainer updates the regrets of every hand of the trained player. But it adds to the average
only for the one hand that each other player was dealt. With 10 card groups such a visit feeds one group in 10.
With 200 it feeds one in 200. The average then stays thin while the regrets are far ahead.

What points that way (measured): 54% of the situations that p3 has visited have no average at all. In R+ it's 18%.

**Tested later the same day, for free: that is not the reason.** An average that every hand adds to is no better
(-0.03 ± 0.01 bb/100 after 18M rounds) and costs 2.4 times the time
(`docs/research/runs/trainer_average/RESULTS.md`).

## Speed: a slow start

| Rounds, on 64 threads | Rounds a second |
|---|---|
| 0 to 4.5M | 41,392 |
| 4.5M to 9M | 85,089 |
| 9M to 18M | 77,161 |
| 18M to 34.65M | 138,782 |
| 34.65M to 36M | 121,234 |

In one minute from a fresh start: 3,436 on 1 thread, 21,801 on 8, 80,442 on 32, 51,454 on 64. So the first minutes
on 64 threads are slow and the later ones aren't. The lock waits stayed the same all along (4.5 to 4.9 a round),
so they aren't the reason. The likely one is memory that is touched for the first time. Not tested.

**Did the slow start decide the test?** Not the reading: a quicker start makes a file cheaper, not stronger, and p3
and p4 are behind at any price. But the points were set from the slow minute. At the later speed the pass mark's
file would have had about 50M rounds, and by the trend it would be about 0.2 to 0.3 behind (estimated): a close call. The
trend also says that about 65M rounds would tie R+ (each doubling gained 2.3, 1.9 and 1.1). At the later speed that is
about 4 times less computing than R+, and about 3 times less than today's trainer with its speed-ups. Estimated, and
no attacker has seen such a file.

## Everything else

- **Memory at 64 threads:** 35.3 GB reserved, 6.5 GB in use at the end, 23.4 GB at the highest point (while a file is
  written).
- **Size of the numbers:** the highest regret stood at 1.9, 3.1, 4.1 and 6.0% of the largest number that fits. None was
  cut off.
- **Today's trainer** would need 24.1 core hours for R+'s iterations at its first minute's speed (R+ itself is counted
  at 33.9). p3 took 4.86 times less than that, p4 2.99 times.
- **The run:** one rented 64-core machine, 25 minutes, no restart, $0.63 of the $5.00 allowed. The machine is gone.
- **Files:** `results/verdict.json` is what the job wrote, `results/speeds.json` the figures of its reports. The small
  match files (5.8 MB) are kept with the run.

**What came after:** with 128 of the 666 hands updated on each deal the same trainer needs about half the computing again, in short trainings (`../../trainer_hands/RESULTS.md`).
