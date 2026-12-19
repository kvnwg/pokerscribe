# AIVAT for limp menus: the figures beside the rules

Reported, not judged (PREREG.md, section 6). The rules: `result-S.md`, `result-M.md`, `result-E.md`.

## Arm S: limp small blind (six-lean as it is; the control, validated 2 Dec 2026)

| Match | Kind | Shared randomness | Deals | AIVAT minus main | Deals AIVAT needs (of main's) | Wall-clock (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| S-X1 | identical | off | 500,000 | +0.112 ± 0.424 | 0.402 | 191 |
| S-X2 | agreement | off | 1,000,000 | +0.402 ± 0.314 | 0.467 | 417 |
| S-X3 | agreement | on | 1,000,000 | +0.297 ± 0.271 | 0.450 | 358 |
| S-X1r | identical | off | 500,000 | -0.045 ± 0.421 | 0.404 | 178 |
| S-X2r | agreement | off | 1,000,000 | +0.018 ± 0.314 | 0.467 | 372 |
| S-X3r | agreement | on | 1,000,000 | +0.197 ± 0.272 | 0.448 | 356 |

- AIVAT minus main, pooled over the 4 agreement matches: +0.232 ± 0.145 bb/100, |d| + 3 SE = 0.667
- ... over all 6 matches: +0.194 ± 0.131 bb/100, |d| + 3 SE = 0.585
- Deals AIVAT needs for main's SE, agreement matches: mean 0.458 (shared randomness off 0.467 to 0.467, on 0.448 to 0.450)
- Limp counts, shares of hands (agreement / identical lineup): limp 0.0000 / 0.0000; limp flop 0.0000 / 0.0000; limp raised 0.0000 / 0.0000; limp multiway flop 0.0000 / 0.0000; complete only 0.1601 / 0.1599; flop 0.3235 / 0.3432; multiway flop 0.0279 / 0.0257
- AIVAT's cost, 100,000 deals on 4 threads: 14,320 hands a second with AIVAT, 133,333 without (41.9 s and 4.5 s, 9.31 times the time)

## Arm M: limp merged (Route L's rule)

| Match | Kind | Shared randomness | Deals | AIVAT minus main | Deals AIVAT needs (of main's) | Wall-clock (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| M-X1 | identical | off | 500,000 | +0.452 ± 0.451 | 0.441 | 198 |
| M-X2 | agreement | off | 1,000,000 | +0.450 ± 0.347 | 0.508 | 453 |
| M-X3 | agreement | on | 1,000,000 | +0.087 ± 0.299 | 0.493 | 430 |
| M-X1r | identical | off | 500,000 | -0.340 ± 0.446 | 0.447 | 240 |
| M-X2r | agreement | off | 1,000,000 | -0.105 ± 0.345 | 0.510 | 489 |
| M-X3r | agreement | on | 1,000,000 | +0.384 ± 0.298 | 0.492 | 408 |

- AIVAT minus main, pooled over the 4 agreement matches: +0.208 ± 0.160 bb/100, |d| + 3 SE = 0.688
- ... over all 6 matches: +0.176 ± 0.143 bb/100, |d| + 3 SE = 0.605
- Deals AIVAT needs for main's SE, agreement matches: mean 0.501 (shared randomness off 0.508 to 0.510, on 0.492 to 0.493)
- Limp counts, shares of hands (agreement / identical lineup): limp 0.3876 / 0.4615; limp flop 0.2759 / 0.3851; limp raised 0.1535 / 0.1495; limp multiway flop 0.0554 / 0.0694; complete only 0.1196 / 0.1040; flop 0.4795 / 0.5731; multiway flop 0.0712 / 0.0829
- Smallest bias confined to hands with a limp that the pooled agreement figure shows at 3 SE: 1.24 bb/100 of those hands
- AIVAT's cost, 100,000 deals on 4 threads: 11,516 hands a second with AIVAT, 92,308 without (52.1 s and 6.5 s, 8.02 times the time)

## Arm E: limp everyone, unmerged

| Match | Kind | Shared randomness | Deals | AIVAT minus main | Deals AIVAT needs (of main's) | Wall-clock (s) |
| --- | --- | --- | ---: | ---: | ---: | ---: |
| E-X1 | identical | off | 500,000 | +0.114 ± 0.444 | 0.451 | 212 |
| E-X2 | agreement | off | 1,000,000 | -0.128 ± 0.344 | 0.509 | 442 |
| E-X3 | agreement | on | 1,000,000 | +0.313 ± 0.297 | 0.493 | 415 |
| E-X1r | identical | off | 500,000 | -0.025 ± 0.443 | 0.453 | 212 |
| E-X2r | agreement | off | 1,000,000 | +1.164 ± 0.343 | 0.510 | 455 |
| E-X3r | agreement | on | 1,000,000 | +0.466 ± 0.297 | 0.491 | 412 |

- AIVAT minus main, pooled over the 4 agreement matches: +0.445 ± 0.159 bb/100, |d| + 3 SE = 0.922
- ... over all 6 matches: +0.363 ± 0.142 bb/100, |d| + 3 SE = 0.788
- Deals AIVAT needs for main's SE, agreement matches: mean 0.501 (shared randomness off 0.509 to 0.510, on 0.491 to 0.493)
- Limp counts, shares of hands (agreement / identical lineup): limp 0.3788 / 0.4449; limp flop 0.2670 / 0.3703; limp raised 0.1510 / 0.1399; limp multiway flop 0.0537 / 0.0684; complete only 0.1194 / 0.1075; flop 0.4678 / 0.5637; multiway flop 0.0697 / 0.0813
- Smallest bias confined to hands with a limp that the pooled agreement figure shows at 3 SE: 1.26 bb/100 of those hands
- AIVAT's cost, 100,000 deals on 4 threads: 12,876 hands a second with AIVAT, 92,308 without (46.6 s and 6.5 s, 7.17 times the time)

```json
{
 "S": {
  "pooled_agreement": [
   0.2316066175220294,
   0.1451669730982568
  ],
  "pooled_all": [
   0.19364048167406236,
   0.1305662488697081
  ],
  "ratio_mean": 0.45824593222409804,
  "timing": [
   14319.809069212411,
   133333.33333333334
  ],
  "coverage": {
   "agreement": {
    "complete_only": 0.16011166666666668,
    "flop": 0.3234516666666667,
    "limp": 0.0,
    "limp_flop": 0.0,
    "limp_multiway_flop": 0.0,
    "limp_raised": 0.0,
    "multiway_flop": 0.027863333333333334
   },
   "identical": {
    "complete_only": 0.15994833333333333,
    "flop": 0.34322833333333336,
    "limp": 0.0,
    "limp_flop": 0.0,
    "limp_multiway_flop": 0.0,
    "limp_raised": 0.0,
    "multiway_flop": 0.025733333333333334
   }
  }
 },
 "M": {
  "pooled_agreement": [
   0.20798744764205693,
   0.15985642337064324
  ],
  "pooled_all": [
   0.17645610841316856,
   0.14274700466928522
  ],
  "ratio_mean": 0.5005672973714659,
  "timing": [
   11516.314779270633,
   92307.69230769231
  ],
  "coverage": {
   "agreement": {
    "complete_only": 0.11955666666666667,
    "flop": 0.4795316666666667,
    "limp": 0.387565,
    "limp_flop": 0.27589833333333336,
    "limp_multiway_flop": 0.05536,
    "limp_raised": 0.15354333333333334,
    "multiway_flop": 0.07115166666666667
   },
   "identical": {
    "complete_only": 0.104025,
    "flop": 0.5730533333333333,
    "limp": 0.46146166666666666,
    "limp_flop": 0.38509666666666664,
    "limp_multiway_flop": 0.06935666666666666,
    "limp_raised": 0.14946833333333334,
    "multiway_flop": 0.08294666666666667
   }
  }
 },
 "E": {
  "pooled_agreement": [
   0.4447871537317598,
   0.15898310998056428
  ],
  "pooled_all": [
   0.36300047198932467,
   0.14181792052200967
  ],
  "ratio_mean": 0.500690882552301,
  "timing": [
   12875.536480686695,
   92307.69230769231
  ],
  "coverage": {
   "agreement": {
    "complete_only": 0.11941333333333333,
    "flop": 0.46779333333333334,
    "limp": 0.3787583333333333,
    "limp_flop": 0.2669916666666667,
    "limp_multiway_flop": 0.053656666666666665,
    "limp_raised": 0.15097333333333332,
    "multiway_flop": 0.06968
   },
   "identical": {
    "complete_only": 0.10749,
    "flop": 0.563695,
    "limp": 0.44487666666666664,
    "limp_flop": 0.37032333333333334,
    "limp_multiway_flop": 0.06836166666666667,
    "limp_raised": 0.13992333333333334,
    "multiway_flop": 0.08130666666666667
   }
  }
 }
}
```
