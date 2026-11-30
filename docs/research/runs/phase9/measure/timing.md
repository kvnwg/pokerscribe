# Phase 9 sizing: what was measured here (30 Nov 2026)

On this container: 4 vCPU, Intel Xeon at 2.1 GHz, 15 GB, rustc 1.97.0, release build of main at
aa03d36. Sizing only: nothing here is a result, and no blueprint, leaf table or network was used.

## Turn solves with random ranges (`subgame-solve`)

Spots made by `mkspot.py SEED SPR OUT`: a random turn board, pot 100, both stacks SPR x 100,
DeepStack's recursive range procedure for both players (with a shuffled order standing in for
its hand-strength order), every live combo (1,128 a side). The turn menu is like the search's
at 200bb (bets of 0.33, 0.75 and 1.5 of the pot and all in; raises of 0.75 and all in; two
raises after the bet), the river menu the turn search's "075" (0.75 of the pot or all in, then
all in). "Pruned" leaves out combos under 0.1% of the largest weight, the search's own rule
(473 to 736 combos a side kept).

```
python3 mkspot.py 2 23.6 s2.json
subgame-solve s2.json --out /dev/null --target-exploitability 0.5 --threads 4 --max-iterations 3000
```

| Seed | SPR | Ranges | Target | Threads | Iterations | Time |
| ---: | ---: | --- | --- | ---: | ---: | ---: |
| 1 | 23.6 | full | 1% | 4 | 173 | 23.6 s (6,946 decision nodes) |
| 2 | 23.6 | full | 1% | 4 | 154 | 21.5 s |
| 3 | 23.6 | full | 1% | 4 | 194 | 28.4 s |
| 3 | 23.6 | full | 1% | 1 | 194 | 89.0 s |
| 4 | 8 | full | 1% | 4 | 97 | 11.5 s |
| 5 | 4 | full | 1% | 4 | 70 | 5.0 s |
| 6 | 1.5 | full | 1% | 4 | 40 | 1.2 s |
| 2 | 23.6 | full | 0.5% | 4 | 218 | 30.3 s |
| 2 | 23.6 | pruned | 0.5% | 4 | 218 | 18.0 s |
| 2 | 23.6 | pruned | 0.5% | 1 | 218 | 54.0 s, peak 775 MB |
| 3 | 23.6 | pruned | 0.5% | 4 | 275 | 23.9 s |

- 4 threads are 3.0 to 3.1 times one thread.
- 0.5% instead of 1% costs 1.4 times (seed 2); pruning saves 40% (seed 2).
- On a c4a Axion core (taken as 1.15 of these threads, as in Phase 7's sizing): a deep pot about
  47 to 63 core-seconds, SPR 8 about 26, SPR 4 about 11, SPR 1.5 about 3 (the last three scaled
  from the 1% full-range runs by 1.4 and 0.6). The plan uses **40 core-seconds an example (30
  to 60)**: 5,760 an hour on a c4a-highcpu-64 (3,840 to 7,680), about $0.26 per 1,000 at $1.48
  an hour.
- 64 deep solves at once need about 50 GB, inside the machine's 128 GB.

## River solves with random ranges

`mkriver.py SEED SPR OUT`: the same, on a random river board, the blueprint's menu (bets 0.33,
0.75, 1.5 and all in; raise 0.75 and all in), pruned, one thread, to 0.5%.

| Seed | SPR | Iterations | Time |
| ---: | ---: | ---: | ---: |
| 11 | 20 | 173 | 211 ms |
| 12 | 8 | 137 | 153 ms |
| 13 | 3 | 78 | 72 ms |

About 0.13 core-seconds an example on an Axion core: 1M examples in about 0.6 hours on a
c4a-highcpu-64, under $1.

## A network's forward pass (`mlp_speed.py`)

numpy 2.5.3 with OpenBLAS 0.3.34 on the 4 threads, random weights (speed doesn't depend on
them). Inputs 2,709 (both ranges, board, pot), outputs 2,652 (both players' values).

| Size | Parameters | Batch 1 | Batch 20 | Batch 960 |
| --- | ---: | ---: | ---: | ---: |
| S, 4 x 512 | 3.5M | 0.27 ms | 0.82 ms | 13.4 ms |
| M, 6 x 1,024 | 10.7M | 0.67 ms | 2.39 ms | 38.8 ms |
| L, 6 x 1,536 (ReBeL's width) | 20.0M | 0.99 ms | 4.34 ms | 67.4 ms |

About 175 GFLOPS at batch 20 and 500 to 570 at batch 960. A first run of the same code gave the
same figures within 10%.
