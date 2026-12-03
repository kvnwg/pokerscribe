# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: tags, portrait, wireframe
- hands per layout: 1
- seed: 1308005
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308005; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 136 (94.44%) | 0 (0.00%) | 8 (5.56%) | - | - |
| stack | 144 | 136 (94.44%) | 0 (0.00%) | 8 (5.56%) | 0.92 | - |
| bet | 126 | 116 (92.06%) | 1 (0.79%) | 9 (7.14%) | 0.78 | 0.85 |
| in hand | 105 | 86 (81.90%) | 5 (4.76%) | 14 (13.33%) | 0.79 | 0.75 |
| position | 126 | 102 (80.95%) | 12 (9.52%) | 12 (9.52%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 12 (66.67%) | 3 (16.67%) | 3 (16.67%) | 0.89 | 0.85 |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 704 (88.89%) | 21 (2.65%) | 67 (8.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 76 worse, 0 better, 716 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 76 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 780.2 / 1448.9 / 2775.5 | 24 |
| reader: cards | 88.4 / 204.4 / 318.5 | 24 |
| reader: layout | 365.2 / 605.3 / 692.1 | 24 |
| reader: ocr | 2421.5 / 5254.6 / 6591.0 | 24 |
| read (whole, confirmations included) | 2953.5 / 6888.3 / 10739.3 | 24 |
| end to end (acquire + read) | 3754.9 / 8123.0 / 11942.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5069.2 / 12042.5 / 19430.2.
Whole run (both reads of every picture, stability reads): CPU 251.9 s (10495 ms per picture), wall 165.5 s, peak memory of the process so far 787 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 4', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308005; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 2 (1.59%) | 4 (3.17%) | 0.78 | 0.85 |
| in hand | 105 | 102 (97.14%) | 3 (2.86%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 126 | 114 (90.48%) | 0 (0.00%) | 12 (9.52%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 753 (95.08%) | 5 (0.63%) | 34 (4.29%) |  |  |
| button (the button seat's position, counted above) | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) |  |  |

Complete game states (every field correct): 16/24 (66.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.018 / 1.347 / 1.358 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.193 / 0.194 |
| residual | 0.067 / 0.079 / 0.079 |
| sharpness | 319.286 / 481.090 / 516.862 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 27 worse, 0 better, 765 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 27 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1064.7 / 2480.5 / 2944.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 88.1 / 382.9 / 439.8 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 8.3 / 18.5 / 31.6 | 24 |
| reader: cards | 74.1 / 162.4 / 166.7 | 24 |
| reader: layout | 396.3 / 684.2 / 912.1 | 24 |
| reader: ocr | 2104.8 / 4346.0 / 4701.7 | 24 |
| read (whole, confirmations included) | 2647.7 / 4972.6 / 5364.7 | 24 |
| end to end (acquire + read) | 3821.7 / 6686.7 / 6804.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4610.2 / 8535.9 / 10424.9.
Whole run (both reads of every picture, stability reads): CPU 128.8 s (5365 ms per picture), wall 100.8 s, peak memory of the process so far 787 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 4', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 4', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308005; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 141 (97.92%) | 0 (0.00%) | 3 (2.08%) | - | - |
| stack | 144 | 140 (97.22%) | 1 (0.69%) | 3 (2.08%) | 0.92 | 0.92 |
| bet | 126 | 120 (95.24%) | 6 (4.76%) | 0 (0.00%) | 0.79 | 0.83 |
| in hand | 105 | 94 (89.52%) | 9 (8.57%) | 2 (1.90%) | 0.79 | 0.75 |
| position | 126 | 120 (95.24%) | 4 (3.17%) | 2 (1.59%) | 0.83 | 0.83 |
| hero rank | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| hero suit | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 12 (66.67%) | 4 (22.22%) | 2 (11.11%) | 0.88 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 742 (93.69%) | 24 (3.03%) | 26 (3.28%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 12/24 (50.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.068 / 1.458 / 1.470 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.193 / 0.194 |
| residual | 0.067 / 0.079 / 0.079 |
| sharpness | 352.962 / 498.865 / 532.945 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 38 worse, 0 better, 754 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 36 | 0 | 0 | 0 | 0 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 915.5 / 1615.5 / 2597.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 24 |
| camera path: quality | 130.6 / 238.3 / 245.1 | 24 |
| camera path: tone | 14.0 / 33.5 / 50.5 | 24 |
| camera path: warp | 9.0 / 19.7 / 21.4 | 24 |
| reader: cards | 92.0 / 151.7 / 163.2 | 24 |
| reader: layout | 376.0 / 855.2 / 933.0 | 24 |
| reader: ocr | 2115.8 / 3869.8 / 5890.9 | 24 |
| read (whole, confirmations included) | 2640.7 / 4472.5 / 13914.8 | 24 |
| end to end (acquire + read) | 3534.1 / 5509.3 / 15438.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4992.6 / 7320.0 / 20657.2.
Whole run (both reads of every picture, stability reads): CPU 143.2 s (5966 ms per picture), wall 106.3 s, peak memory of the process so far 853 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 7', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 4', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'CO', true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read 200.0, true 198.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308005; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 141 (97.92%) | 0 (0.00%) | 3 (2.08%) | - | - |
| stack | 144 | 140 (97.22%) | 1 (0.69%) | 3 (2.08%) | 0.92 | 0.92 |
| bet | 126 | 120 (95.24%) | 6 (4.76%) | 0 (0.00%) | 0.79 | 0.83 |
| in hand | 105 | 94 (89.52%) | 9 (8.57%) | 2 (1.90%) | 0.79 | 0.75 |
| position | 126 | 120 (95.24%) | 4 (3.17%) | 2 (1.59%) | 0.83 | 0.83 |
| hero rank | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| hero suit | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 12 (66.67%) | 4 (22.22%) | 2 (11.11%) | 0.88 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 742 (93.69%) | 24 (3.03%) | 26 (3.28%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 12/24 (50.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.068 / 1.458 / 1.470 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.193 / 0.194 |
| residual | 0.067 / 0.079 / 0.079 |
| sharpness | 352.962 / 498.865 / 532.945 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 38 worse, 0 better, 754 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 36 | 0 | 0 | 0 | 0 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 777.2 / 1516.8 / 1941.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 94.8 / 199.4 / 262.8 | 24 |
| camera path: tone | 12.8 / 20.6 / 23.1 | 24 |
| camera path: warp | 7.3 / 11.8 / 13.9 | 24 |
| reader: cards | 87.0 / 140.7 / 151.8 | 24 |
| reader: layout | 482.9 / 852.3 / 1071.6 | 24 |
| reader: ocr | 2168.8 / 4783.6 / 5183.2 | 24 |
| read (whole, confirmations included) | 2703.0 / 5817.3 / 11799.2 | 24 |
| end to end (acquire + read) | 3825.1 / 6657.6 / 12585.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4842.3 / 8554.0 / 18741.5.
Whole run (both reads of every picture, stability reads): CPU 142.7 s (5945 ms per picture), wall 104.9 s, peak memory of the process so far 853 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 7', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 4', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'CO', true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read 200.0, true 198.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308005; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 102 (70.83%) | 0 (0.00%) | 42 (29.17%) | - | - |
| stack | 144 | 91 (63.19%) | 0 (0.00%) | 53 (36.81%) | 0.92 | - |
| bet | 126 | 106 (84.13%) | 1 (0.79%) | 19 (15.08%) | 0.84 | 0.75 |
| in hand | 105 | 60 (57.14%) | 8 (7.62%) | 37 (35.24%) | 0.80 | 0.75 |
| position | 126 | 12 (9.52%) | 0 (0.00%) | 114 (90.48%) | 0.83 | - |
| hero rank | 36 | 14 (38.89%) | 4 (11.11%) | 18 (50.00%) | 1.00 | 1.00 |
| hero suit | 36 | 13 (36.11%) | 5 (13.89%) | 18 (50.00%) | 1.00 | 1.00 |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 0.87 | - |
| acting seat | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 792 | 460 (58.08%) | 18 (2.27%) | 314 (39.65%) |  |  |
| button (the button seat's position, counted above) | 21 | 2 (9.52%) | 0 (0.00%) | 19 (90.48%) |  |  |

Complete game states (every field correct): 1/24 (4.17%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 320 worse, 0 better, 472 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 114 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 13 | 0 | 0 | 0 | 2 | 7 | 0 |
| hero suit | 14 | 0 | 0 | 0 | 2 | 7 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 314 | 0 | 0 | 0 | 4 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 928.3 / 1621.2 / 2241.7 | 24 |
| reader: cards | 43.1 / 796.5 / 824.7 | 24 |
| reader: layout | 284.0 / 445.7 / 451.3 | 24 |
| reader: ocr | 1838.0 / 3140.9 / 3305.1 | 24 |
| read (whole, confirmations included) | 2436.2 / 3947.7 / 4247.4 | 24 |
| end to end (acquire + read) | 3555.8 / 4586.6 / 5183.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4797.0 / 6145.7 / 7217.9.
Whole run (both reads of every picture, stability reads): CPU 115.1 s (4798 ms per picture), wall 86.8 s, peak memory of the process so far 853 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '2'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_2.png: read '6', true '2'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '2'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_1.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess A', true '2'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_2.png: read 's', true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_1.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308005; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 104 (72.22%) | 0 (0.00%) | 40 (27.78%) | - | - |
| stack | 144 | 88 (61.11%) | 2 (1.39%) | 54 (37.50%) | 0.92 | 0.89 |
| bet | 126 | 99 (78.57%) | 4 (3.17%) | 23 (18.25%) | 0.82 | 0.75 |
| in hand | 105 | 66 (62.86%) | 4 (3.81%) | 35 (33.33%) | 0.80 | 0.75 |
| position | 126 | 54 (42.86%) | 0 (0.00%) | 72 (57.14%) | 0.83 | - |
| hero rank | 36 | 10 (27.78%) | 0 (0.00%) | 26 (72.22%) | 1.00 | - |
| hero suit | 36 | 10 (27.78%) | 0 (0.00%) | 26 (72.22%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 0.87 | - |
| acting seat | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 792 | 493 (62.25%) | 10 (1.26%) | 289 (36.49%) |  |  |
| button (the button seat's position, counted above) | 21 | 9 (42.86%) | 0 (0.00%) | 12 (57.14%) |  |  |

Complete game states (every field correct): 3/24 (12.50%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.744 / 2.595 / 2.776 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.185 / 0.194 / 0.194 |
| residual | 0.160 / 0.163 / 0.163 |
| sharpness | 79.395 / 134.645 / 141.782 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 287 worse, 0 better, 505 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 72 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 15 | 0 | 0 | 0 | 3 | 8 | 0 |
| hero suit | 15 | 0 | 0 | 0 | 3 | 8 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 277 | 0 | 0 | 0 | 6 | 16 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 881.0 / 1972.0 / 2089.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 24 |
| camera path: quality | 76.0 / 270.5 / 293.1 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 7.4 / 16.6 / 19.4 | 24 |
| reader: cards | 22.6 / 115.7 / 189.5 | 24 |
| reader: layout | 282.9 / 578.4 / 704.6 | 24 |
| reader: ocr | 1710.6 / 2938.4 / 3110.0 | 24 |
| read (whole, confirmations included) | 2039.0 / 3681.6 / 5220.5 | 24 |
| end to end (acquire + read) | 3211.3 / 5102.5 / 6644.1 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4510.2 / 6641.1 / 8595.9.
Whole run (both reads of every picture, stability reads): CPU 116.5 s (4853 ms per picture), wall 81.9 s, peak memory of the process so far 853 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '2'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true '2'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_1.png: read None, true '2'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 7', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess J', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read 8200.0, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read 5200.0, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308005; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 48 (33.33%) | 0 (0.00%) | 96 (66.67%) | - | - |
| stack | 144 | 29 (20.14%) | 0 (0.00%) | 115 (79.86%) | 0.91 | - |
| bet | 126 | 86 (68.25%) | 5 (3.97%) | 35 (27.78%) | 0.85 | 0.76 |
| in hand | 105 | 18 (17.14%) | 3 (2.86%) | 84 (80.00%) | 0.80 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 23 (63.89%) | 0 (0.00%) | 13 (36.11%) | 1.00 | - |
| hero suit | 36 | 23 (63.89%) | 0 (0.00%) | 13 (36.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 0.87 | - |
| acting seat | 18 | 7 (38.89%) | 0 (0.00%) | 11 (61.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| **all fields** | 792 | 285 (35.98%) | 8 (1.01%) | 499 (63.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.880 / 2.869 / 3.021 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.185 / 0.194 / 0.194 |
| residual | 0.160 / 0.163 / 0.163 |
| sharpness | 401.660 / 547.468 / 609.847 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 495 worse, 0 better, 297 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 115 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 87 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 5 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 5 | 0 | 0 | 0 | 1 | 7 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 491 | 0 | 0 | 0 | 2 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1274.0 / 1969.5 / 2981.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 181.0 / 538.4 / 581.3 | 24 |
| camera path: tone | 13.2 / 42.2 / 45.1 | 24 |
| camera path: warp | 11.3 / 20.9 / 22.0 | 24 |
| reader: cards | 64.8 / 140.2 / 236.0 | 24 |
| reader: layout | 1141.0 / 4035.4 / 9955.3 | 24 |
| reader: ocr | 2532.6 / 4836.0 / 5086.8 | 24 |
| read (whole, confirmations included) | 3600.9 / 8822.0 / 12837.0 | 24 |
| end to end (acquire + read) | 4751.6 / 9650.2 / 14156.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6544.6 / 11759.9 / 18808.0.
Whole run (both reads of every picture, stability reads): CPU 170.5 s (7105 ms per picture), wall 139.4 s, peak memory of the process so far 853 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_2.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 4', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess T', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 2', true '6'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_2.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308005; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 47 (32.64%) | 0 (0.00%) | 97 (67.36%) | - | - |
| stack | 144 | 29 (20.14%) | 0 (0.00%) | 115 (79.86%) | 0.91 | - |
| bet | 126 | 86 (68.25%) | 5 (3.97%) | 35 (27.78%) | 0.85 | 0.76 |
| in hand | 105 | 18 (17.14%) | 3 (2.86%) | 84 (80.00%) | 0.80 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 21 (58.33%) | 0 (0.00%) | 15 (41.67%) | 1.00 | - |
| hero suit | 36 | 21 (58.33%) | 0 (0.00%) | 15 (41.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 0.87 | - |
| acting seat | 18 | 7 (38.89%) | 0 (0.00%) | 11 (61.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| **all fields** | 792 | 280 (35.35%) | 8 (1.01%) | 504 (63.64%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 1/24 (blurred 1). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 23 accepted pictures alone: 36.29% correct, 8 incorrect, 473 missing; complete game states 0/23.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.880 / 2.869 / 3.021 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.185 / 0.194 / 0.194 |
| residual | 0.160 / 0.163 / 0.163 |
| sharpness | 401.660 / 547.468 / 609.847 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 500 worse, 0 better, 292 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 97 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 115 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 87 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 7 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 7 | 0 | 0 | 0 | 1 | 7 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 496 | 0 | 0 | 0 | 2 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 970.3 / 1790.3 / 1965.0 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 120.3 / 324.5 / 638.5 | 24 |
| camera path: tone | 11.2 / 57.7 / 63.6 | 24 |
| camera path: warp | 7.4 / 20.2 / 35.6 | 24 |
| reader: cards | 48.7 / 148.1 / 214.9 | 23 |
| reader: layout | 1155.5 / 4118.0 / 9473.6 | 23 |
| reader: ocr | 2052.2 / 3721.4 / 3923.8 | 23 |
| read (whole, confirmations included) | 3283.8 / 6920.4 / 13041.5 | 23 |
| end to end (acquire + read) | 4367.5 / 7705.7 / 14257.3 | 23 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6178.8 / 11569.4 / 19084.4.
Whole run (both reads of every picture, stability reads): CPU 159.1 s (6629 ms per picture), wall 117.5 s, peak memory of the process so far 853 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_2.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 4', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess T', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 2', true '6'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_2.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308005; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 38 (26.39%) | 0 (0.00%) | 106 (73.61%) | - | - |
| stack | 144 | 16 (11.11%) | 2 (1.39%) | 126 (87.50%) | 0.92 | 0.92 |
| bet | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | - | - |
| in hand | 105 | 1 (0.95%) | 0 (0.00%) | 104 (99.05%) | 0.86 | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 4 (11.11%) | 0 (0.00%) | 32 (88.89%) | 1.00 | - |
| hero suit | 36 | 4 (11.11%) | 0 (0.00%) | 32 (88.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 18 | 1 (5.56%) | 0 (0.00%) | 17 (94.44%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 792 | 181 (22.85%) | 2 (0.25%) | 609 (76.89%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.250 / 7.828 / 8.807 |
| glare | 0.000 / 0.653 / 0.657 |
| exposure | 0.191 / 0.704 / 0.705 |
| residual | 0.068 / 0.072 / 0.072 |
| sharpness | 69.874 / 106.123 / 114.662 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 599 worse, 0 better, 193 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 128 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 23 | 0 | 0 | 0 | 3 | 6 | 0 |
| hero suit | 23 | 0 | 0 | 0 | 3 | 6 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 593 | 0 | 0 | 0 | 6 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 851.9 / 1935.7 / 2053.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 123.9 / 314.1 / 400.5 | 24 |
| camera path: tone | 14.6 / 40.9 / 63.6 | 24 |
| camera path: warp | 8.0 / 16.3 / 28.1 | 24 |
| reader: cards | 21.1 / 91.9 / 148.5 | 24 |
| reader: layout | 301.7 / 674.0 / 807.8 | 24 |
| reader: ocr | 1257.7 / 2388.4 / 3146.5 | 24 |
| read (whole, confirmations included) | 1645.0 / 2656.8 / 3409.1 | 24 |
| end to end (acquire + read) | 2642.6 / 4303.3 / 4448.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3078.6 / 4602.6 / 5415.4.
Whole run (both reads of every picture, stability reads): CPU 80.8 s (3365 ms per picture), wall 70.0 s, peak memory of the process so far 853 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '2'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 6', true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess T', true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess A', true '2'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess d', true 'h'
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
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 198.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 4.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 4.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 4.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308005; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| hero suit | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 792 | 117 (14.77%) | 0 (0.00%) | 675 (85.23%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (blurred 18, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.250 / 7.828 / 8.807 |
| glare | 0.000 / 0.653 / 0.657 |
| exposure | 0.191 / 0.704 / 0.705 |
| residual | 0.068 / 0.072 / 0.072 |
| sharpness | 69.874 / 106.123 / 114.662 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 780 (98.48%) | 0 (0.00%) | 12 (1.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 663 worse, 0 better, 129 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 30 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 30 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 663 | 0 | 0 | 0 | 12 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1167.4 / 1916.1 / 2737.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 104.8 / 302.0 / 378.6 | 24 |
| camera path: tone | 14.6 / 33.4 / 38.8 | 24 |
| camera path: warp | 8.1 / 16.9 / 18.6 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 690.5 / 1277.8 / 1405.6.
Whole run (both reads of every picture, stability reads): CPU 19.2 s (800 ms per picture), wall 32.5 s, peak memory of the process so far 853 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 901 (62.57%) | 0 (0.00%) | 539 (37.43%) | - | - |
| stack | 1440 | 812 (56.39%) | 6 (0.42%) | 622 (43.19%) | 0.92 | 0.91 |
| bet | 1260 | 1021 (81.03%) | 30 (2.38%) | 209 (16.59%) | 0.80 | 0.80 |
| in hand | 1050 | 539 (51.33%) | 44 (4.19%) | 467 (44.48%) | 0.79 | 0.75 |
| position | 1260 | 522 (41.43%) | 20 (1.59%) | 718 (56.98%) | 0.83 | 0.83 |
| hero rank | 360 | 190 (52.78%) | 4 (1.11%) | 166 (46.11%) | 1.00 | 1.00 |
| hero suit | 360 | 189 (52.50%) | 5 (1.39%) | 166 (46.11%) | 1.00 | 1.00 |
| board count | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 180 | 97 (53.89%) | 11 (6.11%) | 72 (40.00%) | 0.87 | 0.85 |
| acting seat | 180 | 108 (60.00%) | 0 (0.00%) | 72 (40.00%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.86 | - |
| hero to act | 180 | 174 (96.67%) | 0 (0.00%) | 6 (3.33%) | 0.92 | - |
| **all fields** | 7920 | 4757 (60.06%) | 120 (1.52%) | 3043 (38.42%) |  |  |
| button (the button seat's position, counted above) | 210 | 92 (43.81%) | 0 (0.00%) | 118 (56.19%) |  |  |

Complete game states (every field correct): 58/240 (24.17%)
