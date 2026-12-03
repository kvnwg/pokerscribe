# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: avatars, eight, compact
- hands per layout: 1
- seed: 1308131
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308131; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 287 (99.65%) | 0 (0.00%) | 1 (0.35%) | 0.92 | - |
| bet | 270 | 259 (95.93%) | 11 (4.07%) | 0 (0.00%) | 0.84 | 0.80 |
| in hand | 225 | 218 (96.89%) | 7 (3.11%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 270 | 252 (93.33%) | 0 (0.00%) | 18 (6.67%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 1 (16.67%) | 1 (16.67%) | 0.85 | 0.85 |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1374 (96.42%) | 19 (1.33%) | 32 (2.25%) |  |  |
| button (the button seat's position, counted above) | 45 | 42 (93.33%) | 0 (0.00%) | 3 (6.67%) |  |  |

Complete game states (every field correct): 32/48 (66.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 29 worse, 0 better, 1396 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 27 | 0 | 0 | 0 | 2 | 10 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 963.8 / 1513.0 / 1881.3 | 48 |
| reader: cards | 97.7 / 354.0 / 560.8 | 48 |
| reader: layout | 523.4 / 935.3 / 1165.0 | 48 |
| reader: ocr | 1975.7 / 2969.6 / 3120.0 | 48 |
| read (whole, confirmations included) | 2681.3 / 4107.1 / 4975.3 | 48 |
| end to end (acquire + read) | 3602.7 / 5486.2 / 6344.3 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4667.3 / 6204.3 / 7983.7.
Whole run (both reads of every picture, stability reads): CPU 435.2 s (9066 ms per picture), wall 301.8 s, peak memory of the process so far 684 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | card recognition: examples/camera_phone-nominal_raw/hero_rank_card_0.png: read None, true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 4', true '7'
- hero suit | card recognition: examples/camera_phone-nominal_raw/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'd'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'BTN'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 3.0, true 5.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308131; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 284 (98.61%) | 0 (0.00%) | 4 (1.39%) | - | - |
| stack | 288 | 282 (97.92%) | 0 (0.00%) | 6 (2.08%) | 0.92 | - |
| bet | 269 | 262 (97.40%) | 6 (2.23%) | 1 (0.37%) | 0.83 | 0.86 |
| in hand | 225 | 214 (95.11%) | 7 (3.11%) | 4 (1.78%) | 0.78 | 0.75 |
| position | 270 | 246 (91.11%) | 14 (5.19%) | 10 (3.70%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.84 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1424 | 1358 (95.37%) | 27 (1.90%) | 39 (2.74%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 1 (2.22%) | 1 (2.22%) |  |  |

Complete game states (every field correct): 31/48 (64.58%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.067 / 1.249 / 1.267 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.145 / 0.213 / 0.215 |
| residual | 0.077 / 0.086 / 0.086 |
| sharpness | 270.312 / 483.388 / 598.984 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 50 worse, 0 better, 1374 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 42 | 0 | 0 | 0 | 2 | 10 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 862.3 / 1912.2 / 3069.1 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 75.9 / 243.0 / 261.2 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 5.9 / 15.0 / 19.4 | 48 |
| reader: cards | 104.4 / 260.7 / 381.6 | 48 |
| reader: layout | 504.6 / 1215.5 / 1425.9 | 48 |
| reader: ocr | 1684.7 / 3119.3 / 4765.0 | 48 |
| read (whole, confirmations included) | 2582.3 / 4542.3 / 5836.0 | 48 |
| end to end (acquire + read) | 3315.2 / 5890.7 / 7994.4 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4415.9 / 7656.5 / 8951.0.
Whole run (both reads of every picture, stability reads): CPU 233.1 s (4857 ms per picture), wall 179.8 s, peak memory of the process so far 688 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 8.0, true 0.0
- hero rank | card recognition: examples/camera_phone-nominal_geom/hero_rank_card_0.png: read None, true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 8', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 3', true '7'
- hero suit | card recognition: examples/camera_phone-nominal_geom/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'd'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'BB', true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'HJ', true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308131; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 255 (88.54%) | 0 (0.00%) | 33 (11.46%) | - | - |
| stack | 288 | 252 (87.50%) | 0 (0.00%) | 36 (12.50%) | 0.92 | - |
| bet | 244 | 239 (97.95%) | 5 (2.05%) | 0 (0.00%) | 0.83 | 0.85 |
| in hand | 225 | 186 (82.67%) | 8 (3.56%) | 31 (13.78%) | 0.78 | 0.75 |
| position | 270 | 189 (70.00%) | 8 (2.96%) | 73 (27.04%) | 0.83 | 0.83 |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.84 | - |
| acting seat | 40 | 36 (90.00%) | 1 (2.50%) | 3 (7.50%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1400 | 1191 (85.07%) | 22 (1.57%) | 187 (13.36%) |  |  |
| button (the button seat's position, counted above) | 45 | 35 (77.78%) | 0 (0.00%) | 10 (22.22%) |  |  |

Complete game states (every field correct): 17/48 (35.42%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.091 / 1.257 / 1.282 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.145 / 0.213 / 0.215 |
| residual | 0.077 / 0.086 / 0.086 |
| sharpness | 308.549 / 669.881 / 792.377 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 186 worse, 0 better, 1213 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 69 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 4 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 186 | 0 | 0 | 0 | 2 | 8 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 988.6 / 1962.9 / 2373.4 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 82.8 / 228.2 / 247.3 | 48 |
| camera path: tone | 8.1 / 28.7 / 34.8 | 48 |
| camera path: warp | 5.8 / 12.4 / 17.0 | 48 |
| reader: cards | 86.6 / 378.4 / 543.3 | 48 |
| reader: layout | 646.3 / 1351.9 / 1502.8 | 48 |
| reader: ocr | 1706.7 / 3056.2 / 3777.0 | 48 |
| read (whole, confirmations included) | 2595.6 / 4509.9 / 5222.1 | 48 |
| end to end (acquire + read) | 3501.9 / 6254.8 / 6657.2 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4546.7 / 6811.2 / 8654.0.
Whole run (both reads of every picture, stability reads): CPU 239.9 s (4998 ms per picture), wall 188.3 s, peak memory of the process so far 703 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 8.0, true 0.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 8.0, true 0.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 1.0, true 0.0
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 3', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'd'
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
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 192.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308131; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 255 (88.54%) | 0 (0.00%) | 33 (11.46%) | - | - |
| stack | 288 | 252 (87.50%) | 0 (0.00%) | 36 (12.50%) | 0.92 | - |
| bet | 244 | 239 (97.95%) | 5 (2.05%) | 0 (0.00%) | 0.83 | 0.85 |
| in hand | 225 | 186 (82.67%) | 8 (3.56%) | 31 (13.78%) | 0.78 | 0.75 |
| position | 270 | 189 (70.00%) | 8 (2.96%) | 73 (27.04%) | 0.83 | 0.83 |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.84 | - |
| acting seat | 40 | 36 (90.00%) | 1 (2.50%) | 3 (7.50%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1400 | 1191 (85.07%) | 22 (1.57%) | 187 (13.36%) |  |  |
| button (the button seat's position, counted above) | 45 | 35 (77.78%) | 0 (0.00%) | 10 (22.22%) |  |  |

Complete game states (every field correct): 17/48 (35.42%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.091 / 1.257 / 1.282 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.145 / 0.213 / 0.215 |
| residual | 0.077 / 0.086 / 0.086 |
| sharpness | 308.549 / 669.881 / 792.377 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 186 worse, 0 better, 1213 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 69 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 4 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 186 | 0 | 0 | 0 | 2 | 8 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1068.0 / 1922.0 / 2955.3 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 90.9 / 222.4 / 302.2 | 48 |
| camera path: tone | 8.6 / 25.9 / 33.3 | 48 |
| camera path: warp | 6.3 / 16.9 / 19.1 | 48 |
| reader: cards | 102.6 / 325.8 / 336.1 | 48 |
| reader: layout | 648.7 / 1178.5 / 1221.2 | 48 |
| reader: ocr | 1963.5 / 3220.7 / 3635.8 | 48 |
| read (whole, confirmations included) | 2912.8 / 4131.3 / 5024.9 | 48 |
| end to end (acquire + read) | 3981.7 / 5360.1 / 6156.0 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4799.4 / 7210.2 / 8292.7.
Whole run (both reads of every picture, stability reads): CPU 249.2 s (5192 ms per picture), wall 197.9 s, peak memory of the process so far 703 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 8.0, true 0.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 8.0, true 0.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 1.0, true 0.0
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true '3'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 3', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'd'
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
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 192.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308131; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 239 (82.99%) | 0 (0.00%) | 49 (17.01%) | - | - |
| stack | 288 | 183 (63.54%) | 5 (1.74%) | 100 (34.72%) | 0.92 | 0.88 |
| bet | 267 | 216 (80.90%) | 19 (7.12%) | 32 (11.99%) | 0.83 | 0.78 |
| in hand | 225 | 156 (69.33%) | 14 (6.22%) | 55 (24.44%) | 0.78 | 0.75 |
| position | 270 | 180 (66.67%) | 8 (2.96%) | 82 (30.37%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 2 (33.33%) | 0 (0.00%) | 4 (66.67%) | 0.87 | - |
| acting seat | 40 | 28 (70.00%) | 3 (7.50%) | 9 (22.50%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1423 | 1031 (72.45%) | 49 (3.44%) | 343 (24.10%) |  |  |
| button (the button seat's position, counted above) | 45 | 33 (73.33%) | 1 (2.22%) | 11 (24.44%) |  |  |

Complete game states (every field correct): 6/48 (12.50%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 369 worse, 0 better, 1053 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 69 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 78 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 367 | 0 | 0 | 0 | 2 | 10 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 977.1 / 1793.5 / 3003.9 | 48 |
| reader: cards | 300.5 / 1690.2 / 2469.0 | 48 |
| reader: layout | 501.1 / 881.5 / 1125.5 | 48 |
| reader: ocr | 2312.6 / 4382.9 / 4903.4 | 48 |
| read (whole, confirmations included) | 3227.8 / 5670.4 / 5977.8 | 48 |
| end to end (acquire + read) | 4504.2 / 6645.5 / 7224.2 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6314.1 / 8543.5 / 9372.8.
Whole run (both reads of every picture, stability reads): CPU 304.2 s (6338 ms per picture), wall 224.7 s, peak memory of the process so far 726 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read 3, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read 2, true None
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '3'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess J', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess J', true '7'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read 'BB', true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read 'BTN/SB', true 'BTN'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_0.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_1.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308131; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 261 (90.62%) | 0 (0.00%) | 27 (9.38%) | - | - |
| stack | 288 | 193 (67.01%) | 1 (0.35%) | 94 (32.64%) | 0.92 | 0.84 |
| bet | 267 | 205 (76.78%) | 33 (12.36%) | 29 (10.86%) | 0.84 | 0.82 |
| in hand | 225 | 179 (79.56%) | 20 (8.89%) | 26 (11.56%) | 0.78 | 0.76 |
| position | 270 | 194 (71.85%) | 4 (1.48%) | 72 (26.67%) | 0.83 | 0.83 |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 2 (33.33%) | 1 (16.67%) | 3 (50.00%) | 0.88 | 0.85 |
| acting seat | 39 | 31 (79.49%) | 0 (0.00%) | 8 (20.51%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1422 | 1094 (76.93%) | 59 (4.15%) | 269 (18.92%) |  |  |
| button (the button seat's position, counted above) | 45 | 34 (75.56%) | 0 (0.00%) | 11 (24.44%) |  |  |

Complete game states (every field correct): 12/48 (25.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.427 / 1.734 / 1.826 |
| glare | 0.000 / 0.002 / 0.003 |
| exposure | 0.210 / 0.267 / 0.272 |
| residual | 0.182 / 0.189 / 0.189 |
| sharpness | 127.749 / 280.904 / 332.884 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 306 worse, 0 better, 1116 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 64 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 4 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 306 | 0 | 0 | 0 | 2 | 8 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1035.8 / 2341.1 / 2959.3 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 95.9 / 272.1 / 359.3 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 6.4 / 14.0 / 19.1 | 48 |
| reader: cards | 79.1 / 398.8 / 943.1 | 48 |
| reader: layout | 555.2 / 1089.6 / 1338.0 | 48 |
| reader: ocr | 2230.9 / 4696.2 / 4974.7 | 48 |
| read (whole, confirmations included) | 3030.8 / 5660.5 / 6128.4 | 48 |
| end to end (acquire + read) | 4486.5 / 6867.8 / 8407.6 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5372.8 / 9262.5 / 9937.5.
Whole run (both reads of every picture, stability reads): CPU 293.2 s (6108 ms per picture), wall 221.7 s, peak memory of the process so far 818 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '3'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess J', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 'd'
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
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308131; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 253 (87.85%) | 0 (0.00%) | 35 (12.15%) | - | - |
| stack | 288 | 140 (48.61%) | 18 (6.25%) | 130 (45.14%) | 0.92 | 0.87 |
| bet | 243 | 196 (80.66%) | 16 (6.58%) | 31 (12.76%) | 0.79 | 0.75 |
| in hand | 225 | 173 (76.89%) | 17 (7.56%) | 35 (15.56%) | 0.78 | 0.77 |
| position | 270 | 174 (64.44%) | 25 (9.26%) | 71 (26.30%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 41 | 30 (73.17%) | 5 (12.20%) | 6 (14.63%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1400 | 993 (70.93%) | 81 (5.79%) | 326 (23.29%) |  |  |
| button (the button seat's position, counted above) | 45 | 36 (80.00%) | 0 (0.00%) | 9 (20.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.195 / 1.542 / 1.795 |
| glare | 0.000 / 0.000 / 0.001 |
| exposure | 0.210 / 0.267 / 0.272 |
| residual | 0.182 / 0.189 / 0.189 |
| sharpness | 193.176 / 432.017 / 536.071 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 383 worse, 0 better, 1015 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 148 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 84 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 381 | 0 | 0 | 0 | 2 | 10 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1262.4 / 2391.6 / 3453.5 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 122.9 / 370.7 / 445.2 | 48 |
| camera path: tone | 9.8 / 32.6 / 34.0 | 48 |
| camera path: warp | 7.0 / 17.4 / 21.6 | 48 |
| reader: cards | 73.7 / 333.4 / 848.0 | 48 |
| reader: layout | 716.9 / 1339.4 / 1401.8 | 48 |
| reader: ocr | 2174.0 / 4807.8 / 5619.0 | 48 |
| read (whole, confirmations included) | 3436.1 / 5740.5 / 6540.4 | 48 |
| end to end (acquire + read) | 4586.6 / 7256.4 / 8314.7 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6561.5 / 9121.3 / 10345.0.
Whole run (both reads of every picture, stability reads): CPU 314.1 s (6544 ms per picture), wall 236.5 s, peak memory of the process so far 844 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read 3, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read 2, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read 2, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '3'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 4', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess J', true '7'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 'd'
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
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308131; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 253 (87.85%) | 0 (0.00%) | 35 (12.15%) | - | - |
| stack | 288 | 140 (48.61%) | 18 (6.25%) | 130 (45.14%) | 0.92 | 0.87 |
| bet | 243 | 196 (80.66%) | 16 (6.58%) | 31 (12.76%) | 0.79 | 0.75 |
| in hand | 225 | 173 (76.89%) | 17 (7.56%) | 35 (15.56%) | 0.78 | 0.77 |
| position | 270 | 174 (64.44%) | 25 (9.26%) | 71 (26.30%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 41 | 30 (73.17%) | 5 (12.20%) | 6 (14.63%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1400 | 993 (70.93%) | 81 (5.79%) | 326 (23.29%) |  |  |
| button (the button seat's position, counted above) | 45 | 36 (80.00%) | 0 (0.00%) | 9 (20.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.195 / 1.542 / 1.795 |
| glare | 0.000 / 0.000 / 0.001 |
| exposure | 0.210 / 0.267 / 0.272 |
| residual | 0.182 / 0.189 / 0.189 |
| sharpness | 193.176 / 432.017 / 536.071 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 383 worse, 0 better, 1015 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 148 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 84 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 381 | 0 | 0 | 0 | 2 | 10 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1102.4 / 2307.4 / 3461.4 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 109.6 / 298.4 / 415.5 | 48 |
| camera path: tone | 8.8 / 22.8 / 31.1 | 48 |
| camera path: warp | 6.5 / 14.3 / 22.9 | 48 |
| reader: cards | 73.9 / 375.5 / 1158.8 | 48 |
| reader: layout | 741.8 / 1125.2 / 1295.5 | 48 |
| reader: ocr | 2592.4 / 4347.0 / 4585.0 | 48 |
| read (whole, confirmations included) | 3547.7 / 5376.6 / 5528.3 | 48 |
| end to end (acquire + read) | 4598.1 / 6896.5 / 8390.4 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6401.4 / 8585.9 / 9846.4.
Whole run (both reads of every picture, stability reads): CPU 302.8 s (6309 ms per picture), wall 228.8 s, peak memory of the process so far 935 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read 3, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read 2, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read 2, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '3'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 4', true '7'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess J', true '7'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 'd'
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
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308131; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 83 (28.82%) | 0 (0.00%) | 205 (71.18%) | - | - |
| stack | 288 | 41 (14.24%) | 0 (0.00%) | 247 (85.76%) | 0.92 | - |
| bet | 243 | 193 (79.42%) | 2 (0.82%) | 48 (19.75%) | 0.79 | 0.75 |
| in hand | 225 | 21 (9.33%) | 3 (1.33%) | 201 (89.33%) | 0.79 | 0.75 |
| position | 270 | 0 (0.00%) | 2 (0.74%) | 268 (99.26%) | - | 0.83 |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 39 | 5 (12.82%) | 0 (0.00%) | 34 (87.18%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 1398 | 358 (25.61%) | 7 (0.50%) | 1033 (73.89%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.037 / 5.914 / 7.147 |
| glare | 0.000 / 0.727 / 0.769 |
| exposure | 0.240 / 0.759 / 0.785 |
| residual | 0.067 / 0.067 / 0.067 |
| sharpness | 88.790 / 237.367 / 270.127 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 1020 worse, 0 better, 378 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 205 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 247 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 204 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 258 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 7 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 7 | 0 | 0 | 0 | 5 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1018 | 0 | 0 | 0 | 10 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1031.4 / 1878.4 / 2168.3 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 79.6 / 231.6 / 244.0 | 48 |
| camera path: tone | 8.4 / 25.6 / 32.1 | 48 |
| camera path: warp | 7.1 / 14.6 / 20.7 | 48 |
| reader: cards | 27.4 / 339.7 / 619.8 | 48 |
| reader: layout | 483.0 / 1027.3 / 1341.4 | 48 |
| reader: ocr | 1357.7 / 3464.8 / 3750.4 | 48 |
| read (whole, confirmations included) | 2222.2 / 3854.1 / 4564.1 | 48 |
| end to end (acquire + read) | 3218.9 / 4563.3 / 5118.1 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3562.9 / 5751.9 / 6991.3.
Whole run (both reads of every picture, stability reads): CPU 182.3 s (3798 ms per picture), wall 163.1 s, peak memory of the process so far 935 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '7'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '7'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '3'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '3'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '7'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '3'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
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
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308131; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| stack | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| bet | 243 | 189 (77.78%) | 0 (0.00%) | 54 (22.22%) | - | - |
| in hand | 225 | 0 (0.00%) | 0 (0.00%) | 225 (100.00%) | - | - |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | - | - |
| **all fields** | 1398 | 198 (14.16%) | 0 (0.00%) | 1200 (85.84%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Pictures refused by the channel: 48/48 (blurred 33, glare 15). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.037 / 5.914 / 7.147 |
| glare | 0.000 / 0.727 / 0.769 |
| exposure | 0.240 / 0.759 / 0.785 |
| residual | 0.067 / 0.067 / 0.067 |
| sharpness | 88.790 / 237.367 / 270.127 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1425 | 1403 (98.46%) | 0 (0.00%) | 22 (1.54%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 43/48 (89.58%)

Paired, field by field against the read as drawn: 1178 worse, 0 better, 220 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 225 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 258 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 7 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 7 | 0 | 0 | 0 | 5 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1178 | 0 | 0 | 0 | 10 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 954.7 / 1721.8 / 2484.6 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 71.0 / 237.9 / 367.8 | 48 |
| camera path: tone | 8.2 / 23.6 / 32.8 | 48 |
| camera path: warp | 5.7 / 16.7 / 18.1 | 48 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 700.6 / 1125.0 / 1420.4.
Whole run (both reads of every picture, stability reads): CPU 36.8 s (767 ms per picture), wall 53.9 s, peak memory of the process so far 935 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2880 | 2171 (75.38%) | 0 (0.00%) | 709 (24.62%) | - | - |
| stack | 2880 | 1770 (61.46%) | 42 (1.46%) | 1068 (37.08%) | 0.92 | 0.87 |
| bet | 2533 | 2194 (86.62%) | 113 (4.46%) | 226 (8.92%) | 0.83 | 0.79 |
| in hand | 2250 | 1506 (66.93%) | 101 (4.49%) | 643 (28.58%) | 0.78 | 0.76 |
| position | 2700 | 1598 (59.19%) | 94 (3.48%) | 1008 (37.33%) | 0.83 | 0.83 |
| hero rank | 120 | 51 (42.50%) | 0 (0.00%) | 69 (57.50%) | 1.00 | - |
| hero suit | 120 | 51 (42.50%) | 0 (0.00%) | 69 (57.50%) | 1.00 | - |
| board count | 60 | 60 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 60 | 22 (36.67%) | 2 (3.33%) | 36 (60.00%) | 0.85 | 0.85 |
| acting seat | 397 | 274 (69.02%) | 15 (3.78%) | 108 (27.20%) | - | - |
| to call | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.89 | - |
| hero to act | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 0.93 | - |
| **all fields** | 14090 | 9781 (69.42%) | 367 (2.60%) | 3942 (27.98%) |  |  |
| button (the button seat's position, counted above) | 450 | 294 (65.33%) | 2 (0.44%) | 154 (34.22%) |  |  |

Complete game states (every field correct): 115/480 (23.96%)
