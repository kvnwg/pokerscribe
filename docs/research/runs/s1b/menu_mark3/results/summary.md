# Mark 3's menu error (candidate (c)) and card-bucket error ((d)(i))

Agent sha256 0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445; 64 cores.

| Stratum | Asked | Listed | Shards done | Solved in shards | Failed | In the results | Core-hours | Slowest shard, s |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| t2 | 100 | 100 | 100 | 100 | 0 | 100 | 62.59 | 3687 |
| r3 | 100 | 100 | 100 | 100 | 0 | 100 | 28.36 | 551 |
| r2 | 100 | 100 | 25 | 100 | 0 | 100 | 1.05 | 486 |

## The menu error (`bank menu --summary`)

```
group                                  spots      gap % pot   2 drift         gap bb   >0.5%  off menu unsettled
all                                      300   0.093 ± 0.018     3.150   0.014 ± 0.002       9     26.8%       122
turn, 2 players, first to bet             60   0.058 ± 0.019     0.871   0.010 ± 0.004       1     47.4%        13
turn, 2 players, facing a bet             40   0.088 ± 0.023     0.484   0.021 ± 0.008       1     35.6%         7
river, 2 players, first to bet            63   0.034 ± 0.012     0.173   0.005 ± 0.003       1     24.8%         3
river, 2 players, facing a bet            37   0.176 ± 0.094     0.433   0.025 ± 0.013       3      7.8%         5
river, 3 players, first to bet            68   0.163 ± 0.057     9.629   0.018 ± 0.005       3     26.2%        68
river, 3 players, facing a bet            32   0.036 ± 0.010     5.988   0.007 ± 0.002       0      4.0%        26
all: the gap by the size that closes it: bet 0.33 17%, bet 2.00 15%, raise 0.50 13%, raise 1.00 12%, raise 0.33 12%, bet 0.25 6%, bet 0.50 5%, bet 0.75 5%, raise 0.75 5%, raise 2.00 4%, raise 1.50 3%, bet 1.50 3%, bet 0.66 1%, bet 1.00 1%
turn, 2 players, first to bet: the gap by the size that closes it: bet 0.33 33%, bet 0.75 27%, bet 0.50 20%, bet 2.00 14%, bet 0.66 6%, bet 1.50 0%
turn, 2 players, facing a bet: the gap by the size that closes it: raise 0.33 56%, raise 0.50 36%, raise 1.00 4%, raise 1.50 2%, raise 2.00 2%
river, 2 players, first to bet: the gap by the size that closes it: bet 0.25 75%, bet 2.00 13%, bet 0.33 6%, bet 0.75 4%, bet 0.66 2%, bet 1.00 0%, bet 1.50 0%
river, 2 players, facing a bet: the gap by the size that closes it: raise 1.00 47%, raise 0.50 18%, raise 0.75 14%, raise 2.00 11%, raise 1.50 8%, raise 0.33 2%
river, 3 players, first to bet: the gap by the size that closes it: bet 0.33 40%, bet 2.00 39%, bet 1.50 9%, bet 0.50 7%, bet 1.00 3%, bet 0.75 2%, bet 0.66 0%
river, 3 players, facing a bet: the gap by the size that closes it: raise 0.50 30%, raise 0.75 28%, raise 1.00 20%, raise 2.00 12%, raise 1.50 6%, raise 0.33 4%
```

## The card-bucket error (`bank buckets`)

The check passed: the recorded play agrees inside every bucket.

