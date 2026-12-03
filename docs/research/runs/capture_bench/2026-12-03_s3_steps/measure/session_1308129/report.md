# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: tags, portrait, wireframe
- hands per layout: 1
- seed: 1308129
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308129; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 171 (95.00%) | 0 (0.00%) | 9 (5.00%) | - | - |
| stack | 180 | 168 (93.33%) | 0 (0.00%) | 12 (6.67%) | 0.92 | - |
| bet | 162 | 147 (90.74%) | 12 (7.41%) | 3 (1.85%) | 0.80 | 0.83 |
| in hand | 135 | 103 (76.30%) | 14 (10.37%) | 18 (13.33%) | 0.79 | 0.75 |
| position | 162 | 142 (87.65%) | 2 (1.23%) | 18 (11.11%) | 0.83 | 0.83 |
| hero rank | 54 | 44 (81.48%) | 0 (0.00%) | 10 (18.52%) | 1.00 | - |
| hero suit | 54 | 44 (81.48%) | 0 (0.00%) | 10 (18.52%) | 1.00 | - |
| board rank | 27 | 21 (77.78%) | 0 (0.00%) | 6 (22.22%) | 1.00 | - |
| board suit | 27 | 21 (77.78%) | 0 (0.00%) | 6 (22.22%) | 1.00 | - |
| board count | 27 | 26 (96.30%) | 1 (3.70%) | 0 (0.00%) | - | - |
| pot | 27 | 18 (66.67%) | 3 (11.11%) | 6 (22.22%) | 0.88 | 0.85 |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 959 (88.06%) | 32 (2.94%) | 98 (9.00%) |  |  |
| button (the button seat's position, counted above) | 27 | 25 (92.59%) | 0 (0.00%) | 2 (7.41%) |  |  |

Complete game states (every field correct): 12/30 (40.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 105 worse, 0 better, 984 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 22 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board rank | 3 | 0 | 0 | 0 | 0 | 3 | 0 |
| board suit | 3 | 0 | 0 | 0 | 0 | 3 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 91 | 0 | 0 | 0 | 0 | 26 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 852.5 / 1785.9 / 2240.2 | 30 |
| reader: cards | 124.0 / 287.6 / 317.0 | 30 |
| reader: layout | 341.3 / 798.4 / 856.4 | 30 |
| reader: ocr | 2768.2 / 5224.9 / 6463.7 | 30 |
| read (whole, confirmations included) | 3468.8 / 8071.6 / 9613.0 | 30 |
| end to end (acquire + read) | 4231.2 / 9434.8 / 10603.4 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5434.3 / 13137.4 / 15319.8.
Whole run (both reads of every picture, stability reads): CPU 338.1 s (11269 ms per picture), wall 241.2 s, peak memory of the process so far 770 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 1.0, true 0.0
- board count | capture: examples/camera_phone-nominal_raw/board_count_capture_0.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal_raw/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_phone-nominal_raw/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_phone-nominal_raw/board_rank_capture_2.png: read None, true 'A'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_0.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_1.png: read 'guess 7', true '7'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | capture: examples/camera_phone-nominal_raw/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal_raw/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_phone-nominal_raw/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_1.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'BB', true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read 7.0, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308129; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 181 | 176 (97.24%) | 1 (0.55%) | 4 (2.21%) | - | - |
| stack | 180 | 168 (93.33%) | 0 (0.00%) | 12 (6.67%) | 0.92 | - |
| bet | 162 | 148 (91.36%) | 8 (4.94%) | 6 (3.70%) | 0.80 | 0.85 |
| in hand | 135 | 111 (82.22%) | 9 (6.67%) | 15 (11.11%) | 0.79 | 0.75 |
| position | 162 | 143 (88.27%) | 4 (2.47%) | 15 (9.26%) | 0.83 | 0.83 |
| hero rank | 54 | 44 (81.48%) | 0 (0.00%) | 10 (18.52%) | 1.00 | - |
| hero suit | 54 | 44 (81.48%) | 0 (0.00%) | 10 (18.52%) | 1.00 | - |
| board rank | 27 | 18 (66.67%) | 0 (0.00%) | 9 (33.33%) | 1.00 | - |
| board suit | 27 | 18 (66.67%) | 0 (0.00%) | 9 (33.33%) | 1.00 | - |
| board count | 27 | 25 (92.59%) | 2 (7.41%) | 0 (0.00%) | - | - |
| pot | 27 | 17 (62.96%) | 1 (3.70%) | 9 (33.33%) | 0.89 | 0.85 |
| acting seat | 24 | 23 (95.83%) | 0 (0.00%) | 1 (4.17%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1090 | 965 (88.53%) | 25 (2.29%) | 100 (9.17%) |  |  |
| button (the button seat's position, counted above) | 27 | 25 (92.59%) | 0 (0.00%) | 2 (7.41%) |  |  |

Complete game states (every field correct): 12/30 (40.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.191 / 1.557 / 1.625 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.176 / 0.178 |
| residual | 0.063 / 0.069 / 0.069 |
| sharpness | 291.237 / 407.728 / 447.560 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 99 worse, 0 better, 990 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 14 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board rank | 6 | 0 | 0 | 0 | 0 | 3 | 0 |
| board suit | 6 | 0 | 0 | 0 | 0 | 3 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 85 | 1 | 0 | 0 | 0 | 26 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 824.6 / 1771.7 / 2592.0 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 87.2 / 226.8 / 254.7 | 30 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 30 |
| camera path: warp | 8.2 / 19.1 / 27.9 | 30 |
| reader: cards | 90.3 / 231.1 / 282.2 | 30 |
| reader: layout | 398.0 / 749.2 / 1035.2 | 30 |
| reader: ocr | 2205.8 / 5340.2 / 6592.5 | 30 |
| read (whole, confirmations included) | 2845.3 / 6951.7 / 7368.7 | 30 |
| end to end (acquire + read) | 3656.8 / 8080.6 / 8723.3 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4971.8 / 12518.2 / 13892.3.
Whole run (both reads of every picture, stability reads): CPU 200.5 s (6685 ms per picture), wall 135.2 s, peak memory of the process so far 777 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 3
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 1.0, true 0.0
- board count | capture: examples/camera_phone-nominal_geom/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-nominal_geom/board_count_capture_1.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_phone-nominal_geom/board_rank_capture_2.png: read None, true 'A'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_0.png: read 'guess 7', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_1.png: read 'guess 4', true '7'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_phone-nominal_geom/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_1.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_0.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 195.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308129; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 181 | 169 (93.37%) | 1 (0.55%) | 11 (6.08%) | - | - |
| stack | 180 | 168 (93.33%) | 0 (0.00%) | 12 (6.67%) | 0.92 | - |
| bet | 162 | 149 (91.98%) | 11 (6.79%) | 2 (1.23%) | 0.80 | 0.85 |
| in hand | 135 | 109 (80.74%) | 3 (2.22%) | 23 (17.04%) | 0.79 | 0.75 |
| position | 162 | 142 (87.65%) | 1 (0.62%) | 19 (11.73%) | 0.83 | 0.83 |
| hero rank | 54 | 40 (74.07%) | 0 (0.00%) | 14 (25.93%) | 1.00 | - |
| hero suit | 54 | 40 (74.07%) | 0 (0.00%) | 14 (25.93%) | 1.00 | - |
| board rank | 27 | 17 (62.96%) | 0 (0.00%) | 10 (37.04%) | 1.00 | - |
| board suit | 27 | 17 (62.96%) | 0 (0.00%) | 10 (37.04%) | 1.00 | - |
| board count | 27 | 25 (92.59%) | 2 (7.41%) | 0 (0.00%) | - | - |
| pot | 27 | 18 (66.67%) | 3 (11.11%) | 6 (22.22%) | 0.90 | 0.85 |
| acting seat | 24 | 23 (95.83%) | 0 (0.00%) | 1 (4.17%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1090 | 947 (86.88%) | 21 (1.93%) | 122 (11.19%) |  |  |
| button (the button seat's position, counted above) | 27 | 25 (92.59%) | 0 (0.00%) | 2 (7.41%) |  |  |

Complete game states (every field correct): 13/30 (43.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.223 / 1.608 / 1.659 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.176 / 0.178 |
| residual | 0.063 / 0.069 / 0.069 |
| sharpness | 342.519 / 456.854 / 499.383 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 117 worse, 0 better, 972 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 11 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 12 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 12 | 0 |
| board rank | 6 | 0 | 0 | 0 | 0 | 4 | 0 |
| board suit | 6 | 0 | 0 | 0 | 0 | 4 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 95 | 1 | 0 | 0 | 2 | 32 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1123.7 / 2137.4 / 3360.2 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 112.3 / 409.9 / 515.8 | 30 |
| camera path: tone | 10.6 / 43.5 / 50.6 | 30 |
| camera path: warp | 8.6 / 21.6 / 24.1 | 30 |
| reader: cards | 94.3 / 283.7 / 329.9 | 30 |
| reader: layout | 466.5 / 1142.4 / 1242.5 | 30 |
| reader: ocr | 2074.7 / 5362.1 / 5650.4 | 30 |
| read (whole, confirmations included) | 2916.7 / 6519.3 / 7505.4 | 30 |
| end to end (acquire + read) | 4219.3 / 8400.8 / 9014.8 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5362.4 / 10490.8 / 13213.3.
Whole run (both reads of every picture, stability reads): CPU 186.9 s (6230 ms per picture), wall 143.0 s, peak memory of the process so far 777 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 1.0, true 0.0
- board count | capture: examples/camera_phone-nominal_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-nominal_tone/board_count_capture_1.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_phone-nominal_tone/board_rank_capture_2.png: read None, true 'A'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_0.png: read 'guess 7', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_1.png: read 'guess 4', true '7'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_phone-nominal_tone/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_1.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 4', true 'A'
- hero suit | capture: examples/camera_phone-nominal_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'h'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'SB', true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read 7.0, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_0.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308129; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 181 | 169 (93.37%) | 1 (0.55%) | 11 (6.08%) | - | - |
| stack | 180 | 168 (93.33%) | 0 (0.00%) | 12 (6.67%) | 0.92 | - |
| bet | 162 | 149 (91.98%) | 11 (6.79%) | 2 (1.23%) | 0.80 | 0.85 |
| in hand | 135 | 109 (80.74%) | 3 (2.22%) | 23 (17.04%) | 0.79 | 0.75 |
| position | 162 | 142 (87.65%) | 1 (0.62%) | 19 (11.73%) | 0.83 | 0.83 |
| hero rank | 54 | 40 (74.07%) | 0 (0.00%) | 14 (25.93%) | 1.00 | - |
| hero suit | 54 | 40 (74.07%) | 0 (0.00%) | 14 (25.93%) | 1.00 | - |
| board rank | 27 | 17 (62.96%) | 0 (0.00%) | 10 (37.04%) | 1.00 | - |
| board suit | 27 | 17 (62.96%) | 0 (0.00%) | 10 (37.04%) | 1.00 | - |
| board count | 27 | 25 (92.59%) | 2 (7.41%) | 0 (0.00%) | - | - |
| pot | 27 | 18 (66.67%) | 3 (11.11%) | 6 (22.22%) | 0.90 | 0.85 |
| acting seat | 24 | 23 (95.83%) | 0 (0.00%) | 1 (4.17%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1090 | 947 (86.88%) | 21 (1.93%) | 122 (11.19%) |  |  |
| button (the button seat's position, counted above) | 27 | 25 (92.59%) | 0 (0.00%) | 2 (7.41%) |  |  |

Complete game states (every field correct): 13/30 (43.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.223 / 1.608 / 1.659 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.176 / 0.178 |
| residual | 0.063 / 0.069 / 0.069 |
| sharpness | 342.519 / 456.854 / 499.383 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 117 worse, 0 better, 972 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 11 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 12 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 12 | 0 |
| board rank | 6 | 0 | 0 | 0 | 0 | 4 | 0 |
| board suit | 6 | 0 | 0 | 0 | 0 | 4 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 95 | 1 | 0 | 0 | 2 | 32 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 898.6 / 1944.0 / 2264.7 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 100.9 / 299.7 / 319.1 | 30 |
| camera path: tone | 10.3 / 28.5 / 31.1 | 30 |
| camera path: warp | 7.9 / 16.6 / 22.2 | 30 |
| reader: cards | 98.6 / 290.6 / 319.4 | 30 |
| reader: layout | 393.1 / 895.7 / 1459.7 | 30 |
| reader: ocr | 2349.8 / 4742.7 / 5238.8 | 30 |
| read (whole, confirmations included) | 2857.6 / 5793.4 / 6081.5 | 30 |
| end to end (acquire + read) | 4117.6 / 6784.0 / 7401.2 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5331.3 / 9525.2 / 10337.9.
Whole run (both reads of every picture, stability reads): CPU 181.2 s (6039 ms per picture), wall 140.3 s, peak memory of the process so far 777 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 0
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 5.0, true 0.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 1.0, true 0.0
- board count | capture: examples/camera_phone-nominal/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-nominal/board_count_capture_1.png: read 0, true 3
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_phone-nominal/board_rank_capture_2.png: read None, true 'A'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_0.png: read 'guess 7', true '2'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_1.png: read 'guess 4', true '7'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_phone-nominal/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_1.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_0.png: read None, true 'K'
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 4', true 'A'
- hero suit | capture: examples/camera_phone-nominal/hero_suit_capture_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'h'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'SB', true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read 7.0, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-nominal/seat_layout_0.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308129; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 133 (73.89%) | 0 (0.00%) | 47 (26.11%) | - | - |
| stack | 180 | 100 (55.56%) | 3 (1.67%) | 77 (42.78%) | 0.92 | 0.90 |
| bet | 162 | 131 (80.86%) | 11 (6.79%) | 20 (12.35%) | 0.79 | 0.75 |
| in hand | 135 | 66 (48.89%) | 16 (11.85%) | 53 (39.26%) | 0.80 | 0.75 |
| position | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| hero rank | 54 | 46 (85.19%) | 0 (0.00%) | 8 (14.81%) | 1.00 | - |
| hero suit | 54 | 46 (85.19%) | 0 (0.00%) | 8 (14.81%) | 1.00 | - |
| board rank | 27 | 12 (44.44%) | 0 (0.00%) | 15 (55.56%) | 1.00 | - |
| board suit | 27 | 12 (44.44%) | 0 (0.00%) | 15 (55.56%) | 1.00 | - |
| board count | 27 | 22 (81.48%) | 5 (18.52%) | 0 (0.00%) | - | - |
| pot | 27 | 16 (59.26%) | 0 (0.00%) | 11 (40.74%) | 0.90 | - |
| acting seat | 24 | 14 (58.33%) | 0 (0.00%) | 10 (41.67%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1089 | 628 (57.67%) | 35 (3.21%) | 426 (39.12%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) |  |  |

Complete game states (every field correct): 1/30 (3.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 436 worse, 0 better, 653 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 80 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 59 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| board rank | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| board suit | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| board count | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 432 | 0 | 0 | 0 | 0 | 16 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 939.7 / 2090.8 / 3350.0 | 30 |
| reader: cards | 330.0 / 869.6 / 1168.5 | 30 |
| reader: layout | 258.8 / 690.0 / 849.5 | 30 |
| reader: ocr | 3116.7 / 5590.7 / 6232.3 | 30 |
| read (whole, confirmations included) | 4063.7 / 7289.1 / 8635.6 | 30 |
| end to end (acquire + read) | 5033.3 / 7967.6 / 9320.2 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7148.1 / 10668.0 / 14602.5.
Whole run (both reads of every picture, stability reads): CPU 230.8 s (7694 ms per picture), wall 160.9 s, peak memory of the process so far 777 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 5.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 1.0
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_2.png: read None, true 'A'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_2.png: read None, true 's'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 6', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308129; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 130 (72.22%) | 0 (0.00%) | 50 (27.78%) | - | - |
| stack | 180 | 113 (62.78%) | 2 (1.11%) | 65 (36.11%) | 0.92 | 0.85 |
| bet | 162 | 131 (80.86%) | 10 (6.17%) | 21 (12.96%) | 0.79 | 0.75 |
| in hand | 135 | 67 (49.63%) | 17 (12.59%) | 51 (37.78%) | 0.80 | 0.75 |
| position | 162 | 66 (40.74%) | 0 (0.00%) | 96 (59.26%) | 0.83 | - |
| hero rank | 54 | 46 (85.19%) | 0 (0.00%) | 8 (14.81%) | 1.00 | - |
| hero suit | 54 | 46 (85.19%) | 0 (0.00%) | 8 (14.81%) | 1.00 | - |
| board rank | 27 | 18 (66.67%) | 0 (0.00%) | 9 (33.33%) | 1.00 | - |
| board suit | 27 | 18 (66.67%) | 0 (0.00%) | 9 (33.33%) | 1.00 | - |
| board count | 27 | 25 (92.59%) | 2 (7.41%) | 0 (0.00%) | - | - |
| pot | 27 | 16 (59.26%) | 0 (0.00%) | 11 (40.74%) | 0.88 | - |
| acting seat | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1089 | 722 (66.30%) | 31 (2.85%) | 336 (30.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 11 (40.74%) | 0 (0.00%) | 16 (59.26%) |  |  |

Complete game states (every field correct): 2/30 (6.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.549 / 2.195 / 2.268 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.210 / 0.215 / 0.215 |
| residual | 0.179 / 0.188 / 0.188 |
| sharpness | 114.648 / 201.380 / 222.403 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 342 worse, 0 better, 747 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 58 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| board rank | 6 | 0 | 0 | 0 | 0 | 3 | 0 |
| board suit | 6 | 0 | 0 | 0 | 0 | 3 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 332 | 0 | 0 | 0 | 0 | 22 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1379.4 / 2717.4 / 3127.5 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 148.8 / 321.3 / 347.8 | 30 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 30 |
| camera path: warp | 8.8 / 14.9 / 16.0 | 30 |
| reader: cards | 117.6 / 236.6 / 238.6 | 30 |
| reader: layout | 342.0 / 798.7 / 846.2 | 30 |
| reader: ocr | 2373.2 / 4085.4 / 4155.8 | 30 |
| read (whole, confirmations included) | 2879.3 / 6055.5 / 7106.8 | 30 |
| end to end (acquire + read) | 4555.2 / 7515.7 / 8181.8 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5803.1 / 10609.3 / 11594.5.
Whole run (both reads of every picture, stability reads): CPU 194.5 s (6483 ms per picture), wall 147.5 s, peak memory of the process so far 777 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_1.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_2.png: read None, true 'A'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess 4', true '2'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess 4', true '7'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read 8199.0, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308129; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 81 (45.00%) | 0 (0.00%) | 99 (55.00%) | - | - |
| stack | 180 | 53 (29.44%) | 3 (1.67%) | 124 (68.89%) | 0.92 | 0.90 |
| bet | 162 | 116 (71.60%) | 8 (4.94%) | 38 (23.46%) | 0.78 | 0.76 |
| in hand | 135 | 36 (26.67%) | 7 (5.19%) | 92 (68.15%) | 0.80 | 0.75 |
| position | 162 | 34 (20.99%) | 12 (7.41%) | 116 (71.60%) | 0.83 | 0.83 |
| hero rank | 54 | 37 (68.52%) | 4 (7.41%) | 13 (24.07%) | 1.00 | 1.00 |
| hero suit | 54 | 41 (75.93%) | 0 (0.00%) | 13 (24.07%) | 1.00 | - |
| board rank | 27 | 16 (59.26%) | 0 (0.00%) | 11 (40.74%) | 1.00 | - |
| board suit | 27 | 16 (59.26%) | 0 (0.00%) | 11 (40.74%) | 1.00 | - |
| board count | 27 | 25 (92.59%) | 2 (7.41%) | 0 (0.00%) | - | - |
| pot | 27 | 16 (59.26%) | 0 (0.00%) | 11 (40.74%) | 0.89 | - |
| acting seat | 24 | 12 (50.00%) | 3 (12.50%) | 9 (37.50%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1089 | 513 (47.11%) | 39 (3.58%) | 537 (49.31%) |  |  |
| button (the button seat's position, counted above) | 27 | 11 (40.74%) | 1 (3.70%) | 15 (55.56%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.589 / 2.329 / 2.493 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.210 / 0.215 / 0.215 |
| residual | 0.179 / 0.188 / 0.188 |
| sharpness | 359.150 / 528.136 / 552.541 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 551 worse, 0 better, 538 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 99 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 127 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 89 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 128 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 0 | 13 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board rank | 6 | 0 | 0 | 0 | 0 | 5 | 0 |
| board suit | 6 | 0 | 0 | 0 | 0 | 5 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 527 | 0 | 0 | 0 | 0 | 36 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1478.1 / 2960.3 / 3124.6 | 30 |
| camera path: capture | 0.0 / 0.0 / 2.9 | 30 |
| camera path: quality | 173.2 / 452.1 / 526.5 | 30 |
| camera path: tone | 13.3 / 32.9 / 54.1 | 30 |
| camera path: warp | 9.6 / 18.0 / 20.0 | 30 |
| reader: cards | 88.4 / 288.3 / 299.5 | 30 |
| reader: layout | 901.6 / 1778.0 / 1915.2 | 30 |
| reader: ocr | 2950.3 / 4906.3 / 5123.6 | 30 |
| read (whole, confirmations included) | 4551.0 / 6645.0 / 6954.5 | 30 |
| end to end (acquire + read) | 6123.8 / 8368.7 / 8867.5 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7813.0 / 10479.9 / 12896.2.
Whole run (both reads of every picture, stability reads): CPU 231.5 s (7718 ms per picture), wall 186.2 s, peak memory of the process so far 818 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read 3, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read 3, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 5.0
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_1.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_2.png: read None, true 'A'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess 4', true '7'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read 'K', true 'A'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read 'K', true 'A'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_2.png: read 'K', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308129; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 81 (45.00%) | 0 (0.00%) | 99 (55.00%) | - | - |
| stack | 180 | 53 (29.44%) | 3 (1.67%) | 124 (68.89%) | 0.92 | 0.90 |
| bet | 162 | 116 (71.60%) | 8 (4.94%) | 38 (23.46%) | 0.78 | 0.76 |
| in hand | 135 | 36 (26.67%) | 7 (5.19%) | 92 (68.15%) | 0.80 | 0.75 |
| position | 162 | 34 (20.99%) | 12 (7.41%) | 116 (71.60%) | 0.83 | 0.83 |
| hero rank | 54 | 37 (68.52%) | 4 (7.41%) | 13 (24.07%) | 1.00 | 1.00 |
| hero suit | 54 | 41 (75.93%) | 0 (0.00%) | 13 (24.07%) | 1.00 | - |
| board rank | 27 | 16 (59.26%) | 0 (0.00%) | 11 (40.74%) | 1.00 | - |
| board suit | 27 | 16 (59.26%) | 0 (0.00%) | 11 (40.74%) | 1.00 | - |
| board count | 27 | 25 (92.59%) | 2 (7.41%) | 0 (0.00%) | - | - |
| pot | 27 | 16 (59.26%) | 0 (0.00%) | 11 (40.74%) | 0.89 | - |
| acting seat | 24 | 12 (50.00%) | 3 (12.50%) | 9 (37.50%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1089 | 513 (47.11%) | 39 (3.58%) | 537 (49.31%) |  |  |
| button (the button seat's position, counted above) | 27 | 11 (40.74%) | 1 (3.70%) | 15 (55.56%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.589 / 2.329 / 2.493 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.210 / 0.215 / 0.215 |
| residual | 0.179 / 0.188 / 0.188 |
| sharpness | 359.150 / 528.136 / 552.541 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 551 worse, 0 better, 538 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 99 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 127 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 89 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 128 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 0 | 13 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board rank | 6 | 0 | 0 | 0 | 0 | 5 | 0 |
| board suit | 6 | 0 | 0 | 0 | 0 | 5 | 0 |
| board count | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 527 | 0 | 0 | 0 | 0 | 36 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1380.5 / 2425.4 / 3158.7 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 123.6 / 394.8 / 444.7 | 30 |
| camera path: tone | 9.8 / 25.0 / 31.6 | 30 |
| camera path: warp | 7.8 / 16.4 / 16.6 | 30 |
| reader: cards | 105.0 / 243.5 / 292.3 | 30 |
| reader: layout | 826.8 / 2282.6 / 2454.9 | 30 |
| reader: ocr | 2959.9 / 5759.5 / 6201.5 | 30 |
| read (whole, confirmations included) | 4011.6 / 8198.6 / 9083.7 | 30 |
| end to end (acquire + read) | 5450.3 / 9337.7 / 10837.6 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7982.7 / 11523.8 / 13635.6.
Whole run (both reads of every picture, stability reads): CPU 242.4 s (8080 ms per picture), wall 180.6 s, peak memory of the process so far 818 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read 3, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read 3, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 5.0
- board count | capture: examples/camera_phone-hard/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_phone-hard/board_count_capture_1.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_2.png: read None, true 'A'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess 4', true '7'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read 'K', true 'A'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read 'K', true 'A'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_2.png: read 'K', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308129; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 62 (34.44%) | 0 (0.00%) | 118 (65.56%) | - | - |
| stack | 180 | 33 (18.33%) | 2 (1.11%) | 145 (80.56%) | 0.92 | 0.92 |
| bet | 162 | 111 (68.52%) | 4 (2.47%) | 47 (29.01%) | 0.80 | 0.79 |
| in hand | 135 | 19 (14.07%) | 2 (1.48%) | 114 (84.44%) | 0.80 | 0.75 |
| position | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| hero rank | 54 | 6 (11.11%) | 0 (0.00%) | 48 (88.89%) | 1.00 | - |
| hero suit | 54 | 6 (11.11%) | 0 (0.00%) | 48 (88.89%) | 1.00 | - |
| board rank | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| board suit | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| board count | 27 | 18 (66.67%) | 9 (33.33%) | 0 (0.00%) | - | - |
| pot | 27 | 2 (7.41%) | 0 (0.00%) | 25 (92.59%) | 0.92 | - |
| acting seat | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| **all fields** | 1089 | 287 (26.35%) | 17 (1.56%) | 785 (72.08%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.263 / 7.180 / 7.584 |
| glare | 0.263 / 0.647 / 0.649 |
| exposure | 0.393 / 0.691 / 0.691 |
| residual | 0.069 / 0.074 / 0.074 |
| sharpness | 63.245 / 112.104 / 149.483 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 777 worse, 0 better, 312 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 118 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 147 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 106 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 33 | 0 | 0 | 0 | 5 | 10 | 0 |
| hero suit | 33 | 0 | 0 | 0 | 5 | 10 | 0 |
| board rank | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| board suit | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| board count | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 22 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 759 | 0 | 0 | 0 | 10 | 20 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1216.0 / 2469.0 / 3463.6 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 134.5 / 289.4 / 311.1 | 30 |
| camera path: tone | 13.3 / 27.5 / 30.5 | 30 |
| camera path: warp | 8.2 / 17.8 / 21.5 | 30 |
| reader: cards | 69.4 / 427.6 / 602.4 | 30 |
| reader: layout | 304.7 / 1034.0 / 1136.3 | 30 |
| reader: ocr | 1305.9 / 2908.4 / 5767.4 | 30 |
| read (whole, confirmations included) | 1924.8 / 3441.9 / 6245.8 | 30 |
| end to end (acquire + read) | 3011.1 / 5509.1 / 8315.9 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3724.9 / 5261.2 / 9077.9.
Whole run (both reads of every picture, stability reads): CPU 125.9 s (4198 ms per picture), wall 110.1 s, peak memory of the process so far 818 MB.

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
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true '2'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true '7'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true 'A'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 'd'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 'h'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 's'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 4', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess h', true 'h'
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
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308129; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 1 (0.56%) | 0 (0.00%) | 179 (99.44%) | - | - |
| stack | 180 | 0 (0.00%) | 0 (0.00%) | 180 (100.00%) | - | - |
| bet | 162 | 105 (64.81%) | 0 (0.00%) | 57 (35.19%) | - | - |
| in hand | 135 | 0 (0.00%) | 0 (0.00%) | 135 (100.00%) | - | - |
| position | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| hero rank | 54 | 0 (0.00%) | 0 (0.00%) | 54 (100.00%) | - | - |
| hero suit | 54 | 0 (0.00%) | 0 (0.00%) | 54 (100.00%) | - | - |
| board rank | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| board suit | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| board count | 27 | 18 (66.67%) | 0 (0.00%) | 9 (33.33%) | - | - |
| pot | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| acting seat | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| to call | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero to act | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | - | - |
| **all fields** | 1089 | 142 (13.04%) | 0 (0.00%) | 947 (86.96%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Pictures refused by the channel: 29/30 (glare 15, blurred 14). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 1 accepted pictures alone: 8.33% correct, 0 incorrect, 11 missing; complete game states 0/1.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.263 / 7.180 / 7.584 |
| glare | 0.263 / 0.647 / 0.649 |
| exposure | 0.393 / 0.691 / 0.691 |
| residual | 0.069 / 0.074 / 0.074 |
| sharpness | 63.245 / 112.104 / 149.483 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 135 | 125 (92.59%) | 0 (0.00%) | 10 (7.41%) | 0.79 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| hero suit | 54 | 48 (88.89%) | 0 (0.00%) | 6 (11.11%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 0.88 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1089 | 1064 (97.70%) | 0 (0.00%) | 25 (2.30%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 922 worse, 0 better, 167 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 179 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 180 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 125 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 48 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 48 | 0 | 0 | 0 | 6 | 0 | 0 |
| board rank | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| board suit | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| board count | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 24 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 922 | 0 | 0 | 0 | 12 | 0 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1042.1 / 2072.5 / 2641.5 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 97.8 / 511.7 / 612.2 | 30 |
| camera path: tone | 10.0 / 38.6 / 60.5 | 30 |
| camera path: warp | 6.7 / 22.0 / 29.3 | 30 |
| reader: cards | 11.1 / 11.1 / 11.1 | 1 |
| reader: layout | 197.0 / 197.0 / 197.0 | 1 |
| reader: ocr | 1192.4 / 1192.4 / 1192.4 | 1 |
| read (whole, confirmations included) | 1400.5 / 1400.5 / 1400.5 | 1 |
| end to end (acquire + read) | 4211.0 / 4211.0 / 4211.0 | 1 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 712.0 / 1471.8 / 3290.5.
Whole run (both reads of every picture, stability reads): CPU 28.1 s (936 ms per picture), wall 40.1 s, peak memory of the process so far 818 MB.

Examples (pictures as the channel delivered them):

- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1803 | 1173 (65.06%) | 3 (0.17%) | 627 (34.78%) | - | - |
| stack | 1800 | 1024 (56.89%) | 13 (0.72%) | 763 (42.39%) | 0.92 | 0.89 |
| bet | 1620 | 1303 (80.43%) | 83 (5.12%) | 234 (14.44%) | 0.80 | 0.80 |
| in hand | 1350 | 656 (48.59%) | 78 (5.78%) | 616 (45.63%) | 0.79 | 0.75 |
| position | 1620 | 703 (43.40%) | 32 (1.98%) | 885 (54.63%) | 0.83 | 0.83 |
| hero rank | 540 | 340 (62.96%) | 8 (1.48%) | 192 (35.56%) | 1.00 | 1.00 |
| hero suit | 540 | 348 (64.44%) | 0 (0.00%) | 192 (35.56%) | 1.00 | - |
| board rank | 270 | 135 (50.00%) | 0 (0.00%) | 135 (50.00%) | 1.00 | - |
| board suit | 270 | 135 (50.00%) | 0 (0.00%) | 135 (50.00%) | 1.00 | - |
| board count | 270 | 234 (86.67%) | 27 (10.00%) | 9 (3.33%) | - | - |
| pot | 270 | 137 (50.74%) | 10 (3.70%) | 123 (45.56%) | 0.89 | 0.85 |
| acting seat | 240 | 147 (61.25%) | 6 (2.50%) | 87 (36.25%) | - | - |
| to call | 60 | 54 (90.00%) | 0 (0.00%) | 6 (10.00%) | 0.85 | - |
| hero to act | 240 | 234 (97.50%) | 0 (0.00%) | 6 (2.50%) | 0.92 | - |
| **all fields** | 10893 | 6623 (60.80%) | 260 (2.39%) | 4010 (36.81%) |  |  |
| button (the button seat's position, counted above) | 270 | 133 (49.26%) | 2 (0.74%) | 135 (50.00%) |  |  |

Complete game states (every field correct): 53/300 (17.67%)
