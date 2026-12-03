# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: eight, compact, avatars
- hands per layout: 1
- seed: 1308135
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308135; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 142 (98.61%) | 0 (0.00%) | 2 (1.39%) | - | - |
| stack | 144 | 141 (97.92%) | 0 (0.00%) | 3 (2.08%) | 0.92 | - |
| bet | 126 | 122 (96.83%) | 2 (1.59%) | 2 (1.59%) | 0.81 | 0.83 |
| in hand | 105 | 96 (91.43%) | 7 (6.67%) | 2 (1.90%) | 0.78 | 0.76 |
| position | 126 | 122 (96.83%) | 2 (1.59%) | 2 (1.59%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 665 (96.80%) | 11 (1.60%) | 11 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 22 worse, 0 better, 665 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 22 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 876.7 / 1785.7 / 2176.8 | 24 |
| reader: cards | 8.4 / 51.0 / 58.0 | 24 |
| reader: layout | 422.0 / 667.2 / 918.1 | 24 |
| reader: ocr | 1738.2 / 2747.9 / 3093.2 | 24 |
| read (whole, confirmations included) | 2223.3 / 5029.7 / 6327.1 | 24 |
| end to end (acquire + read) | 3375.7 / 6452.3 / 7620.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4531.7 / 9156.1 / 11477.7.
Whole run (both reads of every picture, stability reads): CPU 226.8 s (9450 ms per picture), wall 151.6 s, peak memory of the process so far 674 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 1.0, true 0.0
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'SB', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read 'SB', true 'UTG'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308135; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 140 (97.22%) | 0 (0.00%) | 4 (2.78%) | - | - |
| stack | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.92 | - |
| bet | 126 | 117 (92.86%) | 6 (4.76%) | 3 (2.38%) | 0.81 | 0.78 |
| in hand | 105 | 97 (92.38%) | 4 (3.81%) | 4 (3.81%) | 0.79 | 0.75 |
| position | 126 | 118 (93.65%) | 4 (3.17%) | 4 (3.17%) | 0.83 | 0.83 |
| hero rank | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 1.00 | - |
| hero suit | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 1 (33.33%) | 1 (33.33%) | 1 (33.33%) | 0.89 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 649 (94.47%) | 15 (2.18%) | 23 (3.35%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.020 / 1.090 / 1.144 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.164 / 0.225 / 0.233 |
| residual | 0.063 / 0.073 / 0.073 |
| sharpness | 235.834 / 425.529 / 535.566 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 38 worse, 0 better, 649 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 1 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 36 | 0 | 0 | 0 | 0 | 2 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 981.6 / 1744.8 / 2296.5 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 24 |
| camera path: quality | 63.9 / 223.7 / 229.0 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 5.4 / 13.1 / 14.5 | 24 |
| reader: cards | 6.9 / 66.1 / 86.6 | 24 |
| reader: layout | 357.2 / 1136.3 / 1159.9 | 24 |
| reader: ocr | 1432.3 / 4138.0 / 4301.3 | 24 |
| read (whole, confirmations included) | 2057.3 / 4988.2 / 9219.0 | 24 |
| end to end (acquire + read) | 3391.3 / 6290.7 / 10499.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4102.8 / 7842.5 / 13408.6.
Whole run (both reads of every picture, stability reads): CPU 128.0 s (5333 ms per picture), wall 97.9 s, peak memory of the process so far 697 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 6.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 6.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 3', true '3'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'SB', true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'SB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308135; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 121 (84.03%) | 0 (0.00%) | 23 (15.97%) | - | - |
| stack | 144 | 115 (79.86%) | 0 (0.00%) | 29 (20.14%) | 0.92 | - |
| bet | 111 | 102 (91.89%) | 6 (5.41%) | 3 (2.70%) | 0.79 | 0.79 |
| in hand | 105 | 77 (73.33%) | 4 (3.81%) | 24 (22.86%) | 0.79 | 0.75 |
| position | 126 | 84 (66.67%) | 19 (15.08%) | 23 (18.25%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| acting seat | 19 | 16 (84.21%) | 1 (5.26%) | 2 (10.53%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 673 | 538 (79.94%) | 30 (4.46%) | 105 (15.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) |  |  |

Complete game states (every field correct): 5/24 (20.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.072 / 1.111 / 1.161 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.164 / 0.225 / 0.233 |
| residual | 0.063 / 0.073 / 0.073 |
| sharpness | 296.158 / 657.071 / 769.618 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 134 worse, 0 better, 538 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 134 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 715.8 / 1940.2 / 2311.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 66.5 / 221.1 / 293.1 | 24 |
| camera path: tone | 7.8 / 19.7 / 43.5 | 24 |
| camera path: warp | 4.5 / 16.1 / 16.7 | 24 |
| reader: cards | 6.2 / 56.2 / 117.7 | 24 |
| reader: layout | 539.7 / 1003.2 / 1213.4 | 24 |
| reader: ocr | 1744.4 / 3866.0 / 5138.6 | 24 |
| read (whole, confirmations included) | 2543.4 / 6243.1 / 8649.8 | 24 |
| end to end (acquire + read) | 3788.6 / 8017.4 / 9918.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4885.3 / 9970.3 / 12513.8.
Whole run (both reads of every picture, stability reads): CPU 143.8 s (5990 ms per picture), wall 104.4 s, peak memory of the process so far 727 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 1, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308135; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 121 (84.03%) | 0 (0.00%) | 23 (15.97%) | - | - |
| stack | 144 | 115 (79.86%) | 0 (0.00%) | 29 (20.14%) | 0.92 | - |
| bet | 111 | 102 (91.89%) | 6 (5.41%) | 3 (2.70%) | 0.79 | 0.79 |
| in hand | 105 | 77 (73.33%) | 4 (3.81%) | 24 (22.86%) | 0.79 | 0.75 |
| position | 126 | 84 (66.67%) | 19 (15.08%) | 23 (18.25%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| acting seat | 19 | 16 (84.21%) | 1 (5.26%) | 2 (10.53%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 673 | 538 (79.94%) | 30 (4.46%) | 105 (15.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) |  |  |

Complete game states (every field correct): 5/24 (20.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.072 / 1.111 / 1.161 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.164 / 0.225 / 0.233 |
| residual | 0.063 / 0.073 / 0.073 |
| sharpness | 296.158 / 657.071 / 769.618 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 134 worse, 0 better, 538 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 134 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 810.3 / 1886.6 / 2054.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 75.3 / 216.5 / 250.0 | 24 |
| camera path: tone | 7.1 / 25.2 / 25.8 | 24 |
| camera path: warp | 6.2 / 15.5 / 18.5 | 24 |
| reader: cards | 7.4 / 74.8 / 104.1 | 24 |
| reader: layout | 562.9 / 1470.3 / 1564.2 | 24 |
| reader: ocr | 1817.6 / 5000.8 / 5594.8 | 24 |
| read (whole, confirmations included) | 2972.0 / 7886.1 / 8495.8 | 24 |
| end to end (acquire + read) | 3892.5 / 8782.1 / 9900.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4830.1 / 10555.1 / 13420.3.
Whole run (both reads of every picture, stability reads): CPU 143.0 s (5959 ms per picture), wall 110.8 s, peak memory of the process so far 749 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 1, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308135; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 105 (72.92%) | 0 (0.00%) | 39 (27.08%) | - | - |
| stack | 144 | 79 (54.86%) | 3 (2.08%) | 62 (43.06%) | 0.92 | 0.84 |
| bet | 114 | 82 (71.93%) | 0 (0.00%) | 32 (28.07%) | 0.79 | - |
| in hand | 105 | 66 (62.86%) | 4 (3.81%) | 35 (33.33%) | 0.79 | 0.75 |
| position | 126 | 39 (30.95%) | 2 (1.59%) | 85 (67.46%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.85 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 675 | 405 (60.00%) | 9 (1.33%) | 261 (38.67%) |  |  |
| button (the button seat's position, counted above) | 21 | 7 (33.33%) | 0 (0.00%) | 14 (66.67%) |  |  |

Complete game states (every field correct): 1/24 (4.17%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 270 worse, 0 better, 405 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 65 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 87 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 270 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 844.8 / 1939.0 / 2314.2 | 24 |
| reader: cards | 4.3 / 262.8 / 464.4 | 24 |
| reader: layout | 260.0 / 441.9 / 449.8 | 24 |
| reader: ocr | 1238.7 / 2969.4 / 3018.7 | 24 |
| read (whole, confirmations included) | 1886.7 / 3851.5 / 5014.3 | 24 |
| end to end (acquire + read) | 3204.8 / 5008.6 / 5953.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4969.7 / 8677.0 / 10344.7.
Whole run (both reads of every picture, stability reads): CPU 135.8 s (5660 ms per picture), wall 83.0 s, peak memory of the process so far 749 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308135; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 121 (84.03%) | 0 (0.00%) | 23 (15.97%) | - | - |
| stack | 144 | 88 (61.11%) | 1 (0.69%) | 55 (38.19%) | 0.92 | 0.87 |
| bet | 114 | 90 (78.95%) | 8 (7.02%) | 16 (14.04%) | 0.78 | 0.75 |
| in hand | 105 | 77 (73.33%) | 8 (7.62%) | 20 (19.05%) | 0.78 | 0.75 |
| position | 126 | 40 (31.75%) | 1 (0.79%) | 85 (67.46%) | 0.83 | 0.83 |
| hero rank | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 1.00 | - |
| hero suit | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 1 (33.33%) | 1 (33.33%) | 1 (33.33%) | 0.81 | 0.85 |
| acting seat | 18 | 15 (83.33%) | 1 (5.56%) | 2 (11.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 675 | 449 (66.52%) | 20 (2.96%) | 206 (30.52%) |  |  |
| button (the button seat's position, counted above) | 21 | 7 (33.33%) | 0 (0.00%) | 14 (66.67%) |  |  |

Complete game states (every field correct): 1/24 (4.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.590 / 1.789 / 1.870 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.216 / 0.221 |
| residual | 0.156 / 0.163 / 0.163 |
| sharpness | 74.918 / 146.271 / 168.479 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 226 worse, 0 better, 449 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 86 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 0 | 1 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 224 | 0 | 0 | 0 | 0 | 2 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 821.5 / 1990.5 / 2009.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 79.0 / 95.9 / 118.1 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 4.4 / 11.3 / 12.0 | 24 |
| reader: cards | 4.6 / 44.7 / 51.1 | 24 |
| reader: layout | 358.3 / 561.6 / 571.8 | 24 |
| reader: ocr | 1289.5 / 2724.3 / 3054.4 | 24 |
| read (whole, confirmations included) | 1846.7 / 3685.6 / 3939.7 | 24 |
| end to end (acquire + read) | 2824.1 / 4529.6 / 4955.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4925.9 / 9653.5 / 9920.9.
Whole run (both reads of every picture, stability reads): CPU 135.5 s (5645 ms per picture), wall 74.9 s, peak memory of the process so far 928 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read 4, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 6.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 3', true '3'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308135; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 145 | 65 (44.83%) | 1 (0.69%) | 79 (54.48%) | - | - |
| stack | 144 | 18 (12.50%) | 1 (0.69%) | 125 (86.81%) | 0.91 | 0.85 |
| bet | 110 | 81 (73.64%) | 3 (2.73%) | 26 (23.64%) | 0.77 | 0.75 |
| in hand | 105 | 25 (23.81%) | 13 (12.38%) | 67 (63.81%) | 0.79 | 0.75 |
| position | 126 | 0 (0.00%) | 2 (1.59%) | 124 (98.41%) | - | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 8 (44.44%) | 0 (0.00%) | 10 (55.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 672 | 218 (32.44%) | 20 (2.98%) | 434 (64.58%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.716 / 1.905 / 2.016 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.216 / 0.221 |
| residual | 0.156 / 0.163 / 0.163 |
| sharpness | 552.614 / 660.823 / 692.707 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 453 worse, 0 better, 218 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 79 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 80 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 453 | 1 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 789.2 / 1549.3 / 1769.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 73.6 / 97.9 / 99.8 | 24 |
| camera path: tone | 6.4 / 8.1 / 8.4 | 24 |
| camera path: warp | 4.1 / 6.3 / 7.4 | 24 |
| reader: cards | 5.7 / 58.9 / 75.2 | 24 |
| reader: layout | 711.9 / 8849.8 / 9421.7 | 24 |
| reader: ocr | 1552.9 / 2891.7 / 2983.5 | 24 |
| read (whole, confirmations included) | 3072.5 / 11711.6 / 18121.6 | 24 |
| end to end (acquire + read) | 3839.7 / 12494.7 / 18915.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7822.9 / 28500.7 / 41149.6.
Whole run (both reads of every picture, stability reads): CPU 304.5 s (12687 ms per picture), wall 151.7 s, peak memory of the process so far 1023 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read '357.618,0011og', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308135; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 145 | 65 (44.83%) | 1 (0.69%) | 79 (54.48%) | - | - |
| stack | 144 | 18 (12.50%) | 1 (0.69%) | 125 (86.81%) | 0.91 | 0.85 |
| bet | 110 | 81 (73.64%) | 3 (2.73%) | 26 (23.64%) | 0.77 | 0.75 |
| in hand | 105 | 25 (23.81%) | 13 (12.38%) | 67 (63.81%) | 0.79 | 0.75 |
| position | 126 | 0 (0.00%) | 2 (1.59%) | 124 (98.41%) | - | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 8 (44.44%) | 0 (0.00%) | 10 (55.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 672 | 218 (32.44%) | 20 (2.98%) | 434 (64.58%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.716 / 1.905 / 2.016 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.171 / 0.216 / 0.221 |
| residual | 0.156 / 0.163 / 0.163 |
| sharpness | 552.614 / 660.823 / 692.707 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 453 worse, 0 better, 218 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 79 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 80 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 453 | 1 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 805.2 / 2020.1 / 2116.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 73.2 / 192.7 / 198.0 | 24 |
| camera path: tone | 6.8 / 24.8 / 27.3 | 24 |
| camera path: warp | 5.0 / 13.7 / 16.4 | 24 |
| reader: cards | 6.5 / 26.0 / 69.6 | 24 |
| reader: layout | 751.7 / 9013.5 / 9857.3 | 24 |
| reader: ocr | 1933.3 / 3710.9 / 4058.9 | 24 |
| read (whole, confirmations included) | 3312.4 / 13604.5 / 18704.5 | 24 |
| end to end (acquire + read) | 4870.5 / 14623.7 / 19507.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8308.8 / 30372.3 / 41746.1.
Whole run (both reads of every picture, stability reads): CPU 316.1 s (13170 ms per picture), wall 163.4 s, peak memory of the process so far 1023 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read '357.618,0011og', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308135; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 52 (36.11%) | 0 (0.00%) | 92 (63.89%) | - | - |
| stack | 144 | 26 (18.06%) | 0 (0.00%) | 118 (81.94%) | 0.92 | - |
| bet | 110 | 80 (72.73%) | 2 (1.82%) | 28 (25.45%) | 0.79 | 0.75 |
| in hand | 105 | 8 (7.62%) | 1 (0.95%) | 96 (91.43%) | 0.78 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| **all fields** | 671 | 175 (26.08%) | 3 (0.45%) | 493 (73.47%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.139 / 4.857 / 5.800 |
| glare | 0.258 / 0.726 / 0.734 |
| exposure | 0.429 / 0.762 / 0.769 |
| residual | 0.062 / 0.066 / 0.066 |
| sharpness | 72.133 / 194.915 / 213.745 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 496 worse, 0 better, 175 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 118 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 97 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 496 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 623.9 / 1170.0 / 1551.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 61.9 / 115.4 / 130.1 | 24 |
| camera path: tone | 6.1 / 14.9 / 21.9 | 24 |
| camera path: warp | 3.4 / 8.8 / 10.6 | 24 |
| reader: cards | 5.4 / 73.6 / 113.8 | 24 |
| reader: layout | 235.0 / 488.4 / 672.1 | 24 |
| reader: ocr | 750.6 / 1823.7 / 1883.0 | 24 |
| read (whole, confirmations included) | 1087.8 / 2014.2 / 2023.2 | 24 |
| end to end (acquire + read) | 1892.1 / 2751.9 / 3228.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3060.6 / 5355.5 / 6660.4.
Whole run (both reads of every picture, stability reads): CPU 83.9 s (3496 ms per picture), wall 49.8 s, peak memory of the process so far 1023 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '3'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '3'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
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

## Channel: camera:bad (camera_sim profile bad, rig seed 1308135; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 110 | 78 (70.91%) | 0 (0.00%) | 32 (29.09%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| **all fields** | 671 | 81 (12.07%) | 0 (0.00%) | 590 (87.93%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (blurred 12, glare 12). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.139 / 4.857 / 5.800 |
| glare | 0.258 / 0.726 / 0.734 |
| exposure | 0.429 / 0.762 / 0.769 |
| residual | 0.062 / 0.066 / 0.066 |
| sharpness | 72.133 / 194.915 / 213.745 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 687 | 687 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/24 (100.00%)

Paired, field by field against the read as drawn: 590 worse, 0 better, 81 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 590 | 0 | 0 | 0 | 0 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 643.4 / 1275.9 / 1483.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 67.0 / 131.7 / 194.0 | 24 |
| camera path: tone | 6.6 / 10.4 / 18.1 | 24 |
| camera path: warp | 3.6 / 5.9 / 7.4 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 660.9 / 1271.2 / 1378.0.
Whole run (both reads of every picture, stability reads): CPU 18.9 s (787 ms per picture), wall 18.8 s, peak memory of the process so far 1023 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1442 | 932 (64.63%) | 2 (0.14%) | 508 (35.23%) | - | - |
| stack | 1440 | 739 (51.32%) | 6 (0.42%) | 695 (48.26%) | 0.92 | 0.85 |
| bet | 1142 | 935 (81.87%) | 36 (3.15%) | 171 (14.97%) | 0.80 | 0.77 |
| in hand | 1050 | 548 (52.19%) | 58 (5.52%) | 444 (42.29%) | 0.79 | 0.75 |
| position | 1260 | 487 (38.65%) | 51 (4.05%) | 722 (57.30%) | 0.83 | 0.83 |
| hero rank | 60 | 45 (75.00%) | 0 (0.00%) | 15 (25.00%) | 1.00 | - |
| hero suit | 60 | 45 (75.00%) | 0 (0.00%) | 15 (25.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 10 (33.33%) | 2 (6.67%) | 18 (60.00%) | 0.86 | 0.85 |
| acting seat | 182 | 111 (60.99%) | 3 (1.65%) | 68 (37.36%) | - | - |
| to call | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.86 | - |
| hero to act | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.93 | - |
| **all fields** | 6756 | 3936 (58.26%) | 158 (2.34%) | 2662 (39.40%) |  |  |
| button (the button seat's position, counted above) | 210 | 94 (44.76%) | 0 (0.00%) | 116 (55.24%) |  |  |

Complete game states (every field correct): 44/240 (18.33%)
