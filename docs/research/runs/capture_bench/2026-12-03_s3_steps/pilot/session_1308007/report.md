# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: avatars, eight, compact
- hands per layout: 1
- seed: 1308007
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308007; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 286 (99.31%) | 0 (0.00%) | 2 (0.69%) | 0.92 | - |
| bet | 270 | 261 (96.67%) | 5 (1.85%) | 4 (1.48%) | 0.83 | 0.75 |
| in hand | 225 | 211 (93.78%) | 14 (6.22%) | 0 (0.00%) | 0.77 | 0.75 |
| position | 270 | 264 (97.78%) | 6 (2.22%) | 0 (0.00%) | 0.83 | 0.83 |
| hero rank | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | 1.00 | - |
| hero suit | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 14 (77.78%) | 2 (11.11%) | 2 (11.11%) | 0.86 | 0.85 |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1458 (96.43%) | 27 (1.79%) | 27 (1.79%) |  |  |
| button (the button seat's position, counted above) | 45 | 44 (97.78%) | 1 (2.22%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/48 (64.58%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 42 worse, 1 better, 1469 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 36 | 0 | 0 | 0 | 0 | 18 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 804.6 / 1653.9 / 2011.9 | 48 |
| reader: cards | 117.7 / 258.5 / 285.8 | 48 |
| reader: layout | 441.9 / 885.6 / 1029.6 | 48 |
| reader: ocr | 2266.8 / 3204.6 / 4024.7 | 48 |
| read (whole, confirmations included) | 2802.1 / 3901.0 / 4784.6 | 48 |
| end to end (acquire + read) | 3782.4 / 5222.2 / 5752.1 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4755.7 / 6564.2 / 7056.4.
Whole run (both reads of every picture, stability reads): CPU 409.9 s (8540 ms per picture), wall 290.1 s, peak memory of the process so far 691 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 2
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 3', true '3'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read 'UTG', true 'HJ'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 3.0, true 5.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read 3.0, true 5.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308007; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 287 (99.65%) | 0 (0.00%) | 1 (0.35%) | - | - |
| stack | 288 | 283 (98.26%) | 0 (0.00%) | 5 (1.74%) | 0.92 | - |
| bet | 269 | 269 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 215 (95.56%) | 9 (4.00%) | 1 (0.44%) | 0.77 | 0.76 |
| position | 270 | 231 (85.56%) | 38 (14.07%) | 1 (0.37%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1511 | 1444 (95.57%) | 47 (3.11%) | 20 (1.32%) |  |  |
| button (the button seat's position, counted above) | 45 | 39 (86.67%) | 6 (13.33%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 33/48 (68.75%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.056 / 1.189 / 1.205 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.158 / 0.220 / 0.222 |
| residual | 0.066 / 0.070 / 0.070 |
| sharpness | 264.854 / 466.351 / 504.051 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 55 worse, 1 better, 1455 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| **all** | 55 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 751.9 / 1630.3 / 2231.5 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 69.1 / 156.4 / 213.9 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 5.4 / 13.4 / 15.6 | 48 |
| reader: cards | 123.6 / 271.1 / 331.1 | 48 |
| reader: layout | 401.3 / 1047.5 / 1228.7 | 48 |
| reader: ocr | 1919.0 / 3502.8 / 3686.8 | 48 |
| read (whole, confirmations included) | 2434.9 / 4237.3 / 4867.9 | 48 |
| end to end (acquire + read) | 3271.4 / 5369.8 / 6028.4 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4235.0 / 7061.3 / 7840.5.
Whole run (both reads of every picture, stability reads): CPU 225.3 s (4694 ms per picture), wall 168.3 s, peak memory of the process so far 731 MB.

Examples (pictures as the channel delivered them):

- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 8', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 3', true '3'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'CO', true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read 'BTN', true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'SB', true 'HJ'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308007; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 234 (81.25%) | 0 (0.00%) | 54 (18.75%) | - | - |
| stack | 288 | 226 (78.47%) | 5 (1.74%) | 57 (19.79%) | 0.92 | 0.92 |
| bet | 249 | 249 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 170 (75.56%) | 2 (0.89%) | 53 (23.56%) | 0.78 | 0.78 |
| position | 270 | 151 (55.93%) | 27 (10.00%) | 92 (34.07%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 0.84 | - |
| acting seat | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1491 | 1181 (79.21%) | 34 (2.28%) | 276 (18.51%) |  |  |
| button (the button seat's position, counted above) | 45 | 30 (66.67%) | 3 (6.67%) | 12 (26.67%) |  |  |

Complete game states (every field correct): 19/48 (39.58%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.082 / 1.204 / 1.227 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.158 / 0.220 / 0.222 |
| residual | 0.066 / 0.070 / 0.070 |
| sharpness | 341.026 / 747.912 / 785.449 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 298 worse, 1 better, 1192 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 119 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 298 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 995.0 / 1551.3 / 2194.0 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 75.0 / 185.4 / 208.1 | 48 |
| camera path: tone | 8.6 / 21.4 / 24.5 | 48 |
| camera path: warp | 6.5 / 13.0 / 15.3 | 48 |
| reader: cards | 126.3 / 257.7 / 336.0 | 48 |
| reader: layout | 672.0 / 1101.6 / 1278.8 | 48 |
| reader: ocr | 2226.9 / 3981.8 / 4505.5 | 48 |
| read (whole, confirmations included) | 3164.5 / 5108.3 / 5713.6 | 48 |
| end to end (acquire + read) | 4056.4 / 6282.8 / 6653.8 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4875.8 / 7567.8 / 8198.8.
Whole run (both reads of every picture, stability reads): CPU 247.1 s (5147 ms per picture), wall 204.1 s, peak memory of the process so far 731 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 2
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 2', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 4', true '3'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read True, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 12.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308007; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 234 (81.25%) | 0 (0.00%) | 54 (18.75%) | - | - |
| stack | 288 | 226 (78.47%) | 5 (1.74%) | 57 (19.79%) | 0.92 | 0.92 |
| bet | 249 | 249 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 170 (75.56%) | 2 (0.89%) | 53 (23.56%) | 0.78 | 0.78 |
| position | 270 | 151 (55.93%) | 27 (10.00%) | 92 (34.07%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 0.84 | - |
| acting seat | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1491 | 1181 (79.21%) | 34 (2.28%) | 276 (18.51%) |  |  |
| button (the button seat's position, counted above) | 45 | 30 (66.67%) | 3 (6.67%) | 12 (26.67%) |  |  |

Complete game states (every field correct): 19/48 (39.58%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.082 / 1.204 / 1.227 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.158 / 0.220 / 0.222 |
| residual | 0.066 / 0.070 / 0.070 |
| sharpness | 341.026 / 747.912 / 785.449 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 298 worse, 1 better, 1192 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 119 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 298 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 881.0 / 1693.0 / 2550.6 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 72.9 / 205.5 / 249.9 | 48 |
| camera path: tone | 8.5 / 31.3 / 35.4 | 48 |
| camera path: warp | 5.7 / 14.5 / 21.7 | 48 |
| reader: cards | 112.9 / 274.9 / 329.7 | 48 |
| reader: layout | 584.0 / 936.9 / 1087.6 | 48 |
| reader: ocr | 2028.6 / 3516.2 / 3804.2 | 48 |
| read (whole, confirmations included) | 2867.7 / 4358.1 / 4514.3 | 48 |
| end to end (acquire + read) | 3891.2 / 5211.1 / 6559.4 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4818.4 / 7404.9 / 8013.5.
Whole run (both reads of every picture, stability reads): CPU 247.6 s (5159 ms per picture), wall 185.7 s, peak memory of the process so far 731 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 2
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 2', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 4', true '3'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read True, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 12.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308007; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 243 (84.38%) | 0 (0.00%) | 45 (15.62%) | - | - |
| stack | 288 | 192 (66.67%) | 7 (2.43%) | 89 (30.90%) | 0.92 | 0.89 |
| bet | 266 | 205 (77.07%) | 22 (8.27%) | 39 (14.66%) | 0.84 | 0.82 |
| in hand | 225 | 125 (55.56%) | 29 (12.89%) | 71 (31.56%) | 0.77 | 0.75 |
| position | 270 | 54 (20.00%) | 8 (2.96%) | 208 (77.04%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.85 | - |
| acting seat | 42 | 34 (80.95%) | 2 (4.76%) | 6 (14.29%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1508 | 958 (63.53%) | 68 (4.51%) | 482 (31.96%) |  |  |
| button (the button seat's position, counted above) | 45 | 11 (24.44%) | 0 (0.00%) | 34 (75.56%) |  |  |

Complete game states (every field correct): 3/48 (6.25%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 538 worse, 1 better, 969 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 216 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 538 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 813.2 / 1688.0 / 2023.9 | 48 |
| reader: cards | 495.9 / 1470.6 / 1905.5 | 48 |
| reader: layout | 321.0 / 646.8 / 803.3 | 48 |
| reader: ocr | 1910.1 / 3318.0 / 4327.0 | 48 |
| read (whole, confirmations included) | 2813.8 / 4785.9 / 5441.0 | 48 |
| end to end (acquire + read) | 3708.6 / 6091.9 / 6719.7 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5524.9 / 7802.8 / 10281.2.
Whole run (both reads of every picture, stability reads): CPU 273.8 s (5704 ms per picture), wall 192.4 s, peak memory of the process so far 731 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read 2, true 3
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 3', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 4', true '3'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308007; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 274 (95.14%) | 0 (0.00%) | 14 (4.86%) | - | - |
| stack | 288 | 196 (68.06%) | 4 (1.39%) | 88 (30.56%) | 0.92 | 0.91 |
| bet | 269 | 214 (79.55%) | 25 (9.29%) | 30 (11.15%) | 0.83 | 0.80 |
| in hand | 225 | 159 (70.67%) | 33 (14.67%) | 33 (14.67%) | 0.77 | 0.75 |
| position | 270 | 60 (22.22%) | 0 (0.00%) | 210 (77.78%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1511 | 1049 (69.42%) | 62 (4.10%) | 400 (26.47%) |  |  |
| button (the button seat's position, counted above) | 45 | 10 (22.22%) | 0 (0.00%) | 35 (77.78%) |  |  |

Complete game states (every field correct): 2/48 (4.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.559 / 1.757 / 1.844 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.178 / 0.236 / 0.239 |
| residual | 0.169 / 0.180 / 0.180 |
| sharpness | 110.604 / 239.922 / 250.988 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 450 worse, 1 better, 1060 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 66 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 210 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 450 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 844.5 / 1995.2 / 3070.1 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 87.2 / 265.0 / 320.9 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 5.9 / 16.1 / 21.4 | 48 |
| reader: cards | 112.3 / 234.6 / 265.3 | 48 |
| reader: layout | 432.5 / 1029.2 / 1190.7 | 48 |
| reader: ocr | 1853.2 / 4464.1 / 4984.1 | 48 |
| read (whole, confirmations included) | 2574.8 / 5204.0 / 5755.6 | 48 |
| end to end (acquire + read) | 3491.7 / 6453.0 / 7090.9 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4643.5 / 7777.8 / 9202.8.
Whole run (both reads of every picture, stability reads): CPU 241.5 s (5031 ms per picture), wall 185.2 s, peak memory of the process so far 736 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess J', true '3'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308007; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 130 (45.14%) | 0 (0.00%) | 158 (54.86%) | - | - |
| stack | 288 | 45 (15.62%) | 24 (8.33%) | 219 (76.04%) | 0.90 | 0.88 |
| bet | 247 | 202 (81.78%) | 3 (1.21%) | 42 (17.00%) | 0.76 | 0.75 |
| in hand | 225 | 65 (28.89%) | 11 (4.89%) | 149 (66.22%) | 0.78 | 0.75 |
| position | 270 | 40 (14.81%) | 45 (16.67%) | 185 (68.52%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 42 | 18 (42.86%) | 0 (0.00%) | 24 (57.14%) | - | - |
| to call | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.88 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1489 | 597 (40.09%) | 83 (5.57%) | 809 (54.33%) |  |  |
| button (the button seat's position, counted above) | 45 | 17 (37.78%) | 1 (2.22%) | 27 (60.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.461 / 1.704 / 1.777 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.178 / 0.236 / 0.239 |
| residual | 0.169 / 0.180 / 0.180 |
| sharpness | 278.188 / 582.408 / 592.984 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 879 worse, 0 better, 610 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 158 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 243 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 160 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 230 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 23 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 879 | 0 | 0 | 0 | 0 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1086.7 / 1886.5 / 2590.7 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 86.0 / 205.8 / 269.9 | 48 |
| camera path: tone | 9.6 / 25.6 / 30.6 | 48 |
| camera path: warp | 7.0 / 18.3 / 21.5 | 48 |
| reader: cards | 121.0 / 310.5 / 366.5 | 48 |
| reader: layout | 932.4 / 2092.3 / 2373.5 | 48 |
| reader: ocr | 2600.4 / 4476.1 / 5849.1 | 48 |
| read (whole, confirmations included) | 3857.8 / 6250.4 / 7062.2 | 48 |
| end to end (acquire + read) | 5001.4 / 7492.6 / 8156.8 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6111.4 / 8998.4 / 10787.8.
Whole run (both reads of every picture, stability reads): CPU 309.0 s (6437 ms per picture), wall 252.4 s, peak memory of the process so far 754 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read None, true 2
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 8', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 7', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 4', true '3'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 5.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308007; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 130 (45.14%) | 0 (0.00%) | 158 (54.86%) | - | - |
| stack | 288 | 45 (15.62%) | 24 (8.33%) | 219 (76.04%) | 0.90 | 0.88 |
| bet | 247 | 202 (81.78%) | 3 (1.21%) | 42 (17.00%) | 0.76 | 0.75 |
| in hand | 225 | 65 (28.89%) | 11 (4.89%) | 149 (66.22%) | 0.78 | 0.75 |
| position | 270 | 40 (14.81%) | 45 (16.67%) | 185 (68.52%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 42 | 18 (42.86%) | 0 (0.00%) | 24 (57.14%) | - | - |
| to call | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.88 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1489 | 597 (40.09%) | 83 (5.57%) | 809 (54.33%) |  |  |
| button (the button seat's position, counted above) | 45 | 17 (37.78%) | 1 (2.22%) | 27 (60.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.461 / 1.704 / 1.777 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.178 / 0.236 / 0.239 |
| residual | 0.169 / 0.180 / 0.180 |
| sharpness | 278.188 / 582.408 / 592.984 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 879 worse, 0 better, 610 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 158 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 243 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 160 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 230 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 23 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 879 | 0 | 0 | 0 | 0 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 890.4 / 1995.4 / 2857.7 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 81.4 / 215.3 / 257.5 | 48 |
| camera path: tone | 8.2 / 23.6 / 28.3 | 48 |
| camera path: warp | 6.5 / 14.5 / 16.2 | 48 |
| reader: cards | 115.5 / 298.0 / 386.2 | 48 |
| reader: layout | 969.6 / 1790.5 / 2888.5 | 48 |
| reader: ocr | 2120.5 / 3949.5 / 4589.0 | 48 |
| read (whole, confirmations included) | 3433.2 / 5200.3 / 5882.7 | 48 |
| end to end (acquire + read) | 4605.9 / 6648.5 / 7063.9 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5903.2 / 8308.8 / 9707.5.
Whole run (both reads of every picture, stability reads): CPU 292.0 s (6082 ms per picture), wall 227.6 s, peak memory of the process so far 780 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read None, true 2
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 8', true '3'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 7', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 4', true '3'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 5.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308007; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 92 (31.94%) | 0 (0.00%) | 196 (68.06%) | - | - |
| stack | 288 | 47 (16.32%) | 8 (2.78%) | 233 (80.90%) | 0.92 | 0.92 |
| bet | 247 | 205 (83.00%) | 6 (2.43%) | 36 (14.57%) | 0.78 | 0.77 |
| in hand | 225 | 31 (13.78%) | 5 (2.22%) | 189 (84.00%) | 0.77 | 0.76 |
| position | 270 | 8 (2.96%) | 7 (2.59%) | 255 (94.44%) | 0.83 | 0.83 |
| hero rank | 36 | 4 (11.11%) | 0 (0.00%) | 32 (88.89%) | 1.00 | - |
| hero suit | 36 | 4 (11.11%) | 0 (0.00%) | 32 (88.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 1489 | 424 (28.48%) | 26 (1.75%) | 1039 (69.78%) |  |  |
| button (the button seat's position, counted above) | 45 | 2 (4.44%) | 1 (2.22%) | 42 (93.33%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.026 / 7.184 / 7.441 |
| glare | 0.000 / 0.768 / 0.815 |
| exposure | 0.208 / 0.763 / 0.804 |
| residual | 0.066 / 0.071 / 0.071 |
| sharpness | 82.959 / 227.999 / 262.559 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 1052 worse, 0 better, 437 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 196 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 241 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 194 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 262 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 22 | 0 | 0 | 0 | 3 | 7 | 0 |
| hero suit | 22 | 0 | 0 | 0 | 3 | 7 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 41 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1044 | 0 | 0 | 0 | 6 | 14 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 884.3 / 1733.5 / 3107.1 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 84.5 / 211.7 / 251.7 | 48 |
| camera path: tone | 9.4 / 32.4 / 44.8 | 48 |
| camera path: warp | 7.9 / 16.0 / 20.2 | 48 |
| reader: cards | 52.7 / 344.6 / 559.9 | 48 |
| reader: layout | 404.3 / 837.2 / 1044.8 | 48 |
| reader: ocr | 1363.9 / 2437.2 / 2731.3 | 48 |
| read (whole, confirmations included) | 1931.9 / 3077.8 / 3152.8 | 48 |
| end to end (acquire + read) | 2788.9 / 4244.9 / 4578.1 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3466.0 / 4888.7 / 6033.8.
Whole run (both reads of every picture, stability reads): CPU 176.0 s (3667 ms per picture), wall 147.4 s, peak memory of the process so far 780 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 2
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '2'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '3'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '3'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 4', true '3'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true '3'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 6', true '3'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 5.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308007; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 1 (0.35%) | 0 (0.00%) | 287 (99.65%) | - | - |
| stack | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| bet | 247 | 201 (81.38%) | 0 (0.00%) | 46 (18.62%) | - | - |
| in hand | 225 | 0 (0.00%) | 0 (0.00%) | 225 (100.00%) | - | - |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| hero suit | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 1489 | 235 (15.78%) | 0 (0.00%) | 1254 (84.22%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Pictures refused by the channel: 47/48 (blurred 29, glare 18). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 1 accepted pictures alone: 11.54% correct, 0 incorrect, 23 missing; complete game states 0/1.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.026 / 7.184 / 7.441 |
| glare | 0.000 / 0.768 / 0.815 |
| exposure | 0.208 / 0.763 / 0.804 |
| residual | 0.066 / 0.071 / 0.071 |
| sharpness | 82.959 / 227.999 / 262.559 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 41 (97.62%) | 0 (0.00%) | 1 (2.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1512 | 1499 (99.14%) | 0 (0.00%) | 13 (0.86%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/48 (91.67%)

Paired, field by field against the read as drawn: 1241 worse, 0 better, 248 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 287 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 225 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 30 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 30 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 41 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1241 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 683.5 / 1555.7 / 1812.8 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 59.2 / 191.1 / 224.1 | 48 |
| camera path: tone | 8.1 / 18.1 / 24.3 | 48 |
| camera path: warp | 4.5 / 11.5 / 18.1 | 48 |
| reader: cards | 8.7 / 8.7 / 8.7 | 1 |
| reader: layout | 363.5 / 363.5 / 363.5 | 1 |
| reader: ocr | 1196.4 / 1196.4 / 1196.4 | 1 |
| read (whole, confirmations included) | 1568.7 / 1568.7 / 1568.7 | 1 |
| end to end (acquire + read) | 2649.2 / 2649.2 / 2649.2 | 1 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 588.9 / 1190.0 / 2086.0.
Whole run (both reads of every picture, stability reads): CPU 34.2 s (713 ms per picture), wall 43.4 s, peak memory of the process so far 780 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad/acting_seat_capture_0.png: read None, true 2
- in hand | capture: examples/camera_bad/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_bad/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad/position_capture_2.png: read None, true 'HJ'
- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 198.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2880 | 1913 (66.42%) | 0 (0.00%) | 967 (33.58%) | - | - |
| stack | 2880 | 1546 (53.68%) | 77 (2.67%) | 1257 (43.65%) | 0.92 | 0.89 |
| bet | 2560 | 2257 (88.16%) | 64 (2.50%) | 239 (9.34%) | 0.83 | 0.80 |
| in hand | 2250 | 1211 (53.82%) | 116 (5.16%) | 923 (41.02%) | 0.77 | 0.75 |
| position | 2700 | 999 (37.00%) | 203 (7.52%) | 1498 (55.48%) | 0.83 | 0.83 |
| hero rank | 360 | 241 (66.94%) | 0 (0.00%) | 119 (33.06%) | 1.00 | - |
| hero suit | 360 | 241 (66.94%) | 0 (0.00%) | 119 (33.06%) | 1.00 | - |
| board count | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 180 | 72 (40.00%) | 2 (1.11%) | 106 (58.89%) | 0.85 | 0.85 |
| acting seat | 420 | 270 (64.29%) | 2 (0.48%) | 148 (35.24%) | - | - |
| to call | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 0.87 | - |
| hero to act | 180 | 174 (96.67%) | 0 (0.00%) | 6 (3.33%) | 0.93 | - |
| **all fields** | 14980 | 9124 (60.91%) | 464 (3.10%) | 5392 (35.99%) |  |  |
| button (the button seat's position, counted above) | 450 | 200 (44.44%) | 16 (3.56%) | 234 (52.00%) |  |  |

Complete game states (every field correct): 107/480 (22.29%)
