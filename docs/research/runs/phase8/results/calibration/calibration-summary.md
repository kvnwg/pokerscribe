# Phase 8 calibration: summary

Written by `tools/calibration/job.py` on the machine (`docs/research/runs/phase8/README.md`, section 5). Every figure is from this run.

## 1. Speed

Training stopped by stage at 4,096,470,665 iterations, after 3.20 hours of training in 13 sessions (the longest save 16.3 s).

| | Iterations a second | States a second | States an iteration |
| --- | ---: | ---: | ---: |
| Whole run | 359,835 | 254,329,735 | 706.8 |
| Last third | 462,090 | 271,394,577 | 587.3 |

At the last third's speed, training hours from the checkpoint to each later stage: 8,192M 2.5 h, 16,384M 7.4 h, 32,768M 17.2 h.

## 2. Memory

Peak while training 32.6 GB; after the resume 10.0 GB at the peak (loaded in 11 s). Limit 120 GB: under it.

## 3. Huge pages

- Parts 1 and 2: on 459,497, off 459,658 iterations a second, 1.000 times as fast with them.
- Parts 3 and 4: on 460,926, off 460,219 iterations a second, 1.002 times as fast with them.
- Kept for the full run (only if faster in both pairs): no.

## 4. The change curve

| Stage | Change | Factor | Export (s) | Measure (s) |
| ---: | ---: | ---: | ---: | ---: |
| 16M | not measured | not measured | 9 | 0 |
| 32M | 0.1399 | not measured | 9 | 1 |
| 64M | 0.1232 | 0.881 | 9 | 1 |
| 128M | 0.1104 | 0.896 | 9 | 1 |
| 256M | 0.0990 | 0.897 | 9 | 1 |
| 512M | 0.0827 | 0.835 | 9 | 1 |
| 1,024M | 0.0641 | 0.775 | 9 | 1 |
| 2,048M | 0.0533 | 0.832 | 9 | 2 |
| 4,096M | 0.0441 | 0.827 | 9 | 2 |

The stop rule (a change of at most 0.08) says stop at 1,024M. Mean factor a stage 0.848. The change fell over the last 4 stages.

## 5. The gate's sizes

- AIVAT check, identical agents (a dry run): 1:strategy-64000000.bps, 5,000 deals, 165,292 hands a second on 64 threads. Main: +1.45 ± 4.59 bb/100. AIVAT: +2.34 ± 3.10 bb/100. AIVAT corrected 43,951 decisions, 0 unknown, 0 unexplained; 0 illegal actions.
- G1 sizing match: 1:strategy-64000000.bps, 4,000 deals, 245,535 hands a second on 64 threads. Main: +22.47 ± 5.87 bb/100, sd a deal 371.0, gate N 96,000 (needed 95,574). AIVAT: +18.74 ± 4.04 bb/100, sd a deal 255.8, gate N 46,000 (needed 45,425). AIVAT corrected 34,672 decisions, 0 unknown, 0 unexplained; 0 illegal actions.

## BR6 (one seat)

Seat 0, 600 s: 3,209,326,222 iterations (5,347,216 a second), peak 24.6 GB, 613 s in all. Its value at that seat: 75.81 ± 1.98 bb/100, measured in 5 s.
