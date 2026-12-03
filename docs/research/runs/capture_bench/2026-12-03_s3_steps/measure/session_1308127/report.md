# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: compact, avatars, eight
- hands per layout: 1
- seed: 1308127
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308127; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 395 (99.75%) | 0 (0.00%) | 1 (0.25%) | - | - |
| stack | 396 | 393 (99.24%) | 1 (0.25%) | 2 (0.51%) | 0.91 | 0.87 |
| bet | 378 | 371 (98.15%) | 7 (1.85%) | 0 (0.00%) | 0.83 | 0.84 |
| in hand | 315 | 305 (96.83%) | 9 (2.86%) | 1 (0.32%) | 0.77 | 0.75 |
| position | 378 | 367 (97.09%) | 4 (1.06%) | 7 (1.85%) | 0.83 | 0.83 |
| hero rank | 126 | 120 (95.24%) | 0 (0.00%) | 6 (4.76%) | 1.00 | - |
| hero suit | 126 | 120 (95.24%) | 0 (0.00%) | 6 (4.76%) | 1.00 | - |
| board rank | 153 | 140 (91.50%) | 0 (0.00%) | 13 (8.50%) | 1.00 | - |
| board suit | 153 | 140 (91.50%) | 0 (0.00%) | 13 (8.50%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 60 (95.24%) | 0 (0.00%) | 3 (4.76%) | 0.87 | - |
| acting seat | 57 | 55 (96.49%) | 0 (0.00%) | 2 (3.51%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2676 | 2601 (97.20%) | 21 (0.78%) | 54 (2.02%) |  |  |
| button (the button seat's position, counted above) | 63 | 61 (96.83%) | 0 (0.00%) | 2 (3.17%) |  |  |

Complete game states (every field correct): 43/66 (65.15%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 40 worse, 1 better, 2635 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 6 |
| in hand | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 28 | 0 | 0 | 0 | 0 | 38 | 9 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 583.9 / 1517.3 / 1969.7 | 66 |
| reader: cards | 138.2 / 276.4 / 411.8 | 66 |
| reader: layout | 463.1 / 1031.0 / 1261.6 | 66 |
| reader: ocr | 1761.0 / 2878.0 / 3166.6 | 66 |
| read (whole, confirmations included) | 2426.6 / 3651.9 / 4242.2 | 66 |
| end to end (acquire + read) | 3230.6 / 4758.6 / 4912.6 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4786.0 / 5988.6 / 6734.9.
Whole run (both reads of every picture, stability reads): CPU 602.3 s (9125 ms per picture), wall 378.3 s, peak memory of the process so far 703 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_0.png: read 146.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_1.png: read 146.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_2.png: read 146.0, true 0.0
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_0.png: read 'guess 9', true '9'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_2.png: read 'guess 4', true '4'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'UTG', true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'LJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'BB'
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read 200.0, true 0.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308127; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 390 (98.48%) | 0 (0.00%) | 6 (1.52%) | - | - |
| stack | 396 | 386 (97.47%) | 0 (0.00%) | 10 (2.53%) | 0.91 | - |
| bet | 376 | 370 (98.40%) | 6 (1.60%) | 0 (0.00%) | 0.83 | 0.85 |
| in hand | 315 | 303 (96.19%) | 3 (0.95%) | 9 (2.86%) | 0.77 | 0.75 |
| position | 378 | 362 (95.77%) | 10 (2.65%) | 6 (1.59%) | 0.83 | 0.83 |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 142 (92.81%) | 0 (0.00%) | 11 (7.19%) | 1.00 | - |
| board suit | 153 | 142 (92.81%) | 0 (0.00%) | 11 (7.19%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 0 (0.00%) | 4 (6.35%) | 0.86 | - |
| acting seat | 57 | 56 (98.25%) | 0 (0.00%) | 1 (1.75%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2674 | 2589 (96.82%) | 19 (0.71%) | 66 (2.47%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 42/66 (63.64%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.054 / 1.123 / 1.135 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.176 / 0.242 / 0.244 |
| residual | 0.064 / 0.076 / 0.076 |
| sharpness | 378.526 / 620.965 / 652.108 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 50 worse, 1 better, 2623 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| in hand | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 46 | 0 | 0 | 0 | 0 | 30 | 9 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1076.0 / 1871.7 / 2074.9 | 66 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 66 |
| camera path: quality | 87.9 / 257.0 / 291.6 | 66 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 66 |
| camera path: warp | 7.9 / 18.1 / 30.0 | 66 |
| reader: cards | 199.4 / 456.6 / 540.7 | 66 |
| reader: layout | 511.1 / 1213.1 / 1406.6 | 66 |
| reader: ocr | 2123.2 / 3773.2 / 4319.8 | 66 |
| read (whole, confirmations included) | 2934.3 / 4894.1 / 5426.2 | 66 |
| end to end (acquire + read) | 3900.9 / 6037.6 / 6615.8 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4873.4 / 6909.4 / 7596.2.
Whole run (both reads of every picture, stability reads): CPU 335.3 s (5080 ms per picture), wall 275.3 s, peak memory of the process so far 703 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 3
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_0.png: read 146.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_1.png: read 146.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_2.png: read 146.0, true 0.0
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_0.png: read 'guess 9', true '9'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_2.png: read 'guess 4', true '4'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 194.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 146.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308127; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 343 (86.62%) | 0 (0.00%) | 53 (13.38%) | - | - |
| stack | 396 | 335 (84.60%) | 0 (0.00%) | 61 (15.40%) | 0.91 | - |
| bet | 354 | 340 (96.05%) | 14 (3.95%) | 0 (0.00%) | 0.83 | 0.84 |
| in hand | 315 | 254 (80.63%) | 7 (2.22%) | 54 (17.14%) | 0.78 | 0.75 |
| position | 378 | 237 (62.70%) | 13 (3.44%) | 128 (33.86%) | 0.83 | 0.83 |
| hero rank | 126 | 119 (94.44%) | 0 (0.00%) | 7 (5.56%) | 1.00 | - |
| hero suit | 126 | 119 (94.44%) | 0 (0.00%) | 7 (5.56%) | 1.00 | - |
| board rank | 153 | 139 (90.85%) | 0 (0.00%) | 14 (9.15%) | 1.00 | - |
| board suit | 153 | 139 (90.85%) | 0 (0.00%) | 14 (9.15%) | 1.00 | - |
| board count | 63 | 62 (98.41%) | 1 (1.59%) | 0 (0.00%) | - | - |
| pot | 63 | 52 (82.54%) | 0 (0.00%) | 11 (17.46%) | 0.86 | - |
| acting seat | 57 | 55 (96.49%) | 0 (0.00%) | 2 (3.51%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2652 | 2266 (85.44%) | 35 (1.32%) | 351 (13.24%) |  |  |
| button (the button seat's position, counted above) | 63 | 43 (68.25%) | 0 (0.00%) | 20 (31.75%) |  |  |

Complete game states (every field correct): 24/66 (36.36%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.091 / 1.177 / 1.214 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.176 / 0.242 / 0.244 |
| residual | 0.064 / 0.076 / 0.076 |
| sharpness | 394.822 / 807.197 / 845.804 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 351 worse, 1 better, 2300 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 6 |
| in hand | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 141 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| board rank | 1 | 0 | 0 | 0 | 0 | 13 | 0 |
| board suit | 1 | 0 | 0 | 0 | 0 | 13 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 337 | 0 | 0 | 0 | 0 | 40 | 9 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1007.1 / 1857.0 / 2145.1 | 66 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 66 |
| camera path: quality | 80.2 / 262.5 / 338.2 | 66 |
| camera path: tone | 9.1 / 32.0 / 35.1 | 66 |
| camera path: warp | 7.6 / 16.8 / 19.4 | 66 |
| reader: cards | 178.0 / 376.7 / 426.2 | 66 |
| reader: layout | 717.4 / 1355.3 / 1632.9 | 66 |
| reader: ocr | 2066.9 / 3499.8 / 3685.2 | 66 |
| read (whole, confirmations included) | 2925.7 / 4859.7 / 5609.0 | 66 |
| end to end (acquire + read) | 4004.2 / 5946.1 / 6497.7 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4957.9 / 7371.3 / 9070.3.
Whole run (both reads of every picture, stability reads): CPU 357.9 s (5423 ms per picture), wall 285.4 s, peak memory of the process so far 717 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 1.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_0.png: read 145.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_1.png: read 141.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_2.png: read 146.0, true 0.0
- board count | capture: examples/camera_phone-nominal_tone/board_count_capture_0.png: read 3, true 4
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_0.png: read None, true '9'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_0.png: read 'guess 8', true '9'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_2.png: read 'guess 4', true '4'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 9.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308127; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 343 (86.62%) | 0 (0.00%) | 53 (13.38%) | - | - |
| stack | 396 | 335 (84.60%) | 0 (0.00%) | 61 (15.40%) | 0.91 | - |
| bet | 354 | 340 (96.05%) | 14 (3.95%) | 0 (0.00%) | 0.83 | 0.84 |
| in hand | 315 | 254 (80.63%) | 7 (2.22%) | 54 (17.14%) | 0.78 | 0.75 |
| position | 378 | 237 (62.70%) | 13 (3.44%) | 128 (33.86%) | 0.83 | 0.83 |
| hero rank | 126 | 119 (94.44%) | 0 (0.00%) | 7 (5.56%) | 1.00 | - |
| hero suit | 126 | 119 (94.44%) | 0 (0.00%) | 7 (5.56%) | 1.00 | - |
| board rank | 153 | 139 (90.85%) | 0 (0.00%) | 14 (9.15%) | 1.00 | - |
| board suit | 153 | 139 (90.85%) | 0 (0.00%) | 14 (9.15%) | 1.00 | - |
| board count | 63 | 62 (98.41%) | 1 (1.59%) | 0 (0.00%) | - | - |
| pot | 63 | 52 (82.54%) | 0 (0.00%) | 11 (17.46%) | 0.86 | - |
| acting seat | 57 | 55 (96.49%) | 0 (0.00%) | 2 (3.51%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 2652 | 2266 (85.44%) | 35 (1.32%) | 351 (13.24%) |  |  |
| button (the button seat's position, counted above) | 63 | 43 (68.25%) | 0 (0.00%) | 20 (31.75%) |  |  |

Complete game states (every field correct): 24/66 (36.36%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.091 / 1.177 / 1.214 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.176 / 0.242 / 0.244 |
| residual | 0.064 / 0.076 / 0.076 |
| sharpness | 394.822 / 807.197 / 845.804 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 351 worse, 1 better, 2300 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 6 |
| in hand | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 141 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| board rank | 1 | 0 | 0 | 0 | 0 | 13 | 0 |
| board suit | 1 | 0 | 0 | 0 | 0 | 13 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 337 | 0 | 0 | 0 | 0 | 40 | 9 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 892.1 / 1685.9 / 3184.2 | 66 |
| camera path: capture | 0.0 / 0.0 / 1.4 | 66 |
| camera path: quality | 74.3 / 199.2 / 297.0 | 66 |
| camera path: tone | 8.3 / 25.0 / 31.0 | 66 |
| camera path: warp | 6.7 / 18.3 / 23.0 | 66 |
| reader: cards | 154.2 / 434.2 / 497.0 | 66 |
| reader: layout | 585.0 / 1094.4 / 1261.1 | 66 |
| reader: ocr | 2193.9 / 3279.1 / 3724.9 | 66 |
| read (whole, confirmations included) | 3109.4 / 4284.9 / 5837.4 | 66 |
| end to end (acquire + read) | 4089.9 / 5562.0 / 6808.8 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4966.7 / 6495.0 / 7985.5.
Whole run (both reads of every picture, stability reads): CPU 339.6 s (5145 ms per picture), wall 277.7 s, peak memory of the process so far 747 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 4
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 1.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_0.png: read 145.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_1.png: read 141.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_2.png: read 146.0, true 0.0
- board count | capture: examples/camera_phone-nominal/board_count_capture_0.png: read 3, true 4
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_0.png: read None, true '9'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_0.png: read 'guess 8', true '9'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_2.png: read 'guess 4', true '4'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_0.png: read None, true 'd'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 9.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308127; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 290 (73.23%) | 0 (0.00%) | 106 (26.77%) | - | - |
| stack | 396 | 192 (48.48%) | 21 (5.30%) | 183 (46.21%) | 0.91 | 0.90 |
| bet | 352 | 276 (78.41%) | 30 (8.52%) | 46 (13.07%) | 0.82 | 0.82 |
| in hand | 315 | 199 (63.17%) | 13 (4.13%) | 103 (32.70%) | 0.78 | 0.76 |
| position | 378 | 121 (32.01%) | 5 (1.32%) | 252 (66.67%) | 0.83 | 0.83 |
| hero rank | 126 | 113 (89.68%) | 0 (0.00%) | 13 (10.32%) | 1.00 | - |
| hero suit | 126 | 113 (89.68%) | 0 (0.00%) | 13 (10.32%) | 1.00 | - |
| board rank | 153 | 84 (54.90%) | 0 (0.00%) | 69 (45.10%) | 1.00 | - |
| board suit | 153 | 84 (54.90%) | 0 (0.00%) | 69 (45.10%) | 1.00 | - |
| board count | 63 | 49 (77.78%) | 14 (22.22%) | 0 (0.00%) | - | - |
| pot | 63 | 17 (26.98%) | 1 (1.59%) | 45 (71.43%) | 0.88 | 0.85 |
| acting seat | 57 | 42 (73.68%) | 1 (1.75%) | 14 (24.56%) | - | - |
| to call | 15 | 14 (93.33%) | 1 (6.67%) | 0 (0.00%) | 0.84 | 0.86 |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 2650 | 1651 (62.30%) | 86 (3.25%) | 913 (34.45%) |  |  |
| button (the button seat's position, counted above) | 63 | 21 (33.33%) | 0 (0.00%) | 42 (66.67%) |  |  |

Complete game states (every field correct): 0/66 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 967 worse, 5 better, 1678 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 204 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 74 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 116 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 257 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board rank | 47 | 0 | 0 | 0 | 3 | 19 | 0 |
| board suit | 47 | 0 | 0 | 0 | 3 | 19 | 0 |
| board count | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 42 | 0 | 0 | 0 | 0 | 0 | 4 |
| acting seat | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 923 | 0 | 0 | 0 | 6 | 64 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1016.5 / 2158.9 / 3178.4 | 66 |
| reader: cards | 708.5 / 1828.1 / 2022.1 | 66 |
| reader: layout | 384.2 / 969.6 / 1128.3 | 66 |
| reader: ocr | 2136.5 / 3573.9 / 3793.7 | 66 |
| read (whole, confirmations included) | 3669.3 / 5152.9 / 7070.5 | 66 |
| end to end (acquire + read) | 4635.7 / 6812.4 / 7698.1 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6825.6 / 9048.5 / 13596.1.
Whole run (both reads of every picture, stability reads): CPU 456.8 s (6921 ms per picture), wall 321.8 s, peak memory of the process so far 747 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 52.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read 198.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_1.png: read 194.0, true 0.0
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_1.png: read 0, true 5
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_2.png: read None, true '4'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_1.png: read None, true '6'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_2.png: read None, true '4'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess 9', true '9'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess 4', true '4'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_0.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_1.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 42.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_0.png: read 1.6, true 16.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308127; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 299 (75.51%) | 0 (0.00%) | 97 (24.49%) | - | - |
| stack | 396 | 217 (54.80%) | 17 (4.29%) | 162 (40.91%) | 0.91 | 0.89 |
| bet | 352 | 299 (84.94%) | 22 (6.25%) | 31 (8.81%) | 0.81 | 0.80 |
| in hand | 315 | 208 (66.03%) | 10 (3.17%) | 97 (30.79%) | 0.78 | 0.76 |
| position | 378 | 114 (30.16%) | 15 (3.97%) | 249 (65.87%) | 0.83 | 0.83 |
| hero rank | 126 | 116 (92.06%) | 0 (0.00%) | 10 (7.94%) | 1.00 | - |
| hero suit | 126 | 116 (92.06%) | 0 (0.00%) | 10 (7.94%) | 1.00 | - |
| board rank | 153 | 87 (56.86%) | 0 (0.00%) | 66 (43.14%) | 1.00 | - |
| board suit | 153 | 87 (56.86%) | 0 (0.00%) | 66 (43.14%) | 1.00 | - |
| board count | 63 | 51 (80.95%) | 12 (19.05%) | 0 (0.00%) | - | - |
| pot | 63 | 11 (17.46%) | 0 (0.00%) | 52 (82.54%) | 0.84 | - |
| acting seat | 57 | 49 (85.96%) | 0 (0.00%) | 8 (14.04%) | - | - |
| to call | 15 | 14 (93.33%) | 1 (6.67%) | 0 (0.00%) | 0.84 | 0.91 |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 2650 | 1725 (65.09%) | 77 (2.91%) | 848 (32.00%) |  |  |
| button (the button seat's position, counted above) | 63 | 22 (34.92%) | 0 (0.00%) | 41 (65.08%) |  |  |

Complete game states (every field correct): 1/66 (1.52%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.937 / 2.291 / 2.308 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.220 / 0.223 |
| residual | 0.170 / 0.172 / 0.172 |
| sharpness | 81.000 / 155.746 / 164.630 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 893 worse, 5 better, 1752 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 97 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 179 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 264 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board rank | 48 | 0 | 0 | 0 | 3 | 15 | 0 |
| board suit | 48 | 0 | 0 | 0 | 3 | 15 | 0 |
| board count | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 48 | 0 | 0 | 0 | 0 | 0 | 4 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 863 | 0 | 0 | 0 | 6 | 50 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1283.2 / 2437.6 / 3320.5 | 66 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 66 |
| camera path: quality | 102.4 / 244.4 / 296.1 | 66 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 66 |
| camera path: warp | 6.9 / 15.5 / 17.4 | 66 |
| reader: cards | 152.8 / 324.4 / 445.1 | 66 |
| reader: layout | 485.2 / 1051.4 / 1440.9 | 66 |
| reader: ocr | 2263.2 / 4460.9 / 5787.2 | 66 |
| read (whole, confirmations included) | 2850.2 / 5598.4 / 8030.9 | 66 |
| end to end (acquire + read) | 4374.4 / 7557.0 / 9081.2 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5569.6 / 9297.7 / 11578.1.
Whole run (both reads of every picture, stability reads): CPU 410.2 s (6215 ms per picture), wall 310.2 s, peak memory of the process so far 838 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 2.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read 198.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_1.png: read 194.0, true 0.0
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_2.png: read None, true '4'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_1.png: read None, true '6'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_2.png: read None, true '4'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess 9', true '9'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess 4', true '4'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_0.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_1.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 42.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 194.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 194.0
- to call | capture: examples/camera_phone-hard_geom/to_call_capture_0.png: read 1.6, true 16.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308127; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 400 | 153 (38.25%) | 4 (1.00%) | 243 (60.75%) | - | - |
| stack | 396 | 46 (11.62%) | 42 (10.61%) | 308 (77.78%) | 0.91 | 0.88 |
| bet | 349 | 293 (83.95%) | 13 (3.72%) | 43 (12.32%) | 0.78 | 0.76 |
| in hand | 315 | 46 (14.60%) | 15 (4.76%) | 254 (80.63%) | 0.79 | 0.75 |
| position | 378 | 0 (0.00%) | 0 (0.00%) | 378 (100.00%) | - | - |
| hero rank | 126 | 107 (84.92%) | 0 (0.00%) | 19 (15.08%) | 1.00 | - |
| hero suit | 126 | 105 (83.33%) | 2 (1.59%) | 19 (15.08%) | 1.00 | 1.00 |
| board rank | 153 | 82 (53.59%) | 16 (10.46%) | 55 (35.95%) | 1.00 | 1.00 |
| board suit | 153 | 90 (58.82%) | 8 (5.23%) | 55 (35.95%) | 1.00 | 1.00 |
| board count | 63 | 54 (85.71%) | 9 (14.29%) | 0 (0.00%) | - | - |
| pot | 63 | 0 (0.00%) | 1 (1.59%) | 62 (98.41%) | - | 0.85 |
| acting seat | 57 | 25 (43.86%) | 1 (1.75%) | 31 (54.39%) | - | - |
| to call | 15 | 7 (46.67%) | 0 (0.00%) | 8 (53.33%) | 0.85 | - |
| hero to act | 57 | 48 (84.21%) | 1 (1.75%) | 8 (14.04%) | 0.90 | 0.82 |
| **all fields** | 2651 | 1056 (39.83%) | 112 (4.22%) | 1483 (55.94%) |  |  |
| button (the button seat's position, counted above) | 63 | 0 (0.00%) | 0 (0.00%) | 63 (100.00%) |  |  |

Complete game states (every field correct): 0/66 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.030 / 2.334 / 2.412 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.220 / 0.223 |
| residual | 0.170 / 0.172 / 0.172 |
| sharpness | 446.507 / 657.257 / 669.545 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 1561 worse, 6 better, 1080 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 243 | 4 | 0 | 0 | 0 | 0 | 0 |
| stack | 350 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 269 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 378 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 13 | 0 |
| hero suit | 8 | 0 | 0 | 0 | 0 | 13 | 0 |
| board rank | 43 | 0 | 0 | 0 | 3 | 25 | 0 |
| board suit | 35 | 0 | 0 | 0 | 3 | 25 | 0 |
| board count | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 59 | 0 | 0 | 0 | 0 | 0 | 4 |
| acting seat | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1505 | 4 | 0 | 0 | 6 | 76 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1182.9 / 2104.3 / 2995.3 | 66 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 66 |
| camera path: quality | 88.1 / 298.5 / 379.5 | 66 |
| camera path: tone | 8.0 / 27.6 / 32.9 | 66 |
| camera path: warp | 6.3 / 14.9 / 24.4 | 66 |
| reader: cards | 139.6 / 407.5 / 621.3 | 66 |
| reader: layout | 5141.1 / 11404.6 / 12664.4 | 66 |
| reader: ocr | 2415.7 / 5565.0 / 6784.5 | 66 |
| read (whole, confirmations included) | 7813.2 / 14931.2 / 19606.5 | 66 |
| end to end (acquire + read) | 9722.3 / 16550.6 / 20758.9 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 13774.1 / 22626.7 / 30251.0.
Whole run (both reads of every picture, stability reads): CPU 881.7 s (13359 ms per picture), wall 652.8 s, peak memory of the process so far 1059 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_2.png: read None, true '4'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_1.png: read None, true '6'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_2.png: read None, true '4'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess 9', true '9'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess 4', true '4'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_0.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_1.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read None, true 'A'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 4', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read 18.0, true 42.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read '357.618.001log', true None
- seat | layout: examples/camera_phone-hard_tone/seat_layout_1.png: read '357.618001(og', true None
- seat | layout: examples/camera_phone-hard_tone/seat_layout_2.png: read 'CALEANY', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 16.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 36.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_2.png: read None, true 0.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308127; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 400 | 153 (38.25%) | 4 (1.00%) | 243 (60.75%) | - | - |
| stack | 396 | 46 (11.62%) | 42 (10.61%) | 308 (77.78%) | 0.91 | 0.88 |
| bet | 349 | 293 (83.95%) | 13 (3.72%) | 43 (12.32%) | 0.78 | 0.76 |
| in hand | 315 | 46 (14.60%) | 15 (4.76%) | 254 (80.63%) | 0.79 | 0.75 |
| position | 378 | 0 (0.00%) | 0 (0.00%) | 378 (100.00%) | - | - |
| hero rank | 126 | 107 (84.92%) | 0 (0.00%) | 19 (15.08%) | 1.00 | - |
| hero suit | 126 | 105 (83.33%) | 2 (1.59%) | 19 (15.08%) | 1.00 | 1.00 |
| board rank | 153 | 82 (53.59%) | 16 (10.46%) | 55 (35.95%) | 1.00 | 1.00 |
| board suit | 153 | 90 (58.82%) | 8 (5.23%) | 55 (35.95%) | 1.00 | 1.00 |
| board count | 63 | 54 (85.71%) | 9 (14.29%) | 0 (0.00%) | - | - |
| pot | 63 | 0 (0.00%) | 1 (1.59%) | 62 (98.41%) | - | 0.85 |
| acting seat | 57 | 25 (43.86%) | 1 (1.75%) | 31 (54.39%) | - | - |
| to call | 15 | 7 (46.67%) | 0 (0.00%) | 8 (53.33%) | 0.85 | - |
| hero to act | 57 | 48 (84.21%) | 1 (1.75%) | 8 (14.04%) | 0.90 | 0.82 |
| **all fields** | 2651 | 1056 (39.83%) | 112 (4.22%) | 1483 (55.94%) |  |  |
| button (the button seat's position, counted above) | 63 | 0 (0.00%) | 0 (0.00%) | 63 (100.00%) |  |  |

Complete game states (every field correct): 0/66 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.030 / 2.334 / 2.412 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.220 / 0.223 |
| residual | 0.170 / 0.172 / 0.172 |
| sharpness | 446.507 / 657.257 / 669.545 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 1561 worse, 6 better, 1080 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 243 | 4 | 0 | 0 | 0 | 0 | 0 |
| stack | 350 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 269 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 378 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 13 | 0 |
| hero suit | 8 | 0 | 0 | 0 | 0 | 13 | 0 |
| board rank | 43 | 0 | 0 | 0 | 3 | 25 | 0 |
| board suit | 35 | 0 | 0 | 0 | 3 | 25 | 0 |
| board count | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 59 | 0 | 0 | 0 | 0 | 0 | 4 |
| acting seat | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1505 | 4 | 0 | 0 | 6 | 76 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1362.0 / 2267.3 / 3015.7 | 66 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 66 |
| camera path: quality | 108.7 / 405.1 / 464.9 | 66 |
| camera path: tone | 9.4 / 24.7 / 29.6 | 66 |
| camera path: warp | 7.0 / 19.2 / 26.2 | 66 |
| reader: cards | 129.1 / 420.0 / 796.4 | 66 |
| reader: layout | 5111.5 / 10048.1 / 11507.3 | 66 |
| reader: ocr | 2599.9 / 5238.0 / 6985.9 | 66 |
| read (whole, confirmations included) | 7691.8 / 13161.3 / 21014.3 | 66 |
| end to end (acquire + read) | 9708.6 / 14604.3 / 22517.1 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 12997.2 / 22852.7 / 33316.8.
Whole run (both reads of every picture, stability reads): CPU 914.3 s (13853 ms per picture), wall 661.6 s, peak memory of the process so far 1182 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- board count | capture: examples/camera_phone-hard/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_2.png: read None, true '4'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_1.png: read None, true '6'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_2.png: read None, true '4'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess 9', true '9'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess 4', true '4'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_0.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_1.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read None, true 'A'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 4', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read 18.0, true 42.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read '357.618.001log', true None
- seat | layout: examples/camera_phone-hard/seat_layout_1.png: read '357.618001(og', true None
- seat | layout: examples/camera_phone-hard/seat_layout_2.png: read 'CALEANY', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 16.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 36.0
- to call | capture: examples/camera_phone-hard/to_call_capture_2.png: read None, true 0.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308127; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 115 (29.04%) | 0 (0.00%) | 281 (70.96%) | - | - |
| stack | 396 | 51 (12.88%) | 2 (0.51%) | 343 (86.62%) | 0.92 | 0.92 |
| bet | 349 | 293 (83.95%) | 2 (0.57%) | 54 (15.47%) | 0.78 | 0.75 |
| in hand | 315 | 24 (7.62%) | 6 (1.90%) | 285 (90.48%) | 0.78 | 0.75 |
| position | 378 | 8 (2.12%) | 8 (2.12%) | 362 (95.77%) | 0.83 | 0.83 |
| hero rank | 126 | 22 (17.46%) | 0 (0.00%) | 104 (82.54%) | 1.00 | - |
| hero suit | 126 | 22 (17.46%) | 0 (0.00%) | 104 (82.54%) | 1.00 | - |
| board rank | 153 | 0 (0.00%) | 0 (0.00%) | 153 (100.00%) | - | - |
| board suit | 153 | 0 (0.00%) | 0 (0.00%) | 153 (100.00%) | - | - |
| board count | 63 | 27 (42.86%) | 36 (57.14%) | 0 (0.00%) | - | - |
| pot | 63 | 0 (0.00%) | 1 (1.59%) | 62 (98.41%) | - | 0.85 |
| acting seat | 57 | 2 (3.51%) | 0 (0.00%) | 55 (96.49%) | - | - |
| to call | 15 | 3 (20.00%) | 0 (0.00%) | 12 (80.00%) | 0.85 | - |
| hero to act | 57 | 45 (78.95%) | 0 (0.00%) | 12 (21.05%) | 0.90 | - |
| **all fields** | 2647 | 612 (23.12%) | 55 (2.08%) | 1980 (74.80%) |  |  |
| button (the button seat's position, counted above) | 63 | 3 (4.76%) | 1 (1.59%) | 59 (93.65%) |  |  |

Complete game states (every field correct): 0/66 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.825 / 7.001 / 7.612 |
| glare | 0.000 / 0.702 / 0.774 |
| exposure | 0.228 / 0.740 / 0.780 |
| residual | 0.067 / 0.068 / 0.068 |
| sharpness | 75.381 / 202.349 / 244.512 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 2005 worse, 7 better, 635 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 281 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 345 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 291 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 370 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 87 | 0 | 0 | 0 | 3 | 14 | 0 |
| hero suit | 87 | 0 | 0 | 0 | 3 | 14 | 0 |
| board rank | 144 | 0 | 0 | 0 | 9 | 0 | 0 |
| board suit | 144 | 0 | 0 | 0 | 9 | 0 | 0 |
| board count | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 59 | 0 | 0 | 0 | 0 | 0 | 4 |
| acting seat | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1979 | 0 | 0 | 0 | 24 | 28 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1118.3 / 2175.5 / 2480.4 | 66 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 66 |
| camera path: quality | 87.1 / 277.7 / 304.7 | 66 |
| camera path: tone | 9.5 / 31.5 / 38.8 | 66 |
| camera path: warp | 6.4 / 15.6 / 19.8 | 66 |
| reader: cards | 58.5 / 374.7 / 817.2 | 66 |
| reader: layout | 572.6 / 1182.9 / 1349.1 | 66 |
| reader: ocr | 1334.9 / 2473.8 / 2806.2 | 66 |
| read (whole, confirmations included) | 2182.2 / 3832.6 / 4230.4 | 66 |
| end to end (acquire + read) | 3485.5 / 5060.0 / 5698.9 | 66 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3795.6 / 5975.5 / 6761.6.
Whole run (both reads of every picture, stability reads): CPU 268.4 s (4066 ms per picture), wall 235.9 s, peak memory of the process so far 1182 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read 0.0, true 2.0
- board count | capture: examples/camera_bad_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true '4'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_1.png: read None, true '6'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_2.png: read None, true '4'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 's'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_1.png: read None, true 'd'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_2.png: read None, true 's'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess T', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess K', true 'A'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 's'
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
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 42.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 16.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 36.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 0.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308127; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 0 (0.00%) | 0 (0.00%) | 396 (100.00%) | - | - |
| stack | 396 | 0 (0.00%) | 0 (0.00%) | 396 (100.00%) | - | - |
| bet | 349 | 291 (83.38%) | 0 (0.00%) | 58 (16.62%) | - | - |
| in hand | 315 | 0 (0.00%) | 0 (0.00%) | 315 (100.00%) | - | - |
| position | 378 | 0 (0.00%) | 0 (0.00%) | 378 (100.00%) | - | - |
| hero rank | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero suit | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| board rank | 153 | 0 (0.00%) | 0 (0.00%) | 153 (100.00%) | - | - |
| board suit | 153 | 0 (0.00%) | 0 (0.00%) | 153 (100.00%) | - | - |
| board count | 63 | 27 (42.86%) | 0 (0.00%) | 36 (57.14%) | - | - |
| pot | 63 | 0 (0.00%) | 0 (0.00%) | 63 (100.00%) | - | - |
| acting seat | 57 | 0 (0.00%) | 0 (0.00%) | 57 (100.00%) | - | - |
| to call | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| hero to act | 57 | 42 (73.68%) | 0 (0.00%) | 15 (26.32%) | - | - |
| **all fields** | 2647 | 360 (13.60%) | 0 (0.00%) | 2287 (86.40%) |  |  |
| button (the button seat's position, counted above) | 63 | 0 (0.00%) | 0 (0.00%) | 63 (100.00%) |  |  |

Complete game states (every field correct): 0/66 (0.00%)

Pictures refused by the channel: 66/66 (blurred 48, glare 18). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.825 / 7.001 / 7.612 |
| glare | 0.000 / 0.702 / 0.774 |
| exposure | 0.228 / 0.740 / 0.780 |
| residual | 0.067 / 0.068 / 0.068 |
| sharpness | 75.381 / 202.349 / 244.512 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 396 | 396 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 378 | 372 (98.41%) | 6 (1.59%) | 0 (0.00%) | 0.84 | 0.85 |
| in hand | 315 | 315 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 378 | 378 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| hero suit | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 1.00 | - |
| board rank | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board suit | 153 | 144 (94.12%) | 0 (0.00%) | 9 (5.88%) | 1.00 | - |
| board count | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 63 | 59 (93.65%) | 1 (1.59%) | 3 (4.76%) | 0.87 | 0.90 |
| acting seat | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 57 | 57 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 2676 | 2640 (98.65%) | 7 (0.26%) | 29 (1.08%) |  |  |
| button (the button seat's position, counted above) | 63 | 63 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 54/66 (81.82%)

Paired, field by field against the read as drawn: 2257 worse, 7 better, 383 the same.
Reads as drawn shared with an earlier channel: 66; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 396 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 396 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 58 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 315 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 378 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 122 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 122 | 0 | 0 | 0 | 4 | 0 | 0 |
| board rank | 144 | 0 | 0 | 0 | 9 | 0 | 0 |
| board suit | 144 | 0 | 0 | 0 | 9 | 0 | 0 |
| board count | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 59 | 0 | 0 | 0 | 0 | 0 | 4 |
| acting seat | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 2257 | 0 | 0 | 0 | 26 | 0 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 849.5 / 1700.4 / 1942.6 | 66 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 66 |
| camera path: quality | 75.2 / 167.2 / 220.1 | 66 |
| camera path: tone | 8.3 / 19.9 / 34.7 | 66 |
| camera path: warp | 6.3 / 19.2 / 26.5 | 66 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 658.6 / 815.2 / 1427.7.
Whole run (both reads of every picture, stability reads): CPU 47.2 s (714 ms per picture), wall 66.2 s, peak memory of the process so far 1182 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3968 | 2481 (62.53%) | 8 (0.20%) | 1479 (37.27%) | - | - |
| stack | 3960 | 2001 (50.53%) | 125 (3.16%) | 1834 (46.31%) | 0.91 | 0.89 |
| bet | 3562 | 3166 (88.88%) | 121 (3.40%) | 275 (7.72%) | 0.83 | 0.81 |
| in hand | 3150 | 1639 (52.03%) | 85 (2.70%) | 1426 (45.27%) | 0.78 | 0.75 |
| position | 3780 | 1446 (38.25%) | 68 (1.80%) | 2266 (59.95%) | 0.83 | 0.83 |
| hero rank | 1260 | 945 (75.00%) | 0 (0.00%) | 315 (25.00%) | 1.00 | - |
| hero suit | 1260 | 941 (74.68%) | 4 (0.32%) | 315 (25.00%) | 1.00 | 1.00 |
| board rank | 1530 | 895 (58.50%) | 32 (2.09%) | 603 (39.41%) | 1.00 | 1.00 |
| board suit | 1530 | 911 (59.54%) | 16 (1.05%) | 603 (39.41%) | 1.00 | 1.00 |
| board count | 630 | 512 (81.27%) | 82 (13.02%) | 36 (5.71%) | - | - |
| pot | 630 | 251 (39.84%) | 4 (0.63%) | 375 (59.52%) | 0.86 | 0.85 |
| acting seat | 570 | 364 (63.86%) | 3 (0.53%) | 203 (35.61%) | - | - |
| to call | 150 | 105 (70.00%) | 2 (1.33%) | 43 (28.67%) | 0.85 | 0.88 |
| hero to act | 570 | 525 (92.11%) | 2 (0.35%) | 43 (7.54%) | 0.93 | 0.82 |
| **all fields** | 26550 | 16182 (60.95%) | 552 (2.08%) | 9816 (36.97%) |  |  |
| button (the button seat's position, counted above) | 630 | 256 (40.63%) | 1 (0.16%) | 373 (59.21%) |  |  |

Complete game states (every field correct): 134/660 (20.30%)
