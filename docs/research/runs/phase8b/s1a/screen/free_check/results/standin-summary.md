# S1a repair screen on Mark 3

Written by `tools/s1a_screen/job.py` on the machine (`docs/research/runs/phase8b/s1a/screen/README.md`). Complete.

**A screen, never a promotion (ROADMAP 4.1, the gates table's row "S1a, play-time fixes"): survivors go into S1b's combination, which S1b's gate and leave-one-out judge. Mark 3 is never promoted with them, and the development tables never choose them.**

**No arm survives: Mark 3's play-time settings stay off, and S1b's combination has none of these fixes.**

Base: `strategy-standin.bps`, sha256 `dd905c2aa2eb87b277ef66c5afe16af42f657805952bc9329d8bbf6305c7b9ac`.
Purified file: sha256 `0e4918b43900cfc35b56aebea965f438c98d6bd48255bf3d4fce175b61914aaa`, 1,205,108,372 of 1,211,661,658 information sets changed, mean moved 0.0738.
LBR6-wide-T against Mark 3: +896.7 ± 148.1 bb/100 (all-in equity), A6 +1085.3 ± 134.6, 40 deals.

## The arms (BH at q = 0.1, Te = 20.0 provisional)

| Arm | Tables, arm - Mark 3 | p | LBR6 De (equity) | p | De A6 | Arena (plain) | Tables no loss | Tables no worse | Exploiter | Arena no worse | Discoveries | Verdict |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | --- | --- | --- | --- | --- | --- |
| N | +13.67 ± 18.77 | 0.2333 | -28.6 ± 40.4 | 0.2395 | -78.9 ± 45.3 | +0.62 ± 6.65 | yes | no (flag) | no | no | none | screened out |
| L | -4.64 ± 9.60 | 0.6857 | +38.6 ± 39.9 | 0.8333 | -11.7 ± 14.2 | +0.62 ± 6.65 | yes | no (flag) | no | no | none | screened out |
| P | -11.39 ± 24.11 | 0.6816 | +24.2 ± 114.1 | 0.5838 | +43.2 ± 55.0 | +6.68 ± 6.47 | yes | no (flag) | no | no | none | screened out |
| NL | +15.77 ± 18.77 | 0.2004 | -29.8 ± 40.4 | 0.2300 | -77.0 ± 45.4 | +0.62 ± 6.65 | yes | no (flag) | no | no | none | screened out |
| NP | +3.94 ± 29.16 | 0.4462 | +45.0 ± 91.2 | 0.6890 | -6.3 ± 57.3 | +6.68 ± 6.47 | yes | no (flag) | no | no | none | screened out |
| LP | -11.67 ± 24.22 | 0.6850 | +21.7 ± 114.1 | 0.5752 | +60.7 ± 56.0 | +6.68 ± 6.47 | yes | no (flag) | no | no | none | screened out |
| NLP | +6.04 ± 29.11 | 0.4177 | +43.7 ± 91.3 | 0.6841 | -2.5 ± 57.4 | +6.68 ± 6.47 | yes | no (flag) | no | no | none | screened out |

## Each table (arm - Mark 3, replayed 6 times, bb/100)

| Arm | mixed | stations | nits | tags | lags | maniacs | fish247 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N | -3.26 ± 97.07 | +3.53 ± 3.53 | -3.57 ± 13.90 | -37.58 ± 38.66 | +87.10 ± 41.57 | +45.45 ± 68.27 | +3.99 ± 3.99 |
| L | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +0.00 ± 0.00 | +23.07 ± 16.19 | -55.57 ± 65.38 | +0.00 ± 0.00 |
| P | +26.07 ± 70.54 | +115.76 ± 94.17 | +9.14 ± 15.78 | -39.40 ± 39.61 | -47.65 ± 41.74 | -35.33 ± 73.31 | -108.29 ± 73.56 |
| NL | +2.13 ± 94.93 | +3.53 ± 3.53 | -3.57 ± 13.90 | -37.58 ± 38.66 | +96.43 ± 45.50 | +45.45 ± 68.27 | +3.99 ± 3.99 |
| NP | -10.40 ± 104.47 | +131.61 ± 99.47 | +5.57 ± 18.05 | -80.14 ± 52.44 | +23.58 ± 56.57 | +46.47 ± 93.31 | -89.09 ± 77.17 |
| LP | +26.07 ± 70.54 | +115.76 ± 94.17 | +9.14 ± 15.78 | -39.40 ± 39.61 | -49.65 ± 44.89 | -35.33 ± 73.31 | -108.29 ± 73.56 |
| NLP | -5.02 ± 102.51 | +131.61 ± 99.47 | +5.57 ± 18.05 | -80.14 ± 52.44 | +32.91 ± 58.50 | +46.47 ± 93.31 | -89.09 ± 77.17 |

## Each fix in each context (tables, hand by hand; reported, never judged)

- N: alone: +13.67 ± 18.77; L: +20.41 ± 19.45; P: +15.33 ± 17.88; LP: +17.72 ± 17.90.
- L: alone: -4.64 ± 9.60; N: +2.10 ± 1.53; P: -0.29 ± 2.10; NP: +2.10 ± 1.53.
- P: alone: -11.39 ± 24.11; N: -9.72 ± 25.00; L: -7.03 ± 25.95; NL: -9.72 ± 25.00.

## Flags for Kevin

- N: mixed: 95% lower bound -193.52 under -2 bb/100
- N: stations: 95% lower bound -3.39 under -2 bb/100
- N: nits: 95% lower bound -30.82 under -2 bb/100
- N: tags: 95% lower bound -113.36 under -2 bb/100
- N: maniacs: 95% lower bound -88.35 under -2 bb/100
- N: fish247: 95% lower bound -3.83 under -2 bb/100
- N: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- L: lags: 95% lower bound -8.67 under -2 bb/100
- L: maniacs: 95% lower bound -183.73 under -2 bb/100
- L: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- P: mixed: 95% lower bound -112.18 under -2 bb/100
- P: stations: 95% lower bound -68.81 under -2 bb/100
- P: nits: 95% lower bound -21.80 under -2 bb/100
- P: tags: 95% lower bound -117.04 under -2 bb/100
- P: lags: 95% lower bound -129.45 under -2 bb/100
- P: maniacs: 95% lower bound -179.02 under -2 bb/100
- P: fish247: 95% lower bound -252.47 under -2 bb/100
- P: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- NL: mixed: 95% lower bound -183.94 under -2 bb/100
- NL: stations: 95% lower bound -3.39 under -2 bb/100
- NL: nits: 95% lower bound -30.82 under -2 bb/100
- NL: tags: 95% lower bound -113.36 under -2 bb/100
- NL: maniacs: 95% lower bound -88.35 under -2 bb/100
- NL: fish247: 95% lower bound -3.83 under -2 bb/100
- NL: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- NP: mixed: 95% lower bound -215.17 under -2 bb/100
- NP: stations: 95% lower bound -63.35 under -2 bb/100
- NP: nits: 95% lower bound -29.82 under -2 bb/100
- NP: tags: 95% lower bound -182.92 under -2 bb/100
- NP: lags: 95% lower bound -87.29 under -2 bb/100
- NP: maniacs: 95% lower bound -136.41 under -2 bb/100
- NP: fish247: 95% lower bound -240.34 under -2 bb/100
- NP: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- LP: mixed: 95% lower bound -112.18 under -2 bb/100
- LP: stations: 95% lower bound -68.81 under -2 bb/100
- LP: nits: 95% lower bound -21.80 under -2 bb/100
- LP: tags: 95% lower bound -117.04 under -2 bb/100
- LP: lags: 95% lower bound -137.63 under -2 bb/100
- LP: maniacs: 95% lower bound -179.02 under -2 bb/100
- LP: fish247: 95% lower bound -252.47 under -2 bb/100
- LP: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)
- NLP: mixed: 95% lower bound -205.93 under -2 bb/100
- NLP: stations: 95% lower bound -63.35 under -2 bb/100
- NLP: nits: 95% lower bound -29.82 under -2 bb/100
- NLP: tags: 95% lower bound -182.92 under -2 bb/100
- NLP: lags: 95% lower bound -81.75 under -2 bb/100
- NLP: maniacs: 95% lower bound -136.41 under -2 bb/100
- NLP: fish247: 95% lower bound -240.34 under -2 bb/100
- NLP: tables pooled not shown no worse (x - 2.5 SE at or under -2 bb/100): a possible cost over 2 bb/100, for Kevin before S1b adopts it (safeguard 1)

