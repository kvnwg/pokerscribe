Gate on the linear average, leduc3, arm D1, read at 536,870,912 decisions (R 536,870,912, A 134,217,728; target 0.0688)

| Seed | Linear average | Flags (scored) | Undertrained | Stalled | Last iterate | Its flags (reported) | Uniform | Exponential | Status | CPU hours | Stopped and resumed |
| --- | ---: | --- | --- | --- | ---: | --- | ---: | ---: | --- | ---: | --- |
| 1304081 | 0.4478 | diverges | False | True | 0.5808 | diverges | 0.3399 | 0.5413 | done | 8.377 | True |
| 1304082 | 0.341 | diverges | False | True | 0.29 | diverges | 0.2984 | 0.2762 | done | 7.739 | False |
| 1304083 | 0.3367 | diverges | False | True | 0.4536 | diverges | 0.2716 | 0.4264 | done | 7.771 | False |

Median 0.341 against 0.0688; gate flags: divergence. **Fail**
tau at the read length 0.07563 chips; AQRE floor there: not computed
Commits: 262e81bd1a21a44b54126d10f62308502a1ceafb, 44f1faf2c8ffba278e35822383507bd62c11cc67, d893ef2e18dfde5fefd0d071fb9753748a6186a4

Added after the reading (not a gate condition, PREREG Addendum 6, 6.3): the AQRE floor at the measured tau 0.07563 chips was not solved exactly. Part A's homotopy (`gate_avg/aqre_leduc3.json`, matrix-free) converged at tau 0.1 (0.034882, residual 2.8e-6) and failed at every point below it (0.09 to 0.068, residuals 0.33 to 1.0; none is a floor). The floor at 0.0756 is at most 0.0349 if it rises with tau as on every grid solved, and about 0.025 by estimate: Leduc 2p's AQRE at the same tau (0.0264, log-log between its exact points at 0.07 and 0.0858) times the two games' ratio at tau 0.1 (0.939). Predicted in 6.3: 0.028 at the predicted tau 0.0842.

The commits listed are those checked out when each run started (20:11 on 16 Dec, 00:25 and 00:49 on 17 Dec, the last after the container restart); the code (`tools/`, `engine/`, `app/`) is identical in all three and in 1141b19: only documents and run files changed between them.
