# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: portrait, wireframe, tags
- hands per layout: 1
- seed: 1308121
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308121; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 319 | 316 (99.06%) | 1 (0.31%) | 2 (0.63%) | - | - |
| stack | 318 | 304 (95.60%) | 0 (0.00%) | 14 (4.40%) | 0.92 | - |
| bet | 300 | 289 (96.33%) | 2 (0.67%) | 9 (3.00%) | 0.83 | 0.85 |
| in hand | 250 | 210 (84.00%) | 33 (13.20%) | 7 (2.80%) | 0.78 | 0.75 |
| position | 300 | 262 (87.33%) | 0 (0.00%) | 38 (12.67%) | 0.83 | - |
| hero rank | 76 | 65 (85.53%) | 0 (0.00%) | 11 (14.47%) | 1.00 | - |
| hero suit | 76 | 65 (85.53%) | 0 (0.00%) | 11 (14.47%) | 1.00 | - |
| board rank | 92 | 71 (77.17%) | 6 (6.52%) | 15 (16.30%) | 1.00 | 1.00 |
| board suit | 92 | 77 (83.70%) | 0 (0.00%) | 15 (16.30%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 29 (76.32%) | 1 (2.63%) | 8 (21.05%) | 0.88 | 0.85 |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1987 | 1813 (91.24%) | 43 (2.16%) | 131 (6.59%) |  |  |
| button (the button seat's position, counted above) | 50 | 44 (88.00%) | 0 (0.00%) | 6 (12.00%) |  |  |

Complete game states (every field correct): 22/53 (41.51%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 129 worse, 0 better, 1857 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 26 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| board rank | 6 | 0 | 0 | 0 | 0 | 15 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 15 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 107 | 1 | 0 | 0 | 0 | 52 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 847.6 / 2111.4 / 2657.2 | 53 |
| reader: cards | 148.8 / 373.0 / 573.4 | 53 |
| reader: layout | 449.5 / 872.0 / 1039.6 | 53 |
| reader: ocr | 2386.9 / 6945.1 / 9240.4 | 53 |
| read (whole, confirmations included) | 2972.9 / 9619.4 / 11787.5 | 53 |
| end to end (acquire + read) | 4310.6 / 10271.9 / 12868.5 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5465.3 / 13983.8 / 18212.4.
Whole run (both reads of every picture, stability reads): CPU 630.7 s (11899 ms per picture), wall 421.2 s, peak memory of the process so far 703 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 5.0
- board rank | capture: examples/camera_phone-nominal_raw/board_rank_capture_0.png: read '8', true '2'
- board rank | capture: examples/camera_phone-nominal_raw/board_rank_capture_1.png: read '8', true '2'
- board rank | capture: examples/camera_phone-nominal_raw/board_rank_capture_2.png: read '8', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_0.png: read 'guess 9', true '9'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_2.png: read 'guess 4', true '8'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_2.png: read 'guess c', true 'c'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess A', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 15.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 15.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-nominal_raw/seat_layout_0.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 195.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308121; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 322 | 310 (96.27%) | 4 (1.24%) | 8 (2.48%) | - | - |
| stack | 318 | 294 (92.45%) | 0 (0.00%) | 24 (7.55%) | 0.92 | - |
| bet | 300 | 287 (95.67%) | 2 (0.67%) | 11 (3.67%) | 0.82 | 0.85 |
| in hand | 250 | 219 (87.60%) | 24 (9.60%) | 7 (2.80%) | 0.78 | 0.75 |
| position | 300 | 258 (86.00%) | 3 (1.00%) | 39 (13.00%) | 0.83 | 0.83 |
| hero rank | 76 | 68 (89.47%) | 0 (0.00%) | 8 (10.53%) | 1.00 | - |
| hero suit | 76 | 68 (89.47%) | 0 (0.00%) | 8 (10.53%) | 1.00 | - |
| board rank | 92 | 76 (82.61%) | 0 (0.00%) | 16 (17.39%) | 1.00 | - |
| board suit | 92 | 76 (82.61%) | 0 (0.00%) | 16 (17.39%) | 1.00 | - |
| board count | 38 | 36 (94.74%) | 2 (5.26%) | 0 (0.00%) | - | - |
| pot | 38 | 19 (50.00%) | 1 (2.63%) | 18 (47.37%) | 0.89 | 0.85 |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1990 | 1799 (90.40%) | 36 (1.81%) | 155 (7.79%) |  |  |
| button (the button seat's position, counted above) | 50 | 44 (88.00%) | 0 (0.00%) | 6 (12.00%) |  |  |

Complete game states (every field correct): 17/53 (32.08%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.123 / 1.480 / 1.518 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.188 / 0.192 |
| residual | 0.066 / 0.069 / 0.069 |
| sharpness | 361.509 / 441.785 / 526.182 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 143 worse, 0 better, 1843 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 4 | 0 | 0 | 0 | 0 | 0 |
| stack | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 30 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| board rank | 3 | 0 | 0 | 0 | 3 | 10 | 0 |
| board suit | 3 | 0 | 0 | 0 | 3 | 10 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 131 | 4 | 0 | 0 | 6 | 36 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1076.9 / 2154.7 / 2468.7 | 53 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 53 |
| camera path: quality | 129.7 / 317.2 / 364.9 | 53 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 53 |
| camera path: warp | 6.5 / 22.2 / 28.2 | 53 |
| reader: cards | 126.9 / 396.0 / 775.2 | 53 |
| reader: layout | 508.2 / 1196.4 / 1412.6 | 53 |
| reader: ocr | 2733.2 / 6252.8 / 8744.2 | 53 |
| read (whole, confirmations included) | 3510.8 / 7924.9 / 10318.7 | 53 |
| end to end (acquire + read) | 4699.2 / 9060.7 / 11941.0 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5878.4 / 12694.2 / 17608.0.
Whole run (both reads of every picture, stability reads): CPU 384.2 s (7250 ms per picture), wall 282.3 s, peak memory of the process so far 754 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-nominal_geom/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-nominal_geom/board_count_capture_1.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_2.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-nominal_geom/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-nominal_geom/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_phone-nominal_geom/board_rank_card_2.png: read None, true '8'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_0.png: read 'guess 9', true '9'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_2.png: read 'guess 4', true '8'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-nominal_geom/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-nominal_geom/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-nominal_geom/board_suit_card_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_2.png: read 'guess c', true 'c'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess A', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_0.png: read 'Pot Amt.', true None
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_1.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_2.png: read 'Pot Amt.', true None
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 195.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 195.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308121; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 321 | 301 (93.77%) | 3 (0.93%) | 17 (5.30%) | - | - |
| stack | 318 | 292 (91.82%) | 3 (0.94%) | 23 (7.23%) | 0.92 | 0.92 |
| bet | 300 | 284 (94.67%) | 4 (1.33%) | 12 (4.00%) | 0.82 | 0.82 |
| in hand | 250 | 221 (88.40%) | 13 (5.20%) | 16 (6.40%) | 0.78 | 0.75 |
| position | 300 | 250 (83.33%) | 5 (1.67%) | 45 (15.00%) | 0.83 | 0.83 |
| hero rank | 76 | 68 (89.47%) | 0 (0.00%) | 8 (10.53%) | 1.00 | - |
| hero suit | 76 | 68 (89.47%) | 0 (0.00%) | 8 (10.53%) | 1.00 | - |
| board rank | 92 | 48 (52.17%) | 15 (16.30%) | 29 (31.52%) | 1.00 | 1.00 |
| board suit | 92 | 48 (52.17%) | 15 (16.30%) | 29 (31.52%) | 1.00 | 1.00 |
| board count | 38 | 33 (86.84%) | 5 (13.16%) | 0 (0.00%) | - | - |
| pot | 38 | 19 (50.00%) | 0 (0.00%) | 19 (50.00%) | 0.89 | - |
| acting seat | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1989 | 1718 (86.38%) | 63 (3.17%) | 208 (10.46%) |  |  |
| button (the button seat's position, counted above) | 50 | 44 (88.00%) | 0 (0.00%) | 6 (12.00%) |  |  |

Complete game states (every field correct): 24/53 (45.28%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.169 / 1.576 / 1.604 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.188 / 0.192 |
| residual | 0.066 / 0.069 / 0.069 |
| sharpness | 395.258 / 473.990 / 558.704 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 224 worse, 0 better, 1762 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 17 | 3 | 0 | 0 | 0 | 0 | 0 |
| stack | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 38 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| board rank | 26 | 0 | 0 | 0 | 4 | 14 | 0 |
| board suit | 26 | 0 | 0 | 0 | 4 | 14 | 0 |
| board count | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 202 | 3 | 0 | 0 | 10 | 42 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1157.0 / 2553.7 / 2854.1 | 53 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 53 |
| camera path: quality | 123.8 / 333.0 / 359.9 | 53 |
| camera path: tone | 13.2 / 37.7 / 39.5 | 53 |
| camera path: warp | 8.4 / 19.2 / 20.1 | 53 |
| reader: cards | 126.4 / 440.3 / 688.7 | 53 |
| reader: layout | 555.2 / 956.7 / 1185.9 | 53 |
| reader: ocr | 2435.0 / 4915.6 / 6600.2 | 53 |
| read (whole, confirmations included) | 3283.5 / 6294.1 / 8267.4 | 53 |
| end to end (acquire + read) | 4471.6 / 8254.5 / 9617.8 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5676.2 / 11950.0 / 12912.5.
Whole run (both reads of every picture, stability reads): CPU 351.1 s (6625 ms per picture), wall 261.4 s, peak memory of the process so far 755 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-nominal_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-nominal_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-nominal_tone/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_2.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-nominal_tone/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-nominal_tone/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_phone-nominal_tone/board_rank_card_2.png: read None, true '8'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_0.png: read 'guess Q', true '9'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_1.png: read 'guess 4', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_2.png: read 'guess 4', true '8'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-nominal_tone/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-nominal_tone/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-nominal_tone/board_suit_card_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_0.png: read 'guess s', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_1.png: read 'guess c', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_2.png: read 'guess h', true 'c'
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess A', true 'K'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_0.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_1.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_2.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 195.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read 199.0, true 195.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308121; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 321 | 301 (93.77%) | 3 (0.93%) | 17 (5.30%) | - | - |
| stack | 318 | 292 (91.82%) | 3 (0.94%) | 23 (7.23%) | 0.92 | 0.92 |
| bet | 300 | 284 (94.67%) | 4 (1.33%) | 12 (4.00%) | 0.82 | 0.82 |
| in hand | 250 | 221 (88.40%) | 13 (5.20%) | 16 (6.40%) | 0.78 | 0.75 |
| position | 300 | 250 (83.33%) | 5 (1.67%) | 45 (15.00%) | 0.83 | 0.83 |
| hero rank | 76 | 68 (89.47%) | 0 (0.00%) | 8 (10.53%) | 1.00 | - |
| hero suit | 76 | 68 (89.47%) | 0 (0.00%) | 8 (10.53%) | 1.00 | - |
| board rank | 92 | 48 (52.17%) | 15 (16.30%) | 29 (31.52%) | 1.00 | 1.00 |
| board suit | 92 | 48 (52.17%) | 15 (16.30%) | 29 (31.52%) | 1.00 | 1.00 |
| board count | 38 | 33 (86.84%) | 5 (13.16%) | 0 (0.00%) | - | - |
| pot | 38 | 19 (50.00%) | 0 (0.00%) | 19 (50.00%) | 0.89 | - |
| acting seat | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1989 | 1718 (86.38%) | 63 (3.17%) | 208 (10.46%) |  |  |
| button (the button seat's position, counted above) | 50 | 44 (88.00%) | 0 (0.00%) | 6 (12.00%) |  |  |

Complete game states (every field correct): 24/53 (45.28%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.169 / 1.576 / 1.604 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.188 / 0.192 |
| residual | 0.066 / 0.069 / 0.069 |
| sharpness | 395.258 / 473.990 / 558.704 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 224 worse, 0 better, 1762 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 17 | 3 | 0 | 0 | 0 | 0 | 0 |
| stack | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 38 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| board rank | 26 | 0 | 0 | 0 | 4 | 14 | 0 |
| board suit | 26 | 0 | 0 | 0 | 4 | 14 | 0 |
| board count | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 202 | 3 | 0 | 0 | 10 | 42 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1045.2 / 1989.2 / 2530.9 | 53 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 53 |
| camera path: quality | 139.5 / 361.5 / 500.2 | 53 |
| camera path: tone | 15.3 / 49.8 / 50.5 | 53 |
| camera path: warp | 8.9 / 20.8 / 23.0 | 53 |
| reader: cards | 134.5 / 574.9 / 952.8 | 53 |
| reader: layout | 561.1 / 1061.4 / 1335.3 | 53 |
| reader: ocr | 2567.0 / 4245.6 / 6356.7 | 53 |
| read (whole, confirmations included) | 3418.1 / 6301.3 / 8408.7 | 53 |
| end to end (acquire + read) | 4776.3 / 7945.2 / 9128.5 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5787.3 / 10906.2 / 12074.0.
Whole run (both reads of every picture, stability reads): CPU 342.6 s (6465 ms per picture), wall 270.0 s, peak memory of the process so far 758 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 4
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-nominal/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-nominal/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-nominal/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_2.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-nominal/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-nominal/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_phone-nominal/board_rank_card_2.png: read None, true '8'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_0.png: read 'guess Q', true '9'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_1.png: read 'guess 4', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_2.png: read 'guess 4', true '8'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-nominal/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-nominal/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-nominal/board_suit_card_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_0.png: read 'guess s', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_1.png: read 'guess c', true 's'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_2.png: read 'guess h', true 'c'
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess A', true 'K'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-nominal/seat_layout_0.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal/seat_layout_1.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal/seat_layout_2.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 195.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read 199.0, true 195.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308121; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 319 | 226 (70.85%) | 1 (0.31%) | 92 (28.84%) | - | - |
| stack | 318 | 195 (61.32%) | 0 (0.00%) | 123 (38.68%) | 0.92 | - |
| bet | 300 | 258 (86.00%) | 18 (6.00%) | 24 (8.00%) | 0.82 | 0.81 |
| in hand | 250 | 135 (54.00%) | 28 (11.20%) | 87 (34.80%) | 0.79 | 0.75 |
| position | 300 | 125 (41.67%) | 1 (0.33%) | 174 (58.00%) | 0.83 | 0.83 |
| hero rank | 76 | 65 (85.53%) | 0 (0.00%) | 11 (14.47%) | 1.00 | - |
| hero suit | 76 | 65 (85.53%) | 0 (0.00%) | 11 (14.47%) | 1.00 | - |
| board rank | 92 | 34 (36.96%) | 6 (6.52%) | 52 (56.52%) | 1.00 | 1.00 |
| board suit | 92 | 34 (36.96%) | 6 (6.52%) | 52 (56.52%) | 1.00 | 1.00 |
| board count | 38 | 29 (76.32%) | 9 (23.68%) | 0 (0.00%) | - | - |
| pot | 38 | 18 (47.37%) | 0 (0.00%) | 20 (52.63%) | 0.89 | - |
| acting seat | 45 | 29 (64.44%) | 1 (2.22%) | 15 (33.33%) | - | - |
| to call | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | 0.86 | - |
| hero to act | 34 | 32 (94.12%) | 0 (0.00%) | 2 (5.88%) | 0.92 | - |
| **all fields** | 1987 | 1251 (62.96%) | 70 (3.52%) | 666 (33.52%) |  |  |
| button (the button seat's position, counted above) | 50 | 21 (42.00%) | 0 (0.00%) | 29 (58.00%) |  |  |

Complete game states (every field correct): 3/53 (5.66%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 691 worse, 0 better, 1295 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 92 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 123 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 115 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 163 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 10 | 0 |
| board rank | 31 | 0 | 0 | 0 | 4 | 23 | 0 |
| board suit | 31 | 0 | 0 | 0 | 4 | 23 | 0 |
| board count | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 645 | 1 | 0 | 0 | 10 | 66 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1107.6 / 2034.3 / 2959.9 | 53 |
| reader: cards | 347.5 / 1248.9 / 1747.9 | 53 |
| reader: layout | 333.7 / 616.4 / 693.2 | 53 |
| reader: ocr | 3099.8 / 6463.7 / 7952.8 | 53 |
| read (whole, confirmations included) | 3922.5 / 7586.7 / 11025.8 | 53 |
| end to end (acquire + read) | 5097.2 / 8924.0 / 11694.2 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6861.8 / 12620.2 / 18623.3.
Whole run (both reads of every picture, stability reads): CPU 426.4 s (8046 ms per picture), wall 297.4 s, peak memory of the process so far 758 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read 3, true 1
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_2.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_2.png: read None, true '8'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess 7', true '9'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess K', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess 6', true '8'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess s', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess c', true 's'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess h', true 'c'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard_raw/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard_raw/hero_to_act_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_raw/seat_layout_0.png: read 'PetAist', true None
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_0.png: read None, true 0.0
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_2.png: read None, true 0.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308121; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 320 | 227 (70.94%) | 2 (0.62%) | 91 (28.44%) | - | - |
| stack | 318 | 203 (63.84%) | 3 (0.94%) | 112 (35.22%) | 0.92 | 0.90 |
| bet | 300 | 272 (90.67%) | 2 (0.67%) | 26 (8.67%) | 0.82 | 0.83 |
| in hand | 250 | 137 (54.80%) | 27 (10.80%) | 86 (34.40%) | 0.79 | 0.75 |
| position | 300 | 146 (48.67%) | 4 (1.33%) | 150 (50.00%) | 0.83 | 0.83 |
| hero rank | 76 | 53 (69.74%) | 0 (0.00%) | 23 (30.26%) | 1.00 | - |
| hero suit | 76 | 53 (69.74%) | 0 (0.00%) | 23 (30.26%) | 1.00 | - |
| board rank | 92 | 31 (33.70%) | 2 (2.17%) | 59 (64.13%) | 1.00 | 1.00 |
| board suit | 92 | 31 (33.70%) | 2 (2.17%) | 59 (64.13%) | 1.00 | 1.00 |
| board count | 38 | 27 (71.05%) | 11 (28.95%) | 0 (0.00%) | - | - |
| pot | 38 | 19 (50.00%) | 0 (0.00%) | 19 (50.00%) | 0.89 | - |
| acting seat | 45 | 28 (62.22%) | 1 (2.22%) | 16 (35.56%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 1988 | 1270 (63.88%) | 54 (2.72%) | 664 (33.40%) |  |  |
| button (the button seat's position, counted above) | 50 | 25 (50.00%) | 0 (0.00%) | 25 (50.00%) |  |  |

Complete game states (every field correct): 6/53 (11.32%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.682 / 2.387 / 2.642 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.201 / 0.208 / 0.215 |
| residual | 0.172 / 0.183 / 0.183 |
| sharpness | 115.848 / 192.540 / 219.560 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 672 worse, 0 better, 1314 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 91 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 115 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 113 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 142 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 5 | 0 | 0 | 0 | 1 | 17 | 0 |
| hero suit | 5 | 0 | 0 | 0 | 1 | 17 | 0 |
| board rank | 34 | 0 | 0 | 0 | 5 | 22 | 0 |
| board suit | 34 | 0 | 0 | 0 | 5 | 22 | 0 |
| board count | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 612 | 2 | 0 | 0 | 12 | 78 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1224.9 / 2198.7 / 3042.3 | 53 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 53 |
| camera path: quality | 166.7 / 355.0 / 478.2 | 53 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 53 |
| camera path: warp | 9.7 / 20.4 / 23.9 | 53 |
| reader: cards | 123.3 / 382.0 / 839.0 | 53 |
| reader: layout | 399.4 / 801.6 / 1074.7 | 53 |
| reader: ocr | 2712.7 / 7146.1 / 8192.4 | 53 |
| read (whole, confirmations included) | 3500.4 / 8042.5 / 8987.5 | 53 |
| end to end (acquire + read) | 4743.7 / 9185.7 / 10920.4 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6637.5 / 13921.3 / 14801.9.
Whole run (both reads of every picture, stability reads): CPU 402.7 s (7598 ms per picture), wall 282.3 s, peak memory of the process so far 850 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 1.0, true 0.0
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_2.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_2.png: read None, true '8'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess 9', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess T', true '9'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess 8', true 'Q'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess c', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess d', true 's'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true 'K'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 6', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_geom/seat_layout_0.png: read 'PetAist', true None
- seat | layout: examples/camera_phone-hard_geom/seat_layout_1.png: read 'PotAet', true None
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308121; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 319 | 150 (47.02%) | 1 (0.31%) | 168 (52.66%) | - | - |
| stack | 318 | 112 (35.22%) | 4 (1.26%) | 202 (63.52%) | 0.91 | 0.87 |
| bet | 300 | 231 (77.00%) | 19 (6.33%) | 50 (16.67%) | 0.80 | 0.76 |
| in hand | 250 | 62 (24.80%) | 25 (10.00%) | 163 (65.20%) | 0.79 | 0.75 |
| position | 300 | 59 (19.67%) | 23 (7.67%) | 218 (72.67%) | 0.83 | 0.83 |
| hero rank | 76 | 42 (55.26%) | 0 (0.00%) | 34 (44.74%) | 1.00 | - |
| hero suit | 76 | 42 (55.26%) | 0 (0.00%) | 34 (44.74%) | 1.00 | - |
| board rank | 92 | 38 (41.30%) | 0 (0.00%) | 54 (58.70%) | 1.00 | - |
| board suit | 92 | 38 (41.30%) | 0 (0.00%) | 54 (58.70%) | 1.00 | - |
| board count | 38 | 27 (71.05%) | 11 (28.95%) | 0 (0.00%) | - | - |
| pot | 38 | 19 (50.00%) | 0 (0.00%) | 19 (50.00%) | 0.89 | - |
| acting seat | 45 | 19 (42.22%) | 0 (0.00%) | 26 (57.78%) | - | - |
| to call | 9 | 7 (77.78%) | 1 (11.11%) | 1 (11.11%) | 0.81 | 0.84 |
| hero to act | 34 | 33 (97.06%) | 0 (0.00%) | 1 (2.94%) | 0.85 | - |
| **all fields** | 1987 | 879 (44.24%) | 84 (4.23%) | 1024 (51.53%) |  |  |
| button (the button seat's position, counted above) | 50 | 17 (34.00%) | 1 (2.00%) | 32 (64.00%) |  |  |

Complete game states (every field correct): 0/53 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.548 / 2.247 / 2.620 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.201 / 0.208 / 0.215 |
| residual | 0.172 / 0.183 / 0.183 |
| sharpness | 374.581 / 532.541 / 626.697 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 1063 worse, 0 better, 923 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 168 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 206 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 69 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 188 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 229 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 19 | 0 | 0 | 0 | 2 | 13 | 0 |
| hero suit | 19 | 0 | 0 | 0 | 2 | 13 | 0 |
| board rank | 29 | 0 | 0 | 0 | 4 | 21 | 0 |
| board suit | 29 | 0 | 0 | 0 | 4 | 21 | 0 |
| board count | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1013 | 1 | 0 | 0 | 12 | 68 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1432.0 / 2887.6 / 4163.4 | 53 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 53 |
| camera path: quality | 141.4 / 489.2 / 529.9 | 53 |
| camera path: tone | 10.1 / 36.9 / 47.3 | 53 |
| camera path: warp | 10.2 / 21.4 / 31.2 | 53 |
| reader: cards | 112.8 / 578.7 / 715.4 | 53 |
| reader: layout | 961.8 / 1946.6 / 2550.3 | 53 |
| reader: ocr | 3063.8 / 7508.0 / 8296.5 | 53 |
| read (whole, confirmations included) | 4082.1 / 9067.6 / 10588.4 | 53 |
| end to end (acquire + read) | 5675.5 / 11019.9 / 12202.8 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7073.9 / 14130.8 / 15374.8.
Whole run (both reads of every picture, stability reads): CPU 417.9 s (7886 ms per picture), wall 334.6 s, peak memory of the process so far 859 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_2.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_2.png: read None, true '8'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess 5', true '9'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess J', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess J', true '8'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess s', true 'c'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_2.png: read None, true 'K'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_1.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess T', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 6', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read "AuroraNLHoid'emSl/s2", true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read 82.0, true 2.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 0.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308121; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 319 | 150 (47.02%) | 1 (0.31%) | 168 (52.66%) | - | - |
| stack | 318 | 112 (35.22%) | 4 (1.26%) | 202 (63.52%) | 0.91 | 0.87 |
| bet | 300 | 231 (77.00%) | 19 (6.33%) | 50 (16.67%) | 0.80 | 0.76 |
| in hand | 250 | 62 (24.80%) | 25 (10.00%) | 163 (65.20%) | 0.79 | 0.75 |
| position | 300 | 59 (19.67%) | 23 (7.67%) | 218 (72.67%) | 0.83 | 0.83 |
| hero rank | 76 | 42 (55.26%) | 0 (0.00%) | 34 (44.74%) | 1.00 | - |
| hero suit | 76 | 42 (55.26%) | 0 (0.00%) | 34 (44.74%) | 1.00 | - |
| board rank | 92 | 38 (41.30%) | 0 (0.00%) | 54 (58.70%) | 1.00 | - |
| board suit | 92 | 38 (41.30%) | 0 (0.00%) | 54 (58.70%) | 1.00 | - |
| board count | 38 | 27 (71.05%) | 11 (28.95%) | 0 (0.00%) | - | - |
| pot | 38 | 19 (50.00%) | 0 (0.00%) | 19 (50.00%) | 0.89 | - |
| acting seat | 45 | 19 (42.22%) | 0 (0.00%) | 26 (57.78%) | - | - |
| to call | 9 | 7 (77.78%) | 1 (11.11%) | 1 (11.11%) | 0.81 | 0.84 |
| hero to act | 34 | 33 (97.06%) | 0 (0.00%) | 1 (2.94%) | 0.85 | - |
| **all fields** | 1987 | 879 (44.24%) | 84 (4.23%) | 1024 (51.53%) |  |  |
| button (the button seat's position, counted above) | 50 | 17 (34.00%) | 1 (2.00%) | 32 (64.00%) |  |  |

Complete game states (every field correct): 0/53 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.548 / 2.247 / 2.620 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.201 / 0.208 / 0.215 |
| residual | 0.172 / 0.183 / 0.183 |
| sharpness | 374.581 / 532.541 / 626.697 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 1063 worse, 0 better, 923 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 168 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 206 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 69 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 188 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 229 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 19 | 0 | 0 | 0 | 2 | 13 | 0 |
| hero suit | 19 | 0 | 0 | 0 | 2 | 13 | 0 |
| board rank | 29 | 0 | 0 | 0 | 4 | 21 | 0 |
| board suit | 29 | 0 | 0 | 0 | 4 | 21 | 0 |
| board count | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1013 | 1 | 0 | 0 | 12 | 68 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1346.7 / 2501.2 / 3202.1 | 53 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 53 |
| camera path: quality | 184.3 / 433.7 / 618.0 | 53 |
| camera path: tone | 13.8 / 31.0 / 43.6 | 53 |
| camera path: warp | 9.2 / 20.9 / 26.1 | 53 |
| reader: cards | 138.5 / 414.8 / 667.1 | 53 |
| reader: layout | 946.0 / 1819.3 / 2586.7 | 53 |
| reader: ocr | 2966.5 / 5125.6 / 6956.1 | 53 |
| read (whole, confirmations included) | 4022.3 / 7123.4 / 9937.3 | 53 |
| end to end (acquire + read) | 5603.4 / 8257.0 / 11011.8 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7300.5 / 12410.2 / 13785.2.
Whole run (both reads of every picture, stability reads): CPU 416.2 s (7853 ms per picture), wall 322.4 s, peak memory of the process so far 889 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_2.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_2.png: read None, true '8'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess 5', true '9'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess J', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess J', true '8'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess s', true 'c'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_2.png: read None, true 'K'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_1.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess T', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 6', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_1.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read "AuroraNLHoid'emSl/s2", true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read 82.0, true 2.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 0.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308121; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 77 (24.21%) | 0 (0.00%) | 241 (75.79%) | - | - |
| stack | 318 | 29 (9.12%) | 3 (0.94%) | 286 (89.94%) | 0.92 | 0.92 |
| bet | 300 | 214 (71.33%) | 4 (1.33%) | 82 (27.33%) | 0.82 | 0.80 |
| in hand | 250 | 17 (6.80%) | 1 (0.40%) | 232 (92.80%) | 0.80 | 0.75 |
| position | 300 | 0 (0.00%) | 0 (0.00%) | 300 (100.00%) | - | - |
| hero rank | 76 | 16 (21.05%) | 0 (0.00%) | 60 (78.95%) | 1.00 | - |
| hero suit | 76 | 16 (21.05%) | 0 (0.00%) | 60 (78.95%) | 1.00 | - |
| board rank | 92 | 0 (0.00%) | 0 (0.00%) | 92 (100.00%) | - | - |
| board suit | 92 | 0 (0.00%) | 0 (0.00%) | 92 (100.00%) | - | - |
| board count | 38 | 16 (42.11%) | 22 (57.89%) | 0 (0.00%) | - | - |
| pot | 38 | 3 (7.89%) | 0 (0.00%) | 35 (92.11%) | 0.90 | - |
| acting seat | 45 | 1 (2.22%) | 0 (0.00%) | 44 (97.78%) | - | - |
| to call | 9 | 1 (11.11%) | 0 (0.00%) | 8 (88.89%) | 0.85 | - |
| hero to act | 34 | 26 (76.47%) | 0 (0.00%) | 8 (23.53%) | 0.85 | - |
| **all fields** | 1986 | 416 (20.95%) | 30 (1.51%) | 1540 (77.54%) |  |  |
| button (the button seat's position, counted above) | 50 | 0 (0.00%) | 0 (0.00%) | 50 (100.00%) |  |  |

Complete game states (every field correct): 0/53 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.804 / 8.010 / 8.679 |
| glare | 0.000 / 0.656 / 0.668 |
| exposure | 0.174 / 0.672 / 0.682 |
| residual | 0.059 / 0.062 / 0.062 |
| sharpness | 79.231 / 176.048 / 221.276 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 1526 worse, 0 better, 460 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 241 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 289 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 86 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 233 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 288 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 48 | 0 | 0 | 0 | 5 | 7 | 0 |
| hero suit | 48 | 0 | 0 | 0 | 5 | 7 | 0 |
| board rank | 83 | 0 | 0 | 0 | 9 | 0 | 0 |
| board suit | 83 | 0 | 0 | 0 | 9 | 0 | 0 |
| board count | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 33 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1514 | 0 | 0 | 0 | 28 | 14 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1078.2 / 1755.0 / 2407.5 | 53 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 53 |
| camera path: quality | 120.0 / 294.9 / 432.9 | 53 |
| camera path: tone | 13.4 / 32.4 / 39.7 | 53 |
| camera path: warp | 10.4 / 25.6 / 31.4 | 53 |
| reader: cards | 48.3 / 557.7 / 716.9 | 53 |
| reader: layout | 337.1 / 843.6 / 1054.1 | 53 |
| reader: ocr | 1337.4 / 2764.1 / 4500.4 | 53 |
| read (whole, confirmations included) | 1912.2 / 3618.3 / 4857.3 | 53 |
| end to end (acquire + read) | 3118.9 / 4904.7 / 6001.0 | 53 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4022.1 / 6339.5 / 9130.9.
Whole run (both reads of every picture, stability reads): CPU 228.9 s (4319 ms per picture), wall 179.8 s, peak memory of the process so far 889 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_bad_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true '8'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_0.png: read None, true '9'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_2.png: read None, true '8'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 'c'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_2.png: read None, true 'c'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'd'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 0.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308121; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 0 (0.00%) | 0 (0.00%) | 318 (100.00%) | - | - |
| stack | 318 | 0 (0.00%) | 0 (0.00%) | 318 (100.00%) | - | - |
| bet | 300 | 213 (71.00%) | 0 (0.00%) | 87 (29.00%) | - | - |
| in hand | 250 | 0 (0.00%) | 0 (0.00%) | 250 (100.00%) | - | - |
| position | 300 | 0 (0.00%) | 0 (0.00%) | 300 (100.00%) | - | - |
| hero rank | 76 | 0 (0.00%) | 0 (0.00%) | 76 (100.00%) | - | - |
| hero suit | 76 | 0 (0.00%) | 0 (0.00%) | 76 (100.00%) | - | - |
| board rank | 92 | 0 (0.00%) | 0 (0.00%) | 92 (100.00%) | - | - |
| board suit | 92 | 0 (0.00%) | 0 (0.00%) | 92 (100.00%) | - | - |
| board count | 38 | 16 (42.11%) | 0 (0.00%) | 22 (57.89%) | - | - |
| pot | 38 | 0 (0.00%) | 0 (0.00%) | 38 (100.00%) | - | - |
| acting seat | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) | - | - |
| to call | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| hero to act | 34 | 25 (73.53%) | 0 (0.00%) | 9 (26.47%) | - | - |
| **all fields** | 1986 | 254 (12.79%) | 0 (0.00%) | 1732 (87.21%) |  |  |
| button (the button seat's position, counted above) | 50 | 0 (0.00%) | 0 (0.00%) | 50 (100.00%) |  |  |

Complete game states (every field correct): 0/53 (0.00%)

Pictures refused by the channel: 53/53 (blurred 37, glare 16). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.804 / 8.010 / 8.679 |
| glare | 0.000 / 0.656 / 0.668 |
| exposure | 0.174 / 0.672 / 0.682 |
| residual | 0.059 / 0.062 / 0.062 |
| sharpness | 79.231 / 176.048 / 221.276 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 318 | 318 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 300 | 300 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 250 | 250 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 300 | 288 (96.00%) | 0 (0.00%) | 12 (4.00%) | 0.83 | - |
| hero rank | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| hero suit | 76 | 70 (92.11%) | 0 (0.00%) | 6 (7.89%) | 1.00 | - |
| board rank | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board suit | 92 | 83 (90.22%) | 0 (0.00%) | 9 (9.78%) | 1.00 | - |
| board count | 38 | 38 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 38 | 36 (94.74%) | 0 (0.00%) | 2 (5.26%) | 0.88 | - |
| acting seat | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 34 | 34 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1986 | 1942 (97.78%) | 0 (0.00%) | 44 (2.22%) |  |  |
| button (the button seat's position, counted above) | 50 | 48 (96.00%) | 0 (0.00%) | 2 (4.00%) |  |  |

Complete game states (every field correct): 42/53 (79.25%)

Paired, field by field against the read as drawn: 1688 worse, 0 better, 298 the same.
Reads as drawn shared with an earlier channel: 53; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 318 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 318 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 87 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 250 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 288 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 70 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 70 | 0 | 0 | 0 | 6 | 0 | 0 |
| board rank | 83 | 0 | 0 | 0 | 9 | 0 | 0 |
| board suit | 83 | 0 | 0 | 0 | 9 | 0 | 0 |
| board count | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 36 | 0 | 0 | 0 | 0 | 0 | 2 |
| acting seat | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1688 | 0 | 0 | 0 | 30 | 0 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 957.1 / 1744.3 / 2114.2 | 53 |
| camera path: capture | 0.0 / 0.0 / 2.0 | 53 |
| camera path: quality | 115.3 / 253.2 / 418.7 | 53 |
| camera path: tone | 13.0 / 25.7 / 56.3 | 53 |
| camera path: warp | 8.3 / 16.7 / 21.9 | 53 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 726.6 / 1165.7 / 1457.5.
Whole run (both reads of every picture, stability reads): CPU 43.4 s (819 ms per picture), wall 58.8 s, peak memory of the process so far 889 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3196 | 2058 (64.39%) | 16 (0.50%) | 1122 (35.11%) | - | - |
| stack | 3180 | 1833 (57.64%) | 20 (0.63%) | 1327 (41.73%) | 0.92 | 0.90 |
| bet | 3000 | 2563 (85.43%) | 74 (2.47%) | 363 (12.10%) | 0.82 | 0.79 |
| in hand | 2500 | 1284 (51.36%) | 189 (7.56%) | 1027 (41.08%) | 0.79 | 0.75 |
| position | 3000 | 1409 (46.97%) | 64 (2.13%) | 1527 (50.90%) | 0.83 | 0.83 |
| hero rank | 760 | 487 (64.08%) | 0 (0.00%) | 273 (35.92%) | 1.00 | - |
| hero suit | 760 | 487 (64.08%) | 0 (0.00%) | 273 (35.92%) | 1.00 | - |
| board rank | 920 | 384 (41.74%) | 44 (4.78%) | 492 (53.48%) | 1.00 | 1.00 |
| board suit | 920 | 390 (42.39%) | 38 (4.13%) | 492 (53.48%) | 1.00 | 1.00 |
| board count | 380 | 282 (74.21%) | 76 (20.00%) | 22 (5.79%) | - | - |
| pot | 380 | 164 (43.16%) | 2 (0.53%) | 214 (56.32%) | 0.89 | 0.85 |
| acting seat | 450 | 271 (60.22%) | 2 (0.44%) | 177 (39.33%) | - | - |
| to call | 90 | 66 (73.33%) | 2 (2.22%) | 22 (24.44%) | 0.84 | 0.84 |
| hero to act | 340 | 319 (93.82%) | 0 (0.00%) | 21 (6.18%) | 0.91 | - |
| **all fields** | 19876 | 11997 (60.36%) | 527 (2.65%) | 7352 (36.99%) |  |  |
| button (the button seat's position, counted above) | 500 | 256 (51.20%) | 2 (0.40%) | 242 (48.40%) |  |  |

Complete game states (every field correct): 96/530 (18.11%)
