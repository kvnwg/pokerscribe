Diagnosis, kuhn3 (target 0.01): complete

| Rank | Arm | Read at | Last iterate (seeds) | Geo. mean | Flags | Linear average | Uniform | Exponential | Reaches (last; averages) | tau, AQRE floor | CPU hours |
| ---: | --- | ---: | --- | ---: | --- | --- | ---: | ---: | --- | --- | --- |
| 4 | D0 | 16,777,216 | 0.01905, 0.0197 | 0.01937 | cycles, diverges | 0.01032, 0.01101 (0.01066) | 0.01767 | 0.007932 | no; exp | 0.04368, 0.007372 | 0.213, 0.214 |
| 1 | D1 | 33,554,432 | 0.01142, 0.01053 | 0.01096 | cycles, diverges | 0.007549, 0.007262 (0.007404) | 0.01225 | 0.005106 | no; linear, exp | 0.03038, 0.004751 | 0.498, 0.459 |
| 3 | D2 | 16,777,216 | 0.0193, 0.01556 | 0.01733 | cycles, diverges | 0.01273, 0.01087 (0.01176) | 0.0213 | 0.008988 | no; none | 0.0434, 0.007318 | 0.213, 0.200 |
| 5 | D3 | 16,777,216 | 0.06593, 0.06801 | 0.06696 | cycles, diverges | 0.004498, 0.03325 (0.01223) | 0.01063 | 0.04423 | no; none |  | 0.233, 0.235 |
| 2 | D4 | 16,777,216 | 0.006094, 0.04685 | 0.0169 | diverges | 0.001927, 0.007204 (0.003726) | 0.006582 | 0.008181 | no; uniform |  | 0.235, 0.232 |

F1 (bias): D0's tau 0.04368 chips, AQRE floor 0.007372: a material part
F2 (noise, at most half D0's last iterate): {'averaging': False, 'D1': False, 'D2': False}
F3 (moving magnet, at most half D0's last iterate): {'D3': False, 'D4': False}
Diagnosis, rule 2: (a): only averages reach the target: D0 exp, D1 linear, D1 exp, D4 uniform
Extensions due: none
