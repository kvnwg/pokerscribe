Diagnosis, kuhn2 (target 0.005): complete

| Rank | Arm | Read at | Last iterate (seeds) | Geo. mean | Flags | Linear average | Uniform | Exponential | Reaches (last; averages) | tau, AQRE floor | CPU hours |
| ---: | --- | ---: | --- | ---: | --- | --- | ---: | ---: | --- | --- | --- |
| 1 | D0 | 33,554,432 | 0.0127, 0.01332 | 0.01301 | diverges | 0.005629, 0.005699 (0.005663) | 0.00981 | 0.004329 | no; none | 0.03023, 0.003852 | 0.481, 0.514 |
| 5 | D1 | 33,554,432 | 0.01914, 0.02557 | 0.02212 | cycles, diverges | 0.005828, 0.005873 (0.005851) | 0.009799 | 0.003819 | no; exp | 0.03006, 0.003828 | 0.489, 0.477 |
| 4 | D2 | 16,777,216 | 0.02245, 0.0174 | 0.01976 | cycles, diverges | 0.01, 0.009382 (0.009687) | 0.01568 | 0.008262 | no; none | 0.04335, 0.005959 | 0.250, 0.247 |
| 3 | D3 | 16,777,216 | 0.0134, 0.02894 | 0.01969 | diverges | 0.001093, 0.002004 (0.00148) | 0.005282 | 0.001565 | no; linear |  | 0.256, 0.271 |
| 2 | D4 | 33,554,432 | 0.01208, 0.02463 | 0.01725 | cycles, diverges | 0.001569, 0.001291 (0.001423) | 0.003177 | 0.001314 | no; uniform |  | 0.485, 0.488 |

F1 (bias): D0's tau 0.03023 chips, AQRE floor 0.003852: a material part
F2 (noise, at most half D0's last iterate): {'averaging': True, 'D1': False, 'D2': False}
F3 (moving magnet, at most half D0's last iterate): {'D3': False, 'D4': False}
Diagnosis, rule 2: (a): only averages reach the target: D1 exp, D3 linear, D4 uniform
Extensions due: none
