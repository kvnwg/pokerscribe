Diagnosis, leduc2 (target 0.1): complete

| Rank | Arm | Read at | Last iterate (seeds) | Geo. mean | Flags | Linear average | Uniform | Exponential | Reaches (last; averages) | tau, AQRE floor | CPU hours |
| ---: | --- | ---: | --- | ---: | --- | --- | ---: | ---: | --- | --- | --- |
| 4 | D0 | 67,108,864 | 0.3944, 0.4461 | 0.4195 | cycles, diverges | 0.1235, 0.1187 (0.1211) | 0.1726 | 0.107 | no; none | 0.1749, 0.07235 | 0.935, 0.974 |
| 1 | D1 | 67,108,864 | 0.151, 0.1658 | 0.1582 | none | 0.1305, 0.1699 (0.1489) | 0.1943 | 0.1362 | no; none | 0.1755, 0.07262 | 1.155, 0.975 |
| 2 | D2 | 67,108,864 | 0.2662, 0.2082 | 0.2354 | none | 0.1846, 0.1547 (0.1689) | 0.2 | 0.1651 | no; none | 0.1766, 0.07312 | 1.057, 0.864 |
| 5 | D3 | 67,108,864 | 0.8049, 0.7761 | 0.7904 | diverges | 0.389, 0.3153 (0.3502) | 0.26 | 0.4986 | no; none |  | 0.973, 0.975 |
| 3 | D4 | 67,108,864 | 0.3986, 0.4188 | 0.4086 | diverges | 0.2499, 0.2833 (0.2661) | 0.2152 | 0.3416 | no; none |  | 0.938, 0.983 |

F1 (bias): D0's tau 0.1749 chips, AQRE floor 0.07235: a material part
F2 (noise, at most half D0's last iterate): {'averaging': True, 'D1': True, 'D2': False}
F3 (moving magnet, at most half D0's last iterate): {'D3': False, 'D4': False}
Diagnosis, rule 3: (a), undertrained or mistuned: D0 (linear average) at least 2 times better than D0, D1 at least 2 times better than D0, D2 at least 2 times better than D0
Extensions due: none
