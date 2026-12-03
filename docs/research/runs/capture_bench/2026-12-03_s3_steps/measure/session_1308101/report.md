# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wireframe, tags, portrait
- hands per layout: 1
- seed: 1308101
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308101; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 313 (96.60%) | 0 (0.00%) | 11 (3.40%) | - | - |
| stack | 324 | 309 (95.37%) | 0 (0.00%) | 15 (4.63%) | 0.92 | - |
| bet | 306 | 299 (97.71%) | 0 (0.00%) | 7 (2.29%) | 0.81 | - |
| in hand | 255 | 186 (72.94%) | 28 (10.98%) | 41 (16.08%) | 0.80 | 0.75 |
| position | 306 | 256 (83.66%) | 13 (4.25%) | 37 (12.09%) | 0.83 | 0.80 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 11 (73.33%) | 0 (0.00%) | 4 (26.67%) | 0.90 | - |
| acting seat | 45 | 37 (82.22%) | 0 (0.00%) | 8 (17.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1492 (89.45%) | 41 (2.46%) | 135 (8.09%) |  |  |
| button (the button seat's position, counted above) | 51 | 45 (88.24%) | 0 (0.00%) | 6 (11.76%) |  |  |

Complete game states (every field correct): 22/54 (40.74%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 152 worse, 0 better, 1516 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 69 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 38 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 152 | 0 | 0 | 0 | 0 | 12 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 907.4 / 1421.5 / 1925.5 | 54 |
| reader: cards | 176.7 / 720.1 / 1058.3 | 54 |
| reader: layout | 365.0 / 865.0 / 946.0 | 54 |
| reader: ocr | 2670.7 / 4006.5 / 4593.0 | 54 |
| read (whole, confirmations included) | 3383.1 / 4974.8 / 5420.6 | 54 |
| end to end (acquire + read) | 4191.2 / 6106.4 / 6403.6 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5488.2 / 9222.2 / 9634.3.
Whole run (both reads of every picture, stability reads): CPU 550.8 s (10199 ms per picture), wall 379.1 s, peak memory of the process so far 736 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308101; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 327 | 319 (97.55%) | 3 (0.92%) | 5 (1.53%) | - | - |
| stack | 324 | 306 (94.44%) | 0 (0.00%) | 18 (5.56%) | 0.92 | - |
| bet | 306 | 296 (96.73%) | 5 (1.63%) | 5 (1.63%) | 0.82 | 0.85 |
| in hand | 255 | 225 (88.24%) | 25 (9.80%) | 5 (1.96%) | 0.79 | 0.75 |
| position | 306 | 277 (90.52%) | 8 (2.61%) | 21 (6.86%) | 0.83 | 0.83 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 1 (6.67%) | 4 (26.67%) | 0.87 | 0.85 |
| acting seat | 46 | 42 (91.30%) | 2 (4.35%) | 2 (4.35%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1672 | 1556 (93.06%) | 44 (2.63%) | 72 (4.31%) |  |  |
| button (the button seat's position, counted above) | 51 | 48 (94.12%) | 0 (0.00%) | 3 (5.88%) |  |  |

Complete game states (every field correct): 26/54 (48.15%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.115 / 1.388 / 1.495 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.159 / 0.163 / 0.168 |
| residual | 0.063 / 0.066 / 0.066 |
| sharpness | 335.934 / 420.253 / 434.583 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 94 worse, 6 better, 1568 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 3 | 0 | 0 | 0 | 0 | 0 |
| stack | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 23 | 0 | 0 | 0 | 0 | 0 | 6 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 94 | 3 | 0 | 0 | 0 | 12 | 7 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 858.2 / 1651.5 / 2076.4 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 93.3 / 268.6 / 350.6 | 54 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 54 |
| camera path: warp | 6.2 / 18.0 / 23.0 | 54 |
| reader: cards | 113.5 / 266.9 / 397.6 | 54 |
| reader: layout | 383.5 / 1058.0 / 1222.7 | 54 |
| reader: ocr | 2321.0 / 4615.3 / 5206.0 | 54 |
| read (whole, confirmations included) | 2882.2 / 5873.7 / 8640.4 | 54 |
| end to end (acquire + read) | 3834.0 / 6860.1 / 9775.4 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5005.8 / 8880.0 / 13178.3.
Whole run (both reads of every picture, stability reads): CPU 315.9 s (5850 ms per picture), wall 230.9 s, peak memory of the process so far 785 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read 4, true 5
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 4, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'HJ', true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_0.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_1.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_2.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308101; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 330 | 316 (95.76%) | 6 (1.82%) | 8 (2.42%) | - | - |
| stack | 324 | 303 (93.52%) | 2 (0.62%) | 19 (5.86%) | 0.92 | 0.92 |
| bet | 306 | 301 (98.37%) | 2 (0.65%) | 3 (0.98%) | 0.82 | 0.75 |
| in hand | 255 | 222 (87.06%) | 22 (8.63%) | 11 (4.31%) | 0.79 | 0.75 |
| position | 306 | 254 (83.01%) | 27 (8.82%) | 25 (8.17%) | 0.83 | 0.83 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 11 (73.33%) | 1 (6.67%) | 3 (20.00%) | 0.87 | 0.85 |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1674 | 1532 (91.52%) | 60 (3.58%) | 82 (4.90%) |  |  |
| button (the button seat's position, counted above) | 51 | 48 (94.12%) | 0 (0.00%) | 3 (5.88%) |  |  |

Complete game states (every field correct): 29/54 (53.70%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.135 / 1.447 / 1.551 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.159 / 0.163 / 0.168 |
| residual | 0.063 / 0.066 / 0.066 |
| sharpness | 451.174 / 548.180 / 564.945 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 112 worse, 0 better, 1556 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 6 | 0 | 0 | 0 | 0 | 0 |
| stack | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 40 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 112 | 6 | 0 | 0 | 0 | 12 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 877.3 / 1640.2 / 2064.8 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 97.8 / 258.5 / 300.2 | 54 |
| camera path: tone | 10.7 / 36.3 / 51.6 | 54 |
| camera path: warp | 7.9 / 18.8 / 27.0 | 54 |
| reader: cards | 144.6 / 402.4 / 572.2 | 54 |
| reader: layout | 422.7 / 898.1 / 1218.5 | 54 |
| reader: ocr | 2132.7 / 4503.0 / 4972.6 | 54 |
| read (whole, confirmations included) | 2833.0 / 5269.1 / 6432.4 | 54 |
| end to end (acquire + read) | 3855.7 / 6660.4 / 7572.5 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4814.1 / 8691.5 / 9511.8.
Whole run (both reads of every picture, stability reads): CPU 291.8 s (5404 ms per picture), wall 222.7 s, peak memory of the process so far 785 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read 'BB', true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_0.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_1.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_2.png: read 'Pot Amt.', true None
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308101; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 330 | 316 (95.76%) | 6 (1.82%) | 8 (2.42%) | - | - |
| stack | 324 | 303 (93.52%) | 2 (0.62%) | 19 (5.86%) | 0.92 | 0.92 |
| bet | 306 | 301 (98.37%) | 2 (0.65%) | 3 (0.98%) | 0.82 | 0.75 |
| in hand | 255 | 222 (87.06%) | 22 (8.63%) | 11 (4.31%) | 0.79 | 0.75 |
| position | 306 | 254 (83.01%) | 27 (8.82%) | 25 (8.17%) | 0.83 | 0.83 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 11 (73.33%) | 1 (6.67%) | 3 (20.00%) | 0.87 | 0.85 |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1674 | 1532 (91.52%) | 60 (3.58%) | 82 (4.90%) |  |  |
| button (the button seat's position, counted above) | 51 | 48 (94.12%) | 0 (0.00%) | 3 (5.88%) |  |  |

Complete game states (every field correct): 29/54 (53.70%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.135 / 1.447 / 1.551 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.159 / 0.163 / 0.168 |
| residual | 0.063 / 0.066 / 0.066 |
| sharpness | 451.174 / 548.180 / 564.945 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 112 worse, 0 better, 1556 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 6 | 0 | 0 | 0 | 0 | 0 |
| stack | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 40 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 112 | 6 | 0 | 0 | 0 | 12 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 792.7 / 1413.2 / 1997.3 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 86.0 / 212.3 / 265.9 | 54 |
| camera path: tone | 12.1 / 26.6 / 32.5 | 54 |
| camera path: warp | 7.0 / 18.4 / 20.8 | 54 |
| reader: cards | 115.2 / 273.1 / 340.4 | 54 |
| reader: layout | 448.8 / 935.2 / 1047.2 | 54 |
| reader: ocr | 2038.5 / 4590.5 / 5488.5 | 54 |
| read (whole, confirmations included) | 2708.2 / 5436.9 / 6262.7 | 54 |
| end to end (acquire + read) | 3490.7 / 6482.4 / 7754.1 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4864.5 / 9200.5 / 9787.8.
Whole run (both reads of every picture, stability reads): CPU 294.8 s (5460 ms per picture), wall 210.9 s, peak memory of the process so far 862 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read 'BB', true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-nominal/seat_layout_0.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal/seat_layout_1.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal/seat_layout_2.png: read 'Pot Amt.', true None
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308101; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 237 (73.15%) | 0 (0.00%) | 87 (26.85%) | - | - |
| stack | 324 | 195 (60.19%) | 8 (2.47%) | 121 (37.35%) | 0.92 | 0.92 |
| bet | 306 | 283 (92.48%) | 1 (0.33%) | 22 (7.19%) | 0.80 | 0.78 |
| in hand | 255 | 152 (59.61%) | 18 (7.06%) | 85 (33.33%) | 0.80 | 0.75 |
| position | 306 | 81 (26.47%) | 2 (0.65%) | 223 (72.88%) | 0.83 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.88 | - |
| acting seat | 45 | 29 (64.44%) | 0 (0.00%) | 16 (35.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1668 | 1064 (63.79%) | 29 (1.74%) | 575 (34.47%) |  |  |
| button (the button seat's position, counted above) | 51 | 14 (27.45%) | 0 (0.00%) | 37 (72.55%) |  |  |

Complete game states (every field correct): 9/54 (16.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 580 worse, 0 better, 1088 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 87 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 129 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 103 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 213 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 576 | 0 | 0 | 0 | 0 | 16 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 845.2 / 1577.0 / 2077.2 | 54 |
| reader: cards | 507.1 / 1907.3 / 2398.8 | 54 |
| reader: layout | 284.0 / 543.0 / 636.4 | 54 |
| reader: ocr | 2627.6 / 4964.4 / 5795.7 | 54 |
| read (whole, confirmations included) | 3531.6 / 6370.2 / 6963.6 | 54 |
| end to end (acquire + read) | 4459.3 / 7011.0 / 7960.3 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6404.3 / 10191.3 / 10988.1.
Whole run (both reads of every picture, stability reads): CPU 362.4 s (6711 ms per picture), wall 257.6 s, peak memory of the process so far 862 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 193.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308101; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 238 (73.46%) | 0 (0.00%) | 86 (26.54%) | - | - |
| stack | 324 | 206 (63.58%) | 2 (0.62%) | 116 (35.80%) | 0.92 | 0.92 |
| bet | 306 | 291 (95.10%) | 0 (0.00%) | 15 (4.90%) | 0.79 | - |
| in hand | 255 | 153 (60.00%) | 19 (7.45%) | 83 (32.55%) | 0.80 | 0.75 |
| position | 306 | 168 (54.90%) | 0 (0.00%) | 138 (45.10%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.88 | - |
| acting seat | 45 | 30 (66.67%) | 0 (0.00%) | 15 (33.33%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| **all fields** | 1668 | 1176 (70.50%) | 21 (1.26%) | 471 (28.24%) |  |  |
| button (the button seat's position, counted above) | 51 | 28 (54.90%) | 0 (0.00%) | 23 (45.10%) |  |  |

Complete game states (every field correct): 13/54 (24.07%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.756 / 2.493 / 2.697 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.192 / 0.202 / 0.205 |
| residual | 0.167 / 0.171 / 0.171 |
| sharpness | 110.089 / 201.512 / 215.205 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 468 worse, 0 better, 1200 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 86 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 118 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 102 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 468 | 0 | 0 | 0 | 0 | 12 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1013.1 / 1989.4 / 2988.0 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 108.1 / 392.6 / 429.8 | 54 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 54 |
| camera path: warp | 10.3 / 23.0 / 27.1 | 54 |
| reader: cards | 103.0 / 442.5 / 982.6 | 54 |
| reader: layout | 361.5 / 817.7 / 879.2 | 54 |
| reader: ocr | 2311.3 / 4551.5 / 5822.0 | 54 |
| read (whole, confirmations included) | 2933.6 / 5229.3 / 6799.9 | 54 |
| end to end (acquire + read) | 4158.8 / 6545.8 / 8303.8 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5393.3 / 8162.9 / 9387.2.
Whole run (both reads of every picture, stability reads): CPU 308.7 s (5717 ms per picture), wall 232.9 s, peak memory of the process so far 905 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 'c'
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
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 193.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 193.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_geom/to_call_capture_0.png: read None, true 6.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308101; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 327 | 185 (56.57%) | 3 (0.92%) | 139 (42.51%) | - | - |
| stack | 324 | 147 (45.37%) | 3 (0.93%) | 174 (53.70%) | 0.91 | 0.87 |
| bet | 306 | 269 (87.91%) | 10 (3.27%) | 27 (8.82%) | 0.83 | 0.77 |
| in hand | 255 | 110 (43.14%) | 13 (5.10%) | 132 (51.76%) | 0.80 | 0.75 |
| position | 306 | 52 (16.99%) | 2 (0.65%) | 252 (82.35%) | 0.83 | 0.83 |
| hero rank | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | 1.00 | - |
| hero suit | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 9 (60.00%) | 1 (6.67%) | 5 (33.33%) | 0.89 | 0.84 |
| acting seat | 45 | 27 (60.00%) | 0 (0.00%) | 18 (40.00%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| **all fields** | 1671 | 869 (52.00%) | 32 (1.92%) | 770 (46.08%) |  |  |
| button (the button seat's position, counted above) | 51 | 11 (21.57%) | 0 (0.00%) | 40 (78.43%) |  |  |

Complete game states (every field correct): 0/54 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.414 / 1.767 / 1.936 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.192 / 0.202 / 0.205 |
| residual | 0.167 / 0.171 / 0.171 |
| sharpness | 270.698 / 420.765 / 449.134 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 775 worse, 0 better, 893 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 139 | 3 | 0 | 0 | 0 | 0 | 0 |
| stack | 177 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 145 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 242 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 765 | 3 | 0 | 0 | 0 | 22 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1199.6 / 2196.9 / 2976.4 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 130.1 / 430.4 / 540.8 | 54 |
| camera path: tone | 11.9 / 44.8 / 51.7 | 54 |
| camera path: warp | 10.1 / 21.4 / 22.5 | 54 |
| reader: cards | 118.4 / 346.8 / 508.0 | 54 |
| reader: layout | 458.0 / 1122.0 / 1331.7 | 54 |
| reader: ocr | 3075.7 / 5290.9 / 6343.9 | 54 |
| read (whole, confirmations included) | 3726.4 / 6024.0 / 6867.0 | 54 |
| end to end (acquire + read) | 5159.7 / 6752.4 / 8227.0 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6658.8 / 8868.5 / 10501.2.
Whole run (both reads of every picture, stability reads): CPU 359.6 s (6659 ms per picture), wall 288.5 s, peak memory of the process so far 905 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read 1.0, true 10.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read 'Os22', true None
- seat | layout: examples/camera_phone-hard_tone/seat_layout_1.png: read '', true None
- seat | layout: examples/camera_phone-hard_tone/seat_layout_2.png: read '', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 198.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 6.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308101; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 327 | 185 (56.57%) | 3 (0.92%) | 139 (42.51%) | - | - |
| stack | 324 | 147 (45.37%) | 3 (0.93%) | 174 (53.70%) | 0.91 | 0.87 |
| bet | 306 | 269 (87.91%) | 10 (3.27%) | 27 (8.82%) | 0.83 | 0.77 |
| in hand | 255 | 110 (43.14%) | 13 (5.10%) | 132 (51.76%) | 0.80 | 0.75 |
| position | 306 | 52 (16.99%) | 2 (0.65%) | 252 (82.35%) | 0.83 | 0.83 |
| hero rank | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | 1.00 | - |
| hero suit | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 9 (60.00%) | 1 (6.67%) | 5 (33.33%) | 0.89 | 0.84 |
| acting seat | 45 | 27 (60.00%) | 0 (0.00%) | 18 (40.00%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| **all fields** | 1671 | 869 (52.00%) | 32 (1.92%) | 770 (46.08%) |  |  |
| button (the button seat's position, counted above) | 51 | 11 (21.57%) | 0 (0.00%) | 40 (78.43%) |  |  |

Complete game states (every field correct): 0/54 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.414 / 1.767 / 1.936 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.192 / 0.202 / 0.205 |
| residual | 0.167 / 0.171 / 0.171 |
| sharpness | 270.698 / 420.765 / 449.134 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 775 worse, 0 better, 893 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 139 | 3 | 0 | 0 | 0 | 0 | 0 |
| stack | 177 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 145 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 242 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 765 | 3 | 0 | 0 | 0 | 22 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1114.3 / 2137.0 / 2388.3 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 114.3 / 501.5 / 552.3 | 54 |
| camera path: tone | 11.2 / 39.7 / 53.3 | 54 |
| camera path: warp | 9.4 / 28.1 / 29.6 | 54 |
| reader: cards | 111.6 / 359.7 / 445.5 | 54 |
| reader: layout | 560.1 / 1218.5 / 1618.4 | 54 |
| reader: ocr | 2659.0 / 4831.8 / 7842.8 | 54 |
| read (whole, confirmations included) | 3569.8 / 5972.5 / 9163.6 | 54 |
| end to end (acquire + read) | 4725.8 / 7087.1 / 10738.6 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6402.7 / 9064.5 / 11907.1.
Whole run (both reads of every picture, stability reads): CPU 357.4 s (6619 ms per picture), wall 275.2 s, peak memory of the process so far 905 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read 1.0, true 10.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read 'Os22', true None
- seat | layout: examples/camera_phone-hard/seat_layout_1.png: read '', true None
- seat | layout: examples/camera_phone-hard/seat_layout_2.png: read '', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 198.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 6.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308101; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 82 (25.31%) | 0 (0.00%) | 242 (74.69%) | - | - |
| stack | 324 | 37 (11.42%) | 0 (0.00%) | 287 (88.58%) | 0.92 | - |
| bet | 306 | 256 (83.66%) | 1 (0.33%) | 49 (16.01%) | 0.80 | 0.75 |
| in hand | 255 | 21 (8.24%) | 2 (0.78%) | 232 (90.98%) | 0.79 | 0.75 |
| position | 306 | 4 (1.31%) | 0 (0.00%) | 302 (98.69%) | 0.83 | - |
| hero rank | 30 | 6 (20.00%) | 0 (0.00%) | 24 (80.00%) | 1.00 | - |
| hero suit | 30 | 6 (20.00%) | 0 (0.00%) | 24 (80.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 45 | 2 (4.44%) | 0 (0.00%) | 43 (95.56%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 1668 | 441 (26.44%) | 3 (0.18%) | 1224 (73.38%) |  |  |
| button (the button seat's position, counted above) | 51 | 1 (1.96%) | 0 (0.00%) | 50 (98.04%) |  |  |

Complete game states (every field correct): 0/54 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.266 / 7.630 / 9.287 |
| glare | 0.000 / 0.683 / 0.700 |
| exposure | 0.183 / 0.728 / 0.737 |
| residual | 0.066 / 0.068 / 0.068 |
| sharpness | 83.664 / 175.839 / 187.013 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 1203 worse, 0 better, 465 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 242 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 287 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 290 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 15 | 0 | 0 | 0 | 3 | 6 | 0 |
| hero suit | 15 | 0 | 0 | 0 | 3 | 6 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 43 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1197 | 0 | 0 | 0 | 6 | 12 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1013.5 / 2121.1 / 2804.7 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 92.2 / 268.7 / 337.4 | 54 |
| camera path: tone | 10.8 / 38.0 / 49.0 | 54 |
| camera path: warp | 8.1 / 19.0 / 21.6 | 54 |
| reader: cards | 50.1 / 414.8 / 681.6 | 54 |
| reader: layout | 420.8 / 997.9 / 1079.9 | 54 |
| reader: ocr | 1302.2 / 3179.5 / 4223.7 | 54 |
| read (whole, confirmations included) | 1940.3 / 4025.9 / 5292.5 | 54 |
| end to end (acquire + read) | 3259.7 / 5139.2 / 6264.7 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3563.2 / 6514.1 / 8455.0.
Whole run (both reads of every picture, stability reads): CPU 212.2 s (3929 ms per picture), wall 186.0 s, peak memory of the process so far 905 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '3'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '3'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '3'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '3'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 7', true 'T'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess K', true 'T'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 7', true 'T'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'c'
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

## Channel: camera:bad (camera_sim profile bad, rig seed 1308101; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 0 (0.00%) | 0 (0.00%) | 324 (100.00%) | - | - |
| stack | 324 | 0 (0.00%) | 0 (0.00%) | 324 (100.00%) | - | - |
| bet | 306 | 255 (83.33%) | 0 (0.00%) | 51 (16.67%) | - | - |
| in hand | 255 | 0 (0.00%) | 0 (0.00%) | 255 (100.00%) | - | - |
| position | 306 | 0 (0.00%) | 0 (0.00%) | 306 (100.00%) | - | - |
| hero rank | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| hero suit | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 1668 | 282 (16.91%) | 0 (0.00%) | 1386 (83.09%) |  |  |
| button (the button seat's position, counted above) | 51 | 0 (0.00%) | 0 (0.00%) | 51 (100.00%) |  |  |

Complete game states (every field correct): 0/54 (0.00%)

Pictures refused by the channel: 54/54 (blurred 39, glare 15). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.266 / 7.630 / 9.287 |
| glare | 0.000 / 0.683 / 0.700 |
| exposure | 0.183 / 0.728 / 0.737 |
| residual | 0.066 / 0.068 / 0.068 |
| sharpness | 83.664 / 175.839 / 187.013 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 294 (96.08%) | 0 (0.00%) | 12 (3.92%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1668 | 1644 (98.56%) | 0 (0.00%) | 24 (1.44%) |  |  |
| button (the button seat's position, counted above) | 51 | 49 (96.08%) | 0 (0.00%) | 2 (3.92%) |  |  |

Complete game states (every field correct): 49/54 (90.74%)

Paired, field by field against the read as drawn: 1362 worse, 0 better, 306 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 324 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 255 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 294 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1362 | 0 | 0 | 0 | 12 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1040.4 / 1947.2 / 2410.4 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 102.0 / 365.3 / 482.5 | 54 |
| camera path: tone | 12.7 / 34.8 / 67.8 | 54 |
| camera path: warp | 7.2 / 21.5 / 27.0 | 54 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 646.0 / 986.6 / 1383.6.
Whole run (both reads of every picture, stability reads): CPU 38.5 s (712 ms per picture), wall 62.6 s, peak memory of the process so far 905 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3261 | 2191 (67.19%) | 21 (0.64%) | 1049 (32.17%) | - | - |
| stack | 3240 | 1953 (60.28%) | 20 (0.62%) | 1267 (39.10%) | 0.92 | 0.90 |
| bet | 3060 | 2820 (92.16%) | 31 (1.01%) | 209 (6.83%) | 0.81 | 0.78 |
| in hand | 2550 | 1401 (54.94%) | 162 (6.35%) | 987 (38.71%) | 0.79 | 0.75 |
| position | 3060 | 1398 (45.69%) | 81 (2.65%) | 1581 (51.67%) | 0.83 | 0.82 |
| hero rank | 300 | 186 (62.00%) | 0 (0.00%) | 114 (38.00%) | 1.00 | - |
| hero suit | 300 | 186 (62.00%) | 0 (0.00%) | 114 (38.00%) | 1.00 | - |
| board count | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 150 | 81 (54.00%) | 5 (3.33%) | 64 (42.67%) | 0.88 | 0.85 |
| acting seat | 451 | 282 (62.53%) | 2 (0.44%) | 167 (37.03%) | - | - |
| to call | 30 | 21 (70.00%) | 0 (0.00%) | 9 (30.00%) | 0.89 | - |
| hero to act | 150 | 144 (96.00%) | 0 (0.00%) | 6 (4.00%) | 0.92 | - |
| **all fields** | 16702 | 10813 (64.74%) | 322 (1.93%) | 5567 (33.33%) |  |  |
| button (the button seat's position, counted above) | 510 | 254 (49.80%) | 0 (0.00%) | 256 (50.20%) |  |  |

Complete game states (every field correct): 128/540 (23.70%)
