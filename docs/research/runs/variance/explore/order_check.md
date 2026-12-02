# Deal order: the batch check by permutation (exploratory matches)

Written by `order_check.py`; AIVAT minus main, deal by deal. The two shared-randomness matches
play the same deals as their unshared pair, so 8 of the 10 rows are independent.

| Match | Deals | 10 batches | p | 20 batches | p |
| --- | ---: | ---: | ---: | ---: | ---: |
| six-identical-4m | 200,000 | 2.62 | 0.008 | 1.98 | 0.003 |
| six-16m-among-4m | 200,000 | 1.06 | 0.398 | 1.00 | 0.435 |
| six-16m-among-4m-shared | 200,000 | 1.24 | 0.276 | 1.37 | 0.125 |
| six-16m-among-1m | 200,000 | 1.10 | 0.365 | 0.99 | 0.472 |
| six-bots | 200,000 | 0.89 | 0.538 | 1.33 | 0.168 |
| six-mixed-among-tag | 200,000 | 0.95 | 0.495 | 0.84 | 0.652 |
| hu-identical-16m | 500,000 | 0.90 | 0.511 | 0.61 | 0.899 |
| hu-16m-vs-4m | 500,000 | 2.61 | 0.004 | 1.94 | 0.005 |
| hu-16m-vs-4m-shared | 500,000 | 1.27 | 0.236 | 1.54 | 0.048 |
| hu-16m-vs-1m | 500,000 | 0.79 | 0.632 | 0.85 | 0.648 |

Fisher's combination of the 10-batch p over the 8 independent matches: 29.5 on 16 degrees of freedom, p = 0.021.
