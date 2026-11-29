# Phase 7 gate: search against the blueprint at 200 big blinds

The job ended: every step is played.

Decision time, 200 hands on 4 threads:

| Street | Decisions | p50 | p95 | Max | Bound | Iterations (mean) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| flop | 140 | 1,583 ms | 4,493 ms | 5,927 ms | 40 s | 123 |
| turn | 96 | 4,883 ms | 13,507 ms | 14,762 ms | 65 s | 156 |
| river | 64 | 120 ms | 422 ms | 724 ms | 2 s | 281 |

Bounded: yes.

Pilot: 2,000 deals (seed 7501), 0.58 s a deal. Search, on aivat: +1.03 ± 15.28 bb/100, sd 684 a deal; plain: +27.69 ± 22.23, sd 994 (it would give N = 40,000). N = 30,000 deals (15 chunks of 2,000); at 2.5 SE it sees an edge of 9.9 bb/100.

| Match | Deals | Search, AIVAT bb/100 | z | Plain bb/100 | z | AIVAT minus plain | SE ratio | Unexplained decisions | Illegal actions | Hours |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| Gate (seeds 7601 on) | 30,000 | +20.88 ± 3.94 | +5.30 | +19.71 ± 5.72 | +3.44 | +1.17 ± 4.23 | 0.689 | 0 | 0 | 4.9 |
| Repeat (seeds 7701 on) | 30,000 | +21.02 ± 4.14 | +5.07 | +20.37 ± 5.92 | +3.44 | +0.65 ± 4.38 | 0.700 | 0 | 0 | 4.8 |
| Variant `modicum` (reported) | 8,000 | +9.26 ± 7.94 | +1.17 | +2.02 ± 11.42 | +0.18 | +7.24 ± 8.26 | 0.696 | 0 | 0 | 1.4 |
| Variant `final` (reported) | 8,000 | +14.51 ± 7.71 | +1.88 | +23.96 ± 11.47 | +2.09 | -9.45 ± 8.37 | 0.672 | 0 | 0 | 1.3 |

**The gate's head-to-head condition (beats the blueprint by 2.5 SE), read on aivat: +20.88 ± 3.94 bb/100, z +5.30, passes.**

The repeat, read the same way (for promotion): aivat, z +5.07, passes.

- `modicum` minus the gate agent, on aivat: -11.63 ± 8.87 bb/100 (z -1.31, not paired); plain -17.69 ± 12.77.
- `final` minus the gate agent, on aivat: -6.37 ± 8.66 bb/100 (z -0.74, not paired); plain +4.25 ± 12.82.

| LBR setting | Against the blueprint | Against search | Search minus blueprint (paired) | z |
| --- | ---: | ---: | ---: | ---: |
| `fcpa14` | +141.6 ± 35.6 (10,000) | -41.2 ± 33.9 (10,000) | -182.9 ± 33.7 | -5.42 |
| `b56_14` | +423.4 ± 33.2 (10,000) | +236.5 ± 30.4 (10,000) | -187.0 ± 33.9 | -5.51 |

LBR is reported, not judged.

