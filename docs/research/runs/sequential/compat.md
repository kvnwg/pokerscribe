# A2 (looks over deals) beside EVALUATION.md (looks over runs): the check

Output of `compat.py` (seed 20261203). Part 1 recomputes the case-B per-look levels
with calibrate.py's own functions; part 2 simulates the two stacked uncorrected.

## 1. The case-B levels

Looks at 1, 3 and 5 candidate runs, a bank of 5, overall one-sided 2.5%, every run read
on a fixed number of deals (calibrate.py's model).

| Rule | Level a look, recomputed | Recorded in calibrate.txt | Monte Carlo sd of the overall rate |
| --- | ---: | --- | ---: |
| Pooled t | 0.0107 | 0.0105, 0.0107 | 0.00025 |
| Pooled t with the guard | 0.0154 | 0.0153 | 0.00035 |

## 2. Stacked uncorrected: case-B runs read with A2's looks

EVALUATION.md's three-look procedure at the pooled level above (0.0107 a look), on
the blueprint arena (sigma_E 0.29 a run at the fixed N, margin 1 bb/100). Fixed: every run
on the fixed N. Stacked: each candidate run's arena edge read with A2's looks (bars 5.35, 3.70, 2.96, 2.53)
and its score taken where it stops; the bank on the fixed N. 200,000 draws a row.

**No difference between the configurations.** The PASS rule alone (no FAIL stop) is
the quantity the level is calibrated for (2.5%); the full procedure, with its FAIL
stops, passes less often (EVALUATION.md, section 7.2: 1.6% on the arena).

| sigma_T | rho | PASS rule alone, fixed | stacked | Full procedure: PASS, fixed | stacked | Deals a candidate run, stacked (share of the fixed N) |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.21 | 0 | 0.0248 | 0.0255 | 0.0157 | 0.0167 | 1.016 |
| 0.21 | 0.5 | 0.0248 | 0.0266 | 0.0129 | 0.0145 | 1.016 |
| 1 | 0 | 0.0249 | 0.0270 | 0.0246 | 0.0267 | 0.911 |
| 1 | 0.5 | 0.0251 | 0.0276 | 0.0249 | 0.0275 | 0.912 |

**A difference equal to the margin (+1 bb/100).** The full procedure.

| sigma_T | rho | PASS, fixed | stacked | FAIL, fixed | stacked | Deals a candidate run, stacked |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| 0.21 | 0 | 0.8830 | 0.8882 | 0.0934 | 0.0831 | 0.847 |
| 0.21 | 0.5 | 0.9462 | 0.9472 | 0.0515 | 0.0492 | 0.847 |
| 1 | 0 | 0.2000 | 0.2075 | 0.2228 | 0.2112 | 0.775 |
| 1 | 0.5 | 0.2070 | 0.2168 | 0.2228 | 0.2140 | 0.775 |

Monte Carlo sd of a PASS rate near 2.5%: 0.0003.
