Gate on the linear average, leduc2, arm D0, read at 268,435,456 decisions (R 268,435,456, A 67,108,864; target 0.1)

| Seed | Linear average | Flags (scored) | Undertrained | Stalled | Last iterate | Its flags (reported) | Uniform | Exponential | Status | CPU hours | Stopped and resumed |
| --- | ---: | --- | --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- |
| 1304071 | 0.08928 | none | False | False | 0.4851 | diverges, cycles | 0.1012 | 0.1478 | done | 5.370 | True |
| 1304072 | 0.09538 | none | False | False | 0.7315 | diverges, cycles | 0.1032 | 0.1533 | done | 5.011 | False |
| 1304073 | 0.1085 | none | False | False | 0.414 | diverges | 0.09697 | 0.1789 | done | 4.534 | False |

Median 0.09538 against 0.1; gate flags: none. **Pass**
tau at the read length 0.08581 chips; AQRE floor there: not computed
Commits: 1141b19279e70ee12688c99b1e927fa3e4c04982, 262e81bd1a21a44b54126d10f62308502a1ceafb, 6ba013b2e4bef42b232a4d9077ac952efce4b72c

Added after the reading (not a gate condition, PREREG Addendum 6, 6.3): the AQRE floor at the measured tau 0.085808 chips is 0.030655 (Newton, residual 1.5e-11; `gate_avg/aqre_leduc2.json`). Predicted in 6.3: 0.0315 at the predicted tau 0.0874.

The commits listed are those checked out when each run started (18:59, 19:51 and 20:11 on 16 Dec; the manifests of the two later runs say "dirty" because the running runs' result files were uncommitted then). The code (`tools/`, `engine/`, `app/`) is identical in all three and at the reading (`git diff 1141b19 HEAD -- tools/ engine/ app/` is empty): only documents and run files changed between them.
