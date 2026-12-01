# Phase 8 gate, part 2 (G4): summary

Written by `tools/phase8_gate/g4.py` on the machine (`docs/research/runs/phase8/README.md`, section 4, "The gate"). Complete.

**Part 2 alone decides nothing, as part 1 alone doesn't: the gate passes, and the certified file is promoted, only if part 1 (the AIVAT check, G1, G2, G3) and part 2 (G4) both pass.**

**G4: failed.** The arena failed, the held-out tables failed.

## The file

- The certified file, 1,024M (`strategy-1024000000.bps`, 5,881,958,696 bytes), of the gate files 16M, 64M, 256M, 1,024M.
- Its sha256 `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`: part 1's `gate-plan.json` should give the same for this file.
- Memory: the machine 134.8 GB; the arena needs 107.2 GB, the tables 30.2 GB.
- The bindings built here: sha256 `96f84e18a853b61d62b16de93f1a7d941475a13f53cbffc7765e7edb761c0133`, cargo 1.100.1 (3acc79c0c 2026-11-05), Python 3.11.2.

## The arena: the file among five B0 (z >= 2.5 on the plain figure)

Sizing match (seed 8201 on): the file +2.99 ± 4.90 bb/100, sd 310.1 a deal: N 10,000 deals (needed 6,011).

| Match | Seeds from | bb/100 | z | AIVAT beside |
| --- | ---: | ---: | ---: | ---: |
| run | 8301 | +2.54 ± 3.20 | +0.79 | +2.57 ± 2.51 |
| repeat | 8351 | +8.40 ± 3.15 | +2.67 | +5.53 ± 2.49 |

The arena: failed.

## The held-out tables: the blueprint minus B0 in the app's seat

On the "replayed 6 times" figure, the four tables pooled (each deck of each table one unit); z >= 2.5 in the run and the repeat.

| Table | Run: bb/100 | z | Repeat: bb/100 | z |
| --- | ---: | ---: | ---: | ---: |
| heldout | -25.49 ± 4.01 | -6.36 | -29.72 ± 3.85 | -7.71 |
| regulars | -24.47 ± 4.17 | -5.87 | -24.41 ± 4.02 | -6.08 |
| switchers | -72.90 ± 6.20 | -11.76 | -70.63 ± 6.12 | -11.55 |
| wildcards | -28.80 ± 3.98 | -7.24 | -36.82 ± 4.14 | -8.90 |
| **pooled** | -37.91 ± 2.35 | -16.15 | -40.40 ± 2.32 | -17.44 |

The held-out tables: failed (seeds 8501 and 8551).

## Reported, not judged

- One B0 among five of the file, seed 8301 on: B0 -5.59 ± 3.18 bb/100 (z -1.76).
- stations (a tuning table): -59.62 ± 6.20 bb/100 (z -9.62).
- mixed (a tuning table): -36.37 ± 4.27 bb/100 (z -8.51).

## Checks

- B0 in the arena: 1,076,725 instructions; not legal as said: none; the simulator's always-wrong checks: none.
- tables-8501-heldout: 4126 of 20004 hands differ; the strategy asked 35046 times, 1 the engine could not replay; problems none.
- tables-8501-regulars: 3866 of 20004 hands differ; the strategy asked 33255 times, 6 the engine could not replay; problems none.
- tables-8501-switchers: 3960 of 20004 hands differ; the strategy asked 34229 times, 5 the engine could not replay; problems none.
- tables-8501-wildcards: 4053 of 20004 hands differ; the strategy asked 34585 times, 2 the engine could not replay; problems none.
- tables-8551-heldout: 4041 of 20004 hands differ; the strategy asked 35138 times, 8 the engine could not replay; problems none.
- tables-8551-regulars: 3823 of 20004 hands differ; the strategy asked 33388 times, 7 the engine could not replay; problems none.
- tables-8551-switchers: 3940 of 20004 hands differ; the strategy asked 34277 times, 6 the engine could not replay; problems none.
- tables-8551-wildcards: 4027 of 20004 hands differ; the strategy asked 34586 times, 6 the engine could not replay; problems none.
- tables-8501-stations: 4993 of 20004 hands differ; the strategy asked 40364 times, 9 the engine could not replay; problems none.
- tables-8501-mixed: 4000 of 20004 hands differ; the strategy asked 34636 times, 3 the engine could not replay; problems none.

## Time and memory

- g4-bindings.json: 10 s
- g4-b0-size.json: 138 s
- g4-b0-gate.json: 332 s
- g4-b0-repeat.json: 343 s
- g4-tables-8501-heldout.json: 65 s
- g4-tables-8501-regulars.json: 63 s
- g4-tables-8501-switchers.json: 72 s
- g4-tables-8501-wildcards.json: 70 s
- g4-tables-8551-heldout.json: 67 s
- g4-tables-8551-regulars.json: 61 s
- g4-tables-8551-switchers.json: 69 s
- g4-tables-8551-wildcards.json: 71 s
- g4-b0-one.json: 240 s
- g4-tables-8501-stations.json: 94 s
- g4-tables-8501-mixed.json: 65 s
- Memory in use at the peak 104.2 GB (b0-one); the least available 30.6 GB (b0-one).
