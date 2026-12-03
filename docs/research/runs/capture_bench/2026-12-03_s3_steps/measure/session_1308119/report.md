# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: avatars, eight, compact
- hands per layout: 1
- seed: 1308119
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308119; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 248 (98.41%) | 0 (0.00%) | 4 (1.59%) | 0.92 | - |
| bet | 234 | 230 (98.29%) | 4 (1.71%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 195 | 169 (86.67%) | 11 (5.64%) | 15 (7.69%) | 0.77 | 0.75 |
| position | 234 | 210 (89.74%) | 18 (7.69%) | 6 (2.56%) | 0.83 | 0.83 |
| hero rank | 78 | 72 (92.31%) | 0 (0.00%) | 6 (7.69%) | 1.00 | - |
| hero suit | 78 | 72 (92.31%) | 0 (0.00%) | 6 (7.69%) | 1.00 | - |
| board rank | 75 | 65 (86.67%) | 0 (0.00%) | 10 (13.33%) | 1.00 | - |
| board suit | 75 | 65 (86.67%) | 0 (0.00%) | 10 (13.33%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 33 (84.62%) | 0 (0.00%) | 6 (15.38%) | 0.86 | - |
| acting seat | 36 | 34 (94.44%) | 0 (0.00%) | 2 (5.56%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1632 | 1534 (94.00%) | 33 (2.02%) | 65 (3.98%) |  |  |
| button (the button seat's position, counted above) | 39 | 35 (89.74%) | 3 (7.69%) | 1 (2.56%) |  |  |

Complete game states (every field correct): 22/42 (52.38%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 57 worse, 4 better, 1571 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 15 | 0 | 0 | 0 | 0 | 0 | 11 |
| position | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 52 | 0 | 0 | 0 | 0 | 32 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1012.8 / 1809.8 / 2392.2 | 42 |
| reader: cards | 146.3 / 342.1 / 349.7 | 42 |
| reader: layout | 629.6 / 1079.2 / 1291.4 | 42 |
| reader: ocr | 2256.0 / 3541.9 / 4741.6 | 42 |
| read (whole, confirmations included) | 3293.4 / 4725.9 / 5579.5 | 42 |
| end to end (acquire + read) | 4165.9 / 6323.8 / 6567.9 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4918.0 / 7895.4 / 8158.1.
Whole run (both reads of every picture, stability reads): CPU 404.0 s (9619 ms per picture), wall 312.2 s, peak memory of the process so far 714 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 3
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 5.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 5.0
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_0.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_1.png: read 'guess A', true 'A'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_2.png: read 'guess Q', true 'Q'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read True, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 8.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 195.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308119; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 247 (98.02%) | 0 (0.00%) | 5 (1.98%) | 0.92 | - |
| bet | 234 | 230 (98.29%) | 4 (1.71%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 195 | 175 (89.74%) | 10 (5.13%) | 10 (5.13%) | 0.77 | 0.78 |
| position | 234 | 228 (97.44%) | 6 (2.56%) | 0 (0.00%) | 0.83 | 0.83 |
| hero rank | 78 | 72 (92.31%) | 0 (0.00%) | 6 (7.69%) | 1.00 | - |
| hero suit | 78 | 72 (92.31%) | 0 (0.00%) | 6 (7.69%) | 1.00 | - |
| board rank | 75 | 65 (86.67%) | 0 (0.00%) | 10 (13.33%) | 1.00 | - |
| board suit | 75 | 65 (86.67%) | 0 (0.00%) | 10 (13.33%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 31 (79.49%) | 0 (0.00%) | 8 (20.51%) | 0.85 | - |
| acting seat | 36 | 34 (94.44%) | 0 (0.00%) | 2 (5.56%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1632 | 1555 (95.28%) | 20 (1.23%) | 57 (3.49%) |  |  |
| button (the button seat's position, counted above) | 39 | 38 (97.44%) | 1 (2.56%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/42 (57.14%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.112 / 1.247 / 1.267 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.157 / 0.218 / 0.220 |
| residual | 0.057 / 0.057 / 0.057 |
| sharpness | 271.604 / 479.795 / 529.429 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 36 worse, 4 better, 1592 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 9 | 0 | 0 | 0 | 0 | 0 | 11 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 31 | 0 | 0 | 0 | 0 | 32 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 917.0 / 1772.5 / 1839.0 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 76.7 / 171.7 / 229.5 | 42 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 42 |
| camera path: warp | 7.0 / 17.2 / 17.7 | 42 |
| reader: cards | 145.9 / 321.5 / 375.1 | 42 |
| reader: layout | 524.3 / 993.7 / 1143.9 | 42 |
| reader: ocr | 1898.7 / 3255.6 / 4432.4 | 42 |
| read (whole, confirmations included) | 2643.2 / 4332.8 / 5365.6 | 42 |
| end to end (acquire + read) | 3483.4 / 5803.3 / 6854.1 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4635.6 / 6933.1 / 8200.4.
Whole run (both reads of every picture, stability reads): CPU 212.1 s (5051 ms per picture), wall 165.3 s, peak memory of the process so far 745 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 3
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 1.0
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_0.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_1.png: read 'guess A', true 'A'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_2.png: read 'guess Q', true 'Q'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read True, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read True, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read 'BTN', true 'CO'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'SB', true 'BTN'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308119; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 217 (86.11%) | 0 (0.00%) | 35 (13.89%) | - | - |
| stack | 252 | 201 (79.76%) | 0 (0.00%) | 51 (20.24%) | 0.92 | - |
| bet | 216 | 215 (99.54%) | 1 (0.46%) | 0 (0.00%) | 0.80 | 0.75 |
| in hand | 195 | 141 (72.31%) | 5 (2.56%) | 49 (25.13%) | 0.77 | 0.75 |
| position | 234 | 148 (63.25%) | 23 (9.83%) | 63 (26.92%) | 0.83 | 0.83 |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 23 (58.97%) | 0 (0.00%) | 16 (41.03%) | 0.85 | - |
| acting seat | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1614 | 1338 (82.90%) | 29 (1.80%) | 247 (15.30%) |  |  |
| button (the button seat's position, counted above) | 39 | 27 (69.23%) | 2 (5.13%) | 10 (25.64%) |  |  |

Complete game states (every field correct): 12/42 (28.57%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.141 / 1.279 / 1.296 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.157 / 0.218 / 0.220 |
| residual | 0.057 / 0.057 / 0.057 |
| sharpness | 352.222 / 759.885 / 814.162 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 230 worse, 0 better, 1384 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 39 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 86 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 13 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 230 | 0 | 0 | 0 | 0 | 28 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 956.5 / 1915.4 / 3036.7 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 78.5 / 174.8 / 201.2 | 42 |
| camera path: tone | 8.5 / 23.9 / 35.9 | 42 |
| camera path: warp | 6.7 / 17.4 / 19.4 | 42 |
| reader: cards | 133.1 / 317.0 / 383.8 | 42 |
| reader: layout | 651.9 / 1345.0 / 1527.6 | 42 |
| reader: ocr | 1976.4 / 3372.0 / 3825.2 | 42 |
| read (whole, confirmations included) | 2873.2 / 4710.9 / 4842.4 | 42 |
| end to end (acquire + read) | 3910.9 / 5706.9 / 6033.6 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4966.8 / 7970.0 / 8519.8.
Whole run (both reads of every picture, stability reads): CPU 228.6 s (5444 ms per picture), wall 175.8 s, peak memory of the process so far 745 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 17.0
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_0.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_2.png: read 'guess 2', true '2'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308119; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 217 (86.11%) | 0 (0.00%) | 35 (13.89%) | - | - |
| stack | 252 | 201 (79.76%) | 0 (0.00%) | 51 (20.24%) | 0.92 | - |
| bet | 216 | 215 (99.54%) | 1 (0.46%) | 0 (0.00%) | 0.80 | 0.75 |
| in hand | 195 | 141 (72.31%) | 5 (2.56%) | 49 (25.13%) | 0.77 | 0.75 |
| position | 234 | 148 (63.25%) | 23 (9.83%) | 63 (26.92%) | 0.83 | 0.83 |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 23 (58.97%) | 0 (0.00%) | 16 (41.03%) | 0.85 | - |
| acting seat | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1614 | 1338 (82.90%) | 29 (1.80%) | 247 (15.30%) |  |  |
| button (the button seat's position, counted above) | 39 | 27 (69.23%) | 2 (5.13%) | 10 (25.64%) |  |  |

Complete game states (every field correct): 12/42 (28.57%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.141 / 1.279 / 1.296 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.157 / 0.218 / 0.220 |
| residual | 0.057 / 0.057 / 0.057 |
| sharpness | 352.222 / 759.885 / 814.162 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 230 worse, 0 better, 1384 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 39 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 86 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 13 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 230 | 0 | 0 | 0 | 0 | 28 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1064.9 / 1659.4 / 2214.1 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 82.5 / 183.9 / 213.6 | 42 |
| camera path: tone | 9.3 / 18.3 / 22.3 | 42 |
| camera path: warp | 7.2 / 13.1 / 18.1 | 42 |
| reader: cards | 133.7 / 310.8 / 391.9 | 42 |
| reader: layout | 815.5 / 1427.4 / 1485.3 | 42 |
| reader: ocr | 2049.6 / 4436.1 / 5070.2 | 42 |
| read (whole, confirmations included) | 3170.7 / 5500.9 / 6580.2 | 42 |
| end to end (acquire + read) | 4222.2 / 6897.7 / 7688.0 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5049.0 / 8310.9 / 8823.6.
Whole run (both reads of every picture, stability reads): CPU 233.5 s (5561 ms per picture), wall 199.9 s, peak memory of the process so far 793 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 17.0
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_0.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_2.png: read 'guess 2', true '2'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_2.png: read 'guess d', true 'd'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308119; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 196 (77.78%) | 0 (0.00%) | 56 (22.22%) | - | - |
| stack | 252 | 136 (53.97%) | 7 (2.78%) | 109 (43.25%) | 0.92 | 0.85 |
| bet | 234 | 201 (85.90%) | 6 (2.56%) | 27 (11.54%) | 0.83 | 0.75 |
| in hand | 195 | 80 (41.03%) | 15 (7.69%) | 100 (51.28%) | 0.77 | 0.76 |
| position | 234 | 60 (25.64%) | 0 (0.00%) | 174 (74.36%) | 0.83 | - |
| hero rank | 78 | 67 (85.90%) | 0 (0.00%) | 11 (14.10%) | 1.00 | - |
| hero suit | 78 | 67 (85.90%) | 0 (0.00%) | 11 (14.10%) | 1.00 | - |
| board rank | 75 | 60 (80.00%) | 0 (0.00%) | 15 (20.00%) | 1.00 | - |
| board suit | 75 | 60 (80.00%) | 0 (0.00%) | 15 (20.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 12 (30.77%) | 1 (2.56%) | 26 (66.67%) | 0.86 | 0.83 |
| acting seat | 36 | 26 (72.22%) | 0 (0.00%) | 10 (27.78%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1632 | 1049 (64.28%) | 29 (1.78%) | 554 (33.95%) |  |  |
| button (the button seat's position, counted above) | 39 | 10 (25.64%) | 0 (0.00%) | 29 (74.36%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 537 worse, 0 better, 1095 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 116 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 100 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 174 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 10 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 15 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 15 | 0 |
| pot | 24 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 513 | 0 | 0 | 0 | 2 | 50 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 987.6 / 2401.0 / 3559.1 | 42 |
| reader: cards | 109.1 / 328.4 / 356.3 | 42 |
| reader: layout | 538.6 / 993.8 / 1209.2 | 42 |
| reader: ocr | 2603.3 / 5045.2 / 5637.0 | 42 |
| read (whole, confirmations included) | 3280.8 / 5957.7 / 6478.2 | 42 |
| end to end (acquire + read) | 4413.9 / 6741.6 / 7360.8 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5816.0 / 8710.0 / 9191.1.
Whole run (both reads of every picture, stability reads): CPU 259.5 s (6178 ms per picture), wall 204.2 s, peak memory of the process so far 793 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess 4', true '2'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess c', true 'c'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 8', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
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
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308119; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 210 (83.33%) | 0 (0.00%) | 42 (16.67%) | - | - |
| stack | 252 | 149 (59.13%) | 2 (0.79%) | 101 (40.08%) | 0.92 | 0.90 |
| bet | 234 | 208 (88.89%) | 11 (4.70%) | 15 (6.41%) | 0.81 | 0.75 |
| in hand | 195 | 83 (42.56%) | 16 (8.21%) | 96 (49.23%) | 0.77 | 0.76 |
| position | 234 | 36 (15.38%) | 0 (0.00%) | 198 (84.62%) | 0.83 | - |
| hero rank | 78 | 66 (84.62%) | 0 (0.00%) | 12 (15.38%) | 1.00 | - |
| hero suit | 78 | 66 (84.62%) | 0 (0.00%) | 12 (15.38%) | 1.00 | - |
| board rank | 75 | 61 (81.33%) | 0 (0.00%) | 14 (18.67%) | 1.00 | - |
| board suit | 75 | 61 (81.33%) | 0 (0.00%) | 14 (18.67%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 13 (33.33%) | 5 (12.82%) | 21 (53.85%) | 0.87 | 0.85 |
| acting seat | 36 | 29 (80.56%) | 1 (2.78%) | 6 (16.67%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1632 | 1066 (65.32%) | 35 (2.14%) | 531 (32.54%) |  |  |
| button (the button seat's position, counted above) | 39 | 6 (15.38%) | 0 (0.00%) | 33 (84.62%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.888 / 2.308 / 2.318 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.193 / 0.244 / 0.250 |
| residual | 0.173 / 0.191 / 0.191 |
| sharpness | 88.392 / 179.514 / 198.207 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 520 worse, 0 better, 1112 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 103 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 97 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 198 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 2 | 6 | 0 |
| hero suit | 4 | 0 | 0 | 0 | 2 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| pot | 23 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 504 | 0 | 0 | 0 | 4 | 40 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 894.9 / 1831.6 / 2289.2 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 94.2 / 242.2 / 255.2 | 42 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 42 |
| camera path: warp | 5.4 / 12.6 / 16.1 | 42 |
| reader: cards | 134.5 / 295.8 / 338.8 | 42 |
| reader: layout | 454.1 / 905.5 / 1269.0 | 42 |
| reader: ocr | 2135.9 / 3692.6 / 4019.9 | 42 |
| read (whole, confirmations included) | 2959.8 / 4824.7 / 5325.4 | 42 |
| end to end (acquire + read) | 4105.9 / 5849.1 / 6730.9 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5320.1 / 7480.4 / 9186.9.
Whole run (both reads of every picture, stability reads): CPU 241.6 s (5753 ms per picture), wall 180.2 s, peak memory of the process so far 794 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read 4, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess 4', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess 4', true '2'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess A', true 'A'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess s', true 'c'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '9'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_1.png: read None, true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_1.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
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
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308119; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 253 | 108 (42.69%) | 1 (0.40%) | 144 (56.92%) | - | - |
| stack | 252 | 57 (22.62%) | 9 (3.57%) | 186 (73.81%) | 0.92 | 0.88 |
| bet | 216 | 188 (87.04%) | 11 (5.09%) | 17 (7.87%) | 0.78 | 0.77 |
| in hand | 195 | 52 (26.67%) | 1 (0.51%) | 142 (72.82%) | 0.79 | 0.75 |
| position | 234 | 0 (0.00%) | 0 (0.00%) | 234 (100.00%) | - | - |
| hero rank | 78 | 69 (88.46%) | 0 (0.00%) | 9 (11.54%) | 1.00 | - |
| hero suit | 78 | 69 (88.46%) | 0 (0.00%) | 9 (11.54%) | 1.00 | - |
| board rank | 75 | 65 (86.67%) | 0 (0.00%) | 10 (13.33%) | 1.00 | - |
| board suit | 75 | 65 (86.67%) | 0 (0.00%) | 10 (13.33%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 1 (2.56%) | 4 (10.26%) | 34 (87.18%) | 0.89 | 0.85 |
| acting seat | 37 | 17 (45.95%) | 1 (2.70%) | 19 (51.35%) | - | - |
| to call | 9 | 7 (77.78%) | 0 (0.00%) | 2 (22.22%) | 0.79 | - |
| hero to act | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | 0.91 | - |
| **all fields** | 1616 | 772 (47.77%) | 27 (1.67%) | 817 (50.56%) |  |  |
| button (the button seat's position, counted above) | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.903 / 2.320 / 2.436 |
| glare | 0.000 / 0.004 / 0.006 |
| exposure | 0.193 / 0.244 / 0.250 |
| residual | 0.173 / 0.191 / 0.191 |
| sharpness | 284.934 / 545.787 / 556.186 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 796 worse, 0 better, 818 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 195 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 128 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 1 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| pot | 35 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 19 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 790 | 1 | 0 | 0 | 2 | 32 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1091.0 / 2878.1 / 3257.0 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 111.6 / 260.5 / 330.0 | 42 |
| camera path: tone | 8.2 / 24.0 / 30.0 | 42 |
| camera path: warp | 5.9 / 14.0 / 17.7 | 42 |
| reader: cards | 138.8 / 355.3 / 380.0 | 42 |
| reader: layout | 1436.1 / 5736.1 / 6735.7 | 42 |
| reader: ocr | 2025.2 / 4194.4 / 4555.0 | 42 |
| read (whole, confirmations included) | 4006.6 / 8725.1 / 10773.8 | 42 |
| end to end (acquire + read) | 5395.2 / 9338.9 / 11376.1 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6520.7 / 12849.8 / 14332.0.
Whole run (both reads of every picture, stability reads): CPU 323.7 s (7707 ms per picture), wall 261.4 s, peak memory of the process so far 823 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess 8', true '2'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess A', true 'A'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess 4', true 'Q'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess s', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 's'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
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
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read '357.618.001-log', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 0.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308119; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 253 | 108 (42.69%) | 1 (0.40%) | 144 (56.92%) | - | - |
| stack | 252 | 57 (22.62%) | 9 (3.57%) | 186 (73.81%) | 0.92 | 0.88 |
| bet | 216 | 188 (87.04%) | 11 (5.09%) | 17 (7.87%) | 0.78 | 0.77 |
| in hand | 195 | 52 (26.67%) | 1 (0.51%) | 142 (72.82%) | 0.79 | 0.75 |
| position | 234 | 0 (0.00%) | 0 (0.00%) | 234 (100.00%) | - | - |
| hero rank | 78 | 69 (88.46%) | 0 (0.00%) | 9 (11.54%) | 1.00 | - |
| hero suit | 78 | 69 (88.46%) | 0 (0.00%) | 9 (11.54%) | 1.00 | - |
| board rank | 75 | 65 (86.67%) | 0 (0.00%) | 10 (13.33%) | 1.00 | - |
| board suit | 75 | 65 (86.67%) | 0 (0.00%) | 10 (13.33%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 1 (2.56%) | 4 (10.26%) | 34 (87.18%) | 0.89 | 0.85 |
| acting seat | 37 | 17 (45.95%) | 1 (2.70%) | 19 (51.35%) | - | - |
| to call | 9 | 7 (77.78%) | 0 (0.00%) | 2 (22.22%) | 0.79 | - |
| hero to act | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | 0.91 | - |
| **all fields** | 1616 | 772 (47.77%) | 27 (1.67%) | 817 (50.56%) |  |  |
| button (the button seat's position, counted above) | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.903 / 2.320 / 2.436 |
| glare | 0.000 / 0.004 / 0.006 |
| exposure | 0.193 / 0.244 / 0.250 |
| residual | 0.173 / 0.191 / 0.191 |
| sharpness | 284.934 / 545.787 / 556.186 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 796 worse, 0 better, 818 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 195 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 128 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 1 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| pot | 35 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 19 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 790 | 1 | 0 | 0 | 2 | 32 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1188.8 / 2490.1 / 3521.0 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 126.9 / 268.3 / 324.1 | 42 |
| camera path: tone | 9.6 / 25.5 / 32.5 | 42 |
| camera path: warp | 6.9 / 14.7 / 16.7 | 42 |
| reader: cards | 139.5 / 358.9 / 390.0 | 42 |
| reader: layout | 1301.8 / 5622.6 / 6936.7 | 42 |
| reader: ocr | 2187.5 / 4169.9 / 5027.6 | 42 |
| read (whole, confirmations included) | 4482.1 / 8588.7 / 10118.1 | 42 |
| end to end (acquire + read) | 6018.6 / 10154.9 / 11472.3 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7283.4 / 12843.7 / 14004.1.
Whole run (both reads of every picture, stability reads): CPU 337.4 s (8035 ms per picture), wall 272.6 s, peak memory of the process so far 875 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess 8', true '2'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess A', true 'A'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess 4', true 'Q'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess s', true 'c'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 's'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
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
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read '357.618.001-log', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 0.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308119; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 60 (23.81%) | 0 (0.00%) | 192 (76.19%) | - | - |
| stack | 252 | 23 (9.13%) | 1 (0.40%) | 228 (90.48%) | 0.92 | 0.92 |
| bet | 216 | 181 (83.80%) | 0 (0.00%) | 35 (16.20%) | 0.79 | - |
| in hand | 195 | 12 (6.15%) | 0 (0.00%) | 183 (93.85%) | 0.77 | - |
| position | 234 | 7 (2.99%) | 9 (3.85%) | 218 (93.16%) | 0.83 | 0.83 |
| hero rank | 78 | 18 (23.08%) | 0 (0.00%) | 60 (76.92%) | 1.00 | - |
| hero suit | 78 | 18 (23.08%) | 0 (0.00%) | 60 (76.92%) | 1.00 | - |
| board rank | 75 | 21 (28.00%) | 0 (0.00%) | 54 (72.00%) | 1.00 | - |
| board suit | 75 | 21 (28.00%) | 0 (0.00%) | 54 (72.00%) | 1.00 | - |
| board count | 39 | 22 (56.41%) | 17 (43.59%) | 0 (0.00%) | - | - |
| pot | 39 | 1 (2.56%) | 0 (0.00%) | 38 (97.44%) | 0.86 | - |
| acting seat | 36 | 2 (5.56%) | 0 (0.00%) | 34 (94.44%) | - | - |
| to call | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| hero to act | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | - | - |
| **all fields** | 1614 | 413 (25.59%) | 27 (1.67%) | 1174 (72.74%) |  |  |
| button (the button seat's position, counted above) | 39 | 2 (5.13%) | 1 (2.56%) | 36 (92.31%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.344 / 7.047 / 7.172 |
| glare | 0.000 / 0.538 / 0.560 |
| exposure | 0.164 / 0.547 / 0.570 |
| residual | 0.065 / 0.066 / 0.066 |
| sharpness | 110.070 / 264.817 / 327.976 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 1155 worse, 0 better, 459 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 192 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 229 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 168 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 227 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 49 | 0 | 0 | 0 | 4 | 7 | 0 |
| hero suit | 49 | 0 | 0 | 0 | 4 | 7 | 0 |
| board rank | 40 | 0 | 0 | 0 | 5 | 9 | 0 |
| board suit | 40 | 0 | 0 | 0 | 5 | 9 | 0 |
| board count | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 35 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1133 | 0 | 0 | 0 | 18 | 32 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1237.5 / 2264.7 / 2616.7 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 86.8 / 184.7 / 281.6 | 42 |
| camera path: tone | 8.9 / 23.6 / 36.1 | 42 |
| camera path: warp | 6.1 / 16.9 / 19.7 | 42 |
| reader: cards | 59.0 / 520.6 / 684.9 | 42 |
| reader: layout | 625.9 / 1314.3 / 1681.1 | 42 |
| reader: ocr | 1248.5 / 3069.8 / 3328.3 | 42 |
| read (whole, confirmations included) | 2067.5 / 5647.5 / 8017.5 | 42 |
| end to end (acquire + read) | 3523.9 / 7089.2 / 9618.4 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3945.6 / 7739.0 / 12480.6.
Whole run (both reads of every picture, stability reads): CPU 200.6 s (4777 ms per picture), wall 171.3 s, peak memory of the process so far 994 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_bad_tone/board_count_capture_0.png: read 3, true 4
- board count | capture: examples/camera_bad_tone/board_count_capture_1.png: read 3, true 4
- board count | capture: examples/camera_bad_tone/board_count_capture_2.png: read 3, true 4
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true 'K'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true 'K'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true 'K'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_0.png: read None, true 'K'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_1.png: read None, true 'Q'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_2.png: read None, true '2'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_0.png: read 'guess K', true 'Q'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_1.png: read 'guess T', true '2'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_2.png: read 'guess T', true 'A'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 's'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 's'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_1.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_2.png: read None, true 'd'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_0.png: read 'guess c', true 's'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_2.png: read 'guess s', true 'c'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess Q', true 'A'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess c', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 's'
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
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 0.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308119; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| stack | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| bet | 216 | 180 (83.33%) | 0 (0.00%) | 36 (16.67%) | - | - |
| in hand | 195 | 0 (0.00%) | 0 (0.00%) | 195 (100.00%) | - | - |
| position | 234 | 0 (0.00%) | 0 (0.00%) | 234 (100.00%) | - | - |
| hero rank | 78 | 0 (0.00%) | 0 (0.00%) | 78 (100.00%) | - | - |
| hero suit | 78 | 0 (0.00%) | 0 (0.00%) | 78 (100.00%) | - | - |
| board rank | 75 | 0 (0.00%) | 0 (0.00%) | 75 (100.00%) | - | - |
| board suit | 75 | 0 (0.00%) | 0 (0.00%) | 75 (100.00%) | - | - |
| board count | 39 | 18 (46.15%) | 0 (0.00%) | 21 (53.85%) | - | - |
| pot | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| hero to act | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | - | - |
| **all fields** | 1614 | 225 (13.94%) | 0 (0.00%) | 1389 (86.06%) |  |  |
| button (the button seat's position, counted above) | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Pictures refused by the channel: 42/42 (blurred 36, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.344 / 7.047 / 7.172 |
| glare | 0.000 / 0.538 / 0.560 |
| exposure | 0.164 / 0.547 / 0.570 |
| residual | 0.065 / 0.066 / 0.066 |
| sharpness | 110.070 / 264.817 / 327.976 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 195 | 180 (92.31%) | 0 (0.00%) | 15 (7.69%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| hero suit | 78 | 73 (93.59%) | 0 (0.00%) | 5 (6.41%) | 1.00 | - |
| board rank | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board suit | 75 | 66 (88.00%) | 0 (0.00%) | 9 (12.00%) | 1.00 | - |
| board count | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | 0.87 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1632 | 1586 (97.18%) | 0 (0.00%) | 46 (2.82%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 31/42 (73.81%)

Paired, field by field against the read as drawn: 1343 worse, 0 better, 271 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 180 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 73 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 73 | 0 | 0 | 0 | 5 | 0 | 0 |
| board rank | 66 | 0 | 0 | 0 | 9 | 0 | 0 |
| board suit | 66 | 0 | 0 | 0 | 9 | 0 | 0 |
| board count | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 36 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1343 | 0 | 0 | 0 | 28 | 0 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 946.5 / 1839.4 / 2273.3 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 79.6 / 236.5 / 249.1 | 42 |
| camera path: tone | 8.7 / 24.1 / 34.3 | 42 |
| camera path: warp | 5.7 / 14.5 / 21.4 | 42 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 756.3 / 1413.3 / 1535.7.
Whole run (both reads of every picture, stability reads): CPU 35.3 s (840 ms per picture), wall 47.8 s, peak memory of the process so far 994 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2522 | 1620 (64.23%) | 2 (0.08%) | 900 (35.69%) | - | - |
| stack | 2520 | 1319 (52.34%) | 28 (1.11%) | 1173 (46.55%) | 0.92 | 0.88 |
| bet | 2232 | 2036 (91.22%) | 49 (2.20%) | 147 (6.59%) | 0.81 | 0.76 |
| in hand | 1950 | 905 (46.41%) | 64 (3.28%) | 981 (50.31%) | 0.77 | 0.76 |
| position | 2340 | 837 (35.77%) | 79 (3.38%) | 1424 (60.85%) | 0.83 | 0.83 |
| hero rank | 780 | 579 (74.23%) | 0 (0.00%) | 201 (25.77%) | 1.00 | - |
| hero suit | 780 | 579 (74.23%) | 0 (0.00%) | 201 (25.77%) | 1.00 | - |
| board rank | 750 | 534 (71.20%) | 0 (0.00%) | 216 (28.80%) | 1.00 | - |
| board suit | 750 | 534 (71.20%) | 0 (0.00%) | 216 (28.80%) | 1.00 | - |
| board count | 390 | 352 (90.26%) | 17 (4.36%) | 21 (5.38%) | - | - |
| pot | 390 | 138 (35.38%) | 14 (3.59%) | 238 (61.03%) | 0.85 | 0.85 |
| acting seat | 362 | 221 (61.05%) | 3 (0.83%) | 138 (38.12%) | - | - |
| to call | 90 | 68 (75.56%) | 0 (0.00%) | 22 (24.44%) | 0.82 | - |
| hero to act | 360 | 340 (94.44%) | 0 (0.00%) | 20 (5.56%) | 0.93 | - |
| **all fields** | 16216 | 10062 (62.05%) | 256 (1.58%) | 5898 (36.37%) |  |  |
| button (the button seat's position, counted above) | 390 | 145 (37.18%) | 9 (2.31%) | 236 (60.51%) |  |  |

Complete game states (every field correct): 70/420 (16.67%)
