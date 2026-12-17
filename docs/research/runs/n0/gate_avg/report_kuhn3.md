Gate on the linear average, kuhn3, arm D1, read at 67,108,864 decisions (R 67,108,864, A 16,777,216; target 0.01)

| Seed | Linear average | Flags (scored) | Undertrained | Stalled | Last iterate | Its flags (reported) | Uniform | Exponential | Status | CPU hours | Stopped and resumed |
| --- | ---: | --- | --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- |
| 1304061 | 0.004682 | none | True | False | 0.006178 | diverges | 0.008039 | 0.003021 | done | 1.194 | True |
| 1304062 | 0.004596 | none | True | False | 0.01124 | diverges, cycles | 0.008014 | 0.003843 | done | 1.188 | False |
| 1304063 | 0.004545 | none | True | False | 0.00475 | diverges | 0.007908 | 0.002937 | done | 1.187 | False |

Median 0.004596 against 0.01; gate flags: none. **Pass**
tau at the read length 0.02116 chips; AQRE floor there: not computed
Commits: 1141b19279e70ee12688c99b1e927fa3e4c04982

Added after the reading (not a gate condition, PREREG Addendum 6, 6.3): the AQRE floor at the measured tau 0.021161 chips is 0.002907 (Newton, residual 4.3e-11; `gate_avg/aqre_kuhn3.json`). Predicted in 6.3: 0.0030.
