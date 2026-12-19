## Leduc check

| Strategy | ratio by seed (final) | median | greedy median | pass |
| --- | --- | ---: | ---: | --- |
| uniform | 0.994, 0.992, 0.994 | 0.994 | 0.998 | yes |
| call | 0.998, 0.998, 0.998 | 0.998 | 1.000 | yes |
| raise | 0.964, 0.963, 0.964 | 0.964 | 0.965 | yes |
| dirichlet | 0.975, 0.975, 0.977 | 0.975 | 0.982 | yes |
| es-mccfr | 0.890, 0.904, 0.884 | 0.890 | 0.913 | yes |
| es-mccfr-1e6 (reported) | 0.172 | | 0.295 | |

Check: PASS (threshold 0.8); CPU hours 3.21.

| Run | gain of the exact BR (3 seats) | learner's gain | shortfall | CPU h |
| --- | ---: | ---: | ---: | ---: |
| uniform 1300591 | 12.6112 | 12.5310 | 0.0803 | 0.210 |
| uniform 1300592 | 12.6112 | 12.5164 | 0.0948 | 0.202 |
| uniform 1300593 | 12.6112 | 12.5366 | 0.0746 | 0.206 |
| call 1300591 | 6.8571 | 6.8456 | 0.0115 | 0.196 |
| call 1300592 | 6.8571 | 6.8434 | 0.0137 | 0.199 |
| call 1300593 | 6.8571 | 6.8431 | 0.0140 | 0.203 |
| raise 1300591 | 9.2571 | 8.9234 | 0.3338 | 0.189 |
| raise 1300592 | 9.2571 | 8.9187 | 0.3384 | 0.195 |
| raise 1300593 | 9.2571 | 8.9255 | 0.3316 | 0.193 |
| dirichlet 1300591 | 13.3976 | 13.0690 | 0.3286 | 0.201 |
| dirichlet 1300592 | 13.3976 | 13.0683 | 0.3293 | 0.203 |
| dirichlet 1300593 | 13.3976 | 13.0856 | 0.3120 | 0.202 |
| es-mccfr 1300591 | 2.8553 | 2.5410 | 0.3143 | 0.204 |
| es-mccfr 1300592 | 2.8553 | 2.5823 | 0.2730 | 0.199 |
| es-mccfr 1300593 | 2.8553 | 2.5238 | 0.3315 | 0.202 |
| es-mccfr-1e6 1300591 | 0.1389 | 0.0238 | 0.1150 | 0.204 |

## Lab ranking check

| Exploiter | 1M | 16M | D (paired) | z | verdict | A6 D | A6 verdict |
| --- | ---: | ---: | ---: | ---: | --- | ---: | --- |

Lab check (ABR6-wide-t decides): incomplete.

| Training run | CPU h | decisions | training bb/100 by checkpoint |
| --- | ---: | ---: | --- |

## T2 beside T3 (wide-t, reported)

| Match | T3 | T2 | T3 - T2 (paired) |
| --- | ---: | ---: | ---: |
