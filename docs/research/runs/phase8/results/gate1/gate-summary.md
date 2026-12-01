# Phase 8 gate, part 1: summary

Written by `tools/phase8_gate/job.py` on the machine (`docs/research/runs/phase8/README.md`, section 4, "The gate"). Complete.

**Part 1 alone decides nothing: the gate passes, and the certified file is promoted, only if part 1 and part 2 (G4, B0 in the arena and on the held-out tables) both pass.**

**Part 1: passed.** G1 passed, G2 passed, G3 passed.

## The plan

Gate files 16M, 64M, 256M, 1,024M (the stop rule stops at 1,024M); certified: 1,024M; G3's middle file 256M. N 46,000 deals on AIVAT, 96,000 on the plain figure; H 1,000,000 hands a seat.

| File | sha256 |
| ---: | --- |
| 16M | `b486b75ac34c4f698b85d0e8b6ceba7f4527b5371710951ae19c59bab584287a` |
| 64M | `9613d77b758dbbdef02f05e54cf080b1303a980df418fd77b0e15cba181ba5ab` |
| 256M | `9f1f737f8c342c10ae5c1cfa890d7927b389f432b6af19c0608b35c6bb76ec5c` |
| 1,024M | `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445` |

## The AIVAT check

- Identical agents: AIVAT -1.25 ± 1.62 bb/100: passes (within 2 SE of 0). 0 unknown, 0 unexplained decisions.
- Agreement: AIVAT minus plain -2.33 ± 1.10: fails. 0 unknown, 0 unexplained decisions.
- The gate reads **the plain figure**, N 96,000 deals.

## G1, the last beats the first (z >= 2.5)

| Match | Seeds | bb/100 | z | AIVAT beside |
| --- | ---: | ---: | ---: | ---: |
| 1,024M among five 16M (run) | 8101 | +21.90 ± 1.16 | +18.88 | +21.47 ± 0.81 |
| 1,024M among five 16M (repeat) | 8151 | +17.98 ± 1.15 | +15.61 | +18.39 ± 0.81 |

G1: passed.

## G2, no checkpoint loses to the one before (fails at z <= -2.5)

| Match | Seeds | bb/100 | z | AIVAT beside |
| --- | ---: | ---: | ---: | ---: |
| 64M among five 16M (run) | 8101 | +19.88 ± 1.16 | +17.09 | +19.51 ± 0.82 |
| 64M among five 16M (repeat) | 8151 | +16.19 ± 1.16 | +13.90 | +16.80 ± 0.81 |
| 256M among five 64M (run) | 8101 | +8.07 ± 1.07 | +7.51 | +8.40 ± 0.72 |
| 256M among five 64M (repeat) | 8151 | +7.01 ± 1.06 | +6.61 | +7.47 ± 0.71 |
| 1,024M among five 256M (run) | 8101 | +3.45 ± 0.99 | +3.49 | +3.36 ± 0.65 |
| 1,024M among five 256M (repeat) | 8151 | +3.02 ± 0.96 | +3.14 | +2.83 ± 0.63 |

G2: passed.

## Reported: the reversed lineup

16M among five 1,024M, seed 8101: -21.85 ± 1.13 bb/100 (z -19.32).

## G3, BR6 wins less against the last

BR6 at each seat, H 1,000,000 hands a seat; its win against a file is the mean of six seats. Passes if the win against the first minus the win against the last is at least 2.5 SE (unpaired), in the run and the repeat.

| Run | File | Win (bb/100) | Seats 0 to 5 |
| --- | ---: | ---: | --- |
| run (seed 1) | 16M | 115.74 ± 0.96 | 145.6, 98.9, 87.9, 112.9, 118.1, 131.1 |
| run (seed 1) | 1,024M | 6.09 ± 0.49 | 34.6, -21.8, -36.8, 13.5, 22.1, 24.8 |
| run (seed 1) | 256M (reported) | 13.91 ± 0.55 | 43.3, -9.4, -26.1, 19.4, 23.8, 32.4 |
| repeat (seed 2) | 16M | 115.69 ± 0.96 | 146.4, 94.6, 89.6, 113.4, 121.0, 129.1 |
| repeat (seed 2) | 1,024M | 5.56 ± 0.49 | 34.5, -19.7, -39.0, 14.5, 18.4, 24.7 |

- run: first minus last +109.65 ± 1.08 (z +101.82, needs 2.69): passes.
- repeat: first minus last +110.13 ± 1.08 (z +102.42, needs 2.69): passes.

G3: passed.

## Time and memory

Matches 94 s in all; 30 BR6 seats, 618 s each on average.
Peak memory 25.6 GB (g3-16M-t2-seat4-respond).
