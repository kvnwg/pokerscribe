# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: compact, avatars, eight
- hands per layout: 1
- seed: 1308115
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308115; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 266 (98.52%) | 0 (0.00%) | 4 (1.48%) | - | - |
| stack | 270 | 245 (90.74%) | 0 (0.00%) | 25 (9.26%) | 0.92 | - |
| bet | 252 | 248 (98.41%) | 3 (1.19%) | 1 (0.40%) | 0.83 | 0.82 |
| in hand | 210 | 181 (86.19%) | 9 (4.29%) | 20 (9.52%) | 0.77 | 0.75 |
| position | 252 | 198 (78.57%) | 45 (17.86%) | 9 (3.57%) | 0.83 | 0.83 |
| hero rank | 84 | 67 (79.76%) | 2 (2.38%) | 15 (17.86%) | 1.00 | 1.00 |
| hero suit | 84 | 64 (76.19%) | 5 (5.95%) | 15 (17.86%) | 1.00 | 1.00 |
| board rank | 75 | 64 (85.33%) | 0 (0.00%) | 11 (14.67%) | 1.00 | - |
| board suit | 75 | 64 (85.33%) | 0 (0.00%) | 11 (14.67%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 27 (64.29%) | 1 (2.38%) | 14 (33.33%) | 0.87 | 0.85 |
| acting seat | 40 | 35 (87.50%) | 1 (2.50%) | 4 (10.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1744 | 1549 (88.82%) | 66 (3.78%) | 129 (7.40%) |  |  |
| button (the button seat's position, counted above) | 42 | 34 (80.95%) | 7 (16.67%) | 1 (2.38%) |  |  |

Complete game states (every field correct): 12/45 (26.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 156 worse, 2 better, 1585 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 14 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 1 | 12 | 0 |
| hero suit | 7 | 0 | 0 | 0 | 1 | 12 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 128 | 0 | 0 | 0 | 2 | 46 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 969.4 / 1517.9 / 1796.2 | 45 |
| reader: cards | 131.2 / 336.7 / 372.1 | 45 |
| reader: layout | 584.2 / 1393.8 / 1527.2 | 45 |
| reader: ocr | 2510.3 / 4187.9 / 5415.9 | 45 |
| read (whole, confirmations included) | 3557.7 / 6257.4 / 6978.8 | 45 |
| end to end (acquire + read) | 4762.0 / 7236.3 / 7940.8 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5261.8 / 9485.9 / 10433.1.
Whole run (both reads of every picture, stability reads): CPU 472.2 s (10493 ms per picture), wall 350.5 s, peak memory of the process so far 726 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 8.5, true 0.0
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_0.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_2.png: read 'guess 6', true '6'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_1.png: read None, true 'T'
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_2.png: read 'T', true 'J'
- hero rank | card recognition: examples/camera_phone-nominal_raw/hero_rank_card_0.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-nominal_raw/hero_suit_capture_0.png: read 's', true 'c'
- hero suit | capture: examples/camera_phone-nominal_raw/hero_suit_capture_1.png: read 's', true 'c'
- hero suit | capture: examples/camera_phone-nominal_raw/hero_suit_capture_2.png: read 's', true 'c'
- hero suit | card recognition: examples/camera_phone-nominal_raw/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read 'HJ', true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308115; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 264 (97.78%) | 0 (0.00%) | 6 (2.22%) | - | - |
| stack | 270 | 247 (91.48%) | 2 (0.74%) | 21 (7.78%) | 0.92 | 0.88 |
| bet | 245 | 230 (93.88%) | 14 (5.71%) | 1 (0.41%) | 0.82 | 0.78 |
| in hand | 210 | 188 (89.52%) | 2 (0.95%) | 20 (9.52%) | 0.77 | 0.78 |
| position | 252 | 191 (75.79%) | 51 (20.24%) | 10 (3.97%) | 0.83 | 0.83 |
| hero rank | 84 | 71 (84.52%) | 0 (0.00%) | 13 (15.48%) | 1.00 | - |
| hero suit | 84 | 71 (84.52%) | 0 (0.00%) | 13 (15.48%) | 1.00 | - |
| board rank | 75 | 62 (82.67%) | 0 (0.00%) | 13 (17.33%) | 1.00 | - |
| board suit | 75 | 62 (82.67%) | 0 (0.00%) | 13 (17.33%) | 1.00 | - |
| board count | 42 | 41 (97.62%) | 1 (2.38%) | 0 (0.00%) | - | - |
| pot | 42 | 21 (50.00%) | 7 (16.67%) | 14 (33.33%) | 0.86 | 0.86 |
| acting seat | 41 | 35 (85.37%) | 2 (4.88%) | 4 (9.76%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1738 | 1531 (88.09%) | 79 (4.55%) | 128 (7.36%) |  |  |
| button (the button seat's position, counted above) | 42 | 33 (78.57%) | 8 (19.05%) | 1 (2.38%) |  |  |

Complete game states (every field correct): 14/45 (31.11%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.173 / 1.342 / 1.347 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.159 / 0.232 / 0.234 |
| residual | 0.066 / 0.067 / 0.067 |
| sharpness | 258.417 / 489.855 / 566.362 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 165 worse, 0 better, 1571 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 7 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 1 | 10 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 1 | 10 | 0 |
| board rank | 3 | 0 | 0 | 0 | 0 | 10 | 0 |
| board suit | 3 | 0 | 0 | 0 | 0 | 10 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 145 | 0 | 0 | 0 | 2 | 40 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 989.7 / 1841.6 / 2080.7 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 70.6 / 194.6 / 233.6 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 6.3 / 12.7 / 17.1 | 45 |
| reader: cards | 128.1 / 340.4 / 374.1 | 45 |
| reader: layout | 507.5 / 1066.1 / 1127.0 | 45 |
| reader: ocr | 2254.0 / 3436.2 / 3884.3 | 45 |
| read (whole, confirmations included) | 3014.5 / 4960.3 / 7225.2 | 45 |
| end to end (acquire + read) | 4214.9 / 5820.9 / 7915.0 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5203.7 / 8045.9 / 11069.3.
Whole run (both reads of every picture, stability reads): CPU 254.6 s (5659 ms per picture), wall 200.1 s, peak memory of the process so far 726 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 1.0
- board count | capture: examples/camera_phone-nominal_geom/board_count_capture_0.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_0.png: read None, true 'J'
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_2.png: read None, true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_0.png: read 'guess J', true 'J'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_2.png: read 'guess Q', true 'Q'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-nominal_geom/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_phone-nominal_geom/hero_rank_capture_1.png: read None, true 'T'
- hero rank | card recognition: examples/camera_phone-nominal_geom/hero_rank_card_0.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-nominal_geom/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-nominal_geom/hero_suit_capture_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-nominal_geom/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308115; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 241 (89.26%) | 0 (0.00%) | 29 (10.74%) | - | - |
| stack | 270 | 222 (82.22%) | 1 (0.37%) | 47 (17.41%) | 0.92 | 0.87 |
| bet | 234 | 221 (94.44%) | 13 (5.56%) | 0 (0.00%) | 0.82 | 0.79 |
| in hand | 210 | 166 (79.05%) | 3 (1.43%) | 41 (19.52%) | 0.77 | 0.75 |
| position | 252 | 146 (57.94%) | 49 (19.44%) | 57 (22.62%) | 0.83 | 0.83 |
| hero rank | 84 | 70 (83.33%) | 0 (0.00%) | 14 (16.67%) | 1.00 | - |
| hero suit | 84 | 70 (83.33%) | 0 (0.00%) | 14 (16.67%) | 1.00 | - |
| board rank | 75 | 61 (81.33%) | 0 (0.00%) | 14 (18.67%) | 1.00 | - |
| board suit | 75 | 61 (81.33%) | 0 (0.00%) | 14 (18.67%) | 1.00 | - |
| board count | 42 | 41 (97.62%) | 1 (2.38%) | 0 (0.00%) | - | - |
| pot | 42 | 16 (38.10%) | 5 (11.90%) | 21 (50.00%) | 0.85 | 0.86 |
| acting seat | 40 | 38 (95.00%) | 1 (2.50%) | 1 (2.50%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1726 | 1401 (81.17%) | 73 (4.23%) | 252 (14.60%) |  |  |
| button (the button seat's position, counted above) | 42 | 26 (61.90%) | 7 (16.67%) | 9 (21.43%) |  |  |

Complete game states (every field correct): 7/45 (15.56%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.214 / 1.398 / 1.409 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.159 / 0.232 / 0.234 |
| residual | 0.066 / 0.067 / 0.067 |
| sharpness | 254.385 / 586.087 / 655.286 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 291 worse, 6 better, 1428 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 33 | 0 | 0 | 0 | 0 | 0 | 11 |
| position | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 1 | 11 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 1 | 11 | 0 |
| board rank | 3 | 0 | 0 | 0 | 0 | 11 | 0 |
| board suit | 3 | 0 | 0 | 0 | 0 | 11 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 23 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 264 | 0 | 0 | 0 | 2 | 44 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 892.5 / 1684.9 / 2181.9 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 79.8 / 248.9 / 283.6 | 45 |
| camera path: tone | 7.7 / 16.2 / 19.2 | 45 |
| camera path: warp | 5.2 / 13.6 / 15.9 | 45 |
| reader: cards | 118.1 / 326.5 / 488.4 | 45 |
| reader: layout | 570.5 / 934.5 / 988.1 | 45 |
| reader: ocr | 2081.9 / 4736.0 / 5230.4 | 45 |
| read (whole, confirmations included) | 2799.2 / 5819.3 / 6511.1 | 45 |
| end to end (acquire + read) | 4042.2 / 6622.7 / 7416.8 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5035.3 / 8723.4 / 9182.1.
Whole run (both reads of every picture, stability reads): CPU 255.4 s (5675 ms per picture), wall 190.3 s, peak memory of the process so far 770 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 1.0
- board count | capture: examples/camera_phone-nominal_tone/board_count_capture_0.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_0.png: read None, true 'J'
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_2.png: read None, true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_0.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_2.png: read 'guess J', true 'J'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_1.png: read None, true 'T'
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-nominal_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-nominal_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308115; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 241 (89.26%) | 0 (0.00%) | 29 (10.74%) | - | - |
| stack | 270 | 222 (82.22%) | 1 (0.37%) | 47 (17.41%) | 0.92 | 0.87 |
| bet | 234 | 221 (94.44%) | 13 (5.56%) | 0 (0.00%) | 0.82 | 0.79 |
| in hand | 210 | 166 (79.05%) | 3 (1.43%) | 41 (19.52%) | 0.77 | 0.75 |
| position | 252 | 146 (57.94%) | 49 (19.44%) | 57 (22.62%) | 0.83 | 0.83 |
| hero rank | 84 | 70 (83.33%) | 0 (0.00%) | 14 (16.67%) | 1.00 | - |
| hero suit | 84 | 70 (83.33%) | 0 (0.00%) | 14 (16.67%) | 1.00 | - |
| board rank | 75 | 61 (81.33%) | 0 (0.00%) | 14 (18.67%) | 1.00 | - |
| board suit | 75 | 61 (81.33%) | 0 (0.00%) | 14 (18.67%) | 1.00 | - |
| board count | 42 | 41 (97.62%) | 1 (2.38%) | 0 (0.00%) | - | - |
| pot | 42 | 16 (38.10%) | 5 (11.90%) | 21 (50.00%) | 0.85 | 0.86 |
| acting seat | 40 | 38 (95.00%) | 1 (2.50%) | 1 (2.50%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1726 | 1401 (81.17%) | 73 (4.23%) | 252 (14.60%) |  |  |
| button (the button seat's position, counted above) | 42 | 26 (61.90%) | 7 (16.67%) | 9 (21.43%) |  |  |

Complete game states (every field correct): 7/45 (15.56%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.214 / 1.398 / 1.409 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.159 / 0.232 / 0.234 |
| residual | 0.066 / 0.067 / 0.067 |
| sharpness | 254.385 / 586.087 / 655.286 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 291 worse, 6 better, 1428 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 33 | 0 | 0 | 0 | 0 | 0 | 11 |
| position | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 1 | 11 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 1 | 11 | 0 |
| board rank | 3 | 0 | 0 | 0 | 0 | 11 | 0 |
| board suit | 3 | 0 | 0 | 0 | 0 | 11 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 23 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 264 | 0 | 0 | 0 | 2 | 44 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 725.1 / 1582.1 / 2363.4 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 68.8 / 212.6 / 232.1 | 45 |
| camera path: tone | 7.1 / 23.8 / 25.5 | 45 |
| camera path: warp | 5.5 / 13.5 / 17.2 | 45 |
| reader: cards | 127.6 / 295.7 / 399.7 | 45 |
| reader: layout | 474.1 / 1021.5 / 1258.6 | 45 |
| reader: ocr | 2152.0 / 3890.5 / 4438.8 | 45 |
| read (whole, confirmations included) | 2846.2 / 4926.6 / 5269.0 | 45 |
| end to end (acquire + read) | 3717.3 / 5863.1 / 6442.2 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5056.0 / 8193.6 / 8756.4.
Whole run (both reads of every picture, stability reads): CPU 247.0 s (5490 ms per picture), wall 179.0 s, peak memory of the process so far 792 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 1.0
- board count | capture: examples/camera_phone-nominal/board_count_capture_0.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_0.png: read None, true 'J'
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_2.png: read None, true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_0.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_2.png: read 'guess J', true 'J'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_1.png: read None, true 'T'
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-nominal/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-nominal/hero_suit_capture_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308115; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 223 (82.59%) | 0 (0.00%) | 47 (17.41%) | - | - |
| stack | 270 | 167 (61.85%) | 5 (1.85%) | 98 (36.30%) | 0.92 | 0.83 |
| bet | 249 | 186 (74.70%) | 22 (8.84%) | 41 (16.47%) | 0.84 | 0.80 |
| in hand | 210 | 119 (56.67%) | 10 (4.76%) | 81 (38.57%) | 0.77 | 0.75 |
| position | 252 | 181 (71.83%) | 14 (5.56%) | 57 (22.62%) | 0.83 | 0.83 |
| hero rank | 84 | 74 (88.10%) | 0 (0.00%) | 10 (11.90%) | 1.00 | - |
| hero suit | 84 | 74 (88.10%) | 0 (0.00%) | 10 (11.90%) | 1.00 | - |
| board rank | 75 | 55 (73.33%) | 0 (0.00%) | 20 (26.67%) | 1.00 | - |
| board suit | 75 | 55 (73.33%) | 0 (0.00%) | 20 (26.67%) | 1.00 | - |
| board count | 42 | 39 (92.86%) | 3 (7.14%) | 0 (0.00%) | - | - |
| pot | 42 | 18 (42.86%) | 0 (0.00%) | 24 (57.14%) | 0.88 | - |
| acting seat | 39 | 27 (69.23%) | 1 (2.56%) | 11 (28.21%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1740 | 1266 (72.76%) | 55 (3.16%) | 419 (24.08%) |  |  |
| button (the button seat's position, counted above) | 42 | 36 (85.71%) | 2 (4.76%) | 4 (9.52%) |  |  |

Complete game states (every field correct): 4/45 (8.89%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 434 worse, 0 better, 1306 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 103 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 76 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 71 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board rank | 7 | 0 | 0 | 0 | 3 | 10 | 0 |
| board suit | 7 | 0 | 0 | 0 | 3 | 10 | 0 |
| board count | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 21 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 410 | 0 | 0 | 0 | 6 | 40 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 954.5 / 1793.0 / 2581.8 | 45 |
| reader: cards | 632.2 / 1369.0 / 1534.6 | 45 |
| reader: layout | 421.7 / 841.3 / 880.3 | 45 |
| reader: ocr | 2273.1 / 3931.4 / 4808.2 | 45 |
| read (whole, confirmations included) | 4243.1 / 6198.4 / 8939.5 | 45 |
| end to end (acquire + read) | 5034.1 / 7388.8 / 10265.3 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6972.9 / 11203.1 / 14580.0.
Whole run (both reads of every picture, stability reads): CPU 341.7 s (7594 ms per picture), wall 233.0 s, peak memory of the process so far 792 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 2.0, true 0.0
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_2.png: read 0, true 4
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_0.png: read None, true 'J'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_2.png: read None, true 'Q'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_0.png: read None, true 'J'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_1.png: read None, true '6'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_2.png: read None, true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess J', true 'J'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess J', true 'J'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess 6', true '6'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 5.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308115; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 250 (92.59%) | 0 (0.00%) | 20 (7.41%) | - | - |
| stack | 270 | 174 (64.44%) | 4 (1.48%) | 92 (34.07%) | 0.92 | 0.87 |
| bet | 251 | 210 (83.67%) | 23 (9.16%) | 18 (7.17%) | 0.82 | 0.79 |
| in hand | 210 | 151 (71.90%) | 11 (5.24%) | 48 (22.86%) | 0.77 | 0.75 |
| position | 252 | 212 (84.13%) | 12 (4.76%) | 28 (11.11%) | 0.83 | 0.83 |
| hero rank | 84 | 71 (84.52%) | 0 (0.00%) | 13 (15.48%) | 1.00 | - |
| hero suit | 84 | 58 (69.05%) | 13 (15.48%) | 13 (15.48%) | 1.00 | 1.00 |
| board rank | 75 | 64 (85.33%) | 0 (0.00%) | 11 (14.67%) | 1.00 | - |
| board suit | 75 | 64 (85.33%) | 0 (0.00%) | 11 (14.67%) | 1.00 | - |
| board count | 42 | 40 (95.24%) | 2 (4.76%) | 0 (0.00%) | - | - |
| pot | 42 | 21 (50.00%) | 5 (11.90%) | 16 (38.10%) | 0.88 | 0.85 |
| acting seat | 39 | 32 (82.05%) | 0 (0.00%) | 7 (17.95%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1742 | 1395 (80.08%) | 70 (4.02%) | 277 (15.90%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 3/45 (6.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.684 / 1.828 / 1.982 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.189 / 0.245 / 0.250 |
| residual | 0.158 / 0.164 / 0.164 |
| sharpness | 110.418 / 237.699 / 262.338 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 307 worse, 0 better, 1435 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 41 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 44 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 0 | 12 | 0 |
| hero suit | 14 | 0 | 0 | 0 | 0 | 12 | 0 |
| board rank | 1 | 0 | 0 | 0 | 5 | 5 | 0 |
| board suit | 1 | 0 | 0 | 0 | 5 | 5 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 285 | 0 | 0 | 0 | 10 | 34 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1272.4 / 2408.7 / 2870.3 | 45 |
| camera path: capture | 0.0 / 0.0 / 2.3 | 45 |
| camera path: quality | 96.9 / 302.5 / 345.7 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 7.8 / 16.5 / 20.9 | 45 |
| reader: cards | 120.5 / 275.0 / 323.7 | 45 |
| reader: layout | 612.0 / 1229.1 / 1364.2 | 45 |
| reader: ocr | 2573.6 / 4413.7 / 5476.5 | 45 |
| read (whole, confirmations included) | 3712.0 / 6975.2 / 9616.9 | 45 |
| end to end (acquire + read) | 4924.6 / 7825.3 / 11996.5 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5721.8 / 11377.2 / 14347.5.
Whole run (both reads of every picture, stability reads): CPU 305.9 s (6798 ms per picture), wall 249.1 s, peak memory of the process so far 846 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 5.0, true 0.0
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_1.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_0.png: read None, true 'J'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_0.png: read None, true 'J'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_1.png: read None, true '6'
- board rank | card recognition: examples/camera_phone-hard_geom/board_rank_card_2.png: read None, true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess J', true 'J'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess J', true 'J'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess 8', true '6'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_geom/board_suit_card_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read 's', true 'c'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read 's', true 'c'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read 's', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308115; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 178 (65.93%) | 0 (0.00%) | 92 (34.07%) | - | - |
| stack | 270 | 83 (30.74%) | 18 (6.67%) | 169 (62.59%) | 0.91 | 0.88 |
| bet | 225 | 174 (77.33%) | 10 (4.44%) | 41 (18.22%) | 0.77 | 0.76 |
| in hand | 210 | 96 (45.71%) | 8 (3.81%) | 106 (50.48%) | 0.77 | 0.76 |
| position | 252 | 74 (29.37%) | 8 (3.17%) | 170 (67.46%) | 0.83 | 0.83 |
| hero rank | 84 | 65 (77.38%) | 8 (9.52%) | 11 (13.10%) | 1.00 | 1.00 |
| hero suit | 84 | 68 (80.95%) | 5 (5.95%) | 11 (13.10%) | 1.00 | 1.00 |
| board rank | 75 | 52 (69.33%) | 6 (8.00%) | 17 (22.67%) | 1.00 | 1.00 |
| board suit | 75 | 54 (72.00%) | 4 (5.33%) | 17 (22.67%) | 1.00 | 1.00 |
| board count | 42 | 39 (92.86%) | 3 (7.14%) | 0 (0.00%) | - | - |
| pot | 42 | 2 (4.76%) | 1 (2.38%) | 39 (92.86%) | 0.89 | 0.85 |
| acting seat | 41 | 24 (58.54%) | 3 (7.32%) | 14 (34.15%) | - | - |
| to call | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.86 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1718 | 956 (55.65%) | 74 (4.31%) | 688 (40.05%) |  |  |
| button (the button seat's position, counted above) | 42 | 16 (38.10%) | 0 (0.00%) | 26 (61.90%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.472 / 1.673 / 1.912 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.189 / 0.245 / 0.250 |
| residual | 0.158 / 0.164 / 0.164 |
| sharpness | 267.496 / 598.157 / 630.373 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 720 worse, 0 better, 996 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 187 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 99 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 178 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 8 | 0 | 0 | 0 | 0 | 11 | 0 |
| hero suit | 5 | 0 | 0 | 0 | 0 | 11 | 0 |
| board rank | 11 | 0 | 0 | 0 | 0 | 12 | 0 |
| board suit | 9 | 0 | 0 | 0 | 0 | 12 | 0 |
| board count | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 37 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 15 | 0 | 0 | 0 | 0 | 0 | 2 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 696 | 0 | 0 | 0 | 0 | 46 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1050.0 / 2742.0 / 3544.7 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 114.0 / 328.4 / 359.4 | 45 |
| camera path: tone | 8.3 / 25.1 / 37.7 | 45 |
| camera path: warp | 6.5 / 16.9 / 19.5 | 45 |
| reader: cards | 150.4 / 340.2 / 510.1 | 45 |
| reader: layout | 1072.9 / 3890.6 / 4145.7 | 45 |
| reader: ocr | 2378.4 / 4189.9 / 4203.9 | 45 |
| read (whole, confirmations included) | 4314.9 / 6248.2 / 9920.4 | 45 |
| end to end (acquire + read) | 5502.7 / 8513.2 / 11311.5 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7120.7 / 10153.0 / 13501.5.
Whole run (both reads of every picture, stability reads): CPU 326.9 s (7264 ms per picture), wall 265.0 s, peak memory of the process so far 1024 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read 0, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_1.png: read 3, true 4
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_2.png: read 3, true 4
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_0.png: read None, true 'J'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_2.png: read None, true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess J', true 'J'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess Q', true 'Q'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read 'T', true 'J'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read 'J', true 'T'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_2.png: read 'T', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read 's', true 'c'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read 's', true 'c'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_2.png: read 's', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 2.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308115; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 178 (65.93%) | 0 (0.00%) | 92 (34.07%) | - | - |
| stack | 270 | 83 (30.74%) | 18 (6.67%) | 169 (62.59%) | 0.91 | 0.88 |
| bet | 225 | 174 (77.33%) | 10 (4.44%) | 41 (18.22%) | 0.77 | 0.76 |
| in hand | 210 | 96 (45.71%) | 8 (3.81%) | 106 (50.48%) | 0.77 | 0.76 |
| position | 252 | 74 (29.37%) | 8 (3.17%) | 170 (67.46%) | 0.83 | 0.83 |
| hero rank | 84 | 65 (77.38%) | 8 (9.52%) | 11 (13.10%) | 1.00 | 1.00 |
| hero suit | 84 | 68 (80.95%) | 5 (5.95%) | 11 (13.10%) | 1.00 | 1.00 |
| board rank | 75 | 52 (69.33%) | 6 (8.00%) | 17 (22.67%) | 1.00 | 1.00 |
| board suit | 75 | 54 (72.00%) | 4 (5.33%) | 17 (22.67%) | 1.00 | 1.00 |
| board count | 42 | 39 (92.86%) | 3 (7.14%) | 0 (0.00%) | - | - |
| pot | 42 | 2 (4.76%) | 1 (2.38%) | 39 (92.86%) | 0.89 | 0.85 |
| acting seat | 41 | 24 (58.54%) | 3 (7.32%) | 14 (34.15%) | - | - |
| to call | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.86 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1718 | 956 (55.65%) | 74 (4.31%) | 688 (40.05%) |  |  |
| button (the button seat's position, counted above) | 42 | 16 (38.10%) | 0 (0.00%) | 26 (61.90%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.472 / 1.673 / 1.912 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.189 / 0.245 / 0.250 |
| residual | 0.158 / 0.164 / 0.164 |
| sharpness | 267.496 / 598.157 / 630.373 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 720 worse, 0 better, 996 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 187 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 99 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 178 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 8 | 0 | 0 | 0 | 0 | 11 | 0 |
| hero suit | 5 | 0 | 0 | 0 | 0 | 11 | 0 |
| board rank | 11 | 0 | 0 | 0 | 0 | 12 | 0 |
| board suit | 9 | 0 | 0 | 0 | 0 | 12 | 0 |
| board count | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 37 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 15 | 0 | 0 | 0 | 0 | 0 | 2 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 696 | 0 | 0 | 0 | 0 | 46 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1442.6 / 2224.4 / 2540.3 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 110.4 / 403.9 / 440.4 | 45 |
| camera path: tone | 9.2 / 23.9 / 28.4 | 45 |
| camera path: warp | 8.5 / 18.9 / 22.5 | 45 |
| reader: cards | 130.4 / 377.6 / 440.4 | 45 |
| reader: layout | 1174.5 / 3691.9 / 4347.8 | 45 |
| reader: ocr | 2576.3 / 4309.9 / 4676.4 | 45 |
| read (whole, confirmations included) | 4346.8 / 7474.1 / 10047.1 | 45 |
| end to end (acquire + read) | 5789.4 / 8804.8 / 11487.0 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7575.2 / 10710.8 / 14288.3.
Whole run (both reads of every picture, stability reads): CPU 335.4 s (7454 ms per picture), wall 269.4 s, peak memory of the process so far 1024 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read 0, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard/board_count_capture_1.png: read 3, true 4
- board count | capture: examples/camera_phone-hard/board_count_capture_2.png: read 3, true 4
- board rank | capture: examples/camera_phone-hard/board_rank_capture_0.png: read None, true 'J'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_2.png: read None, true 'Q'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess J', true 'J'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess 6', true '6'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess Q', true 'Q'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read 'T', true 'J'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read 'J', true 'T'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_2.png: read 'T', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read 's', true 'c'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read 's', true 'c'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_2.png: read 's', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 2.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308115; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 84 (31.11%) | 0 (0.00%) | 186 (68.89%) | - | - |
| stack | 270 | 39 (14.44%) | 6 (2.22%) | 225 (83.33%) | 0.91 | 0.89 |
| bet | 225 | 174 (77.33%) | 4 (1.78%) | 47 (20.89%) | 0.87 | 0.75 |
| in hand | 210 | 22 (10.48%) | 0 (0.00%) | 188 (89.52%) | 0.77 | - |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 84 | 10 (11.90%) | 0 (0.00%) | 74 (88.10%) | 1.00 | - |
| hero suit | 84 | 10 (11.90%) | 0 (0.00%) | 74 (88.10%) | 1.00 | - |
| board rank | 75 | 0 (0.00%) | 0 (0.00%) | 75 (100.00%) | - | - |
| board suit | 75 | 0 (0.00%) | 0 (0.00%) | 75 (100.00%) | - | - |
| board count | 42 | 21 (50.00%) | 21 (50.00%) | 0 (0.00%) | - | - |
| pot | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| acting seat | 39 | 3 (7.69%) | 0 (0.00%) | 36 (92.31%) | - | - |
| to call | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.84 | - |
| hero to act | 39 | 33 (84.62%) | 0 (0.00%) | 6 (15.38%) | 0.84 | - |
| **all fields** | 1716 | 399 (23.25%) | 31 (1.81%) | 1286 (74.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.440 / 7.132 / 7.681 |
| glare | 0.000 / 0.736 / 0.745 |
| exposure | 0.226 / 0.751 / 0.759 |
| residual | 0.063 / 0.064 / 0.064 |
| sharpness | 74.726 / 205.372 / 302.267 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 1277 worse, 0 better, 439 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 186 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 231 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 173 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 63 | 0 | 0 | 0 | 3 | 8 | 0 |
| hero suit | 63 | 0 | 0 | 0 | 3 | 8 | 0 |
| board rank | 69 | 0 | 0 | 0 | 6 | 0 | 0 |
| board suit | 69 | 0 | 0 | 0 | 6 | 0 | 0 |
| board count | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 39 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1265 | 0 | 0 | 0 | 18 | 16 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 984.0 / 2198.2 / 2338.7 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 72.7 / 261.0 / 289.3 | 45 |
| camera path: tone | 7.3 / 23.3 / 29.0 | 45 |
| camera path: warp | 5.7 / 14.6 / 19.2 | 45 |
| reader: cards | 46.1 / 457.5 / 663.5 | 45 |
| reader: layout | 582.2 / 1248.6 / 1673.9 | 45 |
| reader: ocr | 1085.1 / 2211.7 / 3949.2 | 45 |
| read (whole, confirmations included) | 1870.2 / 3404.0 / 4884.6 | 45 |
| end to end (acquire + read) | 3085.6 / 4939.1 / 6226.1 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3502.5 / 5506.3 / 6601.9.
Whole run (both reads of every picture, stability reads): CPU 176.5 s (3921 ms per picture), wall 149.5 s, peak memory of the process so far 1024 MB.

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
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true 'J'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true '6'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true 'Q'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_0.png: read None, true 'J'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_1.png: read None, true '6'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_2.png: read None, true 'Q'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_0.png: read None, true 'd'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_2.png: read None, true 's'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'J'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'T'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess T', true 'J'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true 'J'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308115; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| stack | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| bet | 225 | 171 (76.00%) | 0 (0.00%) | 54 (24.00%) | - | - |
| in hand | 210 | 0 (0.00%) | 0 (0.00%) | 210 (100.00%) | - | - |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 84 | 0 (0.00%) | 0 (0.00%) | 84 (100.00%) | - | - |
| hero suit | 84 | 0 (0.00%) | 0 (0.00%) | 84 (100.00%) | - | - |
| board rank | 75 | 0 (0.00%) | 0 (0.00%) | 75 (100.00%) | - | - |
| board suit | 75 | 0 (0.00%) | 0 (0.00%) | 75 (100.00%) | - | - |
| board count | 42 | 21 (50.00%) | 0 (0.00%) | 21 (50.00%) | - | - |
| pot | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| hero to act | 39 | 30 (76.92%) | 0 (0.00%) | 9 (23.08%) | - | - |
| **all fields** | 1716 | 222 (12.94%) | 0 (0.00%) | 1494 (87.06%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Pictures refused by the channel: 45/45 (blurred 30, glare 15). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.440 / 7.132 / 7.681 |
| glare | 0.000 / 0.736 / 0.745 |
| exposure | 0.226 / 0.751 / 0.759 |
| residual | 0.063 / 0.064 / 0.064 |
| sharpness | 74.726 / 205.372 / 302.267 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 210 | 195 (92.86%) | 0 (0.00%) | 15 (7.14%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board suit | 75 | 69 (92.00%) | 0 (0.00%) | 6 (8.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.87 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1743 | 1703 (97.71%) | 0 (0.00%) | 40 (2.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/45 (80.00%)

Paired, field by field against the read as drawn: 1454 worse, 0 better, 262 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 195 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 79 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 79 | 0 | 0 | 0 | 5 | 0 | 0 |
| board rank | 69 | 0 | 0 | 0 | 6 | 0 | 0 |
| board suit | 69 | 0 | 0 | 0 | 6 | 0 | 0 |
| board count | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 39 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1454 | 0 | 0 | 0 | 22 | 0 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1091.7 / 2067.2 / 2262.9 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 95.4 / 258.8 / 338.5 | 45 |
| camera path: tone | 8.0 / 31.6 / 33.0 | 45 |
| camera path: warp | 6.5 / 18.7 / 23.8 | 45 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 690.4 / 1194.7 / 1479.3.
Whole run (both reads of every picture, stability reads): CPU 34.5 s (767 ms per picture), wall 53.7 s, peak memory of the process so far 1024 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2700 | 1925 (71.30%) | 0 (0.00%) | 775 (28.70%) | - | - |
| stack | 2700 | 1482 (54.89%) | 55 (2.04%) | 1163 (43.07%) | 0.92 | 0.88 |
| bet | 2365 | 2009 (84.95%) | 112 (4.74%) | 244 (10.32%) | 0.82 | 0.78 |
| in hand | 2100 | 1185 (56.43%) | 54 (2.57%) | 861 (41.00%) | 0.77 | 0.75 |
| position | 2520 | 1222 (48.49%) | 236 (9.37%) | 1062 (42.14%) | 0.83 | 0.83 |
| hero rank | 840 | 563 (67.02%) | 18 (2.14%) | 259 (30.83%) | 1.00 | 1.00 |
| hero suit | 840 | 553 (65.83%) | 28 (3.33%) | 259 (30.83%) | 1.00 | 1.00 |
| board rank | 750 | 471 (62.80%) | 12 (1.60%) | 267 (35.60%) | 1.00 | 1.00 |
| board suit | 750 | 475 (63.33%) | 8 (1.07%) | 267 (35.60%) | 1.00 | 1.00 |
| board count | 420 | 364 (86.67%) | 35 (8.33%) | 21 (5.00%) | - | - |
| pot | 420 | 123 (29.29%) | 25 (5.95%) | 272 (64.76%) | 0.87 | 0.85 |
| acting seat | 399 | 256 (64.16%) | 12 (3.01%) | 131 (32.83%) | - | - |
| to call | 90 | 73 (81.11%) | 0 (0.00%) | 17 (18.89%) | 0.85 | - |
| hero to act | 390 | 375 (96.15%) | 0 (0.00%) | 15 (3.85%) | 0.93 | - |
| **all fields** | 17284 | 11076 (64.08%) | 595 (3.44%) | 5613 (32.48%) |  |  |
| button (the button seat's position, counted above) | 420 | 227 (54.05%) | 31 (7.38%) | 162 (38.57%) |  |  |

Complete game states (every field correct): 47/450 (10.44%)
