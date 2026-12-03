# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: tags, portrait, wireframe
- hands per layout: 1
- seed: 1308105
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308105; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 243 (90.00%) | 0 (0.00%) | 27 (10.00%) | - | - |
| stack | 270 | 229 (84.81%) | 0 (0.00%) | 41 (15.19%) | 0.92 | - |
| bet | 252 | 237 (94.05%) | 7 (2.78%) | 8 (3.17%) | 0.80 | 0.84 |
| in hand | 210 | 150 (71.43%) | 8 (3.81%) | 52 (24.76%) | 0.80 | 0.75 |
| position | 252 | 164 (65.08%) | 15 (5.95%) | 73 (28.97%) | 0.83 | 0.78 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | 0.88 | - |
| acting seat | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1143 (81.76%) | 30 (2.15%) | 225 (16.09%) |  |  |
| button (the button seat's position, counted above) | 42 | 29 (69.05%) | 0 (0.00%) | 13 (30.95%) |  |  |

Complete game states (every field correct): 20/45 (44.44%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 227 worse, 2 better, 1169 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 41 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 11 | 0 | 0 | 0 | 0 | 0 | 4 |
| in hand | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 76 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 227 | 0 | 0 | 0 | 0 | 12 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 843.4 / 1321.1 / 1957.6 | 45 |
| reader: cards | 135.2 / 718.7 / 856.1 | 45 |
| reader: layout | 356.7 / 763.8 / 883.6 | 45 |
| reader: ocr | 2236.5 / 4718.0 / 5617.2 | 45 |
| read (whole, confirmations included) | 2978.2 / 5711.6 / 6136.8 | 45 |
| end to end (acquire + read) | 3581.4 / 6725.3 / 7232.1 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5044.9 / 9488.6 / 9766.5.
Whole run (both reads of every picture, stability reads): CPU 450.1 s (10003 ms per picture), wall 309.4 s, peak memory of the process so far 745 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 4.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 4.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_0.png: read 15.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_1.png: read 15.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_2.png: read 11.0, true 0.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'UTG', true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'LJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308105; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | - | - |
| stack | 270 | 246 (91.11%) | 1 (0.37%) | 23 (8.52%) | 0.92 | 0.91 |
| bet | 252 | 239 (94.84%) | 8 (3.17%) | 5 (1.98%) | 0.81 | 0.85 |
| in hand | 210 | 167 (79.52%) | 17 (8.10%) | 26 (12.38%) | 0.80 | 0.77 |
| position | 252 | 210 (83.33%) | 10 (3.97%) | 32 (12.70%) | 0.83 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 2 (13.33%) | 3 (20.00%) | 0.88 | 0.85 |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1239 (88.63%) | 38 (2.72%) | 121 (8.66%) |  |  |
| button (the button seat's position, counted above) | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) |  |  |

Complete game states (every field correct): 22/45 (48.89%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.270 / 1.628 / 1.772 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.173 / 0.177 / 0.180 |
| residual | 0.068 / 0.070 / 0.070 |
| sharpness | 229.217 / 313.222 / 333.823 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 131 worse, 2 better, 1265 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 4 |
| in hand | 43 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 30 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 127 | 0 | 0 | 0 | 0 | 16 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 723.8 / 1760.2 / 2296.2 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 80.6 / 207.7 / 274.2 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 5.8 / 19.6 / 26.4 | 45 |
| reader: cards | 103.8 / 284.7 / 447.2 | 45 |
| reader: layout | 322.6 / 777.1 / 958.3 | 45 |
| reader: ocr | 2486.8 / 6081.6 / 6615.4 | 45 |
| read (whole, confirmations included) | 3029.8 / 7283.7 / 9979.9 | 45 |
| end to end (acquire + read) | 4041.0 / 8003.7 / 10691.0 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5245.1 / 11204.0 / 16991.9.
Whole run (both reads of every picture, stability reads): CPU 289.2 s (6427 ms per picture), wall 205.5 s, peak memory of the process so far 835 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_0.png: read 11.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_1.png: read 11.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_2.png: read 11.0, true 0.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'UTG', true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read 'LJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'UTG', true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308105; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 252 (93.33%) | 0 (0.00%) | 18 (6.67%) | - | - |
| stack | 270 | 246 (91.11%) | 1 (0.37%) | 23 (8.52%) | 0.92 | 0.91 |
| bet | 252 | 235 (93.25%) | 9 (3.57%) | 8 (3.17%) | 0.80 | 0.84 |
| in hand | 210 | 168 (80.00%) | 18 (8.57%) | 24 (11.43%) | 0.80 | 0.77 |
| position | 252 | 165 (65.48%) | 6 (2.38%) | 81 (32.14%) | 0.83 | 0.83 |
| hero rank | 30 | 21 (70.00%) | 0 (0.00%) | 9 (30.00%) | 1.00 | - |
| hero suit | 30 | 21 (70.00%) | 0 (0.00%) | 9 (30.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 1 (6.67%) | 4 (26.67%) | 0.90 | 0.85 |
| acting seat | 36 | 34 (94.44%) | 0 (0.00%) | 2 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1185 (84.76%) | 35 (2.50%) | 178 (12.73%) |  |  |
| button (the button seat's position, counted above) | 42 | 29 (69.05%) | 0 (0.00%) | 13 (30.95%) |  |  |

Complete game states (every field correct): 18/45 (40.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.308 / 1.770 / 1.840 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.173 / 0.177 / 0.180 |
| residual | 0.068 / 0.070 / 0.070 |
| sharpness | 303.565 / 395.861 / 414.392 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 185 worse, 2 better, 1211 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 13 | 0 | 0 | 0 | 0 | 0 | 4 |
| in hand | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 75 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 7 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 181 | 0 | 0 | 0 | 2 | 14 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1017.2 / 1845.9 / 2853.0 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 106.7 / 418.3 / 478.9 | 45 |
| camera path: tone | 12.4 / 49.8 / 64.1 | 45 |
| camera path: warp | 7.2 / 19.2 / 31.8 | 45 |
| reader: cards | 122.9 / 469.4 / 721.0 | 45 |
| reader: layout | 419.2 / 1044.0 / 1188.5 | 45 |
| reader: ocr | 2393.7 / 4551.1 / 5515.5 | 45 |
| read (whole, confirmations included) | 3130.2 / 5347.0 / 9211.9 | 45 |
| end to end (acquire + read) | 4285.9 / 6503.4 / 10486.5 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5363.6 / 8338.9 / 14912.0.
Whole run (both reads of every picture, stability reads): CPU 264.9 s (5887 ms per picture), wall 204.7 s, peak memory of the process so far 835 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 1
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_0.png: read 11.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_1.png: read 11.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_2.png: read 11.0, true 0.0
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | capture: examples/camera_phone-nominal_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'UTG', true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'LJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read 'UTG', true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read 1.0, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308105; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 252 (93.33%) | 0 (0.00%) | 18 (6.67%) | - | - |
| stack | 270 | 246 (91.11%) | 1 (0.37%) | 23 (8.52%) | 0.92 | 0.91 |
| bet | 252 | 235 (93.25%) | 9 (3.57%) | 8 (3.17%) | 0.80 | 0.84 |
| in hand | 210 | 168 (80.00%) | 18 (8.57%) | 24 (11.43%) | 0.80 | 0.77 |
| position | 252 | 165 (65.48%) | 6 (2.38%) | 81 (32.14%) | 0.83 | 0.83 |
| hero rank | 30 | 21 (70.00%) | 0 (0.00%) | 9 (30.00%) | 1.00 | - |
| hero suit | 30 | 21 (70.00%) | 0 (0.00%) | 9 (30.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 1 (6.67%) | 4 (26.67%) | 0.90 | 0.85 |
| acting seat | 36 | 34 (94.44%) | 0 (0.00%) | 2 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1185 (84.76%) | 35 (2.50%) | 178 (12.73%) |  |  |
| button (the button seat's position, counted above) | 42 | 29 (69.05%) | 0 (0.00%) | 13 (30.95%) |  |  |

Complete game states (every field correct): 18/45 (40.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.308 / 1.770 / 1.840 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.173 / 0.177 / 0.180 |
| residual | 0.068 / 0.070 / 0.070 |
| sharpness | 303.565 / 395.861 / 414.392 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 185 worse, 2 better, 1211 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 13 | 0 | 0 | 0 | 0 | 0 | 4 |
| in hand | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 75 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 7 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 181 | 0 | 0 | 0 | 2 | 14 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 862.1 / 1534.8 / 1794.6 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 100.3 / 316.7 / 367.1 | 45 |
| camera path: tone | 8.7 / 41.6 / 43.8 | 45 |
| camera path: warp | 6.3 / 17.1 / 20.4 | 45 |
| reader: cards | 118.6 / 317.2 / 486.6 | 45 |
| reader: layout | 467.6 / 1106.2 / 1376.9 | 45 |
| reader: ocr | 2327.9 / 5149.6 / 6433.7 | 45 |
| read (whole, confirmations included) | 3007.8 / 6052.8 / 9239.9 | 45 |
| end to end (acquire + read) | 3910.8 / 7700.2 / 10009.4 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5116.8 / 9417.5 / 15558.8.
Whole run (both reads of every picture, stability reads): CPU 261.7 s (5817 ms per picture), wall 193.9 s, peak memory of the process so far 841 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 1
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_0.png: read 11.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_1.png: read 11.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_2.png: read 11.0, true 0.0
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | capture: examples/camera_phone-nominal/hero_suit_capture_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'UTG', true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'LJ', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read 'UTG', true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read 1.0, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308105; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 193 (71.48%) | 0 (0.00%) | 77 (28.52%) | - | - |
| stack | 270 | 161 (59.63%) | 0 (0.00%) | 109 (40.37%) | 0.92 | - |
| bet | 252 | 220 (87.30%) | 15 (5.95%) | 17 (6.75%) | 0.84 | 0.84 |
| in hand | 210 | 93 (44.29%) | 24 (11.43%) | 93 (44.29%) | 0.79 | 0.75 |
| position | 252 | 162 (64.29%) | 4 (1.59%) | 86 (34.13%) | 0.83 | 0.75 |
| hero rank | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| hero suit | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.88 | - |
| acting seat | 36 | 24 (66.67%) | 0 (0.00%) | 12 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1398 | 936 (66.95%) | 43 (3.08%) | 419 (29.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 27 (64.29%) | 0 (0.00%) | 15 (35.71%) |  |  |

Complete game states (every field correct): 3/45 (6.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 436 worse, 4 better, 958 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 77 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 109 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 117 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 78 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 3 | 0 | 0 | 0 | 4 | 3 | 0 |
| hero suit | 3 | 0 | 0 | 0 | 4 | 3 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 434 | 0 | 0 | 0 | 8 | 6 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1018.8 / 1842.7 / 2323.3 | 45 |
| reader: cards | 146.2 / 542.3 / 808.3 | 45 |
| reader: layout | 287.8 / 434.5 / 447.2 | 45 |
| reader: ocr | 1983.8 / 3636.3 / 5282.3 | 45 |
| read (whole, confirmations included) | 2379.7 / 4349.7 / 5944.1 | 45 |
| end to end (acquire + read) | 3650.7 / 5475.8 / 7775.1 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5213.5 / 7364.6 / 10258.8.
Whole run (both reads of every picture, stability reads): CPU 245.2 s (5448 ms per picture), wall 174.7 s, peak memory of the process so far 841 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 2.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read 11.0, true 0.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_1.png: read 11.0, true 0.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_2.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_1.png: read None, true 'K'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess A', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 8', true 'K'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308105; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 193 (71.48%) | 0 (0.00%) | 77 (28.52%) | - | - |
| stack | 270 | 167 (61.85%) | 2 (0.74%) | 101 (37.41%) | 0.92 | 0.90 |
| bet | 252 | 227 (90.08%) | 9 (3.57%) | 16 (6.35%) | 0.82 | 0.81 |
| in hand | 210 | 98 (46.67%) | 27 (12.86%) | 85 (40.48%) | 0.79 | 0.75 |
| position | 252 | 160 (63.49%) | 6 (2.38%) | 86 (34.13%) | 0.83 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.88 | - |
| acting seat | 36 | 24 (66.67%) | 0 (0.00%) | 12 (33.33%) | - | - |
| to call | 3 | 2 (66.67%) | 1 (33.33%) | 0 (0.00%) | 0.86 | 0.71 |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1398 | 955 (68.31%) | 45 (3.22%) | 398 (28.47%) |  |  |
| button (the button seat's position, counted above) | 42 | 28 (66.67%) | 0 (0.00%) | 14 (33.33%) |  |  |

Complete game states (every field correct): 4/45 (8.89%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.920 / 2.518 / 2.616 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.188 / 0.193 |
| residual | 0.171 / 0.173 / 0.173 |
| sharpness | 88.502 / 137.868 / 142.841 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 419 worse, 6 better, 973 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 77 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 103 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 112 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 80 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 2 | 0 | 0 | 0 | 3 | 3 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 3 | 3 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 419 | 0 | 0 | 0 | 6 | 6 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1163.1 / 2172.8 / 2729.0 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 126.8 / 385.6 / 466.9 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 11.3 / 21.4 / 27.9 | 45 |
| reader: cards | 101.4 / 482.3 / 607.0 | 45 |
| reader: layout | 437.7 / 763.3 / 923.7 | 45 |
| reader: ocr | 2391.8 / 4316.7 / 4635.8 | 45 |
| read (whole, confirmations included) | 3099.4 / 4845.8 / 5267.4 | 45 |
| end to end (acquire + read) | 4605.9 / 6173.3 / 6591.5 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5270.6 / 7299.1 / 7633.2.
Whole run (both reads of every picture, stability reads): CPU 247.6 s (5501 ms per picture), wall 211.5 s, peak memory of the process so far 841 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 1.0, true 0.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess J', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read 'UTG', true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read 'UTG', true 'BB'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_0.png: read None, true 'SB'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0
- to call | capture: examples/camera_phone-hard_geom/to_call_capture_0.png: read 2.0, true 1.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308105; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 78 (28.89%) | 0 (0.00%) | 192 (71.11%) | - | - |
| stack | 270 | 40 (14.81%) | 3 (1.11%) | 227 (84.07%) | 0.91 | 0.90 |
| bet | 252 | 204 (80.95%) | 5 (1.98%) | 43 (17.06%) | 0.78 | 0.74 |
| in hand | 210 | 16 (7.62%) | 4 (1.90%) | 190 (90.48%) | 0.79 | 0.76 |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 9 (60.00%) | 0 (0.00%) | 6 (40.00%) | 0.88 | - |
| acting seat | 36 | 4 (11.11%) | 0 (0.00%) | 32 (88.89%) | - | - |
| to call | 3 | 2 (66.67%) | 1 (33.33%) | 0 (0.00%) | 0.82 | 0.71 |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| **all fields** | 1398 | 431 (30.83%) | 13 (0.93%) | 954 (68.24%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.978 / 2.640 / 2.805 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.188 / 0.193 |
| residual | 0.171 / 0.173 / 0.173 |
| sharpness | 528.797 / 690.093 / 733.410 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 943 worse, 6 better, 449 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 192 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 230 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 194 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 240 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 943 | 0 | 0 | 0 | 2 | 10 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1136.3 / 1785.9 / 2213.6 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 137.9 / 424.7 / 482.7 | 45 |
| camera path: tone | 12.8 / 39.5 / 56.3 | 45 |
| camera path: warp | 8.5 / 28.2 / 35.1 | 45 |
| reader: cards | 94.6 / 290.8 / 347.7 | 45 |
| reader: layout | 2140.3 / 15607.8 / 16360.4 | 45 |
| reader: ocr | 2360.3 / 4505.0 / 4963.8 | 45 |
| read (whole, confirmations included) | 5131.1 / 18375.2 / 20409.6 | 45 |
| end to end (acquire + read) | 6524.4 / 19164.6 / 21320.4 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7748.2 / 25391.7 / 28646.8.
Whole run (both reads of every picture, stability reads): CPU 517.3 s (11496 ms per picture), wall 399.8 s, peak memory of the process so far 841 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 4', true 'K'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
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
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read 2.0, true 1.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308105; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 78 (28.89%) | 0 (0.00%) | 192 (71.11%) | - | - |
| stack | 270 | 40 (14.81%) | 3 (1.11%) | 227 (84.07%) | 0.91 | 0.90 |
| bet | 252 | 204 (80.95%) | 5 (1.98%) | 43 (17.06%) | 0.78 | 0.74 |
| in hand | 210 | 16 (7.62%) | 4 (1.90%) | 190 (90.48%) | 0.79 | 0.76 |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 9 (60.00%) | 0 (0.00%) | 6 (40.00%) | 0.88 | - |
| acting seat | 36 | 4 (11.11%) | 0 (0.00%) | 32 (88.89%) | - | - |
| to call | 3 | 2 (66.67%) | 1 (33.33%) | 0 (0.00%) | 0.82 | 0.71 |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| **all fields** | 1398 | 431 (30.83%) | 13 (0.93%) | 954 (68.24%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.978 / 2.640 / 2.805 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.188 / 0.193 |
| residual | 0.171 / 0.173 / 0.173 |
| sharpness | 528.797 / 690.093 / 733.410 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 943 worse, 6 better, 449 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 192 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 230 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 194 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 240 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 943 | 0 | 0 | 0 | 2 | 10 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 986.6 / 2046.6 / 2469.9 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 92.5 / 520.7 / 619.4 | 45 |
| camera path: tone | 8.5 / 43.4 / 48.8 | 45 |
| camera path: warp | 6.2 / 21.2 / 25.7 | 45 |
| reader: cards | 102.5 / 317.4 / 345.2 | 45 |
| reader: layout | 1964.4 / 12825.8 / 13577.8 | 45 |
| reader: ocr | 2295.9 / 3855.8 / 4674.0 | 45 |
| read (whole, confirmations included) | 4692.3 / 15458.6 / 16304.1 | 45 |
| end to end (acquire + read) | 6591.2 / 16187.1 / 16888.3 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7450.4 / 23812.3 / 27042.4.
Whole run (both reads of every picture, stability reads): CPU 500.1 s (11113 ms per picture), wall 365.3 s, peak memory of the process so far 841 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 4', true 'K'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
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
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read 2.0, true 1.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308105; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 56 (20.74%) | 0 (0.00%) | 214 (79.26%) | - | - |
| stack | 270 | 11 (4.07%) | 0 (0.00%) | 259 (95.93%) | 0.92 | - |
| bet | 252 | 204 (80.95%) | 0 (0.00%) | 48 (19.05%) | - | - |
| in hand | 210 | 2 (0.95%) | 0 (0.00%) | 208 (99.05%) | 0.80 | - |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 30 | 8 (26.67%) | 0 (0.00%) | 22 (73.33%) | 1.00 | - |
| hero suit | 30 | 8 (26.67%) | 0 (0.00%) | 22 (73.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 1398 | 316 (22.60%) | 0 (0.00%) | 1082 (77.40%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.141 / 7.585 / 8.923 |
| glare | 0.000 / 0.727 / 0.752 |
| exposure | 0.191 / 0.757 / 0.767 |
| residual | 0.066 / 0.072 / 0.072 |
| sharpness | 66.881 / 135.181 / 166.916 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 1058 worse, 6 better, 334 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 214 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 259 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 208 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 240 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 11 | 0 | 0 | 0 | 5 | 6 | 0 |
| hero suit | 11 | 0 | 0 | 0 | 5 | 6 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1048 | 0 | 0 | 0 | 10 | 12 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1141.7 / 1705.1 / 2638.6 | 45 |
| camera path: capture | 0.0 / 0.0 / 2.3 | 45 |
| camera path: quality | 126.5 / 310.8 / 456.2 | 45 |
| camera path: tone | 14.1 / 33.7 / 46.0 | 45 |
| camera path: warp | 8.2 / 18.3 / 20.0 | 45 |
| reader: cards | 30.2 / 609.7 / 985.4 | 45 |
| reader: layout | 358.4 / 760.4 / 863.8 | 45 |
| reader: ocr | 1322.7 / 2015.2 / 2435.6 | 45 |
| read (whole, confirmations included) | 1913.1 / 2924.8 / 3975.1 | 45 |
| end to end (acquire + read) | 2976.1 / 4532.2 / 5077.5 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3407.3 / 4598.4 / 5768.5.
Whole run (both reads of every picture, stability reads): CPU 161.8 s (3596 ms per picture), wall 145.8 s, peak memory of the process so far 841 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess T', true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true '6'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess c', true 's'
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
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 1.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 1.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 1.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308105; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| stack | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| bet | 252 | 204 (80.95%) | 0 (0.00%) | 48 (19.05%) | - | - |
| in hand | 210 | 0 (0.00%) | 0 (0.00%) | 210 (100.00%) | - | - |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| hero suit | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 1398 | 231 (16.52%) | 0 (0.00%) | 1167 (83.48%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Pictures refused by the channel: 45/45 (blurred 39, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.141 / 7.585 / 8.923 |
| glare | 0.000 / 0.727 / 0.752 |
| exposure | 0.191 / 0.757 / 0.767 |
| residual | 0.066 / 0.072 / 0.072 |
| sharpness | 66.881 / 135.181 / 166.916 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 6 (2.38%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 252 | 240 (95.24%) | 0 (0.00%) | 12 (4.76%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1398 | 1368 (97.85%) | 6 (0.43%) | 24 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 40 (95.24%) | 0 (0.00%) | 2 (4.76%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Paired, field by field against the read as drawn: 1143 worse, 6 better, 249 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 210 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 240 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1143 | 0 | 0 | 0 | 12 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 923.5 / 1854.2 / 2091.7 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 86.5 / 398.2 / 512.1 | 45 |
| camera path: tone | 12.0 / 43.9 / 49.1 | 45 |
| camera path: warp | 7.1 / 20.7 / 23.3 | 45 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 658.4 / 1064.1 / 1394.5.
Whole run (both reads of every picture, stability reads): CPU 33.2 s (738 ms per picture), wall 50.6 s, peak memory of the process so far 841 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2700 | 1603 (59.37%) | 0 (0.00%) | 1097 (40.63%) | - | - |
| stack | 2700 | 1386 (51.33%) | 11 (0.41%) | 1303 (48.26%) | 0.92 | 0.90 |
| bet | 2520 | 2209 (87.66%) | 67 (2.66%) | 244 (9.68%) | 0.81 | 0.82 |
| in hand | 2100 | 878 (41.81%) | 120 (5.71%) | 1102 (52.48%) | 0.80 | 0.76 |
| position | 2520 | 1026 (40.71%) | 47 (1.87%) | 1447 (57.42%) | 0.83 | 0.81 |
| hero rank | 300 | 186 (62.00%) | 0 (0.00%) | 114 (38.00%) | 1.00 | - |
| hero suit | 300 | 186 (62.00%) | 0 (0.00%) | 114 (38.00%) | 1.00 | - |
| board count | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 150 | 80 (53.33%) | 4 (2.67%) | 66 (44.00%) | 0.88 | 0.85 |
| acting seat | 360 | 183 (50.83%) | 0 (0.00%) | 177 (49.17%) | - | - |
| to call | 30 | 21 (70.00%) | 3 (10.00%) | 6 (20.00%) | 0.87 | 0.71 |
| hero to act | 150 | 144 (96.00%) | 0 (0.00%) | 6 (4.00%) | 0.91 | - |
| **all fields** | 13980 | 8052 (57.60%) | 252 (1.80%) | 5676 (40.60%) |  |  |
| button (the button seat's position, counted above) | 420 | 180 (42.86%) | 0 (0.00%) | 240 (57.14%) |  |  |

Complete game states (every field correct): 85/450 (18.89%)
