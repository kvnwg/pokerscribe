# Phase 9, Stage 1: the networks and O1

T's arrays: 2,499 training rows, 500 test, 50 solved again for the label noise.

T, the turn network (kept: M):

| Size | Parameters | Training rows | Epochs | Best epoch | Validation loss | Validation error | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 704,988 | 2,240 | 128 | 117 | 0.0452818 | 0.0800266 | 10 |
| M | 1,505,884 | 2,240 | 129 | 118 | 0.0429792 | 0.0765491 | 13 |

F, the flop-end network (kept: M):

| Size | Parameters | Training rows | Epochs | Best epoch | Validation loss | Validation error | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 704,988 | 20,244 | 188 | 177 | 0.000567161 | 0.00102003 | 120 |
| M | 1,505,884 | 20,244 | 200 | 191 | 0.000348566 | 0.000633171 | 177 |

Learning curve (M): validation loss 0.0467205 on the first 1,072 rows, 0.0429792 on all 2,240: 8.0% lower.

T on its test set: error 0.0844379 ± 0.0048 over 500 rows. Label noise: 8.59015e-05 (max 0.000380479) over 50 examples.

O1, F against the leaf tables' lane 0 on the harvested test states (range-weighted squared error against the solves' flop-end estimate):

- States: 300. F: 0.122291. Lane 0: 0.0942971. Best lane for each state: 0.0847445.
- F minus lane 0: +0.0279938 ± 0.0043 (sd 0.0745), z +6.51: **does not pass** (z <= -2.5).

Next: stop the value-network line: O1 failed and the learning curve is flat (8.0% drop); back to Kevin.
