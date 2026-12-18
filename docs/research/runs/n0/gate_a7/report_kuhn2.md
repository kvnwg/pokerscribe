Gate on the linear average (Addendum 7), kuhn2, arm D1, read at 134,217,728 decisions (R 134,217,728, A 16,777,216; target 0.005)

| Seed | Linear average | Flags (scored) | Undertrained | Stalled | Last iterate | Its flags (reported) | Uniform | Exponential | Status | CPU hours | Stopped and resumed |
| --- | ---: | --- | --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- |
| 1304054 | 0.002701 | none | True | False | 0.02251 | diverges, cycles | 0.004521 | 0.001511 | done | 3.038 | True |
| 1304055 | 0.002622 | none | True | False | 0.01694 | diverges | 0.004429 | 0.002282 | done | 2.595 | False |
| 1304056 | 0.002787 | none | True | False | 0.01848 | diverges, cycles | 0.004596 | 0.002033 | done | 2.729 | False |

Median 0.002701 against 0.005; gate flags: none. **Pass**
tau at the read length 0.01494 chips; AQRE floor there: not computed
Commits: 51070a5f158f6dc900c734eb47145f25c1c024af

Added after the reading (not a gate condition, PREREG Addendum 7, 7.5 and Addendum 6, 6.3): the AQRE floor at the measured tau 0.014939 chips is 0.001853 (Newton, residual 1.7e-08; `gate_a7/aqre_kuhn2.json`). Predicted in 7.2: 0.00186 at tau 0.0150, with the averages near 1.53 times it (0.0028); they end 1.42 to 1.50 times it.
