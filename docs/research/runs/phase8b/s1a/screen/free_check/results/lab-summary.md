# S1a repair screen on Mark 3

Written by `tools/s1a_screen/job.py` on the machine (`docs/research/runs/phase8b/s1a/screen/README.md`). Complete.

**A screen, never a promotion (ROADMAP 4.1, the gates table's row "S1a, play-time fixes"): survivors go into S1b's combination, which S1b's gate and leave-one-out judge. Mark 3 is never promoted with them, and the development tables never choose them.**

**No arm survives: Mark 3's play-time settings stay off, and S1b's combination has none of these fixes.**

Base: `strategy-64000000.bps`, sha256 `a4a0982193636a9799472085b98d1ea801a362a981018c8eb594f908218893b3`.
Purified file: sha256 `a07b59519d0540d067e71a72b7483fa13ee9274c2700dca187ed5a61936f9d3d`, 7,973,859 of 11,801,411 information sets changed, mean moved 0.2297.
LBR6-wide-T against Mark 3: +318.2 ± 36.7 bb/100 (all-in equity), A6 +328.3 ± 25.8, 512 deals.

## The arms (BH at q = 0.1, Te = 20.0 provisional)

| Arm | Tables, arm - Mark 3 | p | LBR6 De (equity) | p | De A6 | Arena (plain) | Tables no loss | Tables no worse | Exploiter | Arena no worse | Discoveries | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |
| N | +26.14 ± 4.73 | 0.0000 | +13.4 ± 31.6 | 0.6646 | -11.8 ± 24.8 | -1.98 ± 2.16 | yes | yes (flag) | no | no | tables | screened out |
| L | -0.55 ± 1.59 | 0.6356 | +18.7 ± 17.8 | 0.8532 | +26.7 ± 11.0 | -1.98 ± 2.16 | yes | no (flag) | no | no | none | screened out |
| P | +1.29 ± 5.28 | 0.4034 | +12.2 ± 26.8 | 0.6757 | +2.1 ± 20.9 | +1.44 ± 1.91 | yes | no (flag) | no | no | none | screened out |
| NL | +24.37 ± 4.72 | 0.0000 | +16.9 ± 32.9 | 0.6959 | -3.1 ± 25.4 | -1.98 ± 2.16 | yes | yes (flag) | no | no | tables | screened out |
| NP | +25.68 ± 7.15 | 0.0002 | +48.1 ± 35.1 | 0.9146 | +38.7 ± 29.3 | +1.44 ± 1.91 | yes | yes (flag) | no | no | tables | screened out |
| LP | +1.39 ± 5.30 | 0.3968 | +12.2 ± 26.8 | 0.6757 | +2.1 ± 20.9 | +1.44 ± 1.91 | yes | no (flag) | no | no | none | screened out |
| NLP | +25.72 ± 7.15 | 0.0002 | +48.1 ± 35.1 | 0.9146 | +38.7 ± 29.3 | +1.44 ± 1.91 | yes | yes (flag) | no | no | tables | screened out |

## Each table (arm - Mark 3, replayed 6 times, bb/100)

| Arm | mixed | stations | nits | tags | lags | maniacs | fish247 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N | +32.83 ± 14.52 | +6.11 ± 5.49 | +3.17 ± 3.80 | +21.83 ± 8.71 | +26.58 ± 10.31 | +89.50 ± 24.27 | +2.97 ± 6.90 |
| L | -2.20 ± 2.20 | +4.35 ± 4.35 | +0.00 ± 0.00 | +0.00 ± 0.00 | -3.10 ± 4.49 | -2.90 ± 8.93 | +0.00 ± 0.00 |
| P | -1.90 ± 12.61 | +60.25 ± 23.82 | -5.64 ± 4.21 | +0.12 ± 4.66 | -20.91 ± 11.95 | +9.32 ± 18.05 | -32.20 ± 10.47 |
| NL | +32.83 ± 14.52 | +6.11 ± 5.49 | +3.17 ± 3.80 | +21.83 ± 8.71 | +27.01 ± 10.31 | +76.67 ± 24.29 | +2.97 ± 6.90 |
| NP | +35.38 ± 17.59 | +64.84 ± 24.53 | -2.14 ± 6.21 | +20.76 ± 9.81 | +6.83 ± 17.51 | +77.76 ± 32.52 | -23.68 ± 8.14 |
| LP | -1.90 ± 12.61 | +60.25 ± 23.82 | -5.64 ± 4.21 | +0.12 ± 4.66 | -20.91 ± 11.95 | +10.00 ± 18.42 | -32.20 ± 10.47 |
| NLP | +35.38 ± 17.59 | +64.84 ± 24.53 | -2.14 ± 6.21 | +20.76 ± 9.81 | +6.83 ± 17.51 | +78.09 ± 32.50 | -23.68 ± 8.14 |

## Each fix in each context (tables, hand by hand; reported, never judged)

- N: alone: +26.14 ± 4.73; L: +24.92 ± 4.71; P: +24.39 ± 5.03; LP: +24.34 ± 5.01.
- L: alone: -0.55 ± 1.59; N: -1.77 ± 1.39; P: +0.10 ± 0.37; NP: +0.05 ± 0.05.
- P: alone: +1.29 ± 5.28; N: -0.46 ± 5.56; L: +1.94 ± 5.42; NL: +1.35 ± 5.76.

## Flags for Kevin

- N: stations: 95% lower bound -4.65 under -2 bb/100
- N: nits: 95% lower bound -4.28 under -2 bb/100
- N: fish247: 95% lower bound -10.55 under -2 bb/100
- L: mixed: 95% lower bound -6.50 under -2 bb/100
- L: stations: 95% lower bound -4.18 under -2 bb/100
- L: lags: 95% lower bound -11.90 under -2 bb/100
- L: maniacs: 95% lower bound -20.41 under -2 bb/100
- L: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- P: mixed: 95% lower bound -26.62 under -2 bb/100
- P: nits: 95% lower bound -13.89 under -2 bb/100
- P: tags: 95% lower bound -9.02 under -2 bb/100
- P: lags: 95% lower bound -44.33 under -2 bb/100
- P: maniacs: 95% lower bound -26.06 under -2 bb/100
- P: fish247: 95% lower bound -52.73 under -2 bb/100
- P: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- NL: stations: 95% lower bound -4.65 under -2 bb/100
- NL: nits: 95% lower bound -4.28 under -2 bb/100
- NL: fish247: 95% lower bound -10.55 under -2 bb/100
- NP: nits: 95% lower bound -14.31 under -2 bb/100
- NP: lags: 95% lower bound -27.49 under -2 bb/100
- NP: fish247: 95% lower bound -39.63 under -2 bb/100
- LP: mixed: 95% lower bound -26.62 under -2 bb/100
- LP: nits: 95% lower bound -13.89 under -2 bb/100
- LP: tags: 95% lower bound -9.02 under -2 bb/100
- LP: lags: 95% lower bound -44.33 under -2 bb/100
- LP: maniacs: 95% lower bound -26.11 under -2 bb/100
- LP: fish247: 95% lower bound -52.73 under -2 bb/100
- LP: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- NLP: nits: 95% lower bound -14.31 under -2 bb/100
- NLP: lags: 95% lower bound -27.49 under -2 bb/100
- NLP: fish247: 95% lower bound -39.63 under -2 bb/100

## Off the tree in the arena (share of decisions)

- N: strategy-64000000.bps: 0.0000 of 2,806,516; strategy-64000000.bps?read=never-all-in: 0.0000 of 560,526.
- L: strategy-64000000.bps: 0.0000 of 2,806,516; strategy-64000000.bps?read=last-node: 0.0000 of 560,526.
- P: strategy-64000000.bps: 0.0000 of 2,554,155; purified-strategy-64000000.bps: 0.0000 of 569,783.
- NL: strategy-64000000.bps: 0.0000 of 2,806,516; strategy-64000000.bps?read=never-all-in+last-node: 0.0000 of 560,526.
- NP: strategy-64000000.bps: 0.0000 of 2,554,155; purified-strategy-64000000.bps?read=never-all-in: 0.0000 of 569,783.
- LP: strategy-64000000.bps: 0.0000 of 2,554,155; purified-strategy-64000000.bps?read=last-node: 0.0000 of 569,783.
- NLP: strategy-64000000.bps: 0.0000 of 2,554,155; purified-strategy-64000000.bps?read=never-all-in+last-node: 0.0000 of 569,783.

## Decision speed (reported, never a gate; one thread, guard 9500.0 ms)

| Agent | Decisions | p50 ms | p95 ms | p99 ms | Worst ms | Fallbacks | Violations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base | 2210 | 0.028 | 0.040 | 0.070 | 0.351 | 0 | 0 |
| N | 2210 | 0.027 | 0.038 | 0.064 | 0.265 | 0 | 0 |
| L | 2210 | 0.027 | 0.039 | 0.071 | 2.928 | 0 | 0 |
| P | 2210 | 0.027 | 0.037 | 0.067 | 0.348 | 0 | 0 |
| NL | 2210 | 0.027 | 0.037 | 0.066 | 0.602 | 0 | 0 |
| NP | 2210 | 0.028 | 0.037 | 0.058 | 0.245 | 0 | 0 |
| LP | 2210 | 0.029 | 0.037 | 0.059 | 0.234 | 0 | 0 |
| NLP | 2210 | 0.034 | 0.051 | 0.079 | 0.297 | 0 | 0 |

## Time and memory

- bindings: 0 s
- build: 0 s
- post: 5 s
- arena: 111 s
- tables: 713 s
- lbr6: 456 s
- latency: 31 s
- Engine peak 1.0 GB (arena-P).
- Machine memory in use at the peak of the Python steps 2.1 GB (tables-P-mixed).
