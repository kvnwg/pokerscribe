# Training smoke test: rehearsal on today's tree (limps off, dense, plain pruning)

2026-12-03 02:30 UTC to 2026-12-03 02:55 UTC, commit ca3752d, on 4 cores, x86_64, 16.9 GB. `blueprint` sha256 b4feb442e94f.

## The tree

- 6 players, 100 big blinds, menu `six-lean`, limps `menu`, layout `dense`, pruning `{"warmup": 8750000, "threshold": -3000000.0, "probability": 0.95}`.
- Tables `/tmp/claude-0/-home-user-pokerscribe/83c713df-1587-5d01-8ff0-0841dc4f5090/scratchpad/abstraction/k10` (10 buckets), 4 threads, training to 16,000,000 with stages from 1,000,000 at each doubling.

## 1. Convergence (the stop rule's readings, lab scale)

| Stage | Change | Factor | Export (s) | Peak so far (GB) |
| ---: | ---: | ---: | ---: | ---: |
| 1,000,000 | n/a | n/a | 0.8 | 2.89 |
| 2,000,000 | 0.1559 | n/a | 5.6 | 3.26 |
| 4,000,000 | 0.1331 | 0.854 | 0.9 | 3.28 |
| 8,000,000 | 0.1127 | 0.847 | 0.8 | 3.32 |
| 16,000,000 | 0.0978 | 0.868 | 0.9 | 3.35 |

The stop rule (0.08) is not met in this run.
Lab extrapolation, not the full run's: 2 more doublings (about 64,000,000 iterations) if the last factor held.

Training: 16,000,000 iterations in 593 s (26,981 a second on 4 threads, saves included as the trainer counts them), 5 sessions, the longest save 28.2 s.

## 2. Memory against the model

| | Measured (GB) | Model (GB) | Share | Passes (at most 1.10) |
| --- | ---: | ---: | ---: | --- |
| Base (the process when training starts) | 0.61 | | | |
| Resident at a session's end | 2.45 | 2.70 | 0.91 | yes |
| Peak, exports included | 3.35 | 3.63 | 0.92 | yes |

The model at k200 for this tree: arrays 35.46 GB, an export adds 16.96 GB, a checkpoint 35.29 GB.

## 3. Checkpoint recovery (one thread)

Stopped by SIGTERM at 551,572 iterations, resumed at 551,572, to 2,000,000. **Exact**: checkpoint equal, strategy-500000.bps equal, strategy-1000000.bps equal, strategy-2000000.bps equal, changes equal.

Negative control (a copy of the stopped run resumed on two threads, which don't repeat to the bit): its checkpoint differs from the straight run's, as it must.

## 4. The full run's cost, projected (a hypothesis)

- Measured here: this tree 34,066 iterations a second against Mark 3's algorithm on the same tables 23,640 (`bench`, reference, candidate, candidate, reference): 1.441 times.
- Mark 3 to its stop stage: 274,923 a second on 64 threads at k200 (`docs/research/runs/phase8/results/calibration/stages.jsonl`), so this tree 396,178.
- Information sets at k200 against `six-lean`'s: 1.00 times. Memory at an export's peak at k200: 53.03 GB, so c4a-highcpu-64 (128 GB) at $1.5133 an hour.

| Case | Iterations to the stop | Hours | Core-hours | Cost |
| --- | ---: | ---: | ---: | ---: |
| low | 1,024,000,000 | 0.72 | 46 | $1.09 |
| central | 1,024,000,000 | 0.72 | 46 | $1.09 |

Not counted: boot, the build and the tables (about 0.3 h in Phase 8), the export and change measure at each doubling, checkpoint saves (12 bytes a slot in the dense layout), the doubling curve's matches and the gate.

## 5. Against the current best: TODO

TODO: not run (it depends on Kevin's limp choice and the pruning mode).

- this smoke test's lab blueprint (strategy.bps of the training run)
- the current best at lab scale: a lab six-lean with S1a's fixes at the same core-hours, and B0
- the seven tuning tables (TUNING_TABLES; never the held-out ones), paired
- LBR6-wide-T (never LBR6-wide-H)
- an arena among five B0, and an arena among five of the lab baseline
- off-tree shares and limp shares
- limps and the wider menu each left out at lab scale (leave-one-out, ROADMAP 2.9)
- seeds: the allocation s1b-free-check (docs/research/seeds.json)

## Flags

None.
