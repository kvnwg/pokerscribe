# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: ninemax, stock, lvtext
- hands per layout: 1
- seed: 1308116
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308116; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 267 (98.89%) | 3 (1.11%) | 0 (0.00%) | 0.81 | 0.85 |
| in hand | 225 | 224 (99.56%) | 1 (0.44%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 42 | 36 (85.71%) | 3 (7.14%) | 3 (7.14%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1407 | 1397 (99.29%) | 7 (0.50%) | 3 (0.21%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/48 (79.17%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 6 worse, 0 better, 1398 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 6 | 0 | 0 | 0 | 0 | 0 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 977.9 / 1550.6 / 2296.1 | 48 |
| reader: cards | 76.2 / 435.3 / 461.0 | 48 |
| reader: layout | 614.4 / 1224.4 / 1440.1 | 48 |
| reader: ocr | 2280.1 / 3308.7 / 4007.7 | 48 |
| read (whole, confirmations included) | 2980.3 / 4734.9 / 8409.8 | 48 |
| end to end (acquire + read) | 4200.3 / 6061.4 / 9603.5 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5081.0 / 7516.5 / 12028.1.
Whole run (both reads of every picture, stability reads): CPU 497.2 s (10359 ms per picture), wall 361.8 s, peak memory of the process so far 717 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 3, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_2.png: read 3, true None
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 19.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 19.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 19.0, true 0.0
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308116; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 265 (98.15%) | 5 (1.85%) | 0 (0.00%) | 0.82 | 0.77 |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 33 (84.62%) | 0 (0.00%) | 6 (15.38%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1404 | 1393 (99.22%) | 5 (0.36%) | 6 (0.43%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/48 (79.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.046 / 1.175 / 1.183 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.228 / 0.230 |
| residual | 0.059 / 0.067 / 0.067 |
| sharpness | 294.115 / 499.941 / 562.760 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 10 worse, 0 better, 1394 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 10 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1019.7 / 1896.1 / 2577.2 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 88.8 / 232.8 / 255.8 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 5.9 / 13.4 / 17.5 | 48 |
| reader: cards | 105.7 / 351.1 / 456.4 | 48 |
| reader: layout | 596.7 / 1093.4 / 1274.8 | 48 |
| reader: ocr | 2220.1 / 3798.5 / 3949.2 | 48 |
| read (whole, confirmations included) | 2789.8 / 6212.4 / 9076.3 | 48 |
| end to end (acquire + read) | 3925.8 / 7526.8 / 10036.7 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5155.4 / 9571.4 / 12591.1.
Whole run (both reads of every picture, stability reads): CPU 273.1 s (5690 ms per picture), wall 210.5 s, peak memory of the process so far 717 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308116; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 266 (92.36%) | 0 (0.00%) | 22 (7.64%) | - | - |
| stack | 288 | 264 (91.67%) | 0 (0.00%) | 24 (8.33%) | 0.92 | - |
| bet | 270 | 261 (96.67%) | 2 (0.74%) | 7 (2.59%) | 0.82 | 0.71 |
| in hand | 225 | 197 (87.56%) | 1 (0.44%) | 27 (12.00%) | 0.78 | 0.75 |
| position | 270 | 217 (80.37%) | 18 (6.67%) | 35 (12.96%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 41 | 21 (51.22%) | 2 (4.88%) | 18 (43.90%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1406 | 1250 (88.90%) | 23 (1.64%) | 133 (9.46%) |  |  |
| button (the button seat's position, counted above) | 45 | 42 (93.33%) | 0 (0.00%) | 3 (6.67%) |  |  |

Complete game states (every field correct): 23/48 (47.92%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.070 / 1.205 / 1.216 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.228 / 0.230 |
| residual | 0.059 / 0.067 / 0.067 |
| sharpness | 521.152 / 638.665 / 714.374 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 153 worse, 0 better, 1251 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 153 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 789.8 / 1753.9 / 2165.4 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 76.0 / 179.9 / 228.5 | 48 |
| camera path: tone | 7.4 / 23.9 / 27.2 | 48 |
| camera path: warp | 5.3 / 15.4 / 22.9 | 48 |
| reader: cards | 80.3 / 351.1 / 444.7 | 48 |
| reader: layout | 857.0 / 1687.6 / 1906.0 | 48 |
| reader: ocr | 2151.0 / 3874.5 / 4043.7 | 48 |
| read (whole, confirmations included) | 3550.7 / 5923.9 / 8902.4 | 48 |
| end to end (acquire + read) | 4332.3 / 6806.2 / 9957.4 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5366.4 / 8871.8 / 12989.0.
Whole run (both reads of every picture, stability reads): CPU 283.0 s (5896 ms per picture), wall 226.4 s, peak memory of the process so far 755 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 2.0
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308116; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 266 (92.36%) | 0 (0.00%) | 22 (7.64%) | - | - |
| stack | 288 | 264 (91.67%) | 0 (0.00%) | 24 (8.33%) | 0.92 | - |
| bet | 270 | 261 (96.67%) | 2 (0.74%) | 7 (2.59%) | 0.82 | 0.71 |
| in hand | 225 | 197 (87.56%) | 1 (0.44%) | 27 (12.00%) | 0.78 | 0.75 |
| position | 270 | 217 (80.37%) | 18 (6.67%) | 35 (12.96%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 41 | 21 (51.22%) | 2 (4.88%) | 18 (43.90%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1406 | 1250 (88.90%) | 23 (1.64%) | 133 (9.46%) |  |  |
| button (the button seat's position, counted above) | 45 | 42 (93.33%) | 0 (0.00%) | 3 (6.67%) |  |  |

Complete game states (every field correct): 23/48 (47.92%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.070 / 1.205 / 1.216 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.228 / 0.230 |
| residual | 0.059 / 0.067 / 0.067 |
| sharpness | 521.152 / 638.665 / 714.374 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 153 worse, 0 better, 1251 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 153 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1043.6 / 1893.7 / 2058.4 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 85.6 / 248.1 / 302.7 | 48 |
| camera path: tone | 9.9 / 25.5 / 34.1 | 48 |
| camera path: warp | 6.4 / 15.1 / 23.0 | 48 |
| reader: cards | 84.3 / 364.2 / 390.0 | 48 |
| reader: layout | 915.5 / 1515.6 / 1706.0 | 48 |
| reader: ocr | 2187.6 / 3413.5 / 4065.3 | 48 |
| read (whole, confirmations included) | 3315.8 / 5046.7 / 8523.6 | 48 |
| end to end (acquire + read) | 4413.9 / 6452.4 / 9645.6 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5521.6 / 9559.4 / 13001.0.
Whole run (both reads of every picture, stability reads): CPU 294.2 s (6130 ms per picture), wall 227.3 s, peak memory of the process so far 755 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 2.0
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308116; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 240 (83.33%) | 0 (0.00%) | 48 (16.67%) | - | - |
| stack | 288 | 217 (75.35%) | 4 (1.39%) | 67 (23.26%) | 0.92 | 0.84 |
| bet | 270 | 235 (87.04%) | 13 (4.81%) | 22 (8.15%) | 0.82 | 0.74 |
| in hand | 225 | 143 (63.56%) | 30 (13.33%) | 52 (23.11%) | 0.78 | 0.75 |
| position | 270 | 166 (61.48%) | 7 (2.59%) | 97 (35.93%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 1 (33.33%) | 2 (66.67%) | - | 0.85 |
| acting seat | 41 | 27 (65.85%) | 7 (17.07%) | 7 (17.07%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1406 | 1049 (74.61%) | 62 (4.41%) | 295 (20.98%) |  |  |
| button (the button seat's position, counted above) | 45 | 28 (62.22%) | 0 (0.00%) | 17 (37.78%) |  |  |

Complete game states (every field correct): 7/48 (14.58%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 354 worse, 0 better, 1050 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 71 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 82 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 354 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 937.7 / 1869.7 / 2684.8 | 48 |
| reader: cards | 467.2 / 2020.9 / 2332.1 | 48 |
| reader: layout | 516.7 / 996.4 / 1425.5 | 48 |
| reader: ocr | 3129.9 / 5085.2 / 6355.7 | 48 |
| read (whole, confirmations included) | 4656.7 / 7929.7 / 11281.5 | 48 |
| end to end (acquire + read) | 5594.3 / 8740.3 / 12073.4 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7252.8 / 13397.1 / 16618.1.
Whole run (both reads of every picture, stability reads): CPU 380.8 s (7934 ms per picture), wall 283.7 s, peak memory of the process so far 755 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 1.0
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read 1.0, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 193.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308116; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 248 (86.11%) | 0 (0.00%) | 40 (13.89%) | - | - |
| stack | 288 | 215 (74.65%) | 1 (0.35%) | 72 (25.00%) | 0.92 | 0.89 |
| bet | 270 | 247 (91.48%) | 9 (3.33%) | 14 (5.19%) | 0.81 | 0.76 |
| in hand | 225 | 155 (68.89%) | 18 (8.00%) | 52 (23.11%) | 0.78 | 0.75 |
| position | 270 | 175 (64.81%) | 5 (1.85%) | 90 (33.33%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.85 | - |
| acting seat | 40 | 30 (75.00%) | 5 (12.50%) | 5 (12.50%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1405 | 1092 (77.72%) | 38 (2.70%) | 275 (19.57%) |  |  |
| button (the button seat's position, counted above) | 45 | 30 (66.67%) | 0 (0.00%) | 15 (33.33%) |  |  |

Complete game states (every field correct): 10/48 (20.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.459 / 1.869 / 1.962 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.197 / 0.259 / 0.261 |
| residual | 0.169 / 0.171 / 0.171 |
| sharpness | 139.950 / 279.487 / 296.476 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 311 worse, 0 better, 1093 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 73 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 70 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 311 | 0 | 0 | 0 | 0 | 0 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1176.5 / 2417.2 / 2900.0 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 98.1 / 262.2 / 317.0 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 8.2 / 19.1 / 23.2 | 48 |
| reader: cards | 56.6 / 481.4 / 1367.3 | 48 |
| reader: layout | 606.3 / 1467.0 / 1543.8 | 48 |
| reader: ocr | 2445.1 / 4651.9 / 5619.0 | 48 |
| read (whole, confirmations included) | 3178.5 / 7382.2 / 10510.6 | 48 |
| end to end (acquire + read) | 4429.9 / 8482.6 / 12047.5 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5836.3 / 11296.1 / 15109.7.
Whole run (both reads of every picture, stability reads): CPU 330.9 s (6894 ms per picture), wall 250.4 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read 0, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_1.png: read 0, true None
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 2.0
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308116; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 172 (59.72%) | 0 (0.00%) | 116 (40.28%) | - | - |
| stack | 288 | 124 (43.06%) | 0 (0.00%) | 164 (56.94%) | 0.92 | - |
| bet | 270 | 234 (86.67%) | 9 (3.33%) | 27 (10.00%) | 0.81 | 0.77 |
| in hand | 225 | 93 (41.33%) | 14 (6.22%) | 118 (52.44%) | 0.78 | 0.75 |
| position | 270 | 66 (24.44%) | 19 (7.04%) | 185 (68.52%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 1 (33.33%) | 2 (66.67%) | - | 0.85 |
| acting seat | 41 | 21 (51.22%) | 5 (12.20%) | 15 (36.59%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1406 | 731 (51.99%) | 48 (3.41%) | 627 (44.59%) |  |  |
| button (the button seat's position, counted above) | 45 | 9 (20.00%) | 0 (0.00%) | 36 (80.00%) |  |  |

Complete game states (every field correct): 3/48 (6.25%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.536 / 1.886 / 2.150 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.197 / 0.259 / 0.261 |
| residual | 0.169 / 0.171 / 0.171 |
| sharpness | 374.970 / 424.432 / 439.008 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 673 worse, 0 better, 731 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 116 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 164 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 132 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 204 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 672 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1329.2 / 2096.5 / 3176.3 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 125.3 / 294.2 / 328.4 | 48 |
| camera path: tone | 9.7 / 26.1 / 30.8 | 48 |
| camera path: warp | 9.5 / 19.7 / 23.3 | 48 |
| reader: cards | 73.3 / 278.2 / 1384.8 | 48 |
| reader: layout | 1661.7 / 12297.5 / 12895.1 | 48 |
| reader: ocr | 2291.7 / 4197.8 / 4443.6 | 48 |
| read (whole, confirmations included) | 5226.6 / 14826.0 / 21536.2 | 48 |
| end to end (acquire + read) | 6708.8 / 16154.7 / 23205.8 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7557.3 / 21615.7 / 32062.0.
Whole run (both reads of every picture, stability reads): CPU 553.7 s (11535 ms per picture), wall 431.3 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read 0, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 3, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308116; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 172 (59.72%) | 0 (0.00%) | 116 (40.28%) | - | - |
| stack | 288 | 124 (43.06%) | 0 (0.00%) | 164 (56.94%) | 0.92 | - |
| bet | 270 | 234 (86.67%) | 9 (3.33%) | 27 (10.00%) | 0.81 | 0.77 |
| in hand | 225 | 93 (41.33%) | 14 (6.22%) | 118 (52.44%) | 0.78 | 0.75 |
| position | 270 | 66 (24.44%) | 19 (7.04%) | 185 (68.52%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 1 (33.33%) | 2 (66.67%) | - | 0.85 |
| acting seat | 41 | 21 (51.22%) | 5 (12.20%) | 15 (36.59%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1406 | 731 (51.99%) | 48 (3.41%) | 627 (44.59%) |  |  |
| button (the button seat's position, counted above) | 45 | 9 (20.00%) | 0 (0.00%) | 36 (80.00%) |  |  |

Complete game states (every field correct): 3/48 (6.25%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.536 / 1.886 / 2.150 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.197 / 0.259 / 0.261 |
| residual | 0.169 / 0.171 / 0.171 |
| sharpness | 374.970 / 424.432 / 439.008 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 673 worse, 0 better, 731 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 116 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 164 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 132 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 204 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 672 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1207.3 / 2217.9 / 2849.7 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 116.9 / 277.5 / 341.7 | 48 |
| camera path: tone | 9.4 / 24.5 / 29.3 | 48 |
| camera path: warp | 9.9 / 19.6 / 25.4 | 48 |
| reader: cards | 83.2 / 333.3 / 1306.4 | 48 |
| reader: layout | 1727.1 / 13015.1 / 14003.3 | 48 |
| reader: ocr | 2280.9 / 3725.4 / 4315.9 | 48 |
| read (whole, confirmations included) | 5125.2 / 15555.3 / 24033.7 | 48 |
| end to end (acquire + read) | 6278.7 / 17007.2 / 25243.7 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7488.6 / 22507.4 / 33217.6.
Whole run (both reads of every picture, stability reads): CPU 556.0 s (11583 ms per picture), wall 433.6 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read 0, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 3, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308116; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 79 (27.43%) | 0 (0.00%) | 209 (72.57%) | - | - |
| stack | 288 | 39 (13.54%) | 0 (0.00%) | 249 (86.46%) | 0.92 | - |
| bet | 270 | 216 (80.00%) | 1 (0.37%) | 53 (19.63%) | 0.76 | 0.85 |
| in hand | 225 | 16 (7.11%) | 0 (0.00%) | 209 (92.89%) | 0.78 | - |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| **all fields** | 1404 | 353 (25.14%) | 1 (0.07%) | 1050 (74.79%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.259 / 6.480 / 6.946 |
| glare | 0.000 / 0.772 / 0.818 |
| exposure | 0.252 / 0.787 / 0.808 |
| residual | 0.068 / 0.070 / 0.070 |
| sharpness | 87.520 / 205.123 / 213.855 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 1050 worse, 0 better, 354 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 209 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 249 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 209 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 38 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1050 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1096.8 / 1853.4 / 1908.2 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 106.1 / 221.6 / 283.8 | 48 |
| camera path: tone | 7.8 / 25.7 / 35.5 | 48 |
| camera path: warp | 5.4 / 15.7 / 17.4 | 48 |
| reader: cards | 46.4 / 605.4 / 1317.4 | 48 |
| reader: layout | 598.4 / 1342.5 / 1465.0 | 48 |
| reader: ocr | 1420.1 / 3237.7 / 4407.8 | 48 |
| read (whole, confirmations included) | 2312.9 / 4225.6 / 5136.2 | 48 |
| end to end (acquire + read) | 3536.3 / 5519.9 / 6370.1 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3852.5 / 6711.8 / 8159.1.
Whole run (both reads of every picture, stability reads): CPU 207.6 s (4326 ms per picture), wall 175.1 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '2'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'K'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308116; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| stack | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| bet | 270 | 216 (80.00%) | 0 (0.00%) | 54 (20.00%) | - | - |
| in hand | 225 | 0 (0.00%) | 0 (0.00%) | 225 (100.00%) | - | - |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| **all fields** | 1404 | 219 (15.60%) | 0 (0.00%) | 1185 (84.40%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Pictures refused by the channel: 48/48 (blurred 33, glare 15). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.259 / 6.480 / 6.946 |
| glare | 0.000 / 0.772 / 0.818 |
| exposure | 0.252 / 0.787 / 0.808 |
| residual | 0.068 / 0.070 / 0.070 |
| sharpness | 87.520 / 205.123 / 213.855 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1404 | 1403 (99.93%) | 0 (0.00%) | 1 (0.07%) |  |  |
| button (the button seat's position, counted above) | 45 | 45 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 47/48 (97.92%)

Paired, field by field against the read as drawn: 1184 worse, 0 better, 220 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 225 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 38 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1184 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1190.5 / 2039.3 / 3128.1 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 136.2 / 285.1 / 299.6 | 48 |
| camera path: tone | 14.5 / 25.9 / 31.7 | 48 |
| camera path: warp | 7.6 / 15.4 / 20.4 | 48 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 709.3 / 1224.8 / 1511.7.
Whole run (both reads of every picture, stability reads): CPU 37.7 s (785 ms per picture), wall 66.5 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2880 | 2019 (70.10%) | 0 (0.00%) | 861 (29.90%) | - | - |
| stack | 2880 | 1823 (63.30%) | 5 (0.17%) | 1052 (36.53%) | 0.92 | 0.85 |
| bet | 2700 | 2436 (90.22%) | 53 (1.96%) | 211 (7.81%) | 0.81 | 0.76 |
| in hand | 2250 | 1343 (59.69%) | 79 (3.51%) | 828 (36.80%) | 0.78 | 0.75 |
| position | 2700 | 1447 (53.59%) | 86 (3.19%) | 1167 (43.22%) | 0.83 | 0.83 |
| hero rank | 60 | 48 (80.00%) | 0 (0.00%) | 12 (20.00%) | 1.00 | - |
| hero suit | 60 | 48 (80.00%) | 0 (0.00%) | 12 (20.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 13 (43.33%) | 3 (10.00%) | 14 (46.67%) | 0.85 | 0.85 |
| acting seat | 404 | 210 (51.98%) | 29 (7.18%) | 165 (40.84%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.89 | - |
| hero to act | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.93 | - |
| **all fields** | 14054 | 9465 (67.35%) | 255 (1.81%) | 4334 (30.84%) |  |  |
| button (the button seat's position, counted above) | 450 | 250 (55.56%) | 0 (0.00%) | 200 (44.44%) |  |  |

Complete game states (every field correct): 145/480 (30.21%)
