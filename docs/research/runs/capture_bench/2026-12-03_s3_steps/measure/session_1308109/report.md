# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: portrait, wireframe, tags
- hands per layout: 1
- seed: 1308109
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308109; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 202 (93.52%) | 0 (0.00%) | 14 (6.48%) | - | - |
| stack | 216 | 196 (90.74%) | 4 (1.85%) | 16 (7.41%) | 0.92 | 0.92 |
| bet | 198 | 172 (86.87%) | 4 (2.02%) | 22 (11.11%) | 0.81 | 0.79 |
| in hand | 165 | 124 (75.15%) | 8 (4.85%) | 33 (20.00%) | 0.79 | 0.75 |
| position | 198 | 164 (82.83%) | 8 (4.04%) | 26 (13.13%) | 0.83 | 0.83 |
| hero rank | 66 | 65 (98.48%) | 0 (0.00%) | 1 (1.52%) | 1.00 | - |
| hero suit | 66 | 65 (98.48%) | 0 (0.00%) | 1 (1.52%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 20 (60.61%) | 2 (6.06%) | 11 (33.33%) | 0.89 | 0.85 |
| acting seat | 30 | 29 (96.67%) | 0 (0.00%) | 1 (3.33%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1108 (87.94%) | 27 (2.14%) | 125 (9.92%) |  |  |
| button (the button seat's position, counted above) | 33 | 29 (87.88%) | 0 (0.00%) | 4 (12.12%) |  |  |

Complete game states (every field correct): 21/36 (58.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 130 worse, 0 better, 1130 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 13 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 18 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 30 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 32 | 1 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 128 | 4 | 1 | 0 | 0 | 2 | 17 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 874.3 / 1456.1 / 1843.0 | 36 |
| reader: cards | 85.1 / 160.6 / 216.7 | 36 |
| reader: layout | 446.8 / 804.2 / 844.7 | 36 |
| reader: ocr | 2422.3 / 6207.6 / 7211.7 | 36 |
| read (whole, confirmations included) | 2969.1 / 7169.9 / 8207.1 | 36 |
| end to end (acquire + read) | 3948.2 / 8202.0 / 9373.7 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4925.0 / 12538.6 / 13635.0.
Whole run (both reads of every picture, stability reads): CPU 403.2 s (11201 ms per picture), wall 273.0 s, peak memory of the process so far 727 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 3
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 5.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_0.png: read 114.0, true 200.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_1.png: read None, true 114.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero to act | reader (not isolated): examples/camera_phone-nominal_raw/hero_to_act_reader_0.png: read True, true False
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- in hand | layout: examples/camera_phone-nominal_raw/in_hand_layout_0.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read 'BB', true 'UTG'
- position | layout: examples/camera_phone-nominal_raw/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_0.png: read 'BTN', true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 6.0, true 8.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read 6.0, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-nominal_raw/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 198.0
- stack | character recognition: examples/camera_phone-nominal_raw/stack_character_0.png: read 86.0, true 0.0
- stack | layout: examples/camera_phone-nominal_raw/stack_layout_0.png: read None, true 86.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308109; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 207 (95.83%) | 0 (0.00%) | 9 (4.17%) | - | - |
| stack | 216 | 197 (91.20%) | 1 (0.46%) | 18 (8.33%) | 0.92 | 0.91 |
| bet | 198 | 176 (88.89%) | 2 (1.01%) | 20 (10.10%) | 0.81 | 0.83 |
| in hand | 165 | 137 (83.03%) | 9 (5.45%) | 19 (11.52%) | 0.79 | 0.75 |
| position | 198 | 170 (85.86%) | 5 (2.53%) | 23 (11.62%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 20 (60.61%) | 0 (0.00%) | 13 (39.39%) | 0.89 | - |
| acting seat | 30 | 28 (93.33%) | 0 (0.00%) | 2 (6.67%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1138 (90.32%) | 18 (1.43%) | 104 (8.25%) |  |  |
| button (the button seat's position, counted above) | 33 | 29 (87.88%) | 0 (0.00%) | 4 (12.12%) |  |  |

Complete game states (every field correct): 20/36 (55.56%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.113 / 1.453 / 1.514 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.165 / 0.172 / 0.175 |
| residual | 0.066 / 0.068 / 0.068 |
| sharpness | 292.418 / 422.032 / 495.281 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 100 worse, 0 better, 1160 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 17 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 20 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 17 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 26 | 1 | 0 | 0 | 0 | 0 | 1 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 100 | 4 | 1 | 0 | 0 | 0 | 17 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1039.9 / 1742.1 / 2699.0 | 36 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 36 |
| camera path: quality | 102.1 / 250.3 / 333.1 | 36 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 36 |
| camera path: warp | 7.9 / 20.5 / 23.0 | 36 |
| reader: cards | 83.9 / 141.1 / 182.2 | 36 |
| reader: layout | 350.5 / 887.1 / 956.1 | 36 |
| reader: ocr | 2550.4 / 6954.6 / 8362.9 | 36 |
| read (whole, confirmations included) | 3500.0 / 7798.8 / 9127.6 | 36 |
| end to end (acquire + read) | 4474.7 / 8973.3 / 9912.0 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5249.9 / 12407.0 / 14609.9.
Whole run (both reads of every picture, stability reads): CPU 238.0 s (6611 ms per picture), wall 181.3 s, peak memory of the process so far 786 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_0.png: read 114.0, true 200.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_1.png: read None, true 114.0
- hero to act | reader (not isolated): examples/camera_phone-nominal_geom/hero_to_act_reader_0.png: read True, true False
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- in hand | layout: examples/camera_phone-nominal_geom/in_hand_layout_0.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'CO'
- position | layout: examples/camera_phone-nominal_geom/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_0.png: read 'BTN', true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 8.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 195.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 195.0
- stack | character recognition: examples/camera_phone-nominal_geom/stack_character_0.png: read 86.0, true 0.0
- stack | layout: examples/camera_phone-nominal_geom/stack_layout_0.png: read None, true 86.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308109; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 207 (95.83%) | 0 (0.00%) | 9 (4.17%) | - | - |
| stack | 216 | 196 (90.74%) | 2 (0.93%) | 18 (8.33%) | 0.92 | 0.92 |
| bet | 198 | 173 (87.37%) | 3 (1.52%) | 22 (11.11%) | 0.81 | 0.81 |
| in hand | 165 | 133 (80.61%) | 11 (6.67%) | 21 (12.73%) | 0.79 | 0.75 |
| position | 198 | 167 (84.34%) | 7 (3.54%) | 24 (12.12%) | 0.83 | 0.83 |
| hero rank | 66 | 64 (96.97%) | 0 (0.00%) | 2 (3.03%) | 1.00 | - |
| hero suit | 66 | 64 (96.97%) | 0 (0.00%) | 2 (3.03%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 20 (60.61%) | 0 (0.00%) | 13 (39.39%) | 0.89 | - |
| acting seat | 30 | 29 (96.67%) | 0 (0.00%) | 1 (3.33%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1124 (89.21%) | 24 (1.90%) | 112 (8.89%) |  |  |
| button (the button seat's position, counted above) | 33 | 28 (84.85%) | 0 (0.00%) | 5 (15.15%) |  |  |

Complete game states (every field correct): 20/36 (55.56%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.140 / 1.516 / 1.616 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.165 / 0.172 / 0.175 |
| residual | 0.066 / 0.068 / 0.068 |
| sharpness | 320.586 / 444.966 / 521.264 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 114 worse, 0 better, 1146 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 18 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 23 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 21 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 29 | 1 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 114 | 4 | 1 | 0 | 0 | 0 | 17 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 682.5 / 1842.4 / 2291.7 | 36 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 36 |
| camera path: quality | 66.4 / 408.6 / 544.7 | 36 |
| camera path: tone | 8.2 / 50.0 / 63.4 | 36 |
| camera path: warp | 4.2 / 17.6 / 26.4 | 36 |
| reader: cards | 77.3 / 141.2 / 149.6 | 36 |
| reader: layout | 399.3 / 932.3 / 948.0 | 36 |
| reader: ocr | 2313.7 / 5948.3 / 6418.7 | 36 |
| read (whole, confirmations included) | 2745.0 / 6722.6 / 8184.3 | 36 |
| end to end (acquire + read) | 3666.6 / 7685.4 / 8928.8 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4958.1 / 11767.6 / 12952.3.
Whole run (both reads of every picture, stability reads): CPU 230.3 s (6399 ms per picture), wall 160.8 s, peak memory of the process so far 810 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 5.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_0.png: read 114.0, true 200.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_1.png: read None, true 114.0
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_1.png: read None, true 'K'
- hero suit | capture: examples/camera_phone-nominal_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-nominal_tone/hero_suit_capture_1.png: read None, true 'd'
- hero to act | reader (not isolated): examples/camera_phone-nominal_tone/hero_to_act_reader_0.png: read True, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- in hand | layout: examples/camera_phone-nominal_tone/in_hand_layout_0.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'BTN', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'UTG'
- position | layout: examples/camera_phone-nominal_tone/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_0.png: read 'BTN', true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 8.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read 200.0, true 195.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0
- stack | character recognition: examples/camera_phone-nominal_tone/stack_character_0.png: read 86.0, true 0.0
- stack | layout: examples/camera_phone-nominal_tone/stack_layout_0.png: read None, true 86.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308109; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 207 (95.83%) | 0 (0.00%) | 9 (4.17%) | - | - |
| stack | 216 | 196 (90.74%) | 2 (0.93%) | 18 (8.33%) | 0.92 | 0.92 |
| bet | 198 | 173 (87.37%) | 3 (1.52%) | 22 (11.11%) | 0.81 | 0.81 |
| in hand | 165 | 133 (80.61%) | 11 (6.67%) | 21 (12.73%) | 0.79 | 0.75 |
| position | 198 | 167 (84.34%) | 7 (3.54%) | 24 (12.12%) | 0.83 | 0.83 |
| hero rank | 66 | 64 (96.97%) | 0 (0.00%) | 2 (3.03%) | 1.00 | - |
| hero suit | 66 | 64 (96.97%) | 0 (0.00%) | 2 (3.03%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 20 (60.61%) | 0 (0.00%) | 13 (39.39%) | 0.89 | - |
| acting seat | 30 | 29 (96.67%) | 0 (0.00%) | 1 (3.33%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1124 (89.21%) | 24 (1.90%) | 112 (8.89%) |  |  |
| button (the button seat's position, counted above) | 33 | 28 (84.85%) | 0 (0.00%) | 5 (15.15%) |  |  |

Complete game states (every field correct): 20/36 (55.56%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.140 / 1.516 / 1.616 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.165 / 0.172 / 0.175 |
| residual | 0.066 / 0.068 / 0.068 |
| sharpness | 320.586 / 444.966 / 521.264 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 114 worse, 0 better, 1146 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 18 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 23 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 21 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 29 | 1 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 114 | 4 | 1 | 0 | 0 | 0 | 17 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 741.2 / 1776.7 / 2204.5 | 36 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 36 |
| camera path: quality | 105.4 / 278.7 / 348.6 | 36 |
| camera path: tone | 13.5 / 36.3 / 58.7 | 36 |
| camera path: warp | 7.7 / 19.6 / 25.0 | 36 |
| reader: cards | 70.7 / 161.0 / 182.5 | 36 |
| reader: layout | 374.6 / 679.1 / 817.9 | 36 |
| reader: ocr | 2317.4 / 5026.2 / 7457.1 | 36 |
| read (whole, confirmations included) | 2807.1 / 6796.7 / 8213.5 | 36 |
| end to end (acquire + read) | 3935.5 / 8048.6 / 9204.2 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4988.7 / 11823.2 / 13893.2.
Whole run (both reads of every picture, stability reads): CPU 233.4 s (6484 ms per picture), wall 161.9 s, peak memory of the process so far 827 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 5.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_0.png: read 114.0, true 200.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_1.png: read None, true 114.0
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_1.png: read None, true 'K'
- hero suit | capture: examples/camera_phone-nominal/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-nominal/hero_suit_capture_1.png: read None, true 'd'
- hero to act | reader (not isolated): examples/camera_phone-nominal/hero_to_act_reader_0.png: read True, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- in hand | layout: examples/camera_phone-nominal/in_hand_layout_0.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'BTN', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'UTG'
- position | layout: examples/camera_phone-nominal/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_0.png: read 'BTN', true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 8.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-nominal/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read 200.0, true 195.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0
- stack | character recognition: examples/camera_phone-nominal/stack_character_0.png: read 86.0, true 0.0
- stack | layout: examples/camera_phone-nominal/stack_layout_0.png: read None, true 86.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308109; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 155 (71.76%) | 0 (0.00%) | 61 (28.24%) | - | - |
| stack | 216 | 135 (62.50%) | 3 (1.39%) | 78 (36.11%) | 0.91 | 0.87 |
| bet | 198 | 147 (74.24%) | 11 (5.56%) | 40 (20.20%) | 0.81 | 0.75 |
| in hand | 165 | 87 (52.73%) | 12 (7.27%) | 66 (40.00%) | 0.80 | 0.75 |
| position | 198 | 82 (41.41%) | 1 (0.51%) | 115 (58.08%) | 0.83 | 0.83 |
| hero rank | 66 | 64 (96.97%) | 0 (0.00%) | 2 (3.03%) | 1.00 | - |
| hero suit | 66 | 64 (96.97%) | 0 (0.00%) | 2 (3.03%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 20 (60.61%) | 0 (0.00%) | 13 (39.39%) | 0.89 | - |
| acting seat | 30 | 16 (53.33%) | 0 (0.00%) | 14 (46.67%) | - | - |
| to call | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.83 | - |
| hero to act | 30 | 29 (96.67%) | 0 (0.00%) | 1 (3.33%) | 0.86 | - |
| **all fields** | 1260 | 840 (66.67%) | 27 (2.14%) | 393 (31.19%) |  |  |
| button (the button seat's position, counted above) | 33 | 13 (39.39%) | 0 (0.00%) | 20 (60.61%) |  |  |

Complete game states (every field correct): 5/36 (13.89%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 407 worse, 9 better, 844 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 81 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 68 | 0 | 0 | 0 | 0 | 0 | 10 |
| position | 116 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 407 | 0 | 0 | 0 | 0 | 0 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 837.2 / 1735.6 / 1941.7 | 36 |
| reader: cards | 359.9 / 684.6 / 774.6 | 36 |
| reader: layout | 264.8 / 577.9 / 640.1 | 36 |
| reader: ocr | 2705.4 / 4361.4 / 4458.2 | 36 |
| read (whole, confirmations included) | 3346.8 / 5691.8 / 7470.3 | 36 |
| end to end (acquire + read) | 4579.7 / 6575.2 / 8304.6 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6193.7 / 11269.6 / 13617.3.
Whole run (both reads of every picture, stability reads): CPU 235.3 s (6537 ms per picture), wall 166.7 s, peak memory of the process so far 827 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 5.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read None, true 'K'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_1.png: read None, true 'd'
- hero to act | capture: examples/camera_phone-hard_raw/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 8.0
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
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_0.png: read None, true 10.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308109; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 154 (71.30%) | 0 (0.00%) | 62 (28.70%) | - | - |
| stack | 216 | 133 (61.57%) | 5 (2.31%) | 78 (36.11%) | 0.92 | 0.90 |
| bet | 198 | 146 (73.74%) | 11 (5.56%) | 41 (20.71%) | 0.81 | 0.76 |
| in hand | 165 | 90 (54.55%) | 10 (6.06%) | 65 (39.39%) | 0.80 | 0.75 |
| position | 198 | 58 (29.29%) | 1 (0.51%) | 139 (70.20%) | 0.83 | 0.83 |
| hero rank | 66 | 60 (90.91%) | 0 (0.00%) | 6 (9.09%) | 1.00 | - |
| hero suit | 66 | 60 (90.91%) | 0 (0.00%) | 6 (9.09%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 20 (60.61%) | 0 (0.00%) | 13 (39.39%) | 0.88 | - |
| acting seat | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | - | - |
| to call | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.84 | - |
| hero to act | 30 | 28 (93.33%) | 1 (3.33%) | 1 (3.33%) | 0.92 | 0.95 |
| **all fields** | 1260 | 810 (64.29%) | 28 (2.22%) | 422 (33.49%) |  |  |
| button (the button seat's position, counted above) | 33 | 9 (27.27%) | 0 (0.00%) | 24 (72.73%) |  |  |

Complete game states (every field correct): 5/36 (13.89%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.821 / 2.552 / 2.686 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.212 / 0.223 / 0.224 |
| residual | 0.175 / 0.187 / 0.187 |
| sharpness | 103.566 / 172.961 / 203.300 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 428 worse, 1 better, 831 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 61 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 81 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 50 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 64 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 138 | 1 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 3 | 0 | 0 | 0 | 0 | 3 | 0 |
| hero suit | 3 | 0 | 0 | 0 | 0 | 3 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 422 | 4 | 1 | 0 | 0 | 6 | 17 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1033.8 / 2493.5 / 3059.8 | 36 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 36 |
| camera path: quality | 113.9 / 258.3 / 361.5 | 36 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 36 |
| camera path: warp | 7.8 / 18.8 / 23.2 | 36 |
| reader: cards | 59.7 / 146.5 / 235.8 | 36 |
| reader: layout | 318.8 / 585.8 / 700.6 | 36 |
| reader: ocr | 2096.9 / 3665.4 / 3919.0 | 36 |
| read (whole, confirmations included) | 2563.7 / 4784.5 / 6165.5 | 36 |
| end to end (acquire + read) | 3792.7 / 6447.5 / 7267.7 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5006.8 / 8171.5 / 11519.3.
Whole run (both reads of every picture, stability reads): CPU 203.5 s (5654 ms per picture), wall 151.6 s, peak memory of the process so far 827 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 5.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read None, true 200.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_1.png: read None, true 114.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 4', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess T', true 'K'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard_geom/hero_to_act_capture_0.png: read None, true True
- hero to act | reader (not isolated): examples/camera_phone-hard_geom/hero_to_act_reader_0.png: read True, true False
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- in hand | layout: examples/camera_phone-hard_geom/in_hand_layout_0.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'CO'
- position | layout: examples/camera_phone-hard_geom/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_0.png: read 'BTN', true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 8.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_geom/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0
- stack | character recognition: examples/camera_phone-hard_geom/stack_character_0.png: read 86.0, true 0.0
- stack | layout: examples/camera_phone-hard_geom/stack_layout_0.png: read None, true 86.0
- to call | capture: examples/camera_phone-hard_geom/to_call_capture_0.png: read None, true 10.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308109; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 132 (61.11%) | 0 (0.00%) | 84 (38.89%) | - | - |
| stack | 216 | 103 (47.69%) | 2 (0.93%) | 111 (51.39%) | 0.92 | 0.92 |
| bet | 198 | 125 (63.13%) | 8 (4.04%) | 65 (32.83%) | 0.81 | 0.75 |
| in hand | 165 | 73 (44.24%) | 8 (4.85%) | 84 (50.91%) | 0.80 | 0.75 |
| position | 198 | 18 (9.09%) | 13 (6.57%) | 167 (84.34%) | 0.83 | 0.83 |
| hero rank | 66 | 63 (95.45%) | 0 (0.00%) | 3 (4.55%) | 1.00 | - |
| hero suit | 66 | 63 (95.45%) | 0 (0.00%) | 3 (4.55%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 20 (60.61%) | 0 (0.00%) | 13 (39.39%) | 0.89 | - |
| acting seat | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | - | - |
| to call | 9 | 7 (77.78%) | 1 (11.11%) | 1 (11.11%) | 0.85 | 0.78 |
| hero to act | 30 | 29 (96.67%) | 0 (0.00%) | 1 (3.33%) | 0.91 | - |
| **all fields** | 1260 | 685 (54.37%) | 32 (2.54%) | 543 (43.10%) |  |  |
| button (the button seat's position, counted above) | 33 | 7 (21.21%) | 0 (0.00%) | 26 (78.79%) |  |  |

Complete game states (every field correct): 1/36 (2.78%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.914 / 2.843 / 2.970 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.212 / 0.223 / 0.224 |
| residual | 0.175 / 0.187 / 0.187 |
| sharpness | 261.859 / 398.779 / 415.216 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 554 worse, 3 better, 703 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 83 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 111 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 71 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 81 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 178 | 1 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 548 | 4 | 1 | 0 | 0 | 6 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1163.1 / 2067.3 / 3372.4 | 36 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 36 |
| camera path: quality | 146.9 / 626.2 / 650.5 | 36 |
| camera path: tone | 11.8 / 40.3 / 47.6 | 36 |
| camera path: warp | 10.0 / 21.4 / 26.5 | 36 |
| reader: cards | 76.4 / 149.4 / 163.6 | 36 |
| reader: layout | 580.6 / 1420.8 / 1586.5 | 36 |
| reader: ocr | 2684.4 / 4014.7 / 4458.7 | 36 |
| read (whole, confirmations included) | 3590.1 / 6293.5 / 9005.3 | 36 |
| end to end (acquire + read) | 4758.9 / 7247.7 / 10314.5 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5687.3 / 10054.0 / 13911.8.
Whole run (both reads of every picture, stability reads): CPU 231.3 s (6424 ms per picture), wall 184.1 s, peak memory of the process so far 827 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 5.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_0.png: read None, true 200.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_1.png: read None, true 114.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess T', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- in hand | layout: examples/camera_phone-hard_tone/in_hand_layout_0.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'CO'
- position | layout: examples/camera_phone-hard_tone/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_0.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 8.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- stack | character recognition: examples/camera_phone-hard_tone/stack_character_0.png: read 86.0, true 0.0
- stack | layout: examples/camera_phone-hard_tone/stack_layout_0.png: read None, true 86.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read 82.0, true 2.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 10.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308109; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 132 (61.11%) | 0 (0.00%) | 84 (38.89%) | - | - |
| stack | 216 | 103 (47.69%) | 2 (0.93%) | 111 (51.39%) | 0.92 | 0.92 |
| bet | 198 | 125 (63.13%) | 8 (4.04%) | 65 (32.83%) | 0.81 | 0.75 |
| in hand | 165 | 73 (44.24%) | 8 (4.85%) | 84 (50.91%) | 0.80 | 0.75 |
| position | 198 | 18 (9.09%) | 13 (6.57%) | 167 (84.34%) | 0.83 | 0.83 |
| hero rank | 66 | 63 (95.45%) | 0 (0.00%) | 3 (4.55%) | 1.00 | - |
| hero suit | 66 | 63 (95.45%) | 0 (0.00%) | 3 (4.55%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 20 (60.61%) | 0 (0.00%) | 13 (39.39%) | 0.89 | - |
| acting seat | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | - | - |
| to call | 9 | 7 (77.78%) | 1 (11.11%) | 1 (11.11%) | 0.85 | 0.78 |
| hero to act | 30 | 29 (96.67%) | 0 (0.00%) | 1 (3.33%) | 0.91 | - |
| **all fields** | 1260 | 685 (54.37%) | 32 (2.54%) | 543 (43.10%) |  |  |
| button (the button seat's position, counted above) | 33 | 7 (21.21%) | 0 (0.00%) | 26 (78.79%) |  |  |

Complete game states (every field correct): 1/36 (2.78%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.914 / 2.843 / 2.970 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.212 / 0.223 / 0.224 |
| residual | 0.175 / 0.187 / 0.187 |
| sharpness | 261.859 / 398.779 / 415.216 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 554 worse, 3 better, 703 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 83 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 111 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 71 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 81 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 178 | 1 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 548 | 4 | 1 | 0 | 0 | 6 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1079.1 / 1919.7 / 2668.7 | 36 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 36 |
| camera path: quality | 133.8 / 472.7 / 507.8 | 36 |
| camera path: tone | 12.6 / 32.5 / 39.8 | 36 |
| camera path: warp | 8.6 / 16.5 / 19.0 | 36 |
| reader: cards | 74.6 / 155.8 / 188.1 | 36 |
| reader: layout | 614.6 / 1032.4 / 1058.6 | 36 |
| reader: ocr | 2670.8 / 4628.8 / 5108.7 | 36 |
| read (whole, confirmations included) | 3473.4 / 7525.8 / 9198.9 | 36 |
| end to end (acquire + read) | 4628.6 / 8680.6 / 10673.5 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5800.8 / 10975.8 / 14214.7.
Whole run (both reads of every picture, stability reads): CPU 229.5 s (6376 ms per picture), wall 184.8 s, peak memory of the process so far 827 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 5.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_0.png: read None, true 200.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_1.png: read None, true 114.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess T', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- in hand | layout: examples/camera_phone-hard/in_hand_layout_0.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'CO'
- position | layout: examples/camera_phone-hard/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_0.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 8.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- stack | character recognition: examples/camera_phone-hard/stack_character_0.png: read 86.0, true 0.0
- stack | layout: examples/camera_phone-hard/stack_layout_0.png: read None, true 86.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read 82.0, true 2.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 10.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308109; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 68 (31.48%) | 0 (0.00%) | 148 (68.52%) | - | - |
| stack | 216 | 36 (16.67%) | 3 (1.39%) | 177 (81.94%) | 0.92 | 0.92 |
| bet | 198 | 96 (48.48%) | 4 (2.02%) | 98 (49.49%) | 0.79 | 0.81 |
| in hand | 165 | 18 (10.91%) | 2 (1.21%) | 145 (87.88%) | 0.80 | 0.75 |
| position | 198 | 0 (0.00%) | 0 (0.00%) | 198 (100.00%) | - | - |
| hero rank | 66 | 12 (18.18%) | 0 (0.00%) | 54 (81.82%) | 1.00 | - |
| hero suit | 66 | 12 (18.18%) | 0 (0.00%) | 54 (81.82%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 0 (0.00%) | 0 (0.00%) | 33 (100.00%) | - | - |
| acting seat | 30 | 5 (16.67%) | 0 (0.00%) | 25 (83.33%) | - | - |
| to call | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.90 | - |
| hero to act | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.90 | - |
| **all fields** | 1260 | 307 (24.37%) | 9 (0.71%) | 944 (74.92%) |  |  |
| button (the button seat's position, counted above) | 33 | 0 (0.00%) | 0 (0.00%) | 33 (100.00%) |  |  |

Complete game states (every field correct): 0/36 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.612 / 7.326 / 7.585 |
| glare | 0.188 / 0.782 / 0.793 |
| exposure | 0.336 / 0.780 / 0.781 |
| residual | 0.057 / 0.058 / 0.058 |
| sharpness | 69.215 / 157.205 / 194.364 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 932 worse, 4 better, 324 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 147 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 178 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 100 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 136 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 196 | 1 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 52 | 0 | 0 | 0 | 0 | 2 | 0 |
| hero suit | 52 | 0 | 0 | 0 | 0 | 2 | 0 |
| pot | 30 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 928 | 4 | 1 | 0 | 0 | 4 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1054.4 / 1848.8 / 1885.1 | 36 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 36 |
| camera path: quality | 122.5 / 293.3 / 333.9 | 36 |
| camera path: tone | 15.5 / 37.6 / 39.5 | 36 |
| camera path: warp | 8.6 / 19.2 / 20.2 | 36 |
| reader: cards | 28.1 / 206.4 / 210.3 | 36 |
| reader: layout | 285.4 / 621.1 / 729.5 | 36 |
| reader: ocr | 1344.7 / 2314.7 / 3303.9 | 36 |
| read (whole, confirmations included) | 1741.0 / 4043.9 / 4129.2 | 36 |
| end to end (acquire + read) | 3084.8 / 5196.6 / 5280.8 | 36 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3481.8 / 6022.1 / 7297.9.
Whole run (both reads of every picture, stability reads): CPU 139.4 s (3872 ms per picture), wall 113.5 s, peak memory of the process so far 827 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 5.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_0.png: read None, true 200.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_1.png: read None, true 114.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 6', true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true 'K'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess c', true 'h'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | layout: examples/camera_bad_tone/in_hand_layout_0.png: read None, true True
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'CO'
- position | layout: examples/camera_bad_tone/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_0.png: read None, true 'UTG'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 8.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 8.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_bad_tone/seat_layout_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- stack | character recognition: examples/camera_bad_tone/stack_character_0.png: read None, true 0.0
- stack | layout: examples/camera_bad_tone/stack_layout_0.png: read None, true 86.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 66.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308109; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 0 (0.00%) | 0 (0.00%) | 216 (100.00%) | - | - |
| stack | 216 | 0 (0.00%) | 0 (0.00%) | 216 (100.00%) | - | - |
| bet | 198 | 93 (46.97%) | 0 (0.00%) | 105 (53.03%) | - | - |
| in hand | 165 | 0 (0.00%) | 0 (0.00%) | 165 (100.00%) | - | - |
| position | 198 | 0 (0.00%) | 0 (0.00%) | 198 (100.00%) | - | - |
| hero rank | 66 | 0 (0.00%) | 0 (0.00%) | 66 (100.00%) | - | - |
| hero suit | 66 | 0 (0.00%) | 0 (0.00%) | 66 (100.00%) | - | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 0 (0.00%) | 0 (0.00%) | 33 (100.00%) | - | - |
| acting seat | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| to call | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| hero to act | 30 | 21 (70.00%) | 0 (0.00%) | 9 (30.00%) | - | - |
| **all fields** | 1260 | 147 (11.67%) | 0 (0.00%) | 1113 (88.33%) |  |  |
| button (the button seat's position, counted above) | 33 | 0 (0.00%) | 0 (0.00%) | 33 (100.00%) |  |  |

Complete game states (every field correct): 0/36 (0.00%)

Pictures refused by the channel: 36/36 (glare 18, blurred 18). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.612 / 7.326 / 7.585 |
| glare | 0.188 / 0.782 / 0.793 |
| exposure | 0.336 / 0.780 / 0.781 |
| residual | 0.057 / 0.058 / 0.058 |
| sharpness | 69.215 / 157.205 / 194.364 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | - | - |
| stack | 216 | 214 (99.07%) | 1 (0.46%) | 1 (0.46%) | 0.92 | 0.92 |
| bet | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.82 | 0.92 |
| in hand | 165 | 154 (93.33%) | 0 (0.00%) | 11 (6.67%) | 0.78 | - |
| position | 198 | 196 (98.99%) | 1 (0.51%) | 1 (0.51%) | 0.83 | 0.83 |
| hero rank | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 66 | 66 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 33 | 30 (90.91%) | 0 (0.00%) | 3 (9.09%) | 0.88 | - |
| acting seat | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | 0.95 | 0.95 |
| **all fields** | 1260 | 1238 (98.25%) | 4 (0.32%) | 18 (1.43%) |  |  |
| button (the button seat's position, counted above) | 33 | 32 (96.97%) | 0 (0.00%) | 1 (3.03%) |  |  |

Complete game states (every field correct): 32/36 (88.89%)

Paired, field by field against the read as drawn: 1092 worse, 4 better, 164 the same.
Reads as drawn shared with an earlier channel: 36; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 215 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 214 | 1 | 1 | 0 | 0 | 0 | 0 |
| bet | 103 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 154 | 1 | 0 | 0 | 0 | 0 | 10 |
| position | 196 | 1 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 66 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 66 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 30 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1092 | 4 | 1 | 0 | 0 | 0 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 933.9 / 1597.6 / 2321.9 | 36 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 36 |
| camera path: quality | 102.4 / 284.9 / 496.3 | 36 |
| camera path: tone | 10.9 / 35.1 / 53.0 | 36 |
| camera path: warp | 6.8 / 15.7 / 22.1 | 36 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 613.9 / 982.0 / 1325.7.
Whole run (both reads of every picture, stability reads): CPU 26.5 s (735 ms per picture), wall 38.8 s, peak memory of the process so far 827 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2160 | 1464 (67.78%) | 0 (0.00%) | 696 (32.22%) | - | - |
| stack | 2160 | 1295 (59.95%) | 24 (1.11%) | 841 (38.94%) | 0.92 | 0.91 |
| bet | 1980 | 1426 (72.02%) | 54 (2.73%) | 500 (25.25%) | 0.81 | 0.77 |
| in hand | 1650 | 868 (52.61%) | 79 (4.79%) | 703 (42.61%) | 0.79 | 0.75 |
| position | 1980 | 844 (42.63%) | 55 (2.78%) | 1081 (54.60%) | 0.83 | 0.83 |
| hero rank | 660 | 521 (78.94%) | 0 (0.00%) | 139 (21.06%) | 1.00 | - |
| hero suit | 660 | 521 (78.94%) | 0 (0.00%) | 139 (21.06%) | 1.00 | - |
| board count | 330 | 330 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 330 | 160 (48.48%) | 2 (0.61%) | 168 (50.91%) | 0.89 | 0.85 |
| acting seat | 300 | 194 (64.67%) | 0 (0.00%) | 106 (35.33%) | - | - |
| to call | 90 | 69 (76.67%) | 2 (2.22%) | 19 (21.11%) | 0.87 | 0.78 |
| hero to act | 300 | 276 (92.00%) | 5 (1.67%) | 19 (6.33%) | 0.93 | 0.95 |
| **all fields** | 12600 | 7968 (63.24%) | 221 (1.75%) | 4411 (35.01%) |  |  |
| button (the button seat's position, counted above) | 330 | 150 (45.45%) | 0 (0.00%) | 180 (54.55%) |  |  |

Complete game states (every field correct): 93/360 (25.83%)
