# Phase 9, Stage 1: the networks and O1

T's arrays: 39,995 training rows, 2,000 test, 100 solved again for the label noise.

T, the turn network (kept: L):

| Size | Parameters | Training rows | Epochs | Best epoch | Validation loss | Validation error | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 3,533,916 | 36,027 | 66 | 55 | 0.0364525 | 0.0462602 | 44 |
| M | 10,737,244 | 36,027 | 89 | 78 | 0.0350108 | 0.0438381 | 109 |
| L | 20,036,700 | 36,027 | 72 | 61 | 0.0334578 | 0.0412681 | 133 |

F, the flop-end network (kept: M):

| Size | Parameters | Training rows | Epochs | Best epoch | Validation loss | Validation error | Seconds |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| S | 3,533,916 | 872,858 | 185 | 174 | 0.000554595 | 0.000808803 | 2,664 |
| M | 10,737,244 | 872,858 | 190 | 179 | 0.000363711 | 0.000522201 | 5,320 |

Learning curve (L): validation loss 0.040893 on the first 17,940 rows, 0.0334578 on all 36,027: 18.2% lower.

T on its test set: error 0.0417765 ± 0.0013 over 2,000 rows. Label noise: 0.000143502 (max 0.00114337) over 100 examples.

O1, F against the leaf tables' lane 0 on the harvested test states (range-weighted squared error against the solves' flop-end estimate):

- States: 1,000. F: 0.112489. Lane 0: 0.118872. Best lane for each state: 0.105386.
- F minus lane 0: -0.00638271 ± 0.0013 (sd 0.0419), z -4.81: **passes** (z <= -2.5).

Next: Stage 2 (O2, the pilot, G1, G2), within its cap.
