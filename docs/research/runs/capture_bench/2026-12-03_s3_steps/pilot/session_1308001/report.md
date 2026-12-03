# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wireframe, tags, portrait
- hands per layout: 1
- seed: 1308001
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308001; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 278 (96.53%) | 0 (0.00%) | 10 (3.47%) | - | - |
| stack | 288 | 271 (94.10%) | 0 (0.00%) | 17 (5.90%) | 0.92 | - |
| bet | 270 | 264 (97.78%) | 0 (0.00%) | 6 (2.22%) | 0.81 | - |
| in hand | 225 | 177 (78.67%) | 13 (5.78%) | 35 (15.56%) | 0.79 | 0.75 |
| position | 270 | 219 (81.11%) | 5 (1.85%) | 46 (17.04%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.88 | - |
| acting seat | 39 | 35 (89.74%) | 0 (0.00%) | 4 (10.26%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1267 (90.24%) | 18 (1.28%) | 119 (8.48%) |  |  |
| button (the button seat's position, counted above) | 45 | 38 (84.44%) | 0 (0.00%) | 7 (15.56%) |  |  |

Complete game states (every field correct): 27/48 (56.25%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 125 worse, 0 better, 1279 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 39 | 0 | 0 | 0 | 0 | 0 | 12 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 125 | 0 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 826.0 / 1322.2 / 1470.8 | 48 |
| reader: cards | 121.8 / 507.7 / 987.9 | 48 |
| reader: layout | 341.0 / 693.0 / 748.7 | 48 |
| reader: ocr | 2347.4 / 4034.6 / 5137.4 | 48 |
| read (whole, confirmations included) | 2864.8 / 5460.2 / 6401.9 | 48 |
| end to end (acquire + read) | 3842.0 / 6168.6 / 6865.0 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4888.2 / 9181.7 / 11286.7.
Whole run (both reads of every picture, stability reads): CPU 477.6 s (9951 ms per picture), wall 325.1 s, peak memory of the process so far 754 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal_raw/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308001; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 291 | 283 (97.25%) | 3 (1.03%) | 5 (1.72%) | - | - |
| stack | 288 | 278 (96.53%) | 0 (0.00%) | 10 (3.47%) | 0.92 | - |
| bet | 270 | 262 (97.04%) | 0 (0.00%) | 8 (2.96%) | 0.81 | - |
| in hand | 225 | 181 (80.44%) | 16 (7.11%) | 28 (12.44%) | 0.79 | 0.75 |
| position | 270 | 218 (80.74%) | 7 (2.59%) | 45 (16.67%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.90 | - |
| acting seat | 39 | 36 (92.31%) | 0 (0.00%) | 3 (7.69%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1407 | 1281 (91.04%) | 26 (1.85%) | 100 (7.11%) |  |  |
| button (the button seat's position, counted above) | 45 | 38 (84.44%) | 0 (0.00%) | 7 (15.56%) |  |  |

Complete game states (every field correct): 28/48 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.226 / 1.646 / 1.696 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.176 / 0.178 |
| residual | 0.070 / 0.071 / 0.071 |
| sharpness | 240.635 / 336.585 / 387.867 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 111 worse, 0 better, 1293 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 3 | 0 | 0 | 0 | 0 | 0 |
| stack | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 40 | 0 | 0 | 0 | 0 | 0 | 12 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 111 | 3 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 728.8 / 1477.0 / 2062.9 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 58.5 / 267.3 / 318.8 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 6.0 / 22.6 / 31.8 | 48 |
| reader: cards | 56.0 / 289.0 / 352.9 | 48 |
| reader: layout | 376.7 / 713.2 / 914.5 | 48 |
| reader: ocr | 2289.5 / 4831.7 / 5696.8 | 48 |
| read (whole, confirmations included) | 2773.3 / 6306.6 / 8829.3 | 48 |
| end to end (acquire + read) | 3794.2 / 7388.6 / 9656.7 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4849.1 / 10453.9 / 13137.8.
Whole run (both reads of every picture, stability reads): CPU 274.5 s (5718 ms per picture), wall 202.8 s, peak memory of the process so far 754 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 7.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal_geom/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_0.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_1.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_geom/seat_layout_2.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 193.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308001; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 292 | 275 (94.18%) | 4 (1.37%) | 13 (4.45%) | - | - |
| stack | 288 | 268 (93.06%) | 0 (0.00%) | 20 (6.94%) | 0.92 | - |
| bet | 270 | 264 (97.78%) | 0 (0.00%) | 6 (2.22%) | 0.81 | - |
| in hand | 225 | 191 (84.89%) | 20 (8.89%) | 14 (6.22%) | 0.79 | 0.77 |
| position | 270 | 212 (78.52%) | 7 (2.59%) | 51 (18.89%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.89 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1408 | 1271 (90.27%) | 31 (2.20%) | 106 (7.53%) |  |  |
| button (the button seat's position, counted above) | 45 | 37 (82.22%) | 0 (0.00%) | 8 (17.78%) |  |  |

Complete game states (every field correct): 29/48 (60.42%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.266 / 1.686 / 1.766 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.176 / 0.178 |
| residual | 0.070 / 0.071 / 0.071 |
| sharpness | 347.026 / 455.052 / 513.178 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 121 worse, 0 better, 1283 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 13 | 4 | 0 | 0 | 0 | 0 | 0 |
| stack | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 46 | 0 | 0 | 0 | 0 | 0 | 12 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 121 | 4 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 752.5 / 1514.2 / 2191.9 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 48 |
| camera path: quality | 88.7 / 228.9 / 316.1 | 48 |
| camera path: tone | 10.8 / 30.1 / 46.9 | 48 |
| camera path: warp | 7.2 / 17.6 / 26.4 | 48 |
| reader: cards | 77.1 / 319.0 / 512.6 | 48 |
| reader: layout | 383.1 / 716.9 / 1002.1 | 48 |
| reader: ocr | 2411.1 / 4541.8 / 4915.6 | 48 |
| read (whole, confirmations included) | 2981.9 / 5487.6 / 8535.1 | 48 |
| end to end (acquire + read) | 4106.0 / 6587.4 / 9181.2 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4899.1 / 9137.7 / 13276.3.
Whole run (both reads of every picture, stability reads): CPU 275.2 s (5733 ms per picture), wall 198.1 s, peak memory of the process so far 755 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 7.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal_tone/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Quinn'
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_0.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_1.png: read 'Pot Amt.', true None
- seat | layout: examples/camera_phone-nominal_tone/seat_layout_2.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308001; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 292 | 275 (94.18%) | 4 (1.37%) | 13 (4.45%) | - | - |
| stack | 288 | 268 (93.06%) | 0 (0.00%) | 20 (6.94%) | 0.92 | - |
| bet | 270 | 264 (97.78%) | 0 (0.00%) | 6 (2.22%) | 0.81 | - |
| in hand | 225 | 191 (84.89%) | 20 (8.89%) | 14 (6.22%) | 0.79 | 0.77 |
| position | 270 | 212 (78.52%) | 7 (2.59%) | 51 (18.89%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.89 | - |
| acting seat | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1408 | 1271 (90.27%) | 31 (2.20%) | 106 (7.53%) |  |  |
| button (the button seat's position, counted above) | 45 | 37 (82.22%) | 0 (0.00%) | 8 (17.78%) |  |  |

Complete game states (every field correct): 29/48 (60.42%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.266 / 1.686 / 1.766 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.176 / 0.178 |
| residual | 0.070 / 0.071 / 0.071 |
| sharpness | 347.026 / 455.052 / 513.178 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 121 worse, 0 better, 1283 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 13 | 4 | 0 | 0 | 0 | 0 | 0 |
| stack | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 46 | 0 | 0 | 0 | 0 | 0 | 12 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 121 | 4 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 786.8 / 1434.5 / 1618.1 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 94.6 / 223.7 / 285.8 | 48 |
| camera path: tone | 12.1 / 29.9 / 42.1 | 48 |
| camera path: warp | 7.6 / 17.8 / 21.9 | 48 |
| reader: cards | 99.4 / 373.3 / 701.1 | 48 |
| reader: layout | 422.9 / 934.5 / 1019.6 | 48 |
| reader: ocr | 2358.6 / 4235.3 / 5082.4 | 48 |
| read (whole, confirmations included) | 2857.5 / 6006.4 / 8261.1 | 48 |
| end to end (acquire + read) | 3875.4 / 6779.0 / 8765.0 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4662.9 / 9261.0 / 12746.7.
Whole run (both reads of every picture, stability reads): CPU 280.0 s (5832 ms per picture), wall 202.3 s, peak memory of the process so far 918 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 7.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-nominal/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Quinn'
- seat | layout: examples/camera_phone-nominal/seat_layout_0.png: read 'PotAmt.', true None
- seat | layout: examples/camera_phone-nominal/seat_layout_1.png: read 'Pot Amt.', true None
- seat | layout: examples/camera_phone-nominal/seat_layout_2.png: read 'PotAmt.', true None
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308001; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 211 (73.26%) | 0 (0.00%) | 77 (26.74%) | - | - |
| stack | 288 | 189 (65.62%) | 3 (1.04%) | 96 (33.33%) | 0.92 | 0.92 |
| bet | 270 | 246 (91.11%) | 7 (2.59%) | 17 (6.30%) | 0.81 | 0.75 |
| in hand | 225 | 125 (55.56%) | 20 (8.89%) | 80 (35.56%) | 0.80 | 0.75 |
| position | 270 | 145 (53.70%) | 3 (1.11%) | 122 (45.19%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.88 | - |
| acting seat | 39 | 24 (61.54%) | 0 (0.00%) | 15 (38.46%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1404 | 963 (68.59%) | 33 (2.35%) | 408 (29.06%) |  |  |
| button (the button seat's position, counted above) | 45 | 25 (55.56%) | 0 (0.00%) | 20 (44.44%) |  |  |

Complete game states (every field correct): 10/48 (20.83%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 429 worse, 0 better, 975 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 77 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 99 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 113 | 0 | 0 | 0 | 0 | 0 | 12 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 429 | 0 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 872.6 / 1875.8 / 2562.8 | 48 |
| reader: cards | 184.0 / 2161.1 / 2505.2 | 48 |
| reader: layout | 306.0 / 602.6 / 645.4 | 48 |
| reader: ocr | 2720.0 / 4504.0 / 4983.5 | 48 |
| read (whole, confirmations included) | 3892.0 / 7105.0 / 8462.4 | 48 |
| end to end (acquire + read) | 4785.6 / 8259.2 / 9391.1 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6880.6 / 11853.6 / 14062.6.
Whole run (both reads of every picture, stability reads): CPU 336.0 s (7000 ms per picture), wall 245.1 s, peak memory of the process so far 918 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 2.0
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard_raw/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308001; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 289 | 213 (73.70%) | 1 (0.35%) | 75 (25.95%) | - | - |
| stack | 288 | 193 (67.01%) | 0 (0.00%) | 95 (32.99%) | 0.92 | - |
| bet | 270 | 248 (91.85%) | 4 (1.48%) | 18 (6.67%) | 0.82 | 0.82 |
| in hand | 225 | 129 (57.33%) | 19 (8.44%) | 77 (34.22%) | 0.80 | 0.75 |
| position | 270 | 156 (57.78%) | 0 (0.00%) | 114 (42.22%) | 0.83 | - |
| hero rank | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 1.00 | - |
| hero suit | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.85 | - |
| acting seat | 39 | 27 (69.23%) | 0 (0.00%) | 12 (30.77%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1405 | 985 (70.11%) | 24 (1.71%) | 396 (28.19%) |  |  |
| button (the button seat's position, counted above) | 45 | 26 (57.78%) | 0 (0.00%) | 19 (42.22%) |  |  |

Complete game states (every field correct): 10/48 (20.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.630 / 2.275 / 2.538 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.187 / 0.197 / 0.203 |
| residual | 0.165 / 0.175 / 0.175 |
| sharpness | 124.254 / 205.823 / 227.213 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 407 worse, 0 better, 997 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 75 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 102 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 407 | 1 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1082.3 / 1771.4 / 1953.1 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 115.6 / 388.8 / 415.0 | 48 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 48 |
| camera path: warp | 7.4 / 21.5 / 24.7 | 48 |
| reader: cards | 101.0 / 398.5 / 634.5 | 48 |
| reader: layout | 330.5 / 710.1 / 768.8 | 48 |
| reader: ocr | 2201.7 / 3718.7 / 4043.1 | 48 |
| read (whole, confirmations included) | 2780.1 / 4352.1 / 8304.3 | 48 |
| end to end (acquire + read) | 3926.7 / 5479.0 / 9876.9 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5289.0 / 8811.5 / 12901.4.
Whole run (both reads of every picture, stability reads): CPU 275.0 s (5728 ms per picture), wall 199.0 s, peak memory of the process so far 918 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 21.0, true 0.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true 'J'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '6'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard_geom/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_geom/seat_layout_0.png: read 'PotAnt', true None
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308001; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 193 (67.01%) | 0 (0.00%) | 95 (32.99%) | - | - |
| stack | 288 | 166 (57.64%) | 6 (2.08%) | 116 (40.28%) | 0.92 | 0.85 |
| bet | 270 | 236 (87.41%) | 4 (1.48%) | 30 (11.11%) | 0.79 | 0.75 |
| in hand | 225 | 101 (44.89%) | 21 (9.33%) | 103 (45.78%) | 0.79 | 0.75 |
| position | 270 | 116 (42.96%) | 22 (8.15%) | 132 (48.89%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.89 | - |
| acting seat | 39 | 25 (64.10%) | 0 (0.00%) | 14 (35.90%) | - | - |
| to call | 3 | 2 (66.67%) | 1 (33.33%) | 0 (0.00%) | 0.87 | 0.71 |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| **all fields** | 1404 | 859 (61.18%) | 54 (3.85%) | 491 (34.97%) |  |  |
| button (the button seat's position, counted above) | 45 | 25 (55.56%) | 0 (0.00%) | 20 (44.44%) |  |  |

Complete game states (every field correct): 2/48 (4.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.382 / 1.898 / 2.031 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.187 / 0.197 / 0.203 |
| residual | 0.165 / 0.175 / 0.175 |
| sharpness | 250.408 / 392.096 / 460.811 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 533 worse, 0 better, 871 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 122 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 124 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 142 | 0 | 0 | 0 | 0 | 0 | 12 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 533 | 0 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1395.9 / 2255.8 / 3251.6 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 145.2 / 425.3 / 562.4 | 48 |
| camera path: tone | 14.1 / 37.6 / 51.9 | 48 |
| camera path: warp | 8.8 / 28.3 / 44.7 | 48 |
| reader: cards | 99.3 / 355.7 / 1097.2 | 48 |
| reader: layout | 487.9 / 1035.2 / 1125.6 | 48 |
| reader: ocr | 2833.3 / 4384.3 / 4739.7 | 48 |
| read (whole, confirmations included) | 3509.2 / 5586.2 / 7375.3 | 48 |
| end to end (acquire + read) | 5043.3 / 7330.7 / 9099.3 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5954.1 / 9482.9 / 12302.5.
Whole run (both reads of every picture, stability reads): CPU 307.0 s (6396 ms per picture), wall 249.1 s, peak memory of the process so far 918 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard_tone/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read 0.0, true 2.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308001; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 193 (67.01%) | 0 (0.00%) | 95 (32.99%) | - | - |
| stack | 288 | 166 (57.64%) | 6 (2.08%) | 116 (40.28%) | 0.92 | 0.85 |
| bet | 270 | 236 (87.41%) | 4 (1.48%) | 30 (11.11%) | 0.79 | 0.75 |
| in hand | 225 | 101 (44.89%) | 21 (9.33%) | 103 (45.78%) | 0.79 | 0.75 |
| position | 270 | 116 (42.96%) | 22 (8.15%) | 132 (48.89%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.89 | - |
| acting seat | 39 | 25 (64.10%) | 0 (0.00%) | 14 (35.90%) | - | - |
| to call | 3 | 2 (66.67%) | 1 (33.33%) | 0 (0.00%) | 0.87 | 0.71 |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| **all fields** | 1404 | 859 (61.18%) | 54 (3.85%) | 491 (34.97%) |  |  |
| button (the button seat's position, counted above) | 45 | 25 (55.56%) | 0 (0.00%) | 20 (44.44%) |  |  |

Complete game states (every field correct): 2/48 (4.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.382 / 1.898 / 2.031 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.187 / 0.197 / 0.203 |
| residual | 0.165 / 0.175 / 0.175 |
| sharpness | 250.408 / 392.096 / 460.811 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 533 worse, 0 better, 871 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 122 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 124 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 142 | 0 | 0 | 0 | 0 | 0 | 12 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 533 | 0 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1211.0 / 2504.9 / 3268.5 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 136.4 / 532.8 / 693.9 | 48 |
| camera path: tone | 10.0 / 47.5 / 59.5 | 48 |
| camera path: warp | 8.3 / 25.7 / 30.7 | 48 |
| reader: cards | 79.8 / 355.0 / 910.4 | 48 |
| reader: layout | 463.4 / 910.6 / 1125.7 | 48 |
| reader: ocr | 2396.2 / 4954.6 / 5330.3 | 48 |
| read (whole, confirmations included) | 3010.1 / 6265.7 / 7226.0 | 48 |
| end to end (acquire + read) | 4476.5 / 7303.6 / 8522.9 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5529.0 / 9521.3 / 11659.7.
Whole run (both reads of every picture, stability reads): CPU 294.1 s (6127 ms per picture), wall 231.1 s, peak memory of the process so far 918 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_phone-hard/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read 0.0, true 2.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308001; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 60 (20.83%) | 0 (0.00%) | 228 (79.17%) | - | - |
| stack | 288 | 16 (5.56%) | 0 (0.00%) | 272 (94.44%) | 0.92 | - |
| bet | 270 | 220 (81.48%) | 1 (0.37%) | 49 (18.15%) | 0.76 | 0.75 |
| in hand | 225 | 5 (2.22%) | 5 (2.22%) | 215 (95.56%) | 0.82 | 0.75 |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.90 | - |
| hero to act | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.90 | - |
| **all fields** | 1404 | 308 (21.94%) | 6 (0.43%) | 1090 (77.64%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.843 / 7.361 / 7.934 |
| glare | 0.000 / 0.515 / 0.564 |
| exposure | 0.163 / 0.587 / 0.610 |
| residual | 0.064 / 0.071 / 0.071 |
| sharpness | 67.484 / 146.582 / 172.490 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 1084 worse, 0 better, 320 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 228 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 272 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 220 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 258 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1084 | 0 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1068.0 / 1705.4 / 2207.2 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 104.0 / 326.7 / 416.8 | 48 |
| camera path: tone | 13.0 / 29.9 / 52.7 | 48 |
| camera path: warp | 8.0 / 19.5 / 22.1 | 48 |
| reader: cards | 11.4 / 493.0 / 1604.9 | 48 |
| reader: layout | 386.3 / 775.1 / 866.3 | 48 |
| reader: ocr | 1143.9 / 2285.8 / 2647.3 | 48 |
| read (whole, confirmations included) | 1694.7 / 3056.8 / 3844.8 | 48 |
| end to end (acquire + read) | 2942.7 / 4341.7 / 5674.9 | 48 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3249.7 / 4575.0 / 5814.1.
Whole run (both reads of every picture, stability reads): CPU 160.8 s (3350 ms per picture), wall 145.4 s, peak memory of the process so far 918 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'J'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'J'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'CO'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_2.png: read None, true 'CO'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308001; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 3 (1.04%) | 0 (0.00%) | 285 (98.96%) | - | - |
| stack | 288 | 0 (0.00%) | 0 (0.00%) | 288 (100.00%) | - | - |
| bet | 270 | 219 (81.11%) | 0 (0.00%) | 51 (18.89%) | - | - |
| in hand | 225 | 0 (0.00%) | 0 (0.00%) | 225 (100.00%) | - | - |
| position | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| **all fields** | 1404 | 225 (16.03%) | 0 (0.00%) | 1179 (83.97%) |  |  |
| button (the button seat's position, counted above) | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) |  |  |

Complete game states (every field correct): 0/48 (0.00%)

Pictures refused by the channel: 45/48 (blurred 39, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 3 accepted pictures alone: 15.56% correct, 0 incorrect, 76 missing; complete game states 0/3.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.843 / 7.361 / 7.934 |
| glare | 0.000 / 0.515 / 0.564 |
| exposure | 0.163 / 0.587 / 0.610 |
| residual | 0.064 / 0.071 / 0.071 |
| sharpness | 67.484 / 146.582 / 172.490 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 288 | 288 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 225 | 225 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 270 | 258 (95.56%) | 0 (0.00%) | 12 (4.44%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1404 | 1392 (99.15%) | 0 (0.00%) | 12 (0.85%) |  |  |
| button (the button seat's position, counted above) | 45 | 43 (95.56%) | 0 (0.00%) | 2 (4.44%) |  |  |

Complete game states (every field correct): 46/48 (95.83%)

Paired, field by field against the read as drawn: 1167 worse, 0 better, 237 the same.
Reads as drawn shared with an earlier channel: 48; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 285 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 288 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 225 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 258 | 0 | 0 | 0 | 0 | 0 | 12 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1167 | 0 | 0 | 0 | 0 | 0 | 12 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 714.3 / 1822.8 / 1975.6 | 48 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 48 |
| camera path: quality | 56.1 / 245.3 / 478.6 | 48 |
| camera path: tone | 7.9 / 23.7 / 52.3 | 48 |
| camera path: warp | 6.2 / 15.1 / 20.7 | 48 |
| reader: cards | 6.9 / 7.3 / 7.4 | 3 |
| reader: layout | 565.8 / 721.8 / 735.6 | 3 |
| reader: ocr | 981.3 / 1473.5 / 1517.2 | 3 |
| read (whole, confirmations included) | 1554.3 / 1986.7 / 2025.1 | 3 |
| end to end (acquire + read) | 2520.9 / 3197.9 / 3258.1 | 3 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 604.7 / 2232.0 / 2946.5.
Whole run (both reads of every picture, stability reads): CPU 41.0 s (853 ms per picture), wall 47.0 s, peak memory of the process so far 918 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_bad/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_bad/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_bad/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_bad/position_capture_2.png: read None, true 'CO'
- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2892 | 1984 (68.60%) | 12 (0.41%) | 896 (30.98%) | - | - |
| stack | 2880 | 1815 (63.02%) | 15 (0.52%) | 1050 (36.46%) | 0.92 | 0.86 |
| bet | 2700 | 2459 (91.07%) | 20 (0.74%) | 221 (8.19%) | 0.81 | 0.77 |
| in hand | 2250 | 1201 (53.38%) | 155 (6.89%) | 894 (39.73%) | 0.79 | 0.75 |
| position | 2700 | 1394 (51.63%) | 73 (2.70%) | 1233 (45.67%) | 0.83 | 0.83 |
| hero rank | 60 | 46 (76.67%) | 0 (0.00%) | 14 (23.33%) | 1.00 | - |
| hero suit | 60 | 46 (76.67%) | 0 (0.00%) | 14 (23.33%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 16 (53.33%) | 0 (0.00%) | 14 (46.67%) | 0.88 | - |
| acting seat | 390 | 248 (63.59%) | 0 (0.00%) | 142 (36.41%) | - | - |
| to call | 30 | 24 (80.00%) | 2 (6.67%) | 4 (13.33%) | 0.89 | 0.71 |
| hero to act | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 0.92 | - |
| **all fields** | 14052 | 9289 (66.10%) | 277 (1.97%) | 4486 (31.92%) |  |  |
| button (the button seat's position, counted above) | 450 | 251 (55.78%) | 0 (0.00%) | 199 (44.22%) |  |  |

Complete game states (every field correct): 137/480 (28.54%)
