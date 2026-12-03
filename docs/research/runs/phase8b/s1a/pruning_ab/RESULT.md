# Plain against importance-weighted pruning on the lab: the readings (3 Dec 2026)

As declared in `declared.md` (written before either run): P (plain pruning) and W
(importance-weighted, IW), the free check's k10 index spec with the line at -300,000 big blinds,
64M iterations each on this container's 4 cores, P then W, alone. **Reported, not judged.** One
training run an arm: in the terms of `EVALUATION.md` this is a screen (look 1), never evidence
that one configuration is better; the free check's I and A (two runs of one spec) show how far
two runs move apart with nothing changed. Raw lines: `results/`.

## 1. How much pruning fired

**Deviation, found after P's training and before any reading:** reading 1 named the trainer's
lines, but `blueprint train` logs no pruning counters (only the cloud trainer's stage lines
do). Each checkpoint keeps every thread's counters, so they were read from the 64M checkpoints
with one more reader, `counters`, added to the record file `probe_frozen.rs`. A run saves once,
at its end, so "at each save" is at 64M only.

| | P (plain) | W (IW) |
| --- | ---: | ---: |
| Traversals that pruned (of 6 x 55.25M after the warm-up) | 314,918,572 (95.0%) | 314,929,660 (95.0%) |
| Actions pruned | 1,095,218,171 | 1,118,269,957 |
| Actions pruned an iteration after the warm-up | 19.8 | 20.2 |
| Actions a traversal that pruned | 3.48 | 3.55 |
| Nodes an iteration, the whole run | 690.8 | 690.5 |

By street at 64M (`regrets`), prunable pairs below -300,000 and at the floor (-3.1M):

| Street | P below the line | P at the floor | W below the line | W at the floor |
| --- | ---: | ---: | ---: | ---: |
| Preflop | 1,204 of 3,720,966 (0.032%) | 0 | 1,219 of 3,741,501 (0.033%) | 0 |
| Flop | 4,541 of 2,050,904 (0.221%) | 0 | 4,625 of 2,048,752 (0.226%) | 117 |
| Turn | 14,726 of 3,772,044 (0.390%) | 0 | 16,034 of 3,749,837 (0.428%) | 170 |

The river is never pruned. Neither run has a set with an action below the line and no positive
regret (regret matching's uniform fallback), nor a regret at the 32-bit cap (21.5M big blinds).
The largest regrets, preflop, flop, turn, river: P 9,232, 24,781, 17,169 and 11,132 big blinds;
W 10,431, 32,679, 36,922 and 57,795. Under IW a pair below the line keeps falling at the unpruned
rate, so W's lowest pairs reach the floor; P's sit just below the line (its lowest played regret
-859,018).

## 2. What it froze

Pairs below -300,000 that the run's own average plays at 1% or more, at sets of weight 1,000 or
more (`frozen`), with the mean set weight:

| Street | P: below, of them played | P: weight below and played, below, all pairs | W: below, of them played | W: weight below and played, below, all pairs |
| --- | ---: | --- | ---: | --- |
| Preflop | 1,204, 0 | 0, 2.9e4, 3.0e9 | 1,219, 0 | 0, 3.0e4, 3.0e9 |
| Flop | 4,541, 26 | 3.5e4, 9.2e4, 1.4e9 | 4,625, 25 | 1.8e4, 7.3e4, 1.4e9 |
| Turn | 14,726, 326 | 1.8e5, 2.7e5, 2.3e9 | 16,034, 379 | 1.8e5, 2.8e5, 2.2e9 |

The pairs below the line sit at sets 8,000 to 100,000 times lighter than the average prunable
pair.
The two runs have about as many played pairs below the line: under IW such a pair is not frozen
(it moves at the unpruned rate on average), so this count does not separate the two at this
scale.

## 3. BR6

`blueprint respond` with the free check's settings (256M iterations, 4 threads, seed 1,301,907;
1M valuation hands, seed 1,301,908; `results/br6-p.json`, `results/br6-w.json`):

| File | BR6, bb/100 |
| --- | ---: |
| P (plain, -300,000) | +4.74 ± 1.18 |
| W (IW, -300,000) | +4.04 ± 1.18 |
| I (free check, -3M, not rerun) | +3.89 ± 1.19 |
| A (free check, -3M, not rerun) | +5.51 ± 1.19 |

**W minus P: -0.69 ± 1.67 bb/100** (z -0.41), next to I minus A, -1.61 ± 1.68, two runs of one
spec. All four lie within 1.62 bb/100 of each other; `EVALUATION.md` puts BR6's training sd at
lab scale at 0 to 0.8 (95% upper end 5.0). Each response trained in about 1,530 s.

## 4. Time and memory

| Run | Training seconds | Iterations a second | Nodes an iteration | Resident at the end |
| --- | ---: | ---: | ---: | ---: |
| P | 3,350.3 | 19,106.8 | 690.8 | 1.11 GB |
| W | 3,373.2 | 18,979.1 | 690.5 | 1.09 GB |
| I (free check, -3M) | 3,951.7 | 16,196 | 767.5 | |
| A (free check, -3M, resumed at 12.96M) | 709.4 + 3,251.2 | 18,287 and 15,706 | 682.8 and 785.9 | |

At -3M the free check pruned almost nothing (943 of 9.5M pairs), so I and A stand for no
pruning. W took 0.7% longer than P for the same nodes (IW's weighting). Both took about 15% less
time than I and A, with about 10% fewer nodes an iteration over the run (the skipped nodes are
at rarely visited sets, likely out of cache, so time falls faster than nodes; not measured
apart). One run each, on different days, so the 15% is indicative; the audit's branches
(`runs/phase8b/cfr_pruning/audit/savings_declared.md`) measure it paired. The tables are the
same size in all four (about 0.60 GB): pruning saves no memory here.
