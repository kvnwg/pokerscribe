# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: lvtext, ninemax, stock
- hands per layout: 1
- seed: 1308124
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308124; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.81 | 0.90 |
| in hand | 225 | 223 (99.11%) | 2 (0.89%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 270 | 252 (93.33%) | 0 (0.00%) | 18 (6.67%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.85 | - |
| acting seat | 41 | 32 (78.05%) | 2 (4.88%) | 7 (17.07%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1490 | 1451 (97.38%) | 5 (0.34%) | 34 (2.28%) |  |  |
| button (the button seat's position, counted above) | 45 | 42 (93.33%) | 0 (0.00%) | 3 (6.67%) |  |  |

Complete game states (every field correct): 35/48 (72.92%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 16 worse, 5 better, 1467 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 16 | 0 | 0 | 0 | 0 | 8 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 726.0 / 1767.5 / 2197.1 | 48 |
| reader: cards | 141.0 / 659.3 / 811.5 | 48 |
| reader: layout | 668.2 / 1434.4 / 1799.9 | 48 |
| reader: ocr | 2172.8 / 3805.1 / 4676.5 | 48 |
| read (whole, confirmations included) | 2996.1 / 5119.6 / 5888.8 | 48 |
| end to end (acquire + read) | 4070.3 / 6335.5 / 6861.6 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5332.6 / 7324.4 / 8219.6.
Whole run (both reads of every picture, stability reads): CPU 495.4 s (10320 ms per picture), wall 356.5 s, peak memory of the process so far 745 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 10.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308124; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 225 | 224 (99.56%) | 1 (0.44%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 270 | 246 (91.11%) | 0 (0.00%) | 24 (8.89%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.85 | - |
| acting seat | 42 | 31 (73.81%) | 3 (7.14%) | 8 (19.05%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1491 | 1443 (96.78%) | 5 (0.34%) | 43 (2.88%) |  |  |
| button (the button seat's position, counted above) | 45 | 41 (91.11%) | 0 (0.00%) | 4 (8.89%) |  |  |

Complete game states (every field correct): 32/48 (66.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.096 / 1.192 / 1.201 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.246 / 0.251 |
| residual | 0.065 / 0.067 / 0.067 |
| sharpness | 318.865 / 532.600 / 601.555 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 22 worse, 3 better, 1463 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 22 | 0 | 0 | 0 | 0 | 10 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 799.6 / 2352.5 / 2657.0 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 74.9 / 242.1 / 316.6 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 7.0 / 17.7 / 28.1 | 48 |
| reader: cards | 144.8 / 505.6 / 646.7 | 48 |
| reader: layout | 580.3 / 1186.3 / 1634.8 | 48 |
| reader: ocr | 2080.3 / 3382.4 / 4406.9 | 48 |
| read (whole, confirmations included) | 2802.4 / 4961.3 / 5338.2 | 48 |
| end to end (acquire + read) | 3896.3 / 5844.3 / 6104.5 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5169.6 / 7393.4 / 8215.6.
Whole run (both reads of every picture, stability reads): CPU 261.1 s (5440 ms per picture), wall 199.3 s, peak memory of the process so far 745 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 10.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308124; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 283 (98.26%) | 0 (0.00%) | 5 (1.74%) | - | - |
| stack | 288 | 283 (98.26%) | 0 (0.00%) | 5 (1.74%) | 0.92 | - |
| bet | 270 | 264 (97.78%) | 5 (1.85%) | 1 (0.37%) | 0.81 | 0.79 |
| in hand | 225 | 220 (97.78%) | 0 (0.00%) | 5 (2.22%) | 0.78 | - |
| position | 270 | 231 (85.56%) | 5 (1.85%) | 34 (12.59%) | 0.83 | 0.82 |
| hero rank | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| hero suit | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 13 (86.67%) | 0 (0.00%) | 2 (13.33%) | 0.85 | - |
| acting seat | 41 | 30 (73.17%) | 2 (4.88%) | 9 (21.95%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1490 | 1403 (94.16%) | 12 (0.81%) | 75 (5.03%) |  |  |
| button (the button seat's position, counted above) | 45 | 40 (88.89%) | 0 (0.00%) | 5 (11.11%) |  |  |

Complete game states (every field correct): 28/48 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.141 / 1.246 / 1.258 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.246 / 0.251 |
| residual | 0.065 / 0.067 / 0.067 |
| sharpness | 416.022 / 522.330 / 582.769 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 62 worse, 3 better, 1423 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 27 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 58 | 0 | 0 | 0 | 0 | 14 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 899.1 / 1958.4 / 3248.2 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 74.0 / 190.9 / 207.5 | 48 |
| camera path: tone | 8.2 / 25.1 / 32.6 | 48 |
| camera path: warp | 6.7 / 17.9 / 24.5 | 48 |
| reader: cards | 117.6 / 431.3 / 594.7 | 48 |
| reader: layout | 797.3 / 1550.1 / 1703.2 | 48 |
| reader: ocr | 2216.3 / 4067.9 / 4521.3 | 48 |
| read (whole, confirmations included) | 3242.4 / 5258.1 / 5820.1 | 48 |
| end to end (acquire + read) | 4272.6 / 6400.7 / 6922.5 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5293.9 / 8270.5 / 8714.9.
Whole run (both reads of every picture, stability reads): CPU 271.0 s (5647 ms per picture), wall 218.2 s, peak memory of the process so far 745 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 10.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308124; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 283 (98.26%) | 0 (0.00%) | 5 (1.74%) | - | - |
| stack | 288 | 283 (98.26%) | 0 (0.00%) | 5 (1.74%) | 0.92 | - |
| bet | 270 | 264 (97.78%) | 5 (1.85%) | 1 (0.37%) | 0.81 | 0.79 |
| in hand | 225 | 220 (97.78%) | 0 (0.00%) | 5 (2.22%) | 0.78 | - |
| position | 270 | 231 (85.56%) | 5 (1.85%) | 34 (12.59%) | 0.83 | 0.82 |
| hero rank | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| hero suit | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 13 (86.67%) | 0 (0.00%) | 2 (13.33%) | 0.85 | - |
| acting seat | 41 | 30 (73.17%) | 2 (4.88%) | 9 (21.95%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1490 | 1403 (94.16%) | 12 (0.81%) | 75 (5.03%) |  |  |
| button (the button seat's position, counted above) | 45 | 40 (88.89%) | 0 (0.00%) | 5 (11.11%) |  |  |

Complete game states (every field correct): 28/48 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.141 / 1.246 / 1.258 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.246 / 0.251 |
| residual | 0.065 / 0.067 / 0.067 |
| sharpness | 416.022 / 522.330 / 582.769 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 62 worse, 3 better, 1423 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 27 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 58 | 0 | 0 | 0 | 0 | 14 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 905.4 / 1963.4 / 2580.8 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 85.4 / 201.5 / 229.7 | 48 |
| camera path: tone | 9.3 / 24.2 / 30.3 | 48 |
| camera path: warp | 6.6 / 14.4 / 16.6 | 48 |
| reader: cards | 125.0 / 504.9 / 740.1 | 48 |
| reader: layout | 676.3 / 1364.5 / 1480.9 | 48 |
| reader: ocr | 2114.3 / 3365.0 / 3715.6 | 48 |
| read (whole, confirmations included) | 2984.8 / 4656.3 / 4850.0 | 48 |
| end to end (acquire + read) | 4118.8 / 5785.3 / 6335.9 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5221.7 / 7790.3 / 8527.4.
Whole run (both reads of every picture, stability reads): CPU 270.1 s (5628 ms per picture), wall 204.4 s, peak memory of the process so far 745 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 10.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308124; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 226 (78.47%) | 0 (0.00%) | 62 (21.53%) | - | - |
| stack | 288 | 162 (56.25%) | 4 (1.39%) | 122 (42.36%) | 0.92 | 0.86 |
| bet | 270 | 219 (81.11%) | 25 (9.26%) | 26 (9.63%) | 0.77 | 0.77 |
| in hand | 225 | 116 (51.56%) | 23 (10.22%) | 86 (38.22%) | 0.77 | 0.75 |
| position | 270 | 4 (1.48%) | 4 (1.48%) | 262 (97.04%) | 0.83 | 0.83 |
| hero rank | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| hero suit | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 1 (6.67%) | 1 (6.67%) | 13 (86.67%) | 0.85 | 0.85 |
| acting seat | 39 | 29 (74.36%) | 0 (0.00%) | 10 (25.64%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 826 (55.51%) | 57 (3.83%) | 605 (40.66%) |  |  |
| button (the button seat's position, counted above) | 45 | 1 (2.22%) | 0 (0.00%) | 44 (97.78%) |  |  |

Complete game states (every field correct): 1/48 (2.08%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 636 worse, 1 better, 851 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 50 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 109 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 254 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 3 | 0 | 0 | 0 | 2 | 7 | 0 |
| hero suit | 3 | 0 | 0 | 0 | 2 | 7 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 630 | 0 | 0 | 0 | 4 | 14 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1198.5 / 1846.1 / 3036.9 | 48 |
| reader: cards | 445.9 / 1669.0 / 2112.0 | 48 |
| reader: layout | 563.1 / 1046.4 / 1148.6 | 48 |
| reader: ocr | 2682.7 / 5221.0 / 5829.8 | 48 |
| read (whole, confirmations included) | 3868.5 / 6775.8 / 8230.1 | 48 |
| end to end (acquire + read) | 5186.7 / 8131.8 / 9463.6 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7398.3 / 10981.7 / 13155.6.
Whole run (both reads of every picture, stability reads): CPU 373.7 s (7786 ms per picture), wall 261.1 s, peak memory of the process so far 775 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read None, true 21.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '2'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_2.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_1.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 7', true '2'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_1.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308124; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 241 (83.68%) | 0 (0.00%) | 47 (16.32%) | - | - |
| stack | 288 | 198 (68.75%) | 3 (1.04%) | 87 (30.21%) | 0.91 | 0.82 |
| bet | 270 | 233 (86.30%) | 20 (7.41%) | 17 (6.30%) | 0.79 | 0.79 |
| in hand | 225 | 165 (73.33%) | 9 (4.00%) | 51 (22.67%) | 0.78 | 0.75 |
| position | 270 | 3 (1.11%) | 1 (0.37%) | 266 (98.52%) | 0.83 | 0.83 |
| hero rank | 30 | 14 (46.67%) | 0 (0.00%) | 16 (53.33%) | 1.00 | - |
| hero suit | 30 | 14 (46.67%) | 0 (0.00%) | 16 (53.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 7 (46.67%) | 8 (53.33%) | - | 0.85 |
| acting seat | 39 | 34 (87.18%) | 0 (0.00%) | 5 (12.82%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1488 | 935 (62.84%) | 40 (2.69%) | 513 (34.48%) |  |  |
| button (the button seat's position, counted above) | 45 | 1 (2.22%) | 0 (0.00%) | 44 (97.78%) |  |  |

Complete game states (every field correct): 1/48 (2.08%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.854 / 2.120 / 2.183 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.194 / 0.254 / 0.265 |
| residual | 0.178 / 0.180 / 0.180 |
| sharpness | 109.193 / 179.192 / 193.635 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 529 worse, 2 better, 957 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 36 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 255 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 7 | 0 | 0 | 0 | 2 | 7 | 0 |
| hero suit | 7 | 0 | 0 | 0 | 2 | 7 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 521 | 0 | 0 | 0 | 4 | 14 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1033.3 / 1808.0 / 2397.7 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 87.6 / 222.8 / 300.2 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 7.2 / 14.5 / 18.7 | 48 |
| reader: cards | 136.0 / 625.8 / 789.0 | 48 |
| reader: layout | 684.0 / 1195.2 / 1322.2 | 48 |
| reader: ocr | 2726.9 / 4047.5 / 4980.6 | 48 |
| read (whole, confirmations included) | 3621.9 / 5734.0 / 8789.0 | 48 |
| end to end (acquire + read) | 4813.5 / 6557.3 / 10007.0 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6428.7 / 9101.4 / 12055.5.
Whole run (both reads of every picture, stability reads): CPU 324.9 s (6769 ms per picture), wall 243.4 s, peak memory of the process so far 796 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read 921.0, true 21.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true '2'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_1.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 9', true '2'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_1.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308124; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 182 (63.19%) | 0 (0.00%) | 106 (36.81%) | - | - |
| stack | 288 | 118 (40.97%) | 5 (1.74%) | 165 (57.29%) | 0.91 | 0.84 |
| bet | 270 | 224 (82.96%) | 12 (4.44%) | 34 (12.59%) | 0.77 | 0.78 |
| in hand | 225 | 107 (47.56%) | 14 (6.22%) | 104 (46.22%) | 0.78 | 0.75 |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| hero suit | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 3 (20.00%) | 12 (80.00%) | - | 0.85 |
| acting seat | 40 | 21 (52.50%) | 1 (2.50%) | 18 (45.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1489 | 731 (49.09%) | 35 (2.35%) | 723 (48.56%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.892 / 2.254 / 2.361 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.194 / 0.254 / 0.265 |
| residual | 0.178 / 0.180 / 0.180 |
| sharpness | 223.531 / 329.187 / 333.303 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 733 worse, 3 better, 752 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 170 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 118 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 258 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 731 | 0 | 0 | 0 | 2 | 10 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1184.0 / 1991.9 / 3802.2 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 102.6 / 330.0 / 364.5 | 48 |
| camera path: tone | 8.5 / 24.7 / 31.4 | 48 |
| camera path: warp | 7.6 / 21.5 / 30.3 | 48 |
| reader: cards | 134.4 / 867.4 / 1446.2 | 48 |
| reader: layout | 1236.2 / 8290.6 / 8589.1 | 48 |
| reader: ocr | 2193.3 / 4378.8 / 4745.2 | 48 |
| read (whole, confirmations included) | 4548.8 / 11650.1 / 12447.8 | 48 |
| end to end (acquire + read) | 5712.1 / 13478.4 / 14084.3 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7589.7 / 17875.1 / 19492.3.
Whole run (both reads of every picture, stability reads): CPU 461.5 s (9615 ms per picture), wall 342.6 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_0.png: read None, true 21.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 4', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess J', true '2'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308124; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 182 (63.19%) | 0 (0.00%) | 106 (36.81%) | - | - |
| stack | 288 | 118 (40.97%) | 5 (1.74%) | 165 (57.29%) | 0.91 | 0.84 |
| bet | 270 | 224 (82.96%) | 12 (4.44%) | 34 (12.59%) | 0.77 | 0.78 |
| in hand | 225 | 107 (47.56%) | 14 (6.22%) | 104 (46.22%) | 0.78 | 0.75 |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| hero suit | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 3 (20.00%) | 12 (80.00%) | - | 0.85 |
| acting seat | 40 | 21 (52.50%) | 1 (2.50%) | 18 (45.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1489 | 731 (49.09%) | 35 (2.35%) | 723 (48.56%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.892 / 2.254 / 2.361 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.194 / 0.254 / 0.265 |
| residual | 0.178 / 0.180 / 0.180 |
| sharpness | 223.531 / 329.187 / 333.303 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 733 worse, 3 better, 752 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 170 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 118 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 258 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 731 | 0 | 0 | 0 | 2 | 10 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1056.6 / 2004.1 / 2335.9 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 101.1 / 260.5 / 320.5 | 48 |
| camera path: tone | 7.3 / 22.2 / 28.6 | 48 |
| camera path: warp | 5.5 / 17.3 / 19.4 | 48 |
| reader: cards | 154.7 / 719.5 / 1631.2 | 48 |
| reader: layout | 1208.2 / 6884.5 / 7480.2 | 48 |
| reader: ocr | 2336.4 / 4283.7 / 6838.7 | 48 |
| read (whole, confirmations included) | 4533.6 / 10532.0 / 10739.7 | 48 |
| end to end (acquire + read) | 5466.2 / 11416.1 / 11882.7 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7372.2 / 16194.7 / 18127.3.
Whole run (both reads of every picture, stability reads): CPU 456.5 s (9511 ms per picture), wall 327.3 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_0.png: read None, true 21.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 4', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess J', true '2'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308124; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 66 (22.92%) | 0 (0.00%) | 222 (77.08%) | - | - |
| stack | 288 | 20 (6.94%) | 1 (0.35%) | 267 (92.71%) | 0.92 | 0.92 |
| bet | 270 | 215 (79.63%) | 1 (0.37%) | 54 (20.00%) | 0.75 | 0.77 |
| in hand | 225 | 5 (2.22%) | 0 (0.00%) | 220 (97.78%) | 0.77 | - |
| position | 270 | 5 (1.85%) | 2 (0.74%) | 263 (97.41%) | 0.80 | 0.81 |
| hero rank | 30 | 6 (20.00%) | 0 (0.00%) | 24 (80.00%) | 1.00 | - |
| hero suit | 30 | 6 (20.00%) | 0 (0.00%) | 24 (80.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 1488 | 350 (23.52%) | 4 (0.27%) | 1134 (76.21%) |  |  |
| button (the button seat's position, counted above) | 45 | 2 (4.44%) | 0 (0.00%) | 43 (95.56%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.014 / 6.358 / 6.837 |
| glare | 0.000 / 0.738 / 0.813 |
| exposure | 0.183 / 0.746 / 0.792 |
| residual | 0.067 / 0.068 / 0.068 |
| sharpness | 77.237 / 197.969 / 244.000 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 1112 worse, 1 better, 375 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 222 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 268 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 54 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 220 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 253 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 16 | 0 | 0 | 0 | 5 | 3 | 0 |
| hero suit | 16 | 0 | 0 | 0 | 5 | 3 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 38 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1108 | 0 | 0 | 0 | 10 | 6 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1020.4 / 1945.3 / 2781.5 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 95.1 / 197.7 / 236.6 | 48 |
| camera path: tone | 8.0 / 16.1 / 26.9 | 48 |
| camera path: warp | 5.7 / 11.0 / 23.5 | 48 |
| reader: cards | 27.4 / 510.4 / 942.8 | 48 |
| reader: layout | 619.9 / 1480.8 / 1842.6 | 48 |
| reader: ocr | 1284.2 / 2087.8 / 3026.9 | 48 |
| read (whole, confirmations included) | 2168.8 / 3354.3 / 3734.7 | 48 |
| end to end (acquire + read) | 3185.8 / 4802.1 / 4872.0 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3858.7 / 5640.6 / 6601.9.
Whole run (both reads of every picture, stability reads): CPU 192.2 s (4005 ms per picture), wall 164.4 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_0.png: read None, true 21.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '2'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess K', true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 4', true '2'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess d', true 'h'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 6.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 6.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 6.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308124; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| stack | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| bet | 270 | 216 (80.00%) | 0 (0.00%) | 54 (20.00%) | - | - |
| in hand | 225 | 0 (0.00%) | 0 (0.00%) | 225 (100.00%) | - | - |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| hero suit | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 1488 | 243 (16.33%) | 0 (0.00%) | 1245 (83.67%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Pictures refused by the channel: 48/48 (blurred 42, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.014 / 6.358 / 6.837 |
| glare | 0.000 / 0.738 / 0.813 |
| exposure | 0.183 / 0.746 / 0.792 |
| residual | 0.067 / 0.068 / 0.068 |
| sharpness | 77.237 / 197.969 / 244.000 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 269 (99.63%) | 1 (0.37%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1488 | 1462 (98.25%) | 1 (0.07%) | 25 (1.68%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 41/48 (85.42%)

Paired, field by field against the read as drawn: 1219 worse, 1 better, 268 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 53 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 225 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 258 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 38 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1219 | 0 | 0 | 0 | 12 | 0 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1000.3 / 1677.7 / 3181.9 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 104.3 / 225.3 / 252.6 | 48 |
| camera path: tone | 9.7 / 22.4 / 25.2 | 48 |
| camera path: warp | 6.8 / 13.0 / 17.1 | 48 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 666.1 / 1228.2 / 1478.0.
Whole run (both reads of every picture, stability reads): CPU 35.7 s (743 ms per picture), wall 55.7 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2880 | 2039 (70.80%) | 0 (0.00%) | 841 (29.20%) | - | - |
| stack | 2880 | 1758 (61.04%) | 18 (0.62%) | 1104 (38.33%) | 0.92 | 0.84 |
| bet | 2700 | 2397 (88.78%) | 82 (3.04%) | 221 (8.19%) | 0.80 | 0.78 |
| in hand | 2250 | 1387 (61.64%) | 63 (2.80%) | 800 (35.56%) | 0.78 | 0.75 |
| position | 2700 | 972 (36.00%) | 17 (0.63%) | 1711 (63.37%) | 0.83 | 0.82 |
| hero rank | 300 | 181 (60.33%) | 0 (0.00%) | 119 (39.67%) | 1.00 | - |
| hero suit | 300 | 181 (60.33%) | 0 (0.00%) | 119 (39.67%) | 1.00 | - |
| board count | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 150 | 55 (36.67%) | 14 (9.33%) | 81 (54.00%) | 0.85 | 0.85 |
| acting seat | 401 | 228 (56.86%) | 11 (2.74%) | 162 (40.40%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.87 | - |
| hero to act | 150 | 144 (96.00%) | 0 (0.00%) | 6 (4.00%) | 0.92 | - |
| **all fields** | 14891 | 9516 (63.90%) | 205 (1.38%) | 5170 (34.72%) |  |  |
| button (the button seat's position, counted above) | 450 | 167 (37.11%) | 0 (0.00%) | 283 (62.89%) |  |  |

Complete game states (every field correct): 125/480 (26.04%)
