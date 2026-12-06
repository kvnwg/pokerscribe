# Mark 3's menu error (candidate (c)) and card-bucket error ((d)(i))

Agent sha256 ed4845a113620229f9918d20b054b1413482320c62a5bd943c37fa05a1dca340; 2 cores.

| Stratum | Asked | Listed | Shards done | Solved in shards | Failed | In the results | Core-hours | Slowest shard, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| t2 | 1 | 1 | 1 | 1 | 0 | 1 | 0.85 | 1521 |
| r3 | 2 | 0 | 0 | 0 | 0 | 0 | 0.00 |  |
| r2 | 4 | 4 | 2 | 4 | 0 | 4 | 0.04 | 124 |

## The menu error (`bank menu --summary`)

```
group                                  spots      gap % pot   2 drift         gap bb   >0.5%  off menu unsettled
all                                        5   0.135 ± 0.113     0.153   0.016 ± 0.013       1     35.9%         0
turn, 2 players, facing a bet              1   0.586 ± NaN       0.450   0.067 ± NaN         1     91.8%         0
river, 2 players, first to bet             4   0.023 ± 0.016     0.079   0.003 ± 0.002       0     21.9%         0
all: the gap by the size that closes it: raise 0.33 87%, bet 0.25 12%, bet 0.75 1%, bet 0.33 0%, bet 0.66 0%, raise 1.50 0%, raise 0.50 0%
turn, 2 players, facing a bet: the gap by the size that closes it: raise 0.33 100%, raise 1.50 0%, raise 0.50 0%
river, 2 players, first to bet: the gap by the size that closes it: bet 0.25 93%, bet 0.75 6%, bet 0.33 1%, bet 0.66 0%
```

## The card-bucket error (`bank buckets`)

The check passed: the recorded play agrees inside every bucket.

```
group                                  spots      gap % pot   2 drift         gap bb   >0.5% unsettled
all                                        5   0.080 ± 0.035     0.153   0.028 ± 0.022       0         0
turn, 2 players, facing a bet              1   0.083 ± NaN       0.450   0.010 ± NaN         0         0
river, 2 players, first to bet             4   0.079 ± 0.045     0.079   0.033 ± 0.028       0         0
hands a bucket: 78.70 (2125 hands in 27 buckets over 5 spots)
the check: 30 buckets with two hands or more in the recorded play, 0 of them played unlike (0 when --tables are the blueprint's)
```

## Weighted by how often the agent meets each kind (S0's reading)

Kept candidates (one in 20 of the agent's decisions with a reference, over 7,500 hands): t2 16, r2 5.

| Stratum | Decisions a 100 hands | Menu error, bb a decision | bb/100 | Bucket error, bb a decision | bb/100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| t2 | 4.267 | 0.0673 ± n/a | 0.2873 ± n/a | 0.0095 ± n/a | 0.0407 ± n/a |
| r2 | 1.333 | 0.0026 ± 0.0017 | 0.0034 ± 0.0022 | 0.0327 ± 0.0275 | 0.0436 ± 0.0367 |
| together | | | 0.2908 ± n/a | | 0.0843 ± n/a |

(d)'s reading (fixed before any data): 0.084 ± n/a bb/100, under 1: (d) ranks on its prior; (d)(ii) is not built.

## LBR6-wide-T

- wide-200: LBR6 wide-t against blueprint:D/strategy-16000000.bps (6 players, 4 deals, 24 hands): +903.8 ± 609.5 bb/100 (all-in equity), +903.8 ± 609.5 bb/100 actual; A6 +1385.4 ± 1091.0 bb/100 (A6 minus all-in equity +481.6 ± 481.6 bb/100, SE ratio 1.79); 10.1 hands/s on 2 threads (5.05 a thread)
- wide: LBR6 wide-t against blueprint:D/strategy-16000000.bps (6 players, 6 deals, 36 hands): -608.5 ± 999.3 bb/100 (all-in equity), +168.5 ± 1215.9 bb/100 actual; A6 +492.1 ± 343.6 bb/100 (A6 minus all-in equity +1100.6 ± 1232.1 bb/100, SE ratio 0.34); 8.9 hands/s on 2 threads (4.47 a thread)

## The harvest

- L1: 1500 hands in 4 s: 172 decisions on the turn or river; kept [3, 17, 16, 2] (all-in-read, off-tree, limp-read, on-tree), no reference [1, 7, 7, 0], empty range 0
- L2: 1500 hands in 6 s: 376 decisions on the turn or river; kept [5, 6, 133, 4] (all-in-read, off-tree, limp-read, on-tree), no reference [5, 8, 67, 2], empty range 0
- L3: 1500 hands in 3 s: 134 decisions on the turn or river; kept [1, 28, 2, 3] (all-in-read, off-tree, limp-read, on-tree), no reference [2, 5, 0, 0], empty range 0
- L4: 1500 hands in 4 s: 203 decisions on the turn or river; kept [10, 72, 5, 3] (all-in-read, off-tree, limp-read, on-tree), no reference [1, 6, 1, 0], empty range 0
- L5: 1500 hands in 3 s: 186 decisions on the turn or river; kept [1, 1, 0, 9] (all-in-read, off-tree, limp-read, on-tree), no reference [1, 0, 0, 1], empty range 0

Complete: yes.
