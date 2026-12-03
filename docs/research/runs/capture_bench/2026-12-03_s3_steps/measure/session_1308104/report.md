# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: ninemax, stock, lvtext
- hands per layout: 1
- seed: 1308104
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308104; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 5 (1.98%) | 1 (0.40%) | 0.81 | 0.88 |
| in hand | 210 | 209 (99.52%) | 1 (0.48%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 252 | 228 (90.48%) | 0 (0.00%) | 24 (9.52%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 0.85 | - |
| acting seat | 40 | 29 (72.50%) | 2 (5.00%) | 9 (22.50%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1381 | 1326 (96.02%) | 8 (0.58%) | 47 (3.40%) |  |  |
| button (the button seat's position, counted above) | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) |  |  |

Complete game states (every field correct): 29/45 (64.44%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 44 worse, 2 better, 1334 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 43 | 0 | 0 | 0 | 0 | 10 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 831.5 / 1392.1 / 2224.8 | 45 |
| reader: cards | 103.2 / 275.3 / 820.0 | 45 |
| reader: layout | 591.4 / 1138.8 / 1232.4 | 45 |
| reader: ocr | 2268.7 / 3367.3 / 3793.1 | 45 |
| read (whole, confirmations included) | 2988.1 / 4466.5 / 4685.8 | 45 |
| end to end (acquire + read) | 3767.0 / 5673.5 / 5792.9 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4834.0 / 6161.1 / 6286.1.
Whole run (both reads of every picture, stability reads): CPU 409.8 s (9106 ms per picture), wall 302.5 s, peak memory of the process so far 721 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 3, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read 3, true 0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 7.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 91.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 3', true '3'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 5.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308104; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 5 (1.98%) | 1 (0.40%) | 0.81 | 0.84 |
| in hand | 210 | 207 (98.57%) | 3 (1.43%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 252 | 228 (90.48%) | 0 (0.00%) | 24 (9.52%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 11 (91.67%) | 0 (0.00%) | 1 (8.33%) | 0.85 | - |
| acting seat | 39 | 29 (74.36%) | 1 (2.56%) | 9 (23.08%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1326 (96.09%) | 9 (0.65%) | 45 (3.26%) |  |  |
| button (the button seat's position, counted above) | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) |  |  |

Complete game states (every field correct): 28/45 (62.22%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.056 / 1.165 / 1.190 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.192 / 0.251 / 0.252 |
| residual | 0.069 / 0.069 / 0.069 |
| sharpness | 307.635 / 527.249 / 583.964 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 44 worse, 2 better, 1334 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 43 | 0 | 0 | 0 | 0 | 10 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 781.7 / 1721.3 / 2436.5 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.7 | 45 |
| camera path: quality | 71.5 / 179.0 / 187.6 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 6.1 / 17.8 / 18.4 | 45 |
| reader: cards | 129.6 / 1059.0 / 1244.3 | 45 |
| reader: layout | 460.2 / 980.8 / 1187.4 | 45 |
| reader: ocr | 2148.7 / 3244.7 / 3599.9 | 45 |
| read (whole, confirmations included) | 2874.0 / 4561.1 / 5053.5 | 45 |
| end to end (acquire + read) | 3558.3 / 5665.4 / 6599.5 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4885.5 / 6075.9 / 7371.8.
Whole run (both reads of every picture, stability reads): CPU 222.9 s (4954 ms per picture), wall 171.4 s, peak memory of the process so far 735 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 3, true 0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 7.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 91.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 3', true '3'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308104; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 259 (95.93%) | 0 (0.00%) | 11 (4.07%) | - | - |
| stack | 270 | 259 (95.93%) | 0 (0.00%) | 11 (4.07%) | 0.92 | - |
| bet | 252 | 236 (93.65%) | 8 (3.17%) | 8 (3.17%) | 0.81 | 0.84 |
| in hand | 210 | 197 (93.81%) | 3 (1.43%) | 10 (4.76%) | 0.77 | 0.75 |
| position | 252 | 208 (82.54%) | 10 (3.97%) | 34 (13.49%) | 0.83 | 0.83 |
| hero rank | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| hero suit | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 5 (41.67%) | 2 (16.67%) | 5 (41.67%) | 0.85 | 0.85 |
| acting seat | 40 | 34 (85.00%) | 1 (2.50%) | 5 (12.50%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1381 | 1259 (91.17%) | 24 (1.74%) | 98 (7.10%) |  |  |
| button (the button seat's position, counted above) | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) |  |  |

Complete game states (every field correct): 20/45 (44.44%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.104 / 1.216 / 1.224 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.192 / 0.251 / 0.252 |
| residual | 0.069 / 0.069 / 0.069 |
| sharpness | 474.918 / 576.119 / 628.268 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 108 worse, 0 better, 1272 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 106 | 0 | 0 | 0 | 0 | 14 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 929.4 / 1718.0 / 1959.4 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 101.2 / 198.2 / 247.0 | 45 |
| camera path: tone | 12.2 / 25.8 / 34.8 | 45 |
| camera path: warp | 7.4 / 16.7 / 19.8 | 45 |
| reader: cards | 100.5 / 378.4 / 1181.5 | 45 |
| reader: layout | 735.8 / 1260.2 / 1429.7 | 45 |
| reader: ocr | 2177.0 / 3302.3 / 3689.1 | 45 |
| read (whole, confirmations included) | 3117.2 / 5152.1 / 6880.8 | 45 |
| end to end (acquire + read) | 4029.2 / 6413.7 / 7892.0 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4895.8 / 7173.1 / 8858.3.
Whole run (both reads of every picture, stability reads): CPU 238.1 s (5290 ms per picture), wall 197.0 s, peak memory of the process so far 735 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308104; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 259 (95.93%) | 0 (0.00%) | 11 (4.07%) | - | - |
| stack | 270 | 259 (95.93%) | 0 (0.00%) | 11 (4.07%) | 0.92 | - |
| bet | 252 | 236 (93.65%) | 8 (3.17%) | 8 (3.17%) | 0.81 | 0.84 |
| in hand | 210 | 197 (93.81%) | 3 (1.43%) | 10 (4.76%) | 0.77 | 0.75 |
| position | 252 | 208 (82.54%) | 10 (3.97%) | 34 (13.49%) | 0.83 | 0.83 |
| hero rank | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| hero suit | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 5 (41.67%) | 2 (16.67%) | 5 (41.67%) | 0.85 | 0.85 |
| acting seat | 40 | 34 (85.00%) | 1 (2.50%) | 5 (12.50%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1381 | 1259 (91.17%) | 24 (1.74%) | 98 (7.10%) |  |  |
| button (the button seat's position, counted above) | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) |  |  |

Complete game states (every field correct): 20/45 (44.44%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.104 / 1.216 / 1.224 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.192 / 0.251 / 0.252 |
| residual | 0.069 / 0.069 / 0.069 |
| sharpness | 474.918 / 576.119 / 628.268 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 108 worse, 0 better, 1272 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 106 | 0 | 0 | 0 | 0 | 14 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 816.1 / 1888.1 / 1949.0 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 64.1 / 225.5 / 249.7 | 45 |
| camera path: tone | 7.7 / 30.1 / 32.4 | 45 |
| camera path: warp | 6.3 / 16.1 / 18.2 | 45 |
| reader: cards | 112.8 / 363.9 / 969.3 | 45 |
| reader: layout | 712.7 / 1329.8 / 1365.5 | 45 |
| reader: ocr | 1896.2 / 3213.2 / 4216.3 | 45 |
| read (whole, confirmations included) | 2776.1 / 4789.9 / 5941.8 | 45 |
| end to end (acquire + read) | 3826.2 / 6146.6 / 6599.2 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4868.1 / 6590.1 / 8208.7.
Whole run (both reads of every picture, stability reads): CPU 231.6 s (5148 ms per picture), wall 187.1 s, peak memory of the process so far 782 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308104; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 272 | 229 (84.19%) | 2 (0.74%) | 41 (15.07%) | - | - |
| stack | 270 | 192 (71.11%) | 10 (3.70%) | 68 (25.19%) | 0.92 | 0.87 |
| bet | 252 | 208 (82.54%) | 17 (6.75%) | 27 (10.71%) | 0.78 | 0.75 |
| in hand | 210 | 122 (58.10%) | 36 (17.14%) | 52 (24.76%) | 0.77 | 0.75 |
| position | 252 | 149 (59.13%) | 12 (4.76%) | 91 (36.11%) | 0.83 | 0.83 |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| acting seat | 39 | 31 (79.49%) | 0 (0.00%) | 8 (20.51%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1382 | 994 (71.92%) | 77 (5.57%) | 311 (22.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 30 (71.43%) | 0 (0.00%) | 12 (28.57%) |  |  |

Complete game states (every field correct): 3/45 (6.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 373 worse, 0 better, 1007 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 41 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 78 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 88 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 103 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 373 | 2 | 0 | 0 | 0 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 789.7 / 1884.4 / 2497.7 | 45 |
| reader: cards | 175.7 / 460.7 / 788.8 | 45 |
| reader: layout | 472.9 / 1052.6 / 1290.1 | 45 |
| reader: ocr | 2243.8 / 4983.1 / 5794.5 | 45 |
| read (whole, confirmations included) | 2950.5 / 6473.8 / 7163.1 | 45 |
| end to end (acquire + read) | 3846.2 / 7101.8 / 8041.5 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5139.1 / 9211.7 / 10902.4.
Whole run (both reads of every picture, stability reads): CPU 266.2 s (5915 ms per picture), wall 196.5 s, peak memory of the process so far 840 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- seat | layout: examples/camera_phone-hard_raw/seat_layout_0.png: read 'Emptyceat', true None
- seat | layout: examples/camera_phone-hard_raw/seat_layout_1.png: read 'Emptysent', true None
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read 6193.0, true 193.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308104; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 233 (86.30%) | 0 (0.00%) | 37 (13.70%) | - | - |
| stack | 270 | 199 (73.70%) | 7 (2.59%) | 64 (23.70%) | 0.92 | 0.87 |
| bet | 252 | 223 (88.49%) | 17 (6.75%) | 12 (4.76%) | 0.78 | 0.80 |
| in hand | 210 | 132 (62.86%) | 37 (17.62%) | 41 (19.52%) | 0.77 | 0.75 |
| position | 252 | 177 (70.24%) | 9 (3.57%) | 66 (26.19%) | 0.83 | 0.83 |
| hero rank | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 6 (50.00%) | 3 (25.00%) | 3 (25.00%) | 0.85 | 0.85 |
| acting seat | 41 | 33 (80.49%) | 2 (4.88%) | 6 (14.63%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1382 | 1062 (76.85%) | 75 (5.43%) | 245 (17.73%) |  |  |
| button (the button seat's position, counted above) | 42 | 34 (80.95%) | 0 (0.00%) | 8 (19.05%) |  |  |

Complete game states (every field correct): 3/45 (6.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.779 / 2.057 / 2.366 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.181 / 0.237 / 0.240 |
| residual | 0.161 / 0.186 / 0.186 |
| sharpness | 96.202 / 150.183 / 169.304 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 305 worse, 0 better, 1075 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 71 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 78 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 75 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 301 | 0 | 0 | 0 | 0 | 16 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 721.1 / 1358.8 / 1509.1 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 84.4 / 200.0 / 336.9 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 6.2 / 14.7 / 24.1 | 45 |
| reader: cards | 105.4 / 318.9 / 760.2 | 45 |
| reader: layout | 425.9 / 946.3 / 1214.1 | 45 |
| reader: ocr | 2428.7 / 4737.4 / 5653.7 | 45 |
| read (whole, confirmations included) | 3200.7 / 5718.0 / 6530.9 | 45 |
| end to end (acquire + read) | 4189.0 / 6616.5 / 7340.1 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5599.2 / 9054.1 / 10269.2.
Whole run (both reads of every picture, stability reads): CPU 272.3 s (6052 ms per picture), wall 187.9 s, peak memory of the process so far 840 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 7.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read 4.0, true 5.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read 6193.0, true 193.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308104; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 271 | 127 (46.86%) | 1 (0.37%) | 143 (52.77%) | - | - |
| stack | 270 | 87 (32.22%) | 5 (1.85%) | 178 (65.93%) | 0.91 | 0.87 |
| bet | 252 | 203 (80.56%) | 15 (5.95%) | 34 (13.49%) | 0.78 | 0.79 |
| in hand | 210 | 48 (22.86%) | 20 (9.52%) | 142 (67.62%) | 0.78 | 0.75 |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| hero suit | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 0 (0.00%) | 2 (16.67%) | 10 (83.33%) | - | 0.85 |
| acting seat | 39 | 19 (48.72%) | 2 (5.13%) | 18 (46.15%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1381 | 545 (39.46%) | 45 (3.26%) | 791 (57.28%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.863 / 2.149 / 2.345 |
| glare | 0.000 / 0.004 / 0.006 |
| exposure | 0.181 / 0.237 / 0.240 |
| residual | 0.161 / 0.186 / 0.186 |
| sharpness | 340.537 / 467.731 / 470.871 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 822 worse, 0 better, 558 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 143 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 183 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 19 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 820 | 1 | 0 | 0 | 0 | 14 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 943.2 / 1776.7 / 2645.2 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 114.6 / 259.1 / 326.5 | 45 |
| camera path: tone | 10.7 / 25.6 / 28.8 | 45 |
| camera path: warp | 9.6 / 19.2 / 20.4 | 45 |
| reader: cards | 101.9 / 503.1 / 1105.2 | 45 |
| reader: layout | 1450.7 / 18595.1 / 20224.7 | 45 |
| reader: ocr | 2584.6 / 4679.7 / 6565.7 | 45 |
| read (whole, confirmations included) | 5913.2 / 21005.7 / 22263.0 | 45 |
| end to end (acquire + read) | 6753.3 / 22105.5 / 23118.8 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7997.2 / 29163.1 / 30071.0.
Whole run (both reads of every picture, stability reads): CPU 632.9 s (14063 ms per picture), wall 473.7 s, peak memory of the process so far 840 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read 2, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 3', true '3'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read '357.618.0011og', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308104; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 271 | 127 (46.86%) | 1 (0.37%) | 143 (52.77%) | - | - |
| stack | 270 | 87 (32.22%) | 5 (1.85%) | 178 (65.93%) | 0.91 | 0.87 |
| bet | 252 | 203 (80.56%) | 15 (5.95%) | 34 (13.49%) | 0.78 | 0.79 |
| in hand | 210 | 48 (22.86%) | 20 (9.52%) | 142 (67.62%) | 0.78 | 0.75 |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| hero suit | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 0 (0.00%) | 2 (16.67%) | 10 (83.33%) | - | 0.85 |
| acting seat | 39 | 19 (48.72%) | 2 (5.13%) | 18 (46.15%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1381 | 545 (39.46%) | 45 (3.26%) | 791 (57.28%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.863 / 2.149 / 2.345 |
| glare | 0.000 / 0.004 / 0.006 |
| exposure | 0.181 / 0.237 / 0.240 |
| residual | 0.161 / 0.186 / 0.186 |
| sharpness | 340.537 / 467.731 / 470.871 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 822 worse, 0 better, 558 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 143 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 183 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 19 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 820 | 1 | 0 | 0 | 0 | 14 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 920.6 / 1997.7 / 2863.7 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 95.7 / 281.1 / 382.4 | 45 |
| camera path: tone | 9.6 / 30.4 / 41.7 | 45 |
| camera path: warp | 7.9 / 20.9 / 21.7 | 45 |
| reader: cards | 104.7 / 693.3 / 859.0 | 45 |
| reader: layout | 1558.6 / 17199.6 / 18743.9 | 45 |
| reader: ocr | 2510.0 / 4566.3 / 5096.4 | 45 |
| read (whole, confirmations included) | 5446.9 / 19620.2 / 21376.9 | 45 |
| end to end (acquire + read) | 6504.5 / 20700.2 / 22425.2 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8051.0 / 28637.0 / 29235.0.
Whole run (both reads of every picture, stability reads): CPU 618.6 s (13747 ms per picture), wall 457.8 s, peak memory of the process so far 848 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read 2, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 3', true '3'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read '357.618.0011og', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308104; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 94 (34.81%) | 0 (0.00%) | 176 (65.19%) | - | - |
| stack | 270 | 56 (20.74%) | 1 (0.37%) | 213 (78.89%) | 0.92 | 0.77 |
| bet | 252 | 198 (78.57%) | 7 (2.78%) | 47 (18.65%) | 0.79 | 0.79 |
| in hand | 210 | 20 (9.52%) | 3 (1.43%) | 187 (89.05%) | 0.78 | 0.75 |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| hero suit | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 0 (0.00%) | 2 (16.67%) | 10 (83.33%) | - | 0.85 |
| acting seat | 39 | 4 (10.26%) | 0 (0.00%) | 35 (89.74%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| hero to act | 12 | 10 (83.33%) | 0 (0.00%) | 2 (16.67%) | 0.88 | - |
| **all fields** | 1380 | 397 (28.77%) | 13 (0.94%) | 970 (70.29%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.168 / 6.731 / 7.289 |
| glare | 0.000 / 0.731 / 0.767 |
| exposure | 0.247 / 0.741 / 0.759 |
| residual | 0.064 / 0.065 / 0.065 |
| sharpness | 93.582 / 221.077 / 288.693 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 970 worse, 0 better, 410 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 176 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 214 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 190 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 18 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 18 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 34 | 0 | 0 | 0 | 0 | 0 | 1 |
| hero to act | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 970 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 977.1 / 1450.5 / 2234.0 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 100.2 / 190.7 / 223.4 | 45 |
| camera path: tone | 10.5 / 30.7 / 37.0 | 45 |
| camera path: warp | 6.6 / 13.8 / 21.4 | 45 |
| reader: cards | 22.3 / 263.7 / 371.2 | 45 |
| reader: layout | 530.9 / 958.8 / 1244.4 | 45 |
| reader: ocr | 1493.5 / 2579.5 / 3336.1 | 45 |
| read (whole, confirmations included) | 2151.8 / 3670.2 / 3771.7 | 45 |
| end to end (acquire + read) | 3162.3 / 4804.8 / 5136.1 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3526.0 / 4982.1 / 5571.4.
Whole run (both reads of every picture, stability reads): CPU 170.7 s (3793 ms per picture), wall 147.3 s, peak memory of the process so far 848 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'J'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '3'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'J'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'J'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '3'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'J'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308104; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| stack | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| bet | 252 | 195 (77.38%) | 0 (0.00%) | 57 (22.62%) | - | - |
| in hand | 210 | 0 (0.00%) | 0 (0.00%) | 210 (100.00%) | - | - |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| hero suit | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | - | - |
| **all fields** | 1380 | 216 (15.65%) | 0 (0.00%) | 1164 (84.35%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Pictures refused by the channel: 45/45 (blurred 27, glare 18). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.168 / 6.731 / 7.289 |
| glare | 0.000 / 0.731 / 0.767 |
| exposure | 0.247 / 0.741 / 0.759 |
| residual | 0.064 / 0.065 / 0.065 |
| sharpness | 93.582 / 221.077 / 288.693 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1380 | 1367 (99.06%) | 0 (0.00%) | 13 (0.94%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 1151 worse, 0 better, 229 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 210 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 18 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 18 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 38 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1151 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1071.9 / 1834.2 / 2012.1 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 105.0 / 236.9 / 258.3 | 45 |
| camera path: tone | 11.5 / 26.1 / 31.2 | 45 |
| camera path: warp | 6.8 / 16.6 / 21.2 | 45 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 599.5 / 1025.5 / 1286.3.
Whole run (both reads of every picture, stability reads): CPU 29.9 s (665 ms per picture), wall 52.8 s, peak memory of the process so far 848 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2704 | 1868 (69.08%) | 4 (0.15%) | 832 (30.77%) | - | - |
| stack | 2700 | 1679 (62.19%) | 28 (1.04%) | 993 (36.78%) | 0.92 | 0.87 |
| bet | 2520 | 2194 (87.06%) | 97 (3.85%) | 229 (9.09%) | 0.80 | 0.80 |
| in hand | 2100 | 1180 (56.19%) | 126 (6.00%) | 794 (37.81%) | 0.77 | 0.75 |
| position | 2520 | 1198 (47.54%) | 41 (1.63%) | 1281 (50.83%) | 0.83 | 0.83 |
| hero rank | 240 | 140 (58.33%) | 0 (0.00%) | 100 (41.67%) | 1.00 | - |
| hero suit | 240 | 140 (58.33%) | 0 (0.00%) | 100 (41.67%) | 1.00 | - |
| board count | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 120 | 36 (30.00%) | 13 (10.83%) | 71 (59.17%) | 0.85 | 0.85 |
| acting seat | 395 | 232 (58.73%) | 11 (2.78%) | 152 (38.48%) | - | - |
| to call | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| hero to act | 120 | 115 (95.83%) | 0 (0.00%) | 5 (4.17%) | 0.93 | - |
| **all fields** | 13809 | 8929 (64.66%) | 320 (2.32%) | 4560 (33.02%) |  |  |
| button (the button seat's position, counted above) | 420 | 216 (51.43%) | 0 (0.00%) | 204 (48.57%) |  |  |

Complete game states (every field correct): 103/450 (22.89%)