```
group                                  spots      gap % pot   2 drift         gap bb   >0.5% unsettled
all                                      300   0.106 ± 0.016     3.150   0.026 ± 0.005      14       122
turn, 2 players, first to bet             60   0.028 ± 0.009     0.871   0.005 ± 0.003       0        13
turn, 2 players, facing a bet             40   0.225 ± 0.076     0.484   0.065 ± 0.023       7         7
river, 2 players, first to bet            63   0.087 ± 0.031     0.173   0.020 ± 0.011       1         3
river, 2 players, facing a bet            37   0.126 ± 0.055     0.433   0.045 ± 0.023       2         5
river, 3 players, first to bet            68   0.118 ± 0.025     9.629   0.012 ± 0.002       2        68
river, 3 players, facing a bet            32   0.089 ± 0.035     5.988   0.033 ± 0.012       2        26
hands a bucket: 18.69 (97876 hands in 5238 buckets over 300 spots)
the check: 5573 buckets with two hands or more in the recorded play, 0 of them played unlike (0 when --tables are the blueprint's)
```

## Weighted by how often the agent meets each kind (S0's reading)

Kept candidates (one in 20 of the agent's decisions with a reference, over 1,000,000 hands): t2 2734, r3 111, r2 1611.

| Stratum | Decisions a 100 hands | Menu error, bb a decision | bb/100 | Bucket error, bb a decision | bb/100 |
| --- | ---: | ---: | ---: | ---: | ---: |
| t2 | 5.468 | 0.0142 ± 0.0038 | 0.0775 ± 0.0206 | 0.0294 ± 0.0098 | 0.1609 ± 0.0534 |
| r3 | 0.222 | 0.0144 ± 0.0033 | 0.0032 ± 0.0007 | 0.0186 ± 0.0041 | 0.0041 ± 0.0009 |
| r2 | 3.222 | 0.0126 ± 0.0052 | 0.0407 ± 0.0167 | 0.0293 ± 0.0110 | 0.0944 ± 0.0355 |
| together | | | 0.1214 ± 0.0265 | | 0.2594 ± 0.0641 |

(d)'s reading (fixed before any data): 0.259 ± 0.064 bb/100, under 1: (d) ranks on its prior; (d)(ii) is not built.

## LBR6-wide-T

- wide-200: LBR6 wide-t against blueprint:/var/lib/pscloud/checkpoints/strategy-1024000000.bps (6 players, 200 deals, 1200 hands): +290.6 ± 50.6 bb/100 (all-in equity), +261.7 ± 59.4 bb/100 actual; A6 +314.6 ± 39.2 bb/100 (A6 minus all-in equity +24.1 ± 36.2 bb/100, SE ratio 0.78); 142.5 hands/s on 64 threads (2.23 a thread)
- wide: LBR6 wide-t against blueprint:/var/lib/pscloud/checkpoints/strategy-1024000000.bps (6 players, 2000 deals, 12000 hands): +320.3 ± 17.5 bb/100 (all-in equity), +325.7 ± 19.9 bb/100 actual; A6 +331.3 ± 13.2 bb/100 (A6 minus all-in equity +11.0 ± 11.6 bb/100, SE ratio 0.75); 1416.8 hands/s on 64 threads (22.14 a thread)

## The harvest

- L1: 200000 hands in 37 s: 28930 decisions on the turn or river; kept [479, 1579, 4376, 870] (all-in-read, off-tree, limp-read, on-tree), no reference [155, 503, 787, 73], empty range 0
- L2: 200000 hands in 226 s: 52430 decisions on the turn or river; kept [702, 956, 18179, 785] (all-in-read, off-tree, limp-read, on-tree), no reference [1066, 990, 10040, 124], empty range 0
- L3: 200000 hands in 14 s: 14157 decisions on the turn or river; kept [177, 2515, 370, 433] (all-in-read, off-tree, limp-read, on-tree), no reference [29, 594, 21, 11], empty range 0
- L4: 200000 hands in 29 s: 30409 decisions on the turn or river; kept [1628, 5148, 1151, 883] (all-in-read, off-tree, limp-read, on-tree), no reference [97, 629, 60, 26], empty range 0
- L5: 200000 hands in 11 s: 30937 decisions on the turn or river; kept [122, 214, 0, 1485] (all-in-read, off-tree, limp-read, on-tree), no reference [18, 8, 0, 50], empty range 0

Complete: yes.
