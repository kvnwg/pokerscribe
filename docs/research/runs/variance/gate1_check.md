# Phase 8 gate, part 1: AIVAT minus the main figure, match by match

Written by `gate1_check.py` from `runs/phase8/results/gate1/`. The agent measured is
the one at the lineup's first place, among five of the other file.

| Match | Measured among five of | Seed | Deals | Main | AIVAT | AIVAT minus main | z |
| --- | --- | ---: | ---: | ---: | ---: | ---: | ---: |
| aivat-agreement | 256000000 among 64000000 | 8651 | 50,000 | +9.39 ± 1.48 | +7.06 ± 1.01 | -2.33 ± 1.10 | -2.11 |
| aivat-identical | 64000000 among 64000000 | 8601 | 20,000 | +0.76 ± 2.39 | -1.25 ± 1.62 | -2.01 ± 1.78 | -1.13 |
| g1-repeat | 1024000000 among 16000000 | 8151 | 96,000 | +17.98 ± 1.15 | +18.39 ± 0.81 | +0.41 ± 0.82 | +0.51 |
| g1 | 1024000000 among 16000000 | 8101 | 96,000 | +21.90 ± 1.16 | +21.47 ± 0.81 | -0.43 ± 0.82 | -0.52 |
| g2-1024M | 1024000000 among 256000000 | 8101 | 96,000 | +3.45 ± 0.99 | +3.36 ± 0.65 | -0.09 ± 0.76 | -0.12 |
| g2-256M | 256000000 among 64000000 | 8101 | 96,000 | +8.07 ± 1.07 | +8.40 ± 0.72 | +0.33 ± 0.80 | +0.41 |
| g2-64M | 64000000 among 16000000 | 8101 | 96,000 | +19.88 ± 1.16 | +19.51 ± 0.82 | -0.36 ± 0.83 | -0.44 |
| g2-repeat-1024M | 1024000000 among 256000000 | 8151 | 96,000 | +3.02 ± 0.96 | +2.83 ± 0.63 | -0.19 ± 0.74 | -0.25 |
| g2-repeat-256M | 256000000 among 64000000 | 8151 | 96,000 | +7.01 ± 1.06 | +7.47 ± 0.71 | +0.46 ± 0.79 | +0.58 |
| g2-repeat-64M | 64000000 among 16000000 | 8151 | 96,000 | +16.19 ± 1.16 | +16.80 ± 0.81 | +0.62 ± 0.85 | +0.73 |
| reversed | 16000000 among 1024000000 | 8101 | 96,000 | -21.85 ± 1.13 | -23.08 ± 0.84 | -1.22 ± 0.79 | -1.54 |

## All 11 together

- Sum of z squared: 9.94 on 11 degrees of freedom, P = 0.54 (were the SEs understated by a factor f, this would be about 11 f squared).
- Mean of z squared: 0.90 (about 1 if there is no bias and each SE is right).
- Mean z: -0.35; times the square root of 11: -1.17.
- Pooled AIVAT minus main (inverse-variance weights): -0.224 ± 0.256 bb/100 (z -0.87).
- The matches are not all independent (G1 and G2's 64M step share seed 8101 and the five 16M; run and repeat share their lineups), so the P values are a guide, not a test.

## The failed check's own lineup on the other seeds

The agreement check (256M among five 64M, seed 8651, 50,000 deals) is the same match as
G2's 256M step (seeds 8101 and 8151, 96,000 deals each):

- seed 8651: -2.33 ± 1.10 (z -2.11)
- seed 8101: +0.33 ± 0.80 (z +0.41)
- seed 8151: +0.46 ± 0.79 (z +0.58)
- the three pooled: -0.17 ± 0.50 (z -0.34)

## How often an unbiased AIVAT fails the pre-registered check

- One check at 2 SE: 4.6%. Two independent checks (identical, agreement): 8.9%.
- The agreement check's |z| of 2.11 or more: 3.5% on its own.

## What the gate's figures cost: the sd of one hand, in bb/100 (SE times the root of the hands)

| Match | Plain play | Duplicate, real chips | Main (duplicate, all-in equity) | AIVAT | Hands, AIVAT over main |
| --- | ---: | ---: | ---: | ---: | ---: |
| aivat-agreement | 1197 | 934 | 810 | 554 | 0.467 |
| aivat-identical | 1253 | 995 | 829 | 560 | 0.457 |
| g1-repeat | 1310 | 1119 | 874 | 614 | 0.493 |
| g1 | 1311 | 1110 | 880 | 618 | 0.493 |
| g2-1024M | 1088 | 811 | 749 | 490 | 0.428 |
| g2-256M | 1195 | 951 | 816 | 546 | 0.447 |
| g2-64M | 1425 | 1192 | 883 | 624 | 0.500 |
| g2-repeat-1024M | 1088 | 805 | 730 | 478 | 0.428 |
| g2-repeat-256M | 1191 | 932 | 804 | 539 | 0.450 |
| g2-repeat-64M | 1436 | 1196 | 884 | 617 | 0.487 |
| reversed | 1209 | 1060 | 858 | 634 | 0.546 |
