# How many hands a deal? (raw readings, unfinished, 24 December 2026)

Before the page is written. Edge over a stranger that sorts cards differently, bb/100. Six players: `-1` after 20 minutes on 4 threads, `-2` after 40. Four players (`four`): 5 and 10 minutes.

```
six-all-1      edge  +6.96 ± 0.04   alone  +6.18 ± 0.12   the stranger alone  -7.75 ± 0.12   400,000 deals
six-128-1      edge  +7.96 ± 0.04   alone  +7.11 ± 0.12   the stranger alone  -8.81 ± 0.12   400,000 deals   minus six-all-1: +1.00 ± 0.03 (z +34.3)
six-32-1       edge  +7.98 ± 0.04   alone  +7.26 ± 0.12   the stranger alone  -8.71 ± 0.12   400,000 deals   minus six-all-1: +1.02 ± 0.03 (z +33.1)
six-8-1        edge  +6.01 ± 0.04   alone  +5.54 ± 0.12   the stranger alone  -6.49 ± 0.12   400,000 deals   minus six-all-1: -0.95 ± 0.03 (z -27.3)
six-one-1      edge  -3.40 ± 0.05   alone  -3.49 ± 0.13   the stranger alone  +3.31 ± 0.13   400,000 deals   minus six-all-1: -10.36 ± 0.05 (z -212.1)
six-all-2      edge  +8.12 ± 0.04   alone  +7.21 ± 0.12   the stranger alone  -9.03 ± 0.12   400,000 deals
six-128-2      edge  +8.63 ± 0.04   alone  +7.82 ± 0.12   the stranger alone  -9.43 ± 0.12   400,000 deals   minus six-all-2: +0.51 ± 0.03 (z +18.6)
six-32-2       edge  +8.58 ± 0.04   alone  +7.87 ± 0.12   the stranger alone  -9.29 ± 0.12   400,000 deals   minus six-all-2: +0.46 ± 0.03 (z +16.0)
six-8-2        edge  +7.58 ± 0.04   alone  +7.00 ± 0.12   the stranger alone  -8.16 ± 0.12   400,000 deals   minus six-all-2: -0.54 ± 0.03 (z -16.8)
six-one-2      edge  +1.27 ± 0.05   alone  +1.20 ± 0.13   the stranger alone  -1.34 ± 0.12   400,000 deals   minus six-all-2: -6.85 ± 0.04 (z -157.2)

six-all-2      edge  +8.12 ± 0.04   alone  +7.21 ± 0.12   the stranger alone  -9.03 ± 0.12   400,000 deals
six-one-2      edge  +1.27 ± 0.05   alone  +1.20 ± 0.13   the stranger alone  -1.34 ± 0.12   400,000 deals   minus six-all-2: -6.85 ± 0.04 (z -157.2)
six-8-2        edge  +7.58 ± 0.04   alone  +7.00 ± 0.12   the stranger alone  -8.16 ± 0.12   400,000 deals   minus six-all-2: -0.54 ± 0.03 (z -16.8)
six-32-2       edge  +8.58 ± 0.04   alone  +7.87 ± 0.12   the stranger alone  -9.29 ± 0.12   400,000 deals   minus six-all-2: +0.46 ± 0.03 (z +16.0)
six-128-2      edge  +8.63 ± 0.04   alone  +7.82 ± 0.12   the stranger alone  -9.43 ± 0.12   400,000 deals   minus six-all-2: +0.51 ± 0.03 (z +18.6)
13:50:20 attackers: six-one-2 six-128-2 six-32-2
LBR6 fcpa6 against blueprint:six-one-2.bps?read=never-all-in+near-all-in (6 players, 100000 deals, 600000 hands): +32.2 ± 1.3 bb/100 (all-in equity), +31.9 ± 1.6 bb/100 actual; A6 +35.0 ± 1.1 bb/100 (A6 minus all-in equity +2.7 ± 0.9 bb/100, SE ratio 0.80); 2920.9 hands/s on 4 threads (730.23 a thread)
LBR6 fcpa6 against blueprint:six-128-2.bps?read=never-all-in+near-all-in (6 players, 100000 deals, 600000 hands): +33.5 ± 1.3 bb/100 (all-in equity), +33.7 ± 1.5 bb/100 actual; A6 +35.8 ± 1.1 bb/100 (A6 minus all-in equity +2.3 ± 0.9 bb/100, SE ratio 0.83); 2744.1 hands/s on 4 threads (686.02 a thread)
LBR6 fcpa6 against blueprint:six-32-2.bps?read=never-all-in+near-all-in (6 players, 100000 deals, 600000 hands): +32.2 ± 1.3 bb/100 (all-in equity), +33.2 ± 1.5 bb/100 actual; A6 +33.9 ± 1.1 bb/100 (A6 minus all-in equity +1.7 ± 0.9 bb/100, SE ratio 0.83); 3557.0 hands/s on 4 threads (889.25 a thread)
{"name": "fcpa6 wins, six-128-2 minus six-one-2", "deals": 100000, "a6": {"against A": ["35.83", "1.08"], "against B": ["34.98", "1.06"], "A minus B": ["0.85", "1.28"]}, "all_in_equity": {"against A": ["33.54", "1.30"], "against B": ["32.25", "1.32"], "A minus B": ["1.29", "1.57"]}, "actual": {"against A": ["33.66", "1.46"], "against B": ["31.86", "1.57"], "A minus B": ["1.80", "1.82"]}}
{"name": "fcpa6 wins, six-32-2 minus six-one-2", "deals": 100000, "a6": {"against A": ["33.88", "1.08"], "against B": ["34.98", "1.06"], "A minus B": ["-1.10", "1.27"]}, "all_in_equity": {"against A": ["32.23", "1.30"], "against B": ["32.25", "1.32"], "A minus B": ["-0.02", "1.57"]}, "actual": {"against A": ["33.16", "1.46"], "against B": ["31.86", "1.57"], "A minus B": ["1.31", "1.82"]}}
14:01:07 attackers done
14:01:07 speeds, four players
{"gb":0.72,"leg":0,"per_second":18481.0,"rounds":554432,"way":"one"}
{"gb":0.74,"leg":1,"per_second":20210.0,"rounds":606336,"way":"one"}
{"gb":0.85,"leg":0,"per_second":14738.0,"rounds":442176,"way":"8"}
{"gb":0.89,"leg":1,"per_second":11752.0,"rounds":352576,"way":"8"}
{"gb":0.78,"leg":0,"per_second":6709.0,"rounds":201280,"way":"32"}
{"gb":0.83,"leg":1,"per_second":7316.0,"rounds":219520,"way":"32"}
{"gb":0.79,"leg":0,"per_second":7094.0,"rounds":212864,"way":"128"}
{"gb":0.83,"leg":1,"per_second":6323.0,"rounds":189696,"way":"128"}
{"gb":0.7,"leg":0,"per_second":3266.0,"rounds":97984,"way":"all"}
{"gb":0.75,"leg":1,"per_second":2737.0,"rounds":82112,"way":"all"}
14:07:03 batch 1
```