## Off the tree in the arena (share of decisions)

- N: strategy-standin.bps: 0.0000 of 2,465,239; strategy-standin.bps?read=never-all-in: 0.0000 of 493,000.
- L: strategy-standin.bps: 0.0000 of 2,465,239; strategy-standin.bps?read=last-node: 0.0000 of 493,000.
- P: strategy-standin.bps: 0.0000 of 2,276,863; purified-strategy-standin.bps: 0.0000 of 493,357.
- NL: strategy-standin.bps: 0.0000 of 2,465,239; strategy-standin.bps?read=never-all-in+last-node: 0.0000 of 493,000.
- NP: strategy-standin.bps: 0.0000 of 2,276,863; purified-strategy-standin.bps?read=never-all-in: 0.0000 of 493,357.
- LP: strategy-standin.bps: 0.0000 of 2,276,863; purified-strategy-standin.bps?read=last-node: 0.0000 of 493,357.
- NLP: strategy-standin.bps: 0.0000 of 2,276,863; purified-strategy-standin.bps?read=never-all-in+last-node: 0.0000 of 493,357.

## Decision speed (reported, never a gate; one thread, guard 9500.0 ms)

| Agent | Decisions | p50 ms | p95 ms | p99 ms | Worst ms | Fallbacks | Violations |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| base | 2202 | 0.008 | 0.012 | 0.019 | 0.168 | 0 | 0 |
| N | 2202 | 0.008 | 0.031 | 0.037 | 4.030 | 0 | 0 |
| L | 2202 | 0.008 | 0.012 | 0.019 | 0.169 | 0 | 0 |
| P | 2202 | 0.008 | 0.011 | 0.017 | 3.405 | 0 | 0 |
| NL | 2202 | 0.008 | 0.039 | 0.053 | 3.305 | 0 | 0 |
| NP | 2202 | 0.008 | 0.013 | 0.026 | 0.650 | 0 | 0 |
| LP | 2202 | 0.043 | 0.058 | 0.124 | 4.475 | 0 | 0 |
| NLP | 2202 | 0.008 | 0.012 | 0.020 | 0.169 | 0 | 0 |

## Time and memory

- bindings: 0 s
- build: 0 s
- post: 50 s
- arena: 325 s
- tables: 695 s
- lbr6: 181 s
- latency: 47 s
- Engine peak 6.4 GB (post).
- Machine memory in use at the peak of the Python steps 3.1 GB (tables-LP-tags).
