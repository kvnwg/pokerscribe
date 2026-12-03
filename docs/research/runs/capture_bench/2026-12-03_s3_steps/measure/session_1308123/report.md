# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: eight, compact, avatars
- hands per layout: 1
- seed: 1308123
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308123; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 360 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 360 | 352 (97.78%) | 0 (0.00%) | 8 (2.22%) | 0.91 | - |
| bet | 342 | 338 (98.83%) | 4 (1.17%) | 0 (0.00%) | 0.83 | 0.75 |
| in hand | 285 | 271 (95.09%) | 9 (3.16%) | 5 (1.75%) | 0.77 | 0.75 |
| position | 342 | 342 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| hero rank | 114 | 100 (87.72%) | 0 (0.00%) | 14 (12.28%) | 1.00 | - |
| hero suit | 114 | 100 (87.72%) | 0 (0.00%) | 14 (12.28%) | 1.00 | - |
| board rank | 126 | 114 (90.48%) | 0 (0.00%) | 12 (9.52%) | 1.00 | - |
| board suit | 126 | 114 (90.48%) | 0 (0.00%) | 12 (9.52%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 50 (87.72%) | 4 (7.02%) | 3 (5.26%) | 0.86 | 0.85 |
| acting seat | 48 | 47 (97.92%) | 0 (0.00%) | 1 (2.08%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2391 | 2305 (96.40%) | 17 (0.71%) | 69 (2.89%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 30/60 (50.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 51 worse, 10 better, 2330 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 29 | 0 | 0 | 0 | 0 | 52 | 5 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 917.7 / 1750.8 / 2039.1 | 60 |
| reader: cards | 138.5 / 419.1 / 540.4 | 60 |
| reader: layout | 568.8 / 1109.7 / 1235.6 | 60 |
| reader: ocr | 2009.0 / 3446.4 / 4126.3 | 60 |
| read (whole, confirmations included) | 2854.9 / 4532.9 / 4979.8 | 60 |
| end to end (acquire + read) | 3946.6 / 5466.3 / 6032.2 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5175.5 / 6472.2 / 7092.0.
Whole run (both reads of every picture, stability reads): CPU 580.0 s (9666 ms per picture), wall 395.0 s, peak memory of the process so far 695 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_0.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_1.png: read 'guess K', true 'K'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_2.png: read 'guess 9', true '9'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 3', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read 7.0, true 9.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 13.0, true 15.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read 7.0, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read 7.0, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308123; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 353 (98.06%) | 0 (0.00%) | 7 (1.94%) | - | - |
| stack | 360 | 345 (95.83%) | 0 (0.00%) | 15 (4.17%) | 0.91 | - |
| bet | 341 | 334 (97.95%) | 7 (2.05%) | 0 (0.00%) | 0.83 | 0.84 |
| in hand | 285 | 270 (94.74%) | 8 (2.81%) | 7 (2.46%) | 0.77 | 0.76 |
| position | 342 | 326 (95.32%) | 9 (2.63%) | 7 (2.05%) | 0.81 | 0.79 |
| hero rank | 114 | 109 (95.61%) | 0 (0.00%) | 5 (4.39%) | 1.00 | - |
| hero suit | 114 | 109 (95.61%) | 0 (0.00%) | 5 (4.39%) | 1.00 | - |
| board rank | 126 | 110 (87.30%) | 0 (0.00%) | 16 (12.70%) | 1.00 | - |
| board suit | 126 | 110 (87.30%) | 0 (0.00%) | 16 (12.70%) | 1.00 | - |
| board count | 57 | 55 (96.49%) | 2 (3.51%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 0 (0.00%) | 5 (8.77%) | 0.86 | - |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2390 | 2281 (95.44%) | 26 (1.09%) | 83 (3.47%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/60 (51.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.126 / 1.240 / 1.254 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.172 / 0.235 / 0.238 |
| residual | 0.065 / 0.065 / 0.065 |
| sharpness | 279.874 / 473.755 / 496.454 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 76 worse, 12 better, 2302 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| board rank | 1 | 0 | 0 | 0 | 1 | 14 | 0 |
| board suit | 1 | 0 | 0 | 0 | 1 | 14 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 66 | 0 | 0 | 0 | 2 | 38 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 852.6 / 1981.4 / 2656.9 | 60 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 60 |
| camera path: quality | 72.2 / 151.3 / 272.1 | 60 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 60 |
| camera path: warp | 6.0 / 14.2 / 19.5 | 60 |
| reader: cards | 143.3 / 381.8 / 489.7 | 60 |
| reader: layout | 468.7 / 1159.7 / 1243.7 | 60 |
| reader: ocr | 1735.1 / 4080.5 / 4813.4 | 60 |
| read (whole, confirmations included) | 2403.9 / 5118.6 / 5939.4 | 60 |
| end to end (acquire + read) | 3513.4 / 6240.8 / 7024.1 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4827.6 / 7740.4 / 9064.3.
Whole run (both reads of every picture, stability reads): CPU 315.5 s (5258 ms per picture), wall 232.6 s, peak memory of the process so far 769 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 37.0, true 0.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 37.0, true 0.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 37.0, true 0.0
- board count | capture: examples/camera_phone-nominal_geom/board_count_capture_0.png: read 3, true 4
- board count | capture: examples/camera_phone-nominal_geom/board_count_capture_1.png: read 3, true 4
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-nominal_geom/board_rank_card_0.png: read None, true '9'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_0.png: read 'guess 5', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_1.png: read 'guess K', true 'K'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_2.png: read 'guess 5', true '5'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-nominal_geom/board_suit_card_0.png: read None, true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 3', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 43.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308123; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 289 (80.28%) | 0 (0.00%) | 71 (19.72%) | - | - |
| stack | 360 | 268 (74.44%) | 0 (0.00%) | 92 (25.56%) | 0.91 | - |
| bet | 311 | 309 (99.36%) | 2 (0.64%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 285 | 206 (72.28%) | 4 (1.40%) | 75 (26.32%) | 0.77 | 0.75 |
| position | 342 | 213 (62.28%) | 51 (14.91%) | 78 (22.81%) | 0.81 | 0.82 |
| hero rank | 114 | 93 (81.58%) | 15 (13.16%) | 6 (5.26%) | 1.00 | 1.00 |
| hero suit | 114 | 108 (94.74%) | 0 (0.00%) | 6 (5.26%) | 1.00 | - |
| board rank | 126 | 99 (78.57%) | 0 (0.00%) | 27 (21.43%) | 1.00 | - |
| board suit | 126 | 99 (78.57%) | 0 (0.00%) | 27 (21.43%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 34 (59.65%) | 0 (0.00%) | 23 (40.35%) | 0.86 | - |
| acting seat | 49 | 41 (83.67%) | 1 (2.04%) | 7 (14.29%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 2361 | 1876 (79.46%) | 73 (3.09%) | 412 (17.45%) |  |  |
| button (the button seat's position, counted above) | 57 | 48 (84.21%) | 6 (10.53%) | 3 (5.26%) |  |  |

Complete game states (every field correct): 8/60 (13.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.159 / 1.261 / 1.273 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.172 / 0.235 / 0.238 |
| residual | 0.065 / 0.065 / 0.065 |
| sharpness | 330.822 / 711.515 / 734.972 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 451 worse, 12 better, 1897 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 71 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 79 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 129 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 15 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 27 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 27 | 0 |
| pot | 20 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 415 | 0 | 0 | 0 | 0 | 66 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 775.3 / 1608.0 / 2522.4 | 60 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 60 |
| camera path: quality | 77.9 / 180.9 / 209.5 | 60 |
| camera path: tone | 7.9 / 24.0 / 24.9 | 60 |
| camera path: warp | 5.2 / 14.6 / 18.9 | 60 |
| reader: cards | 123.0 / 335.0 / 384.4 | 60 |
| reader: layout | 622.2 / 1134.2 / 1302.0 | 60 |
| reader: ocr | 1828.8 / 2950.7 / 3805.2 | 60 |
| read (whole, confirmations included) | 2688.0 / 4075.5 / 5013.7 | 60 |
| end to end (acquire + read) | 3640.8 / 5593.0 / 5999.6 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5020.6 / 7957.2 / 8894.0.
Whole run (both reads of every picture, stability reads): CPU 323.4 s (5390 ms per picture), wall 231.5 s, peak memory of the process so far 769 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 6.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 6.0
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_0.png: read 'guess 5', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_1.png: read 'guess K', true 'K'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_2.png: read 'guess 5', true '5'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_0.png: read '6', true '5'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_1.png: read '6', true '5'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_2.png: read '6', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308123; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 289 (80.28%) | 0 (0.00%) | 71 (19.72%) | - | - |
| stack | 360 | 268 (74.44%) | 0 (0.00%) | 92 (25.56%) | 0.91 | - |
| bet | 311 | 309 (99.36%) | 2 (0.64%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 285 | 206 (72.28%) | 4 (1.40%) | 75 (26.32%) | 0.77 | 0.75 |
| position | 342 | 213 (62.28%) | 51 (14.91%) | 78 (22.81%) | 0.81 | 0.82 |
| hero rank | 114 | 93 (81.58%) | 15 (13.16%) | 6 (5.26%) | 1.00 | 1.00 |
| hero suit | 114 | 108 (94.74%) | 0 (0.00%) | 6 (5.26%) | 1.00 | - |
| board rank | 126 | 99 (78.57%) | 0 (0.00%) | 27 (21.43%) | 1.00 | - |
| board suit | 126 | 99 (78.57%) | 0 (0.00%) | 27 (21.43%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 34 (59.65%) | 0 (0.00%) | 23 (40.35%) | 0.86 | - |
| acting seat | 49 | 41 (83.67%) | 1 (2.04%) | 7 (14.29%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 2361 | 1876 (79.46%) | 73 (3.09%) | 412 (17.45%) |  |  |
| button (the button seat's position, counted above) | 57 | 48 (84.21%) | 6 (10.53%) | 3 (5.26%) |  |  |

Complete game states (every field correct): 8/60 (13.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.159 / 1.261 / 1.273 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.172 / 0.235 / 0.238 |
| residual | 0.065 / 0.065 / 0.065 |
| sharpness | 330.822 / 711.515 / 734.972 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 451 worse, 12 better, 1897 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 71 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 79 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 129 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 15 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 27 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 27 | 0 |
| pot | 20 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 415 | 0 | 0 | 0 | 0 | 66 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 947.0 / 1671.3 / 2047.3 | 60 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 60 |
| camera path: quality | 79.1 / 214.3 / 251.5 | 60 |
| camera path: tone | 8.4 / 24.3 / 30.6 | 60 |
| camera path: warp | 5.6 / 17.7 / 19.6 | 60 |
| reader: cards | 153.5 / 419.8 / 653.7 | 60 |
| reader: layout | 586.9 / 1300.5 / 1835.5 | 60 |
| reader: ocr | 1768.7 / 3564.4 / 4980.1 | 60 |
| read (whole, confirmations included) | 2679.1 / 5741.0 / 6577.2 | 60 |
| end to end (acquire + read) | 3639.8 / 6916.1 / 7999.7 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5173.3 / 7616.9 / 9674.0.
Whole run (both reads of every picture, stability reads): CPU 321.0 s (5350 ms per picture), wall 247.8 s, peak memory of the process so far 769 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 6.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 6.0
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_0.png: read 'guess 5', true '6'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_1.png: read 'guess K', true 'K'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_2.png: read 'guess 5', true '5'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_0.png: read '6', true '5'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_1.png: read '6', true '5'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_2.png: read '6', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308123; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 276 (76.67%) | 0 (0.00%) | 84 (23.33%) | - | - |
| stack | 360 | 181 (50.28%) | 6 (1.67%) | 173 (48.06%) | 0.91 | 0.88 |
| bet | 326 | 267 (81.90%) | 7 (2.15%) | 52 (15.95%) | 0.83 | 0.79 |
| in hand | 285 | 162 (56.84%) | 15 (5.26%) | 108 (37.89%) | 0.77 | 0.75 |
| position | 342 | 194 (56.73%) | 25 (7.31%) | 123 (35.96%) | 0.83 | 0.83 |
| hero rank | 114 | 104 (91.23%) | 0 (0.00%) | 10 (8.77%) | 1.00 | - |
| hero suit | 114 | 104 (91.23%) | 0 (0.00%) | 10 (8.77%) | 1.00 | - |
| board rank | 126 | 67 (53.17%) | 0 (0.00%) | 59 (46.83%) | 1.00 | - |
| board suit | 126 | 67 (53.17%) | 0 (0.00%) | 59 (46.83%) | 1.00 | - |
| board count | 57 | 44 (77.19%) | 13 (22.81%) | 0 (0.00%) | - | - |
| pot | 57 | 14 (24.56%) | 1 (1.75%) | 42 (73.68%) | 0.86 | 0.86 |
| acting seat | 48 | 37 (77.08%) | 0 (0.00%) | 11 (22.92%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2375 | 1577 (66.40%) | 67 (2.82%) | 731 (30.78%) |  |  |
| button (the button seat's position, counted above) | 57 | 36 (63.16%) | 7 (12.28%) | 14 (24.56%) |  |  |

Complete game states (every field correct): 1/60 (1.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 760 worse, 8 better, 1607 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 84 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 178 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 57 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 123 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 147 | 1 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 9 | 0 |
| board rank | 38 | 0 | 0 | 0 | 5 | 16 | 0 |
| board suit | 38 | 0 | 0 | 0 | 5 | 16 | 0 |
| board count | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 38 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 727 | 2 | 0 | 0 | 12 | 50 | 7 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1065.9 / 2039.8 / 2530.2 | 60 |
| reader: cards | 414.9 / 1179.7 / 1724.5 | 60 |
| reader: layout | 368.3 / 810.1 / 922.2 | 60 |
| reader: ocr | 2667.2 / 3934.2 / 4722.7 | 60 |
| read (whole, confirmations included) | 3617.6 / 4911.6 / 5812.3 | 60 |
| end to end (acquire + read) | 4709.1 / 6281.2 / 7265.0 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6425.7 / 8845.8 / 9214.1.
Whole run (both reads of every picture, stability reads): CPU 392.2 s (6537 ms per picture), wall 290.7 s, peak memory of the process so far 769 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read None, true 6.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_1.png: read None, true 6.0
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_0.png: read None, true '5'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_2.png: read None, true 'K'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_0.png: read None, true '6'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_1.png: read None, true 'K'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_2.png: read None, true '9'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess K', true '6'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess J', true 'K'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess J', true '5'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_0.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_1.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_2.png: read None, true 'd'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess d', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess s', true 'd'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'SB'
- position | layout: examples/camera_phone-hard_raw/position_layout_0.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 15.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 198.0
- stack | layout: examples/camera_phone-hard_raw/stack_layout_0.png: read None, true 194.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308123; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 295 (81.94%) | 0 (0.00%) | 65 (18.06%) | - | - |
| stack | 360 | 211 (58.61%) | 5 (1.39%) | 144 (40.00%) | 0.91 | 0.88 |
| bet | 338 | 274 (81.07%) | 31 (9.17%) | 33 (9.76%) | 0.83 | 0.80 |
| in hand | 285 | 185 (64.91%) | 22 (7.72%) | 78 (27.37%) | 0.77 | 0.75 |
| position | 342 | 238 (69.59%) | 38 (11.11%) | 66 (19.30%) | 0.83 | 0.83 |
| hero rank | 114 | 100 (87.72%) | 0 (0.00%) | 14 (12.28%) | 1.00 | - |
| hero suit | 114 | 98 (85.96%) | 2 (1.75%) | 14 (12.28%) | 1.00 | 1.00 |
| board rank | 126 | 65 (51.59%) | 0 (0.00%) | 61 (48.41%) | 1.00 | - |
| board suit | 126 | 65 (51.59%) | 0 (0.00%) | 61 (48.41%) | 1.00 | - |
| board count | 57 | 44 (77.19%) | 13 (22.81%) | 0 (0.00%) | - | - |
| pot | 57 | 18 (31.58%) | 3 (5.26%) | 36 (63.16%) | 0.86 | 0.85 |
| acting seat | 48 | 39 (81.25%) | 0 (0.00%) | 9 (18.75%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2387 | 1692 (70.88%) | 114 (4.78%) | 581 (24.34%) |  |  |
| button (the button seat's position, counted above) | 57 | 50 (87.72%) | 5 (8.77%) | 2 (3.51%) |  |  |

Complete game states (every field correct): 2/60 (3.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.827 / 2.196 / 2.340 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.170 / 0.219 / 0.222 |
| residual | 0.157 / 0.167 / 0.167 |
| sharpness | 85.017 / 165.377 / 176.783 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 659 worse, 10 better, 1718 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 65 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 149 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 62 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 3 | 0 | 0 | 0 | 1 | 10 | 0 |
| hero suit | 5 | 0 | 0 | 0 | 1 | 10 | 0 |
| board rank | 41 | 0 | 0 | 0 | 4 | 16 | 0 |
| board suit | 41 | 0 | 0 | 0 | 4 | 16 | 0 |
| board count | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 34 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 626 | 0 | 0 | 0 | 10 | 52 | 7 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1131.5 / 2218.5 / 2654.4 | 60 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 60 |
| camera path: quality | 100.1 / 234.2 / 292.5 | 60 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 60 |
| camera path: warp | 6.6 / 15.3 / 18.2 | 60 |
| reader: cards | 155.3 / 575.4 / 1136.7 | 60 |
| reader: layout | 504.8 / 1092.4 / 1177.7 | 60 |
| reader: ocr | 2318.1 / 4376.9 / 5648.1 | 60 |
| read (whole, confirmations included) | 3196.1 / 6231.2 / 10526.4 | 60 |
| end to end (acquire + read) | 4257.2 / 7197.1 / 11424.2 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5702.7 / 9116.9 / 15918.1.
Whole run (both reads of every picture, stability reads): CPU 377.0 s (6284 ms per picture), wall 288.8 s, peak memory of the process so far 777 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read None, true 6.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_1.png: read 0.0, true 6.0
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_0.png: read None, true '5'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_2.png: read None, true 'K'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_0.png: read None, true '6'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_1.png: read None, true 'K'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_2.png: read None, true '9'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess K', true '6'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess 4', true 'K'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess J', true '5'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_0.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_1.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_2.png: read None, true 'd'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess d', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 9', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 9', true '5'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read 'h', true 'c'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read 'c', true 'h'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 15.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308123; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 127 (35.28%) | 0 (0.00%) | 233 (64.72%) | - | - |
| stack | 360 | 61 (16.94%) | 9 (2.50%) | 290 (80.56%) | 0.91 | 0.89 |
| bet | 311 | 250 (80.39%) | 10 (3.22%) | 51 (16.40%) | 0.75 | 0.78 |
| in hand | 285 | 37 (12.98%) | 10 (3.51%) | 238 (83.51%) | 0.79 | 0.76 |
| position | 342 | 0 (0.00%) | 4 (1.17%) | 338 (98.83%) | - | 0.83 |
| hero rank | 114 | 102 (89.47%) | 0 (0.00%) | 12 (10.53%) | 1.00 | - |
| hero suit | 114 | 102 (89.47%) | 0 (0.00%) | 12 (10.53%) | 1.00 | - |
| board rank | 126 | 97 (76.98%) | 0 (0.00%) | 29 (23.02%) | 1.00 | - |
| board suit | 126 | 97 (76.98%) | 0 (0.00%) | 29 (23.02%) | 1.00 | - |
| board count | 57 | 51 (89.47%) | 6 (10.53%) | 0 (0.00%) | - | - |
| pot | 57 | 0 (0.00%) | 2 (3.51%) | 55 (96.49%) | - | 0.86 |
| acting seat | 49 | 20 (40.82%) | 3 (6.12%) | 26 (53.06%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 2361 | 1004 (42.52%) | 44 (1.86%) | 1313 (55.61%) |  |  |
| button (the button seat's position, counted above) | 57 | 0 (0.00%) | 2 (3.51%) | 55 (96.49%) |  |  |

Complete game states (every field correct): 0/60 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.892 / 2.242 / 2.368 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.170 / 0.219 / 0.222 |
| residual | 0.157 / 0.167 / 0.167 |
| sharpness | 411.736 / 676.554 / 685.808 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 1314 worse, 5 better, 1041 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 232 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 298 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 59 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 247 | 1 | 0 | 0 | 0 | 0 | 0 |
| position | 340 | 2 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| board rank | 4 | 0 | 0 | 0 | 2 | 23 | 0 |
| board suit | 4 | 0 | 0 | 0 | 2 | 23 | 0 |
| board count | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 52 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 28 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 1270 | 5 | 0 | 0 | 4 | 70 | 8 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1290.1 / 2258.8 / 2398.6 | 60 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 60 |
| camera path: quality | 96.3 / 307.0 / 360.2 | 60 |
| camera path: tone | 8.1 / 24.2 / 29.5 | 60 |
| camera path: warp | 6.4 / 17.6 / 29.1 | 60 |
| reader: cards | 147.3 / 325.8 / 514.4 | 60 |
| reader: layout | 2225.7 / 8161.5 / 9332.4 | 60 |
| reader: ocr | 2495.9 / 4717.7 / 5195.8 | 60 |
| read (whole, confirmations included) | 6000.7 / 11132.0 / 17270.8 | 60 |
| end to end (acquire + read) | 7125.0 / 11885.7 / 18444.1 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 9328.4 / 16873.3 / 27024.1.
Whole run (both reads of every picture, stability reads): CPU 625.5 s (10425 ms per picture), wall 469.0 s, peak memory of the process so far 848 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_0.png: read None, true 6.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_1.png: read None, true 6.0
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_0.png: read 3, true 4
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_1.png: read 3, true 4
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_2.png: read 3, true 4
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_1.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_2.png: read None, true '3'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_1.png: read None, true '3'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess 5', true '6'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess 5', true 'K'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess 5', true '5'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_1.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 6', true '5'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- in hand | layout: examples/camera_phone-hard_tone/in_hand_layout_0.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BB'
- position | layout: examples/camera_phone-hard_tone/position_layout_0.png: read None, true 'UTG'
- position | layout: examples/camera_phone-hard_tone/position_layout_1.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 15.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- stack | layout: examples/camera_phone-hard_tone/stack_layout_0.png: read None, true 194.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308123; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 127 (35.28%) | 0 (0.00%) | 233 (64.72%) | - | - |
| stack | 360 | 61 (16.94%) | 9 (2.50%) | 290 (80.56%) | 0.91 | 0.89 |
| bet | 311 | 250 (80.39%) | 10 (3.22%) | 51 (16.40%) | 0.75 | 0.78 |
| in hand | 285 | 37 (12.98%) | 10 (3.51%) | 238 (83.51%) | 0.79 | 0.76 |
| position | 342 | 0 (0.00%) | 4 (1.17%) | 338 (98.83%) | - | 0.83 |
| hero rank | 114 | 102 (89.47%) | 0 (0.00%) | 12 (10.53%) | 1.00 | - |
| hero suit | 114 | 102 (89.47%) | 0 (0.00%) | 12 (10.53%) | 1.00 | - |
| board rank | 126 | 97 (76.98%) | 0 (0.00%) | 29 (23.02%) | 1.00 | - |
| board suit | 126 | 97 (76.98%) | 0 (0.00%) | 29 (23.02%) | 1.00 | - |
| board count | 57 | 51 (89.47%) | 6 (10.53%) | 0 (0.00%) | - | - |
| pot | 57 | 0 (0.00%) | 2 (3.51%) | 55 (96.49%) | - | 0.86 |
| acting seat | 49 | 20 (40.82%) | 3 (6.12%) | 26 (53.06%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 2361 | 1004 (42.52%) | 44 (1.86%) | 1313 (55.61%) |  |  |
| button (the button seat's position, counted above) | 57 | 0 (0.00%) | 2 (3.51%) | 55 (96.49%) |  |  |

Complete game states (every field correct): 0/60 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.892 / 2.242 / 2.368 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.170 / 0.219 / 0.222 |
| residual | 0.157 / 0.167 / 0.167 |
| sharpness | 411.736 / 676.554 / 685.808 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 1314 worse, 5 better, 1041 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 232 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 298 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 59 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 247 | 1 | 0 | 0 | 0 | 0 | 0 |
| position | 340 | 2 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| board rank | 4 | 0 | 0 | 0 | 2 | 23 | 0 |
| board suit | 4 | 0 | 0 | 0 | 2 | 23 | 0 |
| board count | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 52 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 28 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 1270 | 5 | 0 | 0 | 4 | 70 | 8 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1240.6 / 2007.8 / 2707.5 | 60 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 60 |
| camera path: quality | 92.4 / 230.8 / 278.1 | 60 |
| camera path: tone | 7.9 / 19.3 / 24.7 | 60 |
| camera path: warp | 6.7 / 15.3 / 19.3 | 60 |
| reader: cards | 145.7 / 331.8 / 616.6 | 60 |
| reader: layout | 2284.1 / 7241.4 / 10053.1 | 60 |
| reader: ocr | 2275.2 / 4300.9 / 4460.2 | 60 |
| read (whole, confirmations included) | 5580.3 / 10298.8 / 17734.7 | 60 |
| end to end (acquire + read) | 6691.4 / 11609.5 / 18673.9 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8993.4 / 16073.8 / 26612.4.
Whole run (both reads of every picture, stability reads): CPU 613.9 s (10232 ms per picture), wall 469.1 s, peak memory of the process so far 974 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_0.png: read None, true 6.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_1.png: read None, true 6.0
- board count | capture: examples/camera_phone-hard/board_count_capture_0.png: read 3, true 4
- board count | capture: examples/camera_phone-hard/board_count_capture_1.png: read 3, true 4
- board count | capture: examples/camera_phone-hard/board_count_capture_2.png: read 3, true 4
- board rank | capture: examples/camera_phone-hard/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_1.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_2.png: read None, true '3'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_1.png: read None, true '3'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess 5', true '6'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess 5', true 'K'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess 5', true '5'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_1.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 6', true '5'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- in hand | layout: examples/camera_phone-hard/in_hand_layout_0.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BB'
- position | layout: examples/camera_phone-hard/position_layout_0.png: read None, true 'UTG'
- position | layout: examples/camera_phone-hard/position_layout_1.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 15.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- stack | layout: examples/camera_phone-hard/stack_layout_0.png: read None, true 194.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308123; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 118 (32.78%) | 0 (0.00%) | 242 (67.22%) | - | - |
| stack | 360 | 68 (18.89%) | 2 (0.56%) | 290 (80.56%) | 0.91 | 0.92 |
| bet | 311 | 256 (82.32%) | 1 (0.32%) | 54 (17.36%) | 0.79 | 0.75 |
| in hand | 285 | 29 (10.18%) | 3 (1.05%) | 253 (88.77%) | 0.78 | 0.75 |
| position | 342 | 0 (0.00%) | 5 (1.46%) | 337 (98.54%) | - | 0.83 |
| hero rank | 114 | 26 (22.81%) | 0 (0.00%) | 88 (77.19%) | 1.00 | - |
| hero suit | 114 | 26 (22.81%) | 0 (0.00%) | 88 (77.19%) | 1.00 | - |
| board rank | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| board suit | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| board count | 57 | 24 (42.11%) | 33 (57.89%) | 0 (0.00%) | - | - |
| pot | 57 | 0 (0.00%) | 0 (0.00%) | 57 (100.00%) | - | - |
| acting seat | 48 | 3 (6.25%) | 1 (2.08%) | 44 (91.67%) | - | - |
| to call | 12 | 3 (25.00%) | 0 (0.00%) | 9 (75.00%) | 0.85 | - |
| hero to act | 48 | 39 (81.25%) | 0 (0.00%) | 9 (18.75%) | 0.85 | - |
| **all fields** | 2360 | 592 (25.08%) | 45 (1.91%) | 1723 (73.01%) |  |  |
| button (the button seat's position, counted above) | 57 | 0 (0.00%) | 1 (1.75%) | 56 (98.25%) |  |  |

Complete game states (every field correct): 0/60 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.618 / 6.640 / 7.138 |
| glare | 0.000 / 0.660 / 0.737 |
| exposure | 0.226 / 0.692 / 0.743 |
| residual | 0.068 / 0.076 / 0.076 |
| sharpness | 70.695 / 180.208 / 254.247 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 1727 worse, 4 better, 629 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 241 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 291 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 53 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 254 | 2 | 0 | 0 | 0 | 0 | 0 |
| position | 340 | 2 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 73 | 0 | 0 | 0 | 4 | 11 | 0 |
| hero suit | 73 | 0 | 0 | 0 | 4 | 11 | 0 |
| board rank | 115 | 0 | 0 | 0 | 11 | 0 | 0 |
| board suit | 115 | 0 | 0 | 0 | 11 | 0 | 0 |
| board count | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 52 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1703 | 6 | 0 | 0 | 30 | 22 | 7 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1168.8 / 1889.9 / 2760.1 | 60 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 60 |
| camera path: quality | 75.8 / 257.1 / 346.4 | 60 |
| camera path: tone | 9.0 / 25.1 / 33.9 | 60 |
| camera path: warp | 7.3 / 18.2 / 19.3 | 60 |
| reader: cards | 68.8 / 330.7 / 464.1 | 60 |
| reader: layout | 443.8 / 1087.1 / 1222.1 | 60 |
| reader: ocr | 1261.6 / 2189.0 / 2435.3 | 60 |
| read (whole, confirmations included) | 1910.9 / 3488.4 / 4223.1 | 60 |
| end to end (acquire + read) | 3137.4 / 5080.5 / 5282.1 | 60 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3648.4 / 5571.1 / 6692.2.
Whole run (both reads of every picture, stability reads): CPU 234.0 s (3900 ms per picture), wall 201.9 s, peak memory of the process so far 974 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_0.png: read None, true 6.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_1.png: read 0.0, true 6.0
- board count | capture: examples/camera_bad_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true '5'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true 'K'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_0.png: read None, true '6'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_1.png: read None, true 'K'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_2.png: read None, true '9'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_0.png: read None, true 'c'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_1.png: read None, true 'c'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_2.png: read None, true 'd'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 3', true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess h', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | layout: examples/camera_bad_tone/in_hand_layout_0.png: read None, true True
- in hand | layout: examples/camera_bad_tone/in_hand_layout_1.png: read False, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BB'
- position | layout: examples/camera_bad_tone/position_layout_0.png: read None, true 'UTG'
- position | layout: examples/camera_bad_tone/position_layout_1.png: read None, true 'UTG'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 15.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_bad_tone/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- stack | layout: examples/camera_bad_tone/stack_layout_0.png: read None, true 194.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 6.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 12.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 0.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308123; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 0 (0.00%) | 0 (0.00%) | 360 (100.00%) | - | - |
| stack | 360 | 0 (0.00%) | 0 (0.00%) | 360 (100.00%) | - | - |
| bet | 311 | 249 (80.06%) | 0 (0.00%) | 62 (19.94%) | - | - |
| in hand | 285 | 0 (0.00%) | 0 (0.00%) | 285 (100.00%) | - | - |
| position | 342 | 0 (0.00%) | 0 (0.00%) | 342 (100.00%) | - | - |
| hero rank | 114 | 0 (0.00%) | 0 (0.00%) | 114 (100.00%) | - | - |
| hero suit | 114 | 0 (0.00%) | 0 (0.00%) | 114 (100.00%) | - | - |
| board rank | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| board suit | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| board count | 57 | 24 (42.11%) | 0 (0.00%) | 33 (57.89%) | - | - |
| pot | 57 | 0 (0.00%) | 0 (0.00%) | 57 (100.00%) | - | - |
| acting seat | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) | - | - |
| to call | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero to act | 48 | 36 (75.00%) | 0 (0.00%) | 12 (25.00%) | - | - |
| **all fields** | 2360 | 309 (13.09%) | 0 (0.00%) | 2051 (86.91%) |  |  |
| button (the button seat's position, counted above) | 57 | 0 (0.00%) | 0 (0.00%) | 57 (100.00%) |  |  |

Complete game states (every field correct): 0/60 (0.00%)

Pictures refused by the channel: 60/60 (blurred 39, glare 21). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.618 / 6.640 / 7.138 |
| glare | 0.000 / 0.660 / 0.737 |
| exposure | 0.226 / 0.692 / 0.743 |
| residual | 0.068 / 0.076 / 0.076 |
| sharpness | 70.695 / 180.208 / 254.247 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | - | - |
| stack | 360 | 358 (99.44%) | 0 (0.00%) | 2 (0.56%) | 0.92 | - |
| bet | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.83 | - |
| in hand | 285 | 283 (99.30%) | 0 (0.00%) | 2 (0.70%) | 0.77 | - |
| position | 342 | 340 (99.42%) | 0 (0.00%) | 2 (0.58%) | 0.81 | - |
| hero rank | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| hero suit | 114 | 110 (96.49%) | 0 (0.00%) | 4 (3.51%) | 1.00 | - |
| board rank | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board suit | 126 | 115 (91.27%) | 0 (0.00%) | 11 (8.73%) | 1.00 | - |
| board count | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 57 | 52 (91.23%) | 2 (3.51%) | 3 (5.26%) | 0.86 | 0.90 |
| acting seat | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 48 | 48 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2391 | 2346 (98.12%) | 2 (0.08%) | 43 (1.80%) |  |  |
| button (the button seat's position, counted above) | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 44/60 (73.33%)

Paired, field by field against the read as drawn: 2006 worse, 2 better, 352 the same.
Reads as drawn shared with an earlier channel: 60; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 358 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 358 | 2 | 0 | 0 | 0 | 0 | 0 |
| bet | 60 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 283 | 2 | 0 | 0 | 0 | 0 | 0 |
| position | 340 | 2 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 110 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 110 | 0 | 0 | 0 | 4 | 0 | 0 |
| board rank | 115 | 0 | 0 | 0 | 11 | 0 | 0 |
| board suit | 115 | 0 | 0 | 0 | 11 | 0 | 0 |
| board count | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 52 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 2006 | 8 | 0 | 0 | 30 | 0 | 7 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 804.0 / 1753.2 / 2104.9 | 60 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 60 |
| camera path: quality | 67.4 / 174.8 / 246.3 | 60 |
| camera path: tone | 7.2 / 23.8 / 24.9 | 60 |
| camera path: warp | 6.3 / 13.6 / 16.1 | 60 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 665.3 / 894.6 / 1403.5.
Whole run (both reads of every picture, stability reads): CPU 43.4 s (723 ms per picture), wall 57.6 s, peak memory of the process so far 974 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3600 | 2234 (62.06%) | 0 (0.00%) | 1366 (37.94%) | - | - |
| stack | 3600 | 1815 (50.42%) | 31 (0.86%) | 1754 (48.72%) | 0.91 | 0.89 |
| bet | 3213 | 2836 (88.27%) | 74 (2.30%) | 303 (9.43%) | 0.82 | 0.79 |
| in hand | 2850 | 1403 (49.23%) | 85 (2.98%) | 1362 (47.79%) | 0.77 | 0.75 |
| position | 3420 | 1526 (44.62%) | 187 (5.47%) | 1707 (49.91%) | 0.81 | 0.82 |
| hero rank | 1140 | 829 (72.72%) | 30 (2.63%) | 281 (24.65%) | 1.00 | 1.00 |
| hero suit | 1140 | 857 (75.18%) | 2 (0.18%) | 281 (24.65%) | 1.00 | 1.00 |
| board rank | 1260 | 748 (59.37%) | 0 (0.00%) | 512 (40.63%) | 1.00 | - |
| board suit | 1260 | 748 (59.37%) | 0 (0.00%) | 512 (40.63%) | 1.00 | - |
| board count | 570 | 464 (81.40%) | 73 (12.81%) | 33 (5.79%) | - | - |
| pot | 570 | 202 (35.44%) | 12 (2.11%) | 356 (62.46%) | 0.86 | 0.86 |
| acting seat | 484 | 296 (61.16%) | 9 (1.86%) | 179 (36.98%) | - | - |
| to call | 120 | 99 (82.50%) | 0 (0.00%) | 21 (17.50%) | 0.85 | - |
| hero to act | 480 | 459 (95.62%) | 0 (0.00%) | 21 (4.38%) | 0.93 | - |
| **all fields** | 23707 | 14516 (61.23%) | 503 (2.12%) | 8688 (36.65%) |  |  |
| button (the button seat's position, counted above) | 570 | 296 (51.93%) | 29 (5.09%) | 245 (42.98%) |  |  |

Complete game states (every field correct): 80/600 (13.33%)
