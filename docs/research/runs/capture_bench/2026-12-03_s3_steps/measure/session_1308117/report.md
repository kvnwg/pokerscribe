# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: tags, portrait, wireframe
- hands per layout: 1
- seed: 1308117
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308117; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 140 (97.22%) | 0 (0.00%) | 4 (2.78%) | - | - |
| stack | 144 | 136 (94.44%) | 0 (0.00%) | 8 (5.56%) | 0.92 | - |
| bet | 126 | 117 (92.86%) | 0 (0.00%) | 9 (7.14%) | 0.78 | - |
| in hand | 105 | 82 (78.10%) | 18 (17.14%) | 5 (4.76%) | 0.79 | 0.75 |
| position | 126 | 118 (93.65%) | 1 (0.79%) | 7 (5.56%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.92 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 633 (92.14%) | 19 (2.77%) | 35 (5.09%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 12/24 (50.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 54 worse, 0 better, 633 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 54 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 814.0 / 2680.9 / 3176.7 | 24 |
| reader: cards | 5.7 / 59.5 / 120.1 | 24 |
| reader: layout | 425.7 / 892.3 / 920.2 | 24 |
| reader: ocr | 2054.7 / 5217.6 / 6119.2 | 24 |
| read (whole, confirmations included) | 2546.7 / 5994.4 / 11505.6 | 24 |
| end to end (acquire + read) | 3709.0 / 7342.8 / 12341.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5002.1 / 10623.0 / 20012.6.
Whole run (both reads of every picture, stability reads): CPU 262.7 s (10945 ms per picture), wall 170.6 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308117; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | - | - |
| stack | 144 | 140 (97.22%) | 0 (0.00%) | 4 (2.78%) | 0.92 | - |
| bet | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 0.79 | - |
| in hand | 105 | 99 (94.29%) | 5 (4.76%) | 1 (0.95%) | 0.78 | 0.75 |
| position | 126 | 124 (98.41%) | 1 (0.79%) | 1 (0.79%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 668 (97.23%) | 6 (0.87%) | 13 (1.89%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 0.996 / 1.352 / 1.374 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.164 / 0.173 / 0.175 |
| residual | 0.061 / 0.074 / 0.074 |
| sharpness | 236.880 / 408.534 / 479.612 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 19 worse, 0 better, 668 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 19 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1042.3 / 2075.3 / 2921.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 104.0 / 264.8 / 340.7 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 6.8 / 18.5 / 24.1 | 24 |
| reader: cards | 7.5 / 82.3 / 92.5 | 24 |
| reader: layout | 396.1 / 818.9 / 835.9 | 24 |
| reader: ocr | 2038.9 / 4595.8 / 5818.7 | 24 |
| read (whole, confirmations included) | 2507.0 / 6515.8 / 7827.3 | 24 |
| end to end (acquire + read) | 3799.6 / 7572.1 / 9376.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4769.7 / 10705.8 / 13141.4.
Whole run (both reads of every picture, stability reads): CPU 144.7 s (6028 ms per picture), wall 108.0 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 7.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'BB'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 193.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308117; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 141 (97.92%) | 0 (0.00%) | 3 (2.08%) | - | - |
| stack | 144 | 140 (97.22%) | 0 (0.00%) | 4 (2.78%) | 0.92 | - |
| bet | 126 | 118 (93.65%) | 1 (0.79%) | 7 (5.56%) | 0.78 | 0.75 |
| in hand | 105 | 93 (88.57%) | 8 (7.62%) | 4 (3.81%) | 0.79 | 0.75 |
| position | 126 | 116 (92.06%) | 2 (1.59%) | 8 (6.35%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.84 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 649 (94.47%) | 11 (1.60%) | 27 (3.93%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 16/24 (66.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.023 / 1.443 / 1.480 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.164 / 0.173 / 0.175 |
| residual | 0.061 / 0.074 / 0.074 |
| sharpness | 346.042 / 529.526 / 624.624 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 38 worse, 0 better, 649 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 38 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 731.6 / 1588.5 / 2098.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 69.9 / 242.7 / 258.6 | 24 |
| camera path: tone | 8.3 / 27.8 / 30.5 | 24 |
| camera path: warp | 5.5 / 15.8 / 17.4 | 24 |
| reader: cards | 5.3 / 90.8 / 110.4 | 24 |
| reader: layout | 422.7 / 789.9 / 899.6 | 24 |
| reader: ocr | 1562.0 / 4139.5 / 4197.8 | 24 |
| read (whole, confirmations included) | 2045.8 / 4930.4 / 7391.5 | 24 |
| end to end (acquire + read) | 3078.9 / 6131.3 / 8317.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4386.4 / 9230.7 / 12421.0.
Whole run (both reads of every picture, stability reads): CPU 133.9 s (5581 ms per picture), wall 92.7 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 1.0
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308117; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 141 (97.92%) | 0 (0.00%) | 3 (2.08%) | - | - |
| stack | 144 | 140 (97.22%) | 0 (0.00%) | 4 (2.78%) | 0.92 | - |
| bet | 126 | 118 (93.65%) | 1 (0.79%) | 7 (5.56%) | 0.78 | 0.75 |
| in hand | 105 | 93 (88.57%) | 8 (7.62%) | 4 (3.81%) | 0.79 | 0.75 |
| position | 126 | 116 (92.06%) | 2 (1.59%) | 8 (6.35%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.84 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 649 (94.47%) | 11 (1.60%) | 27 (3.93%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 16/24 (66.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.023 / 1.443 / 1.480 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.164 / 0.173 / 0.175 |
| residual | 0.061 / 0.074 / 0.074 |
| sharpness | 346.042 / 529.526 / 624.624 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 38 worse, 0 better, 649 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 38 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 855.5 / 1819.1 / 3155.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 101.4 / 266.2 / 271.9 | 24 |
| camera path: tone | 10.1 / 33.4 / 40.0 | 24 |
| camera path: warp | 7.7 / 17.1 / 23.3 | 24 |
| reader: cards | 7.7 / 69.2 / 89.9 | 24 |
| reader: layout | 549.5 / 1214.7 / 1437.4 | 24 |
| reader: ocr | 1978.3 / 4626.1 / 6065.0 | 24 |
| read (whole, confirmations included) | 2981.5 / 6844.0 / 8822.1 | 24 |
| end to end (acquire + read) | 4202.0 / 7700.2 / 10238.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5069.1 / 10487.6 / 14447.1.
Whole run (both reads of every picture, stability reads): CPU 147.1 s (6131 ms per picture), wall 110.6 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 1.0
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308117; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 104 (72.22%) | 0 (0.00%) | 40 (27.78%) | - | - |
| stack | 144 | 83 (57.64%) | 0 (0.00%) | 61 (42.36%) | 0.92 | - |
| bet | 126 | 109 (86.51%) | 1 (0.79%) | 16 (12.70%) | 0.80 | 0.75 |
| in hand | 105 | 53 (50.48%) | 16 (15.24%) | 36 (34.29%) | 0.79 | 0.75 |
| position | 126 | 62 (49.21%) | 2 (1.59%) | 62 (49.21%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.89 | - |
| acting seat | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 687 | 445 (64.77%) | 19 (2.77%) | 223 (32.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 11 (52.38%) | 0 (0.00%) | 10 (47.62%) |  |  |

Complete game states (every field correct): 2/24 (8.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 242 worse, 0 better, 445 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 242 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1515.2 / 2981.5 / 4615.5 | 24 |
| reader: cards | 6.6 / 262.1 / 358.5 | 24 |
| reader: layout | 409.9 / 766.8 / 852.2 | 24 |
| reader: ocr | 2611.2 / 6474.1 / 7671.5 | 24 |
| read (whole, confirmations included) | 3853.7 / 7987.3 / 8447.3 | 24 |
| end to end (acquire + read) | 5367.2 / 9254.3 / 9608.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6555.3 / 12439.8 / 12825.1.
Whole run (both reads of every picture, stability reads): CPU 181.0 s (7542 ms per picture), wall 143.5 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308117; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 104 (72.22%) | 0 (0.00%) | 40 (27.78%) | - | - |
| stack | 144 | 88 (61.11%) | 0 (0.00%) | 56 (38.89%) | 0.92 | - |
| bet | 126 | 112 (88.89%) | 0 (0.00%) | 14 (11.11%) | 0.78 | - |
| in hand | 105 | 53 (50.48%) | 17 (16.19%) | 35 (33.33%) | 0.79 | 0.75 |
| position | 126 | 60 (47.62%) | 0 (0.00%) | 66 (52.38%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.90 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 687 | 452 (65.79%) | 17 (2.47%) | 218 (31.73%) |  |  |
| button (the button seat's position, counted above) | 21 | 10 (47.62%) | 0 (0.00%) | 11 (52.38%) |  |  |

Complete game states (every field correct): 2/24 (8.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.402 / 2.107 / 2.137 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.228 / 0.242 / 0.244 |
| residual | 0.177 / 0.179 / 0.179 |
| sharpness | 122.884 / 215.497 / 222.574 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 235 worse, 0 better, 452 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 66 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 235 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1098.8 / 2433.0 / 2452.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.3 | 24 |
| camera path: quality | 100.7 / 289.2 / 316.1 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 7.4 / 18.4 / 21.4 | 24 |
| reader: cards | 7.4 / 77.2 / 146.3 | 24 |
| reader: layout | 406.7 / 755.3 / 800.8 | 24 |
| reader: ocr | 2568.1 / 4265.1 / 4789.2 | 24 |
| read (whole, confirmations included) | 3458.2 / 5673.6 / 6268.9 | 24 |
| end to end (acquire + read) | 4883.0 / 7360.7 / 7521.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6717.3 / 11068.8 / 11954.9.
Whole run (both reads of every picture, stability reads): CPU 173.4 s (7226 ms per picture), wall 120.4 s, peak memory of the process so far 787 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 2.0
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308117; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 92 (63.89%) | 0 (0.00%) | 52 (36.11%) | - | - |
| stack | 144 | 81 (56.25%) | 0 (0.00%) | 63 (43.75%) | 0.92 | - |
| bet | 126 | 111 (88.10%) | 0 (0.00%) | 15 (11.90%) | 0.79 | - |
| in hand | 105 | 32 (30.48%) | 18 (17.14%) | 55 (52.38%) | 0.79 | 0.75 |
| position | 126 | 58 (46.03%) | 10 (7.94%) | 58 (46.03%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.91 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 687 | 408 (59.39%) | 28 (4.08%) | 251 (36.54%) |  |  |
| button (the button seat's position, counted above) | 21 | 13 (61.90%) | 0 (0.00%) | 8 (38.10%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.239 / 1.600 / 1.704 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.228 / 0.242 / 0.244 |
| residual | 0.177 / 0.179 / 0.179 |
| sharpness | 154.737 / 321.506 / 322.695 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 279 worse, 0 better, 408 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 73 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 68 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 279 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1337.9 / 2756.3 / 4174.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 156.6 / 413.9 / 433.5 | 24 |
| camera path: tone | 10.6 / 31.2 / 47.6 | 24 |
| camera path: warp | 7.5 / 18.0 / 27.1 | 24 |
| reader: cards | 11.4 / 47.5 / 51.1 | 24 |
| reader: layout | 421.8 / 739.4 / 1044.7 | 24 |
| reader: ocr | 2686.2 / 4562.0 / 4989.3 | 24 |
| read (whole, confirmations included) | 3452.1 / 5551.2 / 7604.8 | 24 |
| end to end (acquire + read) | 5189.8 / 7295.7 / 9030.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6299.1 / 9809.8 / 12339.1.
Whole run (both reads of every picture, stability reads): CPU 165.4 s (6894 ms per picture), wall 127.8 s, peak memory of the process so far 810 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 2.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308117; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 92 (63.89%) | 0 (0.00%) | 52 (36.11%) | - | - |
| stack | 144 | 81 (56.25%) | 0 (0.00%) | 63 (43.75%) | 0.92 | - |
| bet | 126 | 111 (88.10%) | 0 (0.00%) | 15 (11.90%) | 0.79 | - |
| in hand | 105 | 32 (30.48%) | 18 (17.14%) | 55 (52.38%) | 0.79 | 0.75 |
| position | 126 | 58 (46.03%) | 10 (7.94%) | 58 (46.03%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.91 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 687 | 408 (59.39%) | 28 (4.08%) | 251 (36.54%) |  |  |
| button (the button seat's position, counted above) | 21 | 13 (61.90%) | 0 (0.00%) | 8 (38.10%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.239 / 1.600 / 1.704 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.228 / 0.242 / 0.244 |
| residual | 0.177 / 0.179 / 0.179 |
| sharpness | 154.737 / 321.506 / 322.695 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 279 worse, 0 better, 408 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 73 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 68 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 279 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1560.1 / 2452.8 / 2504.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 186.3 / 415.5 / 482.8 | 24 |
| camera path: tone | 10.7 / 25.9 / 36.0 | 24 |
| camera path: warp | 7.3 / 19.6 / 23.5 | 24 |
| reader: cards | 11.3 / 48.4 / 75.9 | 24 |
| reader: layout | 321.1 / 818.6 / 923.9 | 24 |
| reader: ocr | 2730.5 / 4692.3 / 4943.9 | 24 |
| read (whole, confirmations included) | 3400.9 / 5373.1 / 7440.6 | 24 |
| end to end (acquire + read) | 4932.7 / 7327.1 / 8551.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6188.4 / 10489.9 / 12207.6.
Whole run (both reads of every picture, stability reads): CPU 162.9 s (6786 ms per picture), wall 127.3 s, peak memory of the process so far 850 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 2.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308117; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 28 (19.44%) | 0 (0.00%) | 116 (80.56%) | - | - |
| stack | 144 | 4 (2.78%) | 0 (0.00%) | 140 (97.22%) | 0.92 | - |
| bet | 126 | 87 (69.05%) | 1 (0.79%) | 38 (30.16%) | 0.83 | 0.85 |
| in hand | 105 | 4 (3.81%) | 0 (0.00%) | 101 (96.19%) | 0.79 | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 1.00 | - |
| hero suit | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 2 (11.11%) | 0 (0.00%) | 16 (88.89%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| **all fields** | 687 | 136 (19.80%) | 1 (0.15%) | 550 (80.06%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.418 / 7.777 / 7.894 |
| glare | 0.000 / 0.651 / 0.653 |
| exposure | 0.164 / 0.692 / 0.693 |
| residual | 0.068 / 0.068 / 0.068 |
| sharpness | 61.124 / 127.847 / 133.985 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 551 worse, 0 better, 136 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 116 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 140 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 101 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 551 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1012.6 / 1727.9 / 2616.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 127.8 / 324.6 / 335.9 | 24 |
| camera path: tone | 9.7 / 29.3 / 31.0 | 24 |
| camera path: warp | 7.0 / 15.1 / 16.4 | 24 |
| reader: cards | 6.8 / 140.2 / 210.2 | 24 |
| reader: layout | 336.2 / 629.5 / 925.9 | 24 |
| reader: ocr | 1186.2 / 2185.6 / 3961.4 | 24 |
| read (whole, confirmations included) | 1624.1 / 4250.3 / 4742.0 | 24 |
| end to end (acquire + read) | 2757.3 / 5517.5 / 5671.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3365.7 / 6484.1 / 7839.7.
Whole run (both reads of every picture, stability reads): CPU 91.2 s (3798 ms per picture), wall 76.1 s, peak memory of the process so far 850 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'K'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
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
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308117; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| **all fields** | 687 | 87 (12.66%) | 0 (0.00%) | 600 (87.34%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (blurred 21, glare 3). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.418 / 7.777 / 7.894 |
| glare | 0.000 / 0.651 / 0.653 |
| exposure | 0.164 / 0.692 / 0.693 |
| residual | 0.068 / 0.068 / 0.068 |
| sharpness | 61.124 / 127.847 / 133.985 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 600 worse, 0 better, 87 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 600 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1260.0 / 2450.8 / 2603.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 142.9 / 301.0 / 308.4 | 24 |
| camera path: tone | 13.2 / 32.6 / 43.1 | 24 |
| camera path: warp | 9.7 / 18.3 / 21.9 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 769.2 / 1372.5 / 1493.8.
Whole run (both reads of every picture, stability reads): CPU 20.9 s (869 ms per picture), wall 34.0 s, peak memory of the process so far 850 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 985 (68.40%) | 0 (0.00%) | 455 (31.60%) | - | - |
| stack | 1440 | 893 (62.01%) | 0 (0.00%) | 547 (37.99%) | 0.92 | - |
| bet | 1260 | 1089 (86.43%) | 4 (0.32%) | 167 (13.25%) | 0.79 | 0.77 |
| in hand | 1050 | 541 (51.52%) | 108 (10.29%) | 401 (38.19%) | 0.79 | 0.75 |
| position | 1260 | 712 (56.51%) | 28 (2.22%) | 520 (41.27%) | 0.83 | 0.83 |
| hero rank | 60 | 52 (86.67%) | 0 (0.00%) | 8 (13.33%) | 1.00 | - |
| hero suit | 60 | 52 (86.67%) | 0 (0.00%) | 8 (13.33%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 17 (56.67%) | 0 (0.00%) | 13 (43.33%) | 0.88 | - |
| acting seat | 180 | 118 (65.56%) | 0 (0.00%) | 62 (34.44%) | - | - |
| to call | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 0.87 | - |
| hero to act | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.92 | - |
| **all fields** | 6870 | 4535 (66.01%) | 140 (2.04%) | 2195 (31.95%) |  |  |
| button (the button seat's position, counted above) | 210 | 128 (60.95%) | 0 (0.00%) | 82 (39.05%) |  |  |

Complete game states (every field correct): 66/240 (27.50%)
