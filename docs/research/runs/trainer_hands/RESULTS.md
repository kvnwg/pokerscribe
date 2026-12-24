# How many hands a deal? 128 beats all of them (24 December 2026, $0)

**Unfinished: the three-player table, the bigger tree and the second six-player trainings are still running.** What is below is read.

**The question** (`PLAN.md`). Today's trainer deals the trained player one hand and updates that one. The new trainer updates all 666 hands it could hold. Is a handful
of hands on more deals better, with 200 card groups?

**The answer so far: yes, but not a small handful.** 128 or 32 hands a deal beat all 666 at the same processor time, and all of them beat today's trainer by far, in short trainings. 8 hands
are too few. 128 hands need about half the computing that all hands need for the same strength.

## Six players, 40 minutes on 4 threads each (measured)

Edge over a stranger that sorts cards differently: half of what the file wins alone among five strangers, minus what a stranger wins alone among five of the file. bb/100, ± one standard
error of the cards. 400,000 deals, the same for all.

| Hands a deal | Rounds a second | Rounds in 40 minutes | After 20 minutes | After 40 minutes | Minus all hands, same deals |
| --- | --- | --- | --- | --- | --- |
| 1 (today's trainer) | 35,454 | 70.3M | -3.40 ± 0.05 | +1.27 ± 0.05 | -6.85 ± 0.04 |
| 8 | 20,273 | 50.9M | +6.01 | +7.58 ± 0.04 | -0.54 ± 0.03 |
| 32 | 18,304 | 43.3M | +7.98 | +8.58 ± 0.04 | +0.46 ± 0.03 |
| **128** | 12,957 | 27.6M | +7.96 | **+8.63 ± 0.04** | **+0.51 ± 0.03** |
| All 666 | 7,903 | 14.6M | +6.96 | +8.12 ± 0.04 | |

- **128 hands pass both bars**, the brief's (0.5 ahead of today's trainer) and mine (0.5 ahead of all hands), the second one only just. 32 hands miss mine by 0.04 and are level with 128.
- **The lead over all hands shrinks with time:** 1.00 after 20 minutes, 0.51 after 40.
- **The attacker sees no price.** fcpa6 (100,000 deals, the same cards) wins +0.85 ± 1.28 more from the file of 128 hands than from today's trainer's, and -1.10 ± 1.27 from the one of 32.
- The project's own evaluator reads the same: +8.40 ± 0.18 for 128 hands, where the exact one says +8.63 ± 0.04.

## Four players, 30 minutes on one thread each, two trainings (measured)

| Hands a deal | After 15 minutes | After 30 minutes | Minus all hands at 30 minutes (first training) |
| --- | --- | --- | --- |
| 1 (today's trainer) | -7.78, -8.87 | -0.54, -1.44 | -10.72, -11.61 |
| 32 | +9.87 | +11.15 | +0.98 |
| **128** | +10.22, +10.18 | **+11.47, +11.44** | **+1.30, +1.26** |
| All | +7.60, +7.28 | +10.17, +9.90 | -0.28 (the second) |

Errors of the cards are 0.04 to 0.07. **The luck between two trainings** is 0.03 with 128 hands, 0.3 with all hands and 0.9 with today's trainer. So a gap of 1.3 between 128 and all hands isn't luck.

fcpa6 (100,000 deals, the same cards) wins 4.38 ± 1.82 less from the file of 128 hands than from today's trainer's, and 1.87 ± 1.81 less from the one of all hands. No price here either.

**This table doesn't stand in for a long training.** Each situation that play reaches was trained about 5 times here, as in the six-player runs. R+ had 42, R4 134 (`PLAN.md`, corrected at 14:56 UTC).
I first wrote that it stood where R+ stands. That was wrong.

## In money: how many times less computing for the same strength

| Compared | Figure | |
| --- | --- | --- |
| 128 hands against all hands, six players | about 1.8 times less: 128 hands have after 20 minutes nearly what all hands have after 40 | Measured, short trainings |
| 128 hands against all hands, four players | about 2 times less | Measured, short trainings |
| All hands against today's trainer, full size | 2.2 to 2.6 times less as paid, 4 to 7 at the later speed, less the longer it runs | From the paid run (`../fast_trainer/full_size/`), turned into time in `NEXT.md` |
| 128 hands against today's trainer at R4's length | 3.5 to 7 times less | **Estimated**, until the three-player table is read |

## What next

`NEXT.md`: what a full-size file would gain, and the test of the bigger tree. `full_size/`: the job, its settings and its dry run. Nothing is launched.
