# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: levels, green, wide
- hands per layout: 1
- seed: 1308010
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308010; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 288 | 284 (98.61%) | 4 (1.39%) | 0 (0.00%) | 0.81 | 0.78 |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 1 (11.11%) | 0 (0.00%) | 0.85 | 0.85 |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1521 (99.02%) | 5 (0.33%) | 10 (0.65%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 45/51 (88.24%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 7 worse, 0 better, 1529 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 5 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 644.3 / 1522.0 / 1584.2 | 51 |
| reader: cards | 139.3 / 405.4 / 526.9 | 51 |
| reader: layout | 508.9 / 922.1 / 1017.2 | 51 |
| reader: ocr | 2013.4 / 2908.2 / 3431.3 | 51 |
| read (whole, confirmations included) | 2636.8 / 4045.1 / 5095.6 | 51 |
| end to end (acquire + read) | 3441.3 / 4897.5 / 6243.7 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4657.6 / 5854.4 / 7802.4.
Whole run (both reads of every picture, stability reads): CPU 484.9 s (9508 ms per picture), wall 334.1 s, peak memory of the process so far 754 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read 8.0, true 10.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308010; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 288 | 279 (96.88%) | 8 (2.78%) | 1 (0.35%) | 0.81 | 0.76 |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 7 (77.78%) | 1 (11.11%) | 1 (11.11%) | 0.86 | 0.85 |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1515 (98.63%) | 9 (0.59%) | 12 (0.78%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/51 (80.39%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.209 / 1.292 / 1.305 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.165 / 0.173 / 0.178 |
| residual | 0.065 / 0.076 / 0.076 |
| sharpness | 250.368 / 304.034 / 327.369 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 13 worse, 0 better, 1523 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 11 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 757.6 / 1547.5 / 1976.2 | 51 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 51 |
| camera path: quality | 80.5 / 232.2 / 298.7 | 51 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 51 |
| camera path: warp | 7.3 / 17.0 / 21.1 | 51 |
| reader: cards | 149.6 / 406.9 / 538.5 | 51 |
| reader: layout | 424.3 / 923.0 / 1305.8 | 51 |
| reader: ocr | 2006.8 / 3352.8 / 3557.9 | 51 |
| read (whole, confirmations included) | 2850.0 / 4122.1 / 4756.0 | 51 |
| end to end (acquire + read) | 3648.4 / 5233.5 / 6257.5 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4785.5 / 6203.6 / 7106.7.
Whole run (both reads of every picture, stability reads): CPU 245.3 s (4811 ms per picture), wall 191.7 s, peak memory of the process so far 790 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 7.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read 8.0, true 10.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 10.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308010; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 288 | 282 (97.92%) | 6 (2.08%) | 0 (0.00%) | 0.81 | 0.77 |
| in hand | 240 | 238 (99.17%) | 2 (0.83%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 1 (11.11%) | 0 (0.00%) | 0.86 | 0.85 |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1517 (98.76%) | 9 (0.59%) | 10 (0.65%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/51 (80.39%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.230 / 1.316 / 1.337 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.165 / 0.173 / 0.178 |
| residual | 0.065 / 0.076 / 0.076 |
| sharpness | 325.994 / 380.360 / 401.670 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 11 worse, 0 better, 1525 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 9 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 788.3 / 1582.3 / 2643.7 | 51 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 51 |
| camera path: quality | 106.7 / 186.4 / 242.7 | 51 |
| camera path: tone | 10.8 / 25.0 / 29.2 | 51 |
| camera path: warp | 6.6 / 16.0 / 16.7 | 51 |
| reader: cards | 130.0 / 458.5 / 523.4 | 51 |
| reader: layout | 576.3 / 1088.2 / 1233.0 | 51 |
| reader: ocr | 1984.0 / 3233.8 / 3747.5 | 51 |
| read (whole, confirmations included) | 2714.1 / 4470.4 / 6486.9 | 51 |
| end to end (acquire + read) | 3634.4 / 5986.2 / 7867.1 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5015.5 / 6572.0 / 10198.6.
Whole run (both reads of every picture, stability reads): CPU 263.6 s (5168 ms per picture), wall 199.6 s, peak memory of the process so far 790 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read 8.0, true 10.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308010; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 288 | 282 (97.92%) | 6 (2.08%) | 0 (0.00%) | 0.81 | 0.77 |
| in hand | 240 | 238 (99.17%) | 2 (0.83%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 1 (11.11%) | 0 (0.00%) | 0.86 | 0.85 |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1517 (98.76%) | 9 (0.59%) | 10 (0.65%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/51 (80.39%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.230 / 1.316 / 1.337 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.165 / 0.173 / 0.178 |
| residual | 0.065 / 0.076 / 0.076 |
| sharpness | 325.994 / 380.360 / 401.670 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 11 worse, 0 better, 1525 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 9 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 746.7 / 1572.6 / 1694.1 | 51 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 51 |
| camera path: quality | 91.2 / 182.9 / 212.0 | 51 |
| camera path: tone | 9.4 / 23.7 / 24.7 | 51 |
| camera path: warp | 6.0 / 11.9 / 14.0 | 51 |
| reader: cards | 132.5 / 416.6 / 522.1 | 51 |
| reader: layout | 645.8 / 1386.6 / 1517.7 | 51 |
| reader: ocr | 2138.1 / 3347.7 / 3724.0 | 51 |
| read (whole, confirmations included) | 2966.8 / 4560.6 / 5321.6 | 51 |
| end to end (acquire + read) | 3819.6 / 5594.8 / 6174.2 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4831.1 / 6483.7 / 7526.4.
Whole run (both reads of every picture, stability reads): CPU 255.4 s (5008 ms per picture), wall 204.1 s, peak memory of the process so far 790 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read 8.0, true 10.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308010; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 298 (97.39%) | 0 (0.00%) | 8 (2.61%) | - | - |
| stack | 306 | 270 (88.24%) | 2 (0.65%) | 34 (11.11%) | 0.91 | 0.84 |
| bet | 288 | 252 (87.50%) | 3 (1.04%) | 33 (11.46%) | 0.83 | 0.85 |
| in hand | 240 | 218 (90.83%) | 14 (5.83%) | 8 (3.33%) | 0.78 | 0.75 |
| position | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.89 | - |
| acting seat | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| **all fields** | 1536 | 1125 (73.24%) | 19 (1.24%) | 392 (25.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) |  |  |

Complete game states (every field correct): 2/51 (3.92%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 403 worse, 0 better, 1133 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 399 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 764.5 / 1693.0 / 2216.1 | 51 |
| reader: cards | 339.5 / 976.7 / 1106.0 | 51 |
| reader: layout | 276.5 / 524.1 / 650.5 | 51 |
| reader: ocr | 1572.2 / 3665.3 / 4847.0 | 51 |
| read (whole, confirmations included) | 2291.2 / 4469.7 / 6075.5 | 51 |
| end to end (acquire + read) | 3117.5 / 5899.4 / 6738.7 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5394.9 / 8483.8 / 10233.5.
Whole run (both reads of every picture, stability reads): CPU 295.0 s (5784 ms per picture), wall 181.9 s, peak memory of the process so far 790 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308010; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 305 (99.67%) | 0 (0.00%) | 1 (0.33%) | - | - |
| stack | 306 | 285 (93.14%) | 2 (0.65%) | 19 (6.21%) | 0.91 | 0.87 |
| bet | 288 | 250 (86.81%) | 5 (1.74%) | 33 (11.46%) | 0.83 | 0.85 |
| in hand | 240 | 235 (97.92%) | 4 (1.67%) | 1 (0.42%) | 0.78 | 0.75 |
| position | 288 | 54 (18.75%) | 0 (0.00%) | 234 (81.25%) | 0.83 | - |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.87 | - |
| acting seat | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1536 | 1217 (79.23%) | 11 (0.72%) | 308 (20.05%) |  |  |
| button (the button seat's position, counted above) | 48 | 9 (18.75%) | 0 (0.00%) | 39 (81.25%) |  |  |

Complete game states (every field correct): 5/51 (9.80%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.842 / 2.128 / 2.253 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.172 / 0.180 / 0.181 |
| residual | 0.159 / 0.169 / 0.169 |
| sharpness | 85.977 / 97.969 / 101.054 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 311 worse, 0 better, 1225 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 309 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 670.7 / 1250.3 / 1727.8 | 51 |
| camera path: capture | 0.0 / 0.1 / 0.2 | 51 |
| camera path: quality | 83.2 / 161.3 / 188.6 | 51 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 51 |
| camera path: warp | 4.5 / 14.7 / 20.8 | 51 |
| reader: cards | 50.6 / 233.4 / 251.2 | 51 |
| reader: layout | 301.9 / 511.0 / 601.9 | 51 |
| reader: ocr | 1136.8 / 2309.3 / 3346.5 | 51 |
| read (whole, confirmations included) | 1509.2 / 2847.6 / 3790.6 | 51 |
| end to end (acquire + read) | 2234.7 / 3895.1 / 4920.0 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5115.3 / 7455.8 / 8478.7.
Whole run (both reads of every picture, stability reads): CPU 268.9 s (5273 ms per picture), wall 130.9 s, peak memory of the process so far 790 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308010; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 307 | 67 (21.82%) | 1 (0.33%) | 239 (77.85%) | - | - |
| stack | 306 | 37 (12.09%) | 26 (8.50%) | 243 (79.41%) | 0.92 | 0.91 |
| bet | 288 | 231 (80.21%) | 6 (2.08%) | 51 (17.71%) | 0.77 | 0.79 |
| in hand | 240 | 13 (5.42%) | 2 (0.83%) | 225 (93.75%) | 0.80 | 0.78 |
| position | 288 | 1 (0.35%) | 2 (0.69%) | 285 (98.96%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.84 | - |
| acting seat | 42 | 5 (11.90%) | 0 (0.00%) | 37 (88.10%) | - | - |
| to call | 3 | 0 (0.00%) | 1 (33.33%) | 2 (66.67%) | - | 0.71 |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 1537 | 396 (25.76%) | 38 (2.47%) | 1103 (71.76%) |  |  |
| button (the button seat's position, counted above) | 48 | 1 (2.08%) | 0 (0.00%) | 47 (97.92%) |  |  |

Complete game states (every field correct): 0/51 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.882 / 2.189 / 2.330 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.172 / 0.180 / 0.181 |
| residual | 0.159 / 0.169 / 0.169 |
| sharpness | 539.156 / 577.232 / 604.136 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 1132 worse, 0 better, 404 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 239 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 269 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 227 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 287 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1128 | 1 | 0 | 0 | 4 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 619.9 / 725.2 / 1329.6 | 51 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 51 |
| camera path: quality | 78.9 / 97.6 / 102.6 | 51 |
| camera path: tone | 7.0 / 9.8 / 12.2 | 51 |
| camera path: warp | 3.3 / 5.5 / 5.9 | 51 |
| reader: cards | 23.8 / 59.8 / 91.7 | 51 |
| reader: layout | 6124.4 / 13121.3 / 14607.7 | 51 |
| reader: ocr | 764.7 / 1384.1 / 1568.2 | 51 |
| read (whole, confirmations included) | 6733.5 / 14308.1 / 15571.7 | 51 |
| end to end (acquire + read) | 7457.3 / 15011.1 / 16176.2 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 22783.2 / 46537.7 / 48552.8.
Whole run (both reads of every picture, stability reads): CPU 1385.0 s (27156 ms per picture), wall 450.7 s, peak memory of the process so far 1005 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '8'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_1.png: read None, true '8'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read '357.618.001lo', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 7.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 7.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_2.png: read 2.0, true 7.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308010; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 307 | 67 (21.82%) | 1 (0.33%) | 239 (77.85%) | - | - |
| stack | 306 | 37 (12.09%) | 26 (8.50%) | 243 (79.41%) | 0.92 | 0.91 |
| bet | 288 | 231 (80.21%) | 6 (2.08%) | 51 (17.71%) | 0.77 | 0.79 |
| in hand | 240 | 13 (5.42%) | 2 (0.83%) | 225 (93.75%) | 0.80 | 0.78 |
| position | 288 | 1 (0.35%) | 2 (0.69%) | 285 (98.96%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.84 | - |
| acting seat | 42 | 5 (11.90%) | 0 (0.00%) | 37 (88.10%) | - | - |
| to call | 3 | 0 (0.00%) | 1 (33.33%) | 2 (66.67%) | - | 0.71 |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 1537 | 396 (25.76%) | 38 (2.47%) | 1103 (71.76%) |  |  |
| button (the button seat's position, counted above) | 48 | 1 (2.08%) | 0 (0.00%) | 47 (97.92%) |  |  |

Complete game states (every field correct): 0/51 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.882 / 2.189 / 2.330 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.172 / 0.180 / 0.181 |
| residual | 0.159 / 0.169 / 0.169 |
| sharpness | 539.156 / 577.232 / 604.136 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 1132 worse, 0 better, 404 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 239 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 269 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 227 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 287 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1128 | 1 | 0 | 0 | 4 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 613.5 / 840.6 / 1231.8 | 51 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 51 |
| camera path: quality | 76.4 / 106.6 / 116.5 | 51 |
| camera path: tone | 7.0 / 10.1 / 11.6 | 51 |
| camera path: warp | 3.8 / 5.9 / 7.2 | 51 |
| reader: cards | 28.9 / 70.1 / 79.1 | 51 |
| reader: layout | 6258.9 / 14125.4 / 15015.9 | 51 |
| reader: ocr | 823.9 / 1295.0 / 1610.3 | 51 |
| read (whole, confirmations included) | 6896.2 / 14985.3 / 16382.7 | 51 |
| end to end (acquire + read) | 7463.5 / 15589.7 / 17045.4 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 23216.0 / 46447.1 / 51596.3.
Whole run (both reads of every picture, stability reads): CPU 1408.4 s (27615 ms per picture), wall 459.3 s, peak memory of the process so far 1097 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '8'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_1.png: read None, true '8'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_1.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 'c'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read '357.618.001lo', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 7.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 7.0
- to call | capture: examples/camera_phone-hard/to_call_capture_2.png: read 2.0, true 7.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308010; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 91 (29.74%) | 0 (0.00%) | 215 (70.26%) | - | - |
| stack | 306 | 49 (16.01%) | 2 (0.65%) | 255 (83.33%) | 0.92 | 0.91 |
| bet | 288 | 235 (81.60%) | 2 (0.69%) | 51 (17.71%) | 0.76 | 0.75 |
| in hand | 240 | 21 (8.75%) | 4 (1.67%) | 215 (89.58%) | 0.78 | 0.75 |
| position | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| hero rank | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 1.00 | - |
| hero suit | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 42 | 4 (9.52%) | 0 (0.00%) | 38 (90.48%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 1536 | 427 (27.80%) | 8 (0.52%) | 1101 (71.68%) |  |  |
| button (the button seat's position, counted above) | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) |  |  |

Complete game states (every field correct): 0/51 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.140 / 7.616 / 8.036 |
| glare | 0.000 / 0.663 / 0.703 |
| exposure | 0.178 / 0.680 / 0.730 |
| residual | 0.063 / 0.065 / 0.065 |
| sharpness | 105.442 / 160.225 / 181.455 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 1101 worse, 0 better, 435 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 215 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 257 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 219 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 8 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 8 | 0 | 0 | 0 | 4 | 0 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1101 | 0 | 0 | 0 | 8 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 532.8 / 723.0 / 933.3 | 51 |
| camera path: capture | 0.0 / 0.0 / 0.2 | 51 |
| camera path: quality | 58.1 / 103.8 / 128.1 | 51 |
| camera path: tone | 7.5 / 10.8 / 11.2 | 51 |
| camera path: warp | 2.8 / 4.7 / 5.2 | 51 |
| reader: cards | 16.2 / 100.5 / 147.4 | 51 |
| reader: layout | 349.1 / 555.9 / 674.5 | 51 |
| reader: ocr | 510.2 / 777.4 / 913.2 | 51 |
| read (whole, confirmations included) | 920.0 / 1523.0 / 1867.3 | 51 |
| end to end (acquire + read) | 1497.1 / 2066.4 / 2456.0 | 51 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3482.0 / 5641.2 / 6516.9.
Whole run (both reads of every picture, stability reads): CPU 191.4 s (3754 ms per picture), wall 81.4 s, peak memory of the process so far 1097 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '8'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '8'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'A'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 7.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 7.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 7.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308010; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 4 (1.31%) | 0 (0.00%) | 302 (98.69%) | - | - |
| stack | 306 | 0 (0.00%) | 0 (0.00%) | 306 (100.00%) | - | - |
| bet | 288 | 234 (81.25%) | 0 (0.00%) | 54 (18.75%) | - | - |
| in hand | 240 | 0 (0.00%) | 0 (0.00%) | 240 (100.00%) | - | - |
| position | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| hero rank | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| hero suit | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 1536 | 253 (16.47%) | 0 (0.00%) | 1283 (83.53%) |  |  |
| button (the button seat's position, counted above) | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) |  |  |

Complete game states (every field correct): 0/51 (0.00%)

Pictures refused by the channel: 47/51 (blurred 33, glare 14). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 4 accepted pictures alone: 11.90% correct, 0 incorrect, 74 missing; complete game states 0/4.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.140 / 7.616 / 8.036 |
| glare | 0.000 / 0.663 / 0.703 |
| exposure | 0.178 / 0.680 / 0.730 |
| residual | 0.063 / 0.065 / 0.065 |
| sharpness | 105.442 / 160.225 / 181.455 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1536 | 1528 (99.48%) | 0 (0.00%) | 8 (0.52%) |  |  |
| button (the button seat's position, counted above) | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 49/51 (96.08%)

Paired, field by field against the read as drawn: 1275 worse, 0 better, 261 the same.
Reads as drawn shared with an earlier channel: 51; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 302 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 306 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 240 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 14 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 14 | 0 | 0 | 0 | 4 | 0 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1275 | 0 | 0 | 0 | 8 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 490.3 / 609.1 / 963.0 | 51 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 51 |
| camera path: quality | 55.5 / 91.5 / 120.4 | 51 |
| camera path: tone | 7.2 / 9.0 / 10.0 | 51 |
| camera path: warp | 2.5 / 3.8 / 5.1 | 51 |
| reader: cards | 5.0 / 6.3 / 6.4 | 4 |
| reader: layout | 339.2 / 366.4 / 370.0 | 4 |
| reader: ocr | 521.2 / 549.9 / 552.7 | 4 |
| read (whole, confirmations included) | 866.3 / 921.1 / 927.7 | 4 |
| end to end (acquire + read) | 1513.5 / 1818.8 / 1849.8 | 4 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 600.0 / 3326.2 / 3658.5.
Whole run (both reads of every picture, stability reads): CPU 44.1 s (865 ms per picture), wall 31.6 s, peak memory of the process so far 1097 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad/acting_seat_capture_1.png: read None, true 3
- bet | capture: examples/camera_bad/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad/bet_capture_2.png: read None, true 7.0
- in hand | capture: examples/camera_bad/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_bad/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_bad/position_capture_2.png: read None, true 'SB'
- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3062 | 2056 (67.15%) | 2 (0.07%) | 1004 (32.79%) | - | - |
| stack | 3060 | 1902 (62.16%) | 58 (1.90%) | 1100 (35.95%) | 0.92 | 0.91 |
| bet | 2880 | 2560 (88.89%) | 46 (1.60%) | 274 (9.51%) | 0.81 | 0.79 |
| in hand | 2400 | 1456 (60.67%) | 30 (1.25%) | 914 (38.08%) | 0.78 | 0.76 |
| position | 2880 | 1208 (41.94%) | 4 (0.14%) | 1668 (57.92%) | 0.83 | 0.83 |
| hero rank | 180 | 107 (59.44%) | 0 (0.00%) | 73 (40.56%) | 1.00 | - |
| hero suit | 180 | 107 (59.44%) | 0 (0.00%) | 73 (40.56%) | 1.00 | - |
| board count | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 90 | 43 (47.78%) | 4 (4.44%) | 43 (47.78%) | 0.86 | 0.85 |
| acting seat | 420 | 259 (61.67%) | 0 (0.00%) | 161 (38.33%) | - | - |
| to call | 30 | 18 (60.00%) | 2 (6.67%) | 10 (33.33%) | 0.88 | 0.71 |
| hero to act | 90 | 78 (86.67%) | 0 (0.00%) | 12 (13.33%) | 0.93 | - |
| **all fields** | 15362 | 9884 (64.34%) | 146 (0.95%) | 5332 (34.71%) |  |  |
| button (the button seat's position, counted above) | 480 | 203 (42.29%) | 0 (0.00%) | 277 (57.71%) |  |  |

Complete game states (every field correct): 175/510 (34.31%)
