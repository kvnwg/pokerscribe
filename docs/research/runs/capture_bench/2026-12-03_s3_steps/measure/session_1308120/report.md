# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: stock, lvtext, ninemax
- hands per layout: 1
- seed: 1308120
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308120; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 260 (96.30%) | 9 (3.33%) | 1 (0.37%) | 0.81 | 0.79 |
| in hand | 225 | 220 (97.78%) | 5 (2.22%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 7 (77.78%) | 1 (11.11%) | 1 (11.11%) | 0.85 | 0.85 |
| acting seat | 43 | 41 (95.35%) | 1 (2.33%) | 1 (2.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1450 | 1419 (97.86%) | 16 (1.10%) | 15 (1.03%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 33/48 (68.75%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 19 worse, 2 better, 1428 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 17 | 0 | 0 | 0 | 0 | 12 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1061.4 / 1919.6 / 2565.6 | 48 |
| reader: cards | 136.5 / 311.6 / 435.9 | 48 |
| reader: layout | 637.7 / 1114.9 / 1513.1 | 48 |
| reader: ocr | 2785.2 / 4140.7 / 4528.2 | 48 |
| read (whole, confirmations included) | 3738.3 / 5612.4 / 6433.1 | 48 |
| end to end (acquire + read) | 4718.9 / 7175.7 / 8087.2 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5679.9 / 8521.9 / 10626.9.
Whole run (both reads of every picture, stability reads): CPU 516.4 s (10759 ms per picture), wall 389.5 s, peak memory of the process so far 710 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read 4, true None
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 19.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 19.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 8.0, true 10.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308120; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 260 (96.30%) | 8 (2.96%) | 2 (0.74%) | 0.81 | 0.79 |
| in hand | 225 | 222 (98.67%) | 3 (1.33%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| hero suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 6 (66.67%) | 1 (11.11%) | 2 (22.22%) | 0.85 | 0.85 |
| acting seat | 43 | 41 (95.35%) | 1 (2.33%) | 1 (2.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1450 | 1414 (97.52%) | 13 (0.90%) | 23 (1.59%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 34/48 (70.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.051 / 1.144 / 1.154 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.225 / 0.228 |
| residual | 0.073 / 0.077 / 0.077 |
| sharpness | 295.424 / 522.422 / 552.863 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 22 worse, 0 better, 1427 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 16 | 0 | 0 | 0 | 0 | 18 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 888.2 / 2106.4 / 2301.4 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 73.1 / 226.3 / 248.0 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 5.4 / 17.2 / 19.6 | 48 |
| reader: cards | 121.2 / 361.1 / 719.8 | 48 |
| reader: layout | 624.6 / 1433.1 / 1585.6 | 48 |
| reader: ocr | 2383.7 / 3593.7 / 4009.0 | 48 |
| read (whole, confirmations included) | 3201.2 / 4890.1 / 5374.3 | 48 |
| end to end (acquire + read) | 4221.1 / 6495.8 / 6802.1 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5615.8 / 7830.3 / 9875.8.
Whole run (both reads of every picture, stability reads): CPU 284.0 s (5917 ms per picture), wall 213.1 s, peak memory of the process so far 732 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read 3, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read 8.0, true 10.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308120; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 268 (93.06%) | 0 (0.00%) | 20 (6.94%) | - | - |
| stack | 288 | 266 (92.36%) | 0 (0.00%) | 22 (7.64%) | 0.92 | - |
| bet | 270 | 253 (93.70%) | 10 (3.70%) | 7 (2.59%) | 0.81 | 0.74 |
| in hand | 225 | 195 (86.67%) | 3 (1.33%) | 27 (12.00%) | 0.78 | 0.75 |
| position | 270 | 223 (82.59%) | 16 (5.93%) | 31 (11.48%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 44 | 20 (45.45%) | 3 (6.82%) | 21 (47.73%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1451 | 1279 (88.15%) | 32 (2.21%) | 140 (9.65%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 17/48 (35.42%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.077 / 1.170 / 1.181 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.225 / 0.228 |
| residual | 0.073 / 0.077 / 0.077 |
| sharpness | 545.093 / 673.125 / 705.511 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 158 worse, 0 better, 1291 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 157 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1081.1 / 1954.7 / 2895.7 | 48 |
| camera path: capture | 0.0 / 0.0 / 2.2 | 48 |
| camera path: quality | 120.4 / 244.8 / 261.3 | 48 |
| camera path: tone | 9.0 / 23.5 / 29.9 | 48 |
| camera path: warp | 6.0 / 14.7 / 29.1 | 48 |
| reader: cards | 157.1 / 290.4 / 899.2 | 48 |
| reader: layout | 1025.4 / 1554.1 / 1640.7 | 48 |
| reader: ocr | 2307.1 / 3717.7 / 4338.4 | 48 |
| read (whole, confirmations included) | 3391.9 / 4921.4 / 6396.3 | 48 |
| end to end (acquire + read) | 4447.1 / 6580.7 / 7227.8 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5412.7 / 6938.0 / 7600.2.
Whole run (both reads of every picture, stability reads): CPU 269.3 s (5609 ms per picture), wall 231.0 s, peak memory of the process so far 732 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read 3, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 97.0, true 7.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 1.0, true 0.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'SB'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308120; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 268 (93.06%) | 0 (0.00%) | 20 (6.94%) | - | - |
| stack | 288 | 266 (92.36%) | 0 (0.00%) | 22 (7.64%) | 0.92 | - |
| bet | 270 | 253 (93.70%) | 10 (3.70%) | 7 (2.59%) | 0.81 | 0.74 |
| in hand | 225 | 195 (86.67%) | 3 (1.33%) | 27 (12.00%) | 0.78 | 0.75 |
| position | 270 | 223 (82.59%) | 16 (5.93%) | 31 (11.48%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 44 | 20 (45.45%) | 3 (6.82%) | 21 (47.73%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1451 | 1279 (88.15%) | 32 (2.21%) | 140 (9.65%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 17/48 (35.42%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.077 / 1.170 / 1.181 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.225 / 0.228 |
| residual | 0.073 / 0.077 / 0.077 |
| sharpness | 545.093 / 673.125 / 705.511 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 158 worse, 0 better, 1291 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 157 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1140.1 / 1677.1 / 2425.4 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 71.5 / 208.9 / 237.9 | 48 |
| camera path: tone | 7.4 / 18.5 / 27.8 | 48 |
| camera path: warp | 5.4 / 15.3 / 21.2 | 48 |
| reader: cards | 138.4 / 255.6 / 499.9 | 48 |
| reader: layout | 949.7 / 1540.9 / 1599.6 | 48 |
| reader: ocr | 2162.5 / 3423.9 / 3821.3 | 48 |
| read (whole, confirmations included) | 3320.5 / 4797.0 / 5390.0 | 48 |
| end to end (acquire + read) | 4559.2 / 5954.0 / 6564.3 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5363.0 / 6433.1 / 7562.8.
Whole run (both reads of every picture, stability reads): CPU 265.2 s (5525 ms per picture), wall 222.4 s, peak memory of the process so far 732 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read 3, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 97.0, true 7.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 1.0, true 0.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'SB'
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308120; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 265 (92.01%) | 0 (0.00%) | 23 (7.99%) | - | - |
| stack | 288 | 201 (69.79%) | 8 (2.78%) | 79 (27.43%) | 0.92 | 0.86 |
| bet | 270 | 221 (81.85%) | 42 (15.56%) | 7 (2.59%) | 0.80 | 0.79 |
| in hand | 225 | 158 (70.22%) | 28 (12.44%) | 39 (17.33%) | 0.78 | 0.75 |
| position | 270 | 18 (6.67%) | 0 (0.00%) | 252 (93.33%) | 0.81 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 2 (22.22%) | 0 (0.00%) | 7 (77.78%) | 0.85 | - |
| acting seat | 42 | 35 (83.33%) | 0 (0.00%) | 7 (16.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1449 | 945 (65.22%) | 78 (5.38%) | 426 (29.40%) |  |  |
| button (the button seat's position, counted above) | 45 | 3 (6.67%) | 0 (0.00%) | 42 (93.33%) |  |  |

Complete game states (every field correct): 2/48 (4.17%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 491 worse, 0 better, 958 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 87 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 491 | 0 | 0 | 0 | 0 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1236.7 / 2410.7 / 3264.9 | 48 |
| reader: cards | 411.8 / 1100.2 / 1245.7 | 48 |
| reader: layout | 523.7 / 1072.0 / 1202.1 | 48 |
| reader: ocr | 2921.7 / 6242.5 / 8081.4 | 48 |
| read (whole, confirmations included) | 4150.9 / 6697.3 / 9228.2 | 48 |
| end to end (acquire + read) | 5217.2 / 7844.2 / 9958.7 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7197.8 / 12003.2 / 14517.4.
Whole run (both reads of every picture, stability reads): CPU 373.1 s (7774 ms per picture), wall 273.5 s, peak memory of the process so far 791 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308120; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 250 (86.81%) | 0 (0.00%) | 38 (13.19%) | - | - |
| stack | 288 | 199 (69.10%) | 8 (2.78%) | 81 (28.12%) | 0.92 | 0.87 |
| bet | 270 | 248 (91.85%) | 18 (6.67%) | 4 (1.48%) | 0.79 | 0.78 |
| in hand | 225 | 163 (72.44%) | 22 (9.78%) | 40 (17.78%) | 0.78 | 0.75 |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| hero suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 2 (22.22%) | 2 (22.22%) | 5 (55.56%) | 0.85 | 0.85 |
| acting seat | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1449 | 941 (64.94%) | 50 (3.45%) | 458 (31.61%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.618 / 1.893 / 1.945 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.238 / 0.301 / 0.303 |
| residual | 0.176 / 0.178 / 0.178 |
| sharpness | 115.521 / 215.507 / 223.859 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 495 worse, 0 better, 954 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 89 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 491 | 0 | 0 | 0 | 0 | 16 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1205.6 / 2196.0 / 3571.8 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 98.0 / 241.2 / 285.5 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 6.3 / 13.8 / 16.0 | 48 |
| reader: cards | 97.3 / 310.2 / 484.2 | 48 |
| reader: layout | 650.7 / 1477.5 / 1943.3 | 48 |
| reader: ocr | 2788.4 / 5232.4 / 6963.0 | 48 |
| read (whole, confirmations included) | 3786.6 / 8309.7 / 9095.7 | 48 |
| end to end (acquire + read) | 4718.9 / 9585.5 / 10473.7 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6123.1 / 11939.2 / 15179.5.
Whole run (both reads of every picture, stability reads): CPU 346.8 s (7226 ms per picture), wall 257.0 s, peak memory of the process so far 791 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 6', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read 100.0, true 10.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308120; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 235 (81.60%) | 0 (0.00%) | 53 (18.40%) | - | - |
| stack | 288 | 181 (62.85%) | 4 (1.39%) | 103 (35.76%) | 0.92 | 0.89 |
| bet | 270 | 232 (85.93%) | 32 (11.85%) | 6 (2.22%) | 0.80 | 0.80 |
| in hand | 225 | 113 (50.22%) | 29 (12.89%) | 83 (36.89%) | 0.77 | 0.75 |
| position | 270 | 96 (35.56%) | 18 (6.67%) | 156 (57.78%) | 0.82 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 2 (22.22%) | 2 (22.22%) | 5 (55.56%) | 0.84 | 0.85 |
| acting seat | 43 | 27 (62.79%) | 3 (6.98%) | 13 (30.23%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.82 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| **all fields** | 1450 | 932 (64.28%) | 88 (6.07%) | 430 (29.66%) |  |  |
| button (the button seat's position, counted above) | 45 | 22 (48.89%) | 0 (0.00%) | 23 (51.11%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.419 / 1.761 / 1.785 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.238 / 0.301 / 0.303 |
| residual | 0.176 / 0.178 / 0.178 |
| sharpness | 161.533 / 339.246 / 356.937 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 507 worse, 2 better, 940 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 112 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 174 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 2 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 506 | 0 | 0 | 0 | 0 | 10 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1548.1 / 2553.1 / 2858.1 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 158.9 / 323.7 / 348.6 | 48 |
| camera path: tone | 10.6 / 25.4 / 36.1 | 48 |
| camera path: warp | 8.4 / 18.8 / 21.8 | 48 |
| reader: cards | 141.7 / 335.6 / 525.1 | 48 |
| reader: layout | 574.1 / 1370.5 / 1632.0 | 48 |
| reader: ocr | 2581.6 / 5076.0 / 6705.5 | 48 |
| read (whole, confirmations included) | 3216.2 / 6448.7 / 7834.2 | 48 |
| end to end (acquire + read) | 4879.1 / 8588.9 / 10101.0 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6204.2 / 11749.4 / 12874.1.
Whole run (both reads of every picture, stability reads): CPU 341.8 s (7120 ms per picture), wall 263.7 s, peak memory of the process so far 791 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read 1, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read 21.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 6', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read 100.0, true 10.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 7.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308120; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 235 (81.60%) | 0 (0.00%) | 53 (18.40%) | - | - |
| stack | 288 | 181 (62.85%) | 4 (1.39%) | 103 (35.76%) | 0.92 | 0.89 |
| bet | 270 | 232 (85.93%) | 32 (11.85%) | 6 (2.22%) | 0.80 | 0.80 |
| in hand | 225 | 113 (50.22%) | 29 (12.89%) | 83 (36.89%) | 0.77 | 0.75 |
| position | 270 | 96 (35.56%) | 18 (6.67%) | 156 (57.78%) | 0.82 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 2 (22.22%) | 2 (22.22%) | 5 (55.56%) | 0.84 | 0.85 |
| acting seat | 43 | 27 (62.79%) | 3 (6.98%) | 13 (30.23%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.82 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| **all fields** | 1450 | 932 (64.28%) | 88 (6.07%) | 430 (29.66%) |  |  |
| button (the button seat's position, counted above) | 45 | 22 (48.89%) | 0 (0.00%) | 23 (51.11%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.419 / 1.761 / 1.785 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.238 / 0.301 / 0.303 |
| residual | 0.176 / 0.178 / 0.178 |
| sharpness | 161.533 / 339.246 / 356.937 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 507 worse, 2 better, 940 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 112 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 174 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 2 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 506 | 0 | 0 | 0 | 0 | 10 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1246.7 / 2639.3 / 3561.0 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 135.8 / 362.3 / 442.4 | 48 |
| camera path: tone | 9.0 / 32.1 / 40.0 | 48 |
| camera path: warp | 7.6 / 19.1 / 23.4 | 48 |
| reader: cards | 122.6 / 341.7 / 415.6 | 48 |
| reader: layout | 495.2 / 1526.4 / 1877.9 | 48 |
| reader: ocr | 3033.6 / 5105.1 / 5798.9 | 48 |
| read (whole, confirmations included) | 3854.6 / 6415.4 / 8310.6 | 48 |
| end to end (acquire + read) | 4887.4 / 8670.3 / 9572.1 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6611.9 / 10054.9 / 12973.9.
Whole run (both reads of every picture, stability reads): CPU 336.7 s (7016 ms per picture), wall 266.3 s, peak memory of the process so far 791 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read 1, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read 21.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 6', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read 100.0, true 10.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 7.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308120; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 87 (30.21%) | 0 (0.00%) | 201 (69.79%) | - | - |
| stack | 288 | 52 (18.06%) | 0 (0.00%) | 236 (81.94%) | 0.92 | - |
| bet | 270 | 218 (80.74%) | 9 (3.33%) | 43 (15.93%) | 0.79 | 0.82 |
| in hand | 225 | 32 (14.22%) | 0 (0.00%) | 193 (85.78%) | 0.78 | - |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| hero suit | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 42 | 3 (7.14%) | 1 (2.38%) | 38 (90.48%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| **all fields** | 1449 | 413 (28.50%) | 10 (0.69%) | 1026 (70.81%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.504 / 7.150 / 7.484 |
| glare | 0.000 / 0.686 / 0.702 |
| exposure | 0.233 / 0.712 / 0.729 |
| residual | 0.062 / 0.064 / 0.064 |
| sharpness | 82.667 / 200.113 / 249.631 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 1024 worse, 0 better, 425 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 201 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 236 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 193 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 10 | 0 | 0 | 0 | 6 | 2 | 0 |
| hero suit | 10 | 0 | 0 | 0 | 6 | 2 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 38 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 1019 | 0 | 0 | 0 | 12 | 4 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1074.2 / 1846.9 / 2053.7 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 79.5 / 187.5 / 277.5 | 48 |
| camera path: tone | 7.8 / 15.9 / 29.1 | 48 |
| camera path: warp | 5.3 / 11.9 / 13.6 | 48 |
| reader: cards | 62.5 / 204.4 / 281.8 | 48 |
| reader: layout | 562.6 / 1501.7 / 1959.5 | 48 |
| reader: ocr | 1465.3 / 3045.3 / 3725.7 | 48 |
| read (whole, confirmations included) | 2135.9 / 4325.9 / 4854.2 | 48 |
| end to end (acquire + read) | 3384.2 / 5702.8 / 6356.1 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3888.4 / 6839.5 / 7733.6.
Whole run (both reads of every picture, stability reads): CPU 210.1 s (4378 ms per picture), wall 177.2 s, peak memory of the process so far 791 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read 4, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '2'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 6', true '2'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 's'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308120; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| stack | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| bet | 270 | 213 (78.89%) | 0 (0.00%) | 57 (21.11%) | - | - |
| in hand | 225 | 0 (0.00%) | 0 (0.00%) | 225 (100.00%) | - | - |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| hero suit | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 1449 | 228 (15.73%) | 0 (0.00%) | 1221 (84.27%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Pictures refused by the channel: 48/48 (blurred 30, glare 18). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.504 / 7.150 / 7.484 |
| glare | 0.000 / 0.686 / 0.702 |
| exposure | 0.233 / 0.712 / 0.729 |
| residual | 0.062 / 0.064 / 0.064 |
| sharpness | 82.667 / 200.113 / 249.631 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1449 | 1436 (99.10%) | 0 (0.00%) | 13 (0.90%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 1208 worse, 0 better, 241 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 225 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 12 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 12 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 41 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1208 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1048.2 / 1998.5 / 3136.9 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 72.9 / 219.8 / 325.8 | 48 |
| camera path: tone | 8.2 / 24.3 / 32.0 | 48 |
| camera path: warp | 5.3 / 14.8 / 16.0 | 48 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 702.1 / 1215.1 / 1496.5.
Whole run (both reads of every picture, stability reads): CPU 38.0 s (792 ms per picture), wall 58.0 s, peak memory of the process so far 791 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2880 | 2184 (75.83%) | 0 (0.00%) | 696 (24.17%) | - | - |
| stack | 2880 | 1922 (66.74%) | 24 (0.83%) | 934 (32.43%) | 0.92 | 0.87 |
| bet | 2700 | 2390 (88.52%) | 170 (6.30%) | 140 (5.19%) | 0.81 | 0.79 |
| in hand | 2250 | 1411 (62.71%) | 122 (5.42%) | 717 (31.87%) | 0.78 | 0.75 |
| position | 2700 | 1196 (44.30%) | 68 (2.52%) | 1436 (53.19%) | 0.83 | 0.83 |
| hero rank | 180 | 93 (51.67%) | 0 (0.00%) | 87 (48.33%) | 1.00 | - |
| hero suit | 180 | 93 (51.67%) | 0 (0.00%) | 87 (48.33%) | 1.00 | - |
| board count | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 90 | 39 (43.33%) | 8 (8.89%) | 43 (47.78%) | 0.85 | 0.85 |
| acting seat | 428 | 252 (58.88%) | 15 (3.50%) | 161 (37.62%) | - | - |
| to call | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 0.87 | - |
| hero to act | 90 | 87 (96.67%) | 0 (0.00%) | 3 (3.33%) | 0.91 | - |
| **all fields** | 14498 | 9782 (67.47%) | 407 (2.81%) | 4309 (29.72%) |  |  |
| button (the button seat's position, counted above) | 450 | 223 (49.56%) | 0 (0.00%) | 227 (50.44%) |  |  |

Complete game states (every field correct): 103/480 (21.46%)
