# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wireframe, tags, portrait
- hands per layout: 1
- seed: 1308125
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308125; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | - | - |
| stack | 144 | 136 (94.44%) | 0 (0.00%) | 8 (5.56%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 2 (1.59%) | 4 (3.17%) | 0.79 | 0.80 |
| in hand | 105 | 86 (81.90%) | 10 (9.52%) | 9 (8.57%) | 0.79 | 0.75 |
| position | 126 | 123 (97.62%) | 2 (1.59%) | 1 (0.79%) | 0.83 | 0.83 |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 750 | 697 (92.93%) | 14 (1.87%) | 39 (5.20%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 41 worse, 0 better, 709 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 41 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 847.9 / 2214.7 / 2733.1 | 24 |
| reader: cards | 40.1 / 265.9 / 365.2 | 24 |
| reader: layout | 545.4 / 912.8 / 980.9 | 24 |
| reader: ocr | 2914.0 / 5569.4 / 6651.7 | 24 |
| read (whole, confirmations included) | 3638.2 / 6358.7 / 7243.6 | 24 |
| end to end (acquire + read) | 4716.4 / 7864.3 / 8254.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5478.8 / 10380.5 / 10854.1.
Whole run (both reads of every picture, stability reads): CPU 259.3 s (10805 ms per picture), wall 187.8 s, peak memory of the process so far 749 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 4', true '6'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 11.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308125; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | - | - |
| stack | 144 | 138 (95.83%) | 0 (0.00%) | 6 (4.17%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 1 (0.79%) | 5 (3.97%) | 0.79 | 0.85 |
| in hand | 105 | 101 (96.19%) | 4 (3.81%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 15 (62.50%) | 2 (8.33%) | 7 (29.17%) | 1.00 | 1.00 |
| hero suit | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 713 (95.07%) | 7 (0.93%) | 30 (4.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.021 / 1.342 / 1.350 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.190 / 0.191 |
| residual | 0.065 / 0.068 / 0.068 |
| sharpness | 277.587 / 471.960 / 487.052 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 25 worse, 0 better, 725 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 23 | 0 | 0 | 0 | 0 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1106.7 / 2125.3 / 2402.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 134.6 / 259.1 / 291.0 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 9.4 / 17.5 / 18.7 | 24 |
| reader: cards | 41.3 / 107.1 / 120.2 | 24 |
| reader: layout | 445.9 / 1216.7 / 1270.7 | 24 |
| reader: ocr | 2404.6 / 5382.7 / 6116.3 | 24 |
| read (whole, confirmations included) | 2819.3 / 6509.1 / 11509.9 | 24 |
| end to end (acquire + read) | 4090.0 / 8022.7 / 12808.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5024.9 / 9540.2 / 17669.3.
Whole run (both reads of every picture, stability reads): CPU 149.6 s (6234 ms per picture), wall 118.1 s, peak memory of the process so far 749 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-nominal_geom/hero_rank_capture_0.png: read 'K', true '6'
- hero rank | capture: examples/camera_phone-nominal_geom/hero_rank_capture_1.png: read 'K', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 11.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308125; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | - | - |
| stack | 144 | 131 (90.97%) | 0 (0.00%) | 13 (9.03%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 2 (1.59%) | 4 (3.17%) | 0.80 | 0.80 |
| in hand | 105 | 92 (87.62%) | 9 (8.57%) | 4 (3.81%) | 0.79 | 0.75 |
| position | 126 | 114 (90.48%) | 8 (6.35%) | 4 (3.17%) | 0.83 | 0.83 |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 8 (66.67%) | 1 (8.33%) | 3 (25.00%) | 0.89 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 685 (91.33%) | 20 (2.67%) | 45 (6.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.057 / 1.434 / 1.473 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.190 / 0.191 |
| residual | 0.065 / 0.068 / 0.068 |
| sharpness | 341.110 / 526.006 / 548.016 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 53 worse, 0 better, 697 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 53 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1179.0 / 2175.7 / 2730.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 75.3 / 322.0 / 335.5 | 24 |
| camera path: tone | 8.3 / 25.7 / 32.1 | 24 |
| camera path: warp | 5.9 / 23.5 / 27.6 | 24 |
| reader: cards | 35.2 / 101.7 / 184.4 | 24 |
| reader: layout | 517.2 / 1228.4 / 1279.7 | 24 |
| reader: ocr | 2722.2 / 6031.5 / 7057.5 | 24 |
| read (whole, confirmations included) | 3379.3 / 7644.6 / 8875.3 | 24 |
| end to end (acquire + read) | 4458.6 / 8431.0 / 10015.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5418.4 / 11744.1 / 13288.7.
Whole run (both reads of every picture, stability reads): CPU 161.2 s (6718 ms per picture), wall 130.3 s, peak memory of the process so far 767 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 1.0
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 4', true '6'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 11.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308125; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | - | - |
| stack | 144 | 131 (90.97%) | 0 (0.00%) | 13 (9.03%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 2 (1.59%) | 4 (3.17%) | 0.80 | 0.80 |
| in hand | 105 | 92 (87.62%) | 9 (8.57%) | 4 (3.81%) | 0.79 | 0.75 |
| position | 126 | 114 (90.48%) | 8 (6.35%) | 4 (3.17%) | 0.83 | 0.83 |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 8 (66.67%) | 1 (8.33%) | 3 (25.00%) | 0.89 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 685 (91.33%) | 20 (2.67%) | 45 (6.00%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.057 / 1.434 / 1.473 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.190 / 0.191 |
| residual | 0.065 / 0.068 / 0.068 |
| sharpness | 341.110 / 526.006 / 548.016 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 53 worse, 0 better, 697 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 53 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1238.5 / 2330.2 / 2944.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 123.5 / 217.5 / 239.0 | 24 |
| camera path: tone | 12.6 / 30.2 / 36.5 | 24 |
| camera path: warp | 6.7 / 16.7 / 21.2 | 24 |
| reader: cards | 23.6 / 101.3 / 121.4 | 24 |
| reader: layout | 616.3 / 1124.8 / 1292.0 | 24 |
| reader: ocr | 2676.8 / 5697.1 / 6374.3 | 24 |
| read (whole, confirmations included) | 3374.2 / 7249.8 / 8010.7 | 24 |
| end to end (acquire + read) | 4510.1 / 8511.2 / 9722.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5390.4 / 10822.9 / 12650.7.
Whole run (both reads of every picture, stability reads): CPU 156.1 s (6503 ms per picture), wall 124.1 s, peak memory of the process so far 767 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 1.0
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 4', true '6'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 11.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308125; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 108 (75.00%) | 0 (0.00%) | 36 (25.00%) | - | - |
| stack | 144 | 91 (63.19%) | 0 (0.00%) | 53 (36.81%) | 0.92 | - |
| bet | 126 | 98 (77.78%) | 7 (5.56%) | 21 (16.67%) | 0.79 | 0.77 |
| in hand | 105 | 67 (63.81%) | 5 (4.76%) | 33 (31.43%) | 0.79 | 0.75 |
| position | 126 | 72 (57.14%) | 0 (0.00%) | 54 (42.86%) | 0.83 | - |
| hero rank | 24 | 14 (58.33%) | 2 (8.33%) | 8 (33.33%) | 1.00 | 1.00 |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 0.87 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 750 | 513 (68.40%) | 14 (1.87%) | 223 (29.73%) |  |  |
| button (the button seat's position, counted above) | 21 | 12 (57.14%) | 0 (0.00%) | 9 (42.86%) |  |  |

Complete game states (every field correct): 3/24 (12.50%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 225 worse, 0 better, 525 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 225 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1171.0 / 1780.4 / 3117.8 | 24 |
| reader: cards | 17.6 / 601.5 / 692.2 | 24 |
| reader: layout | 251.1 / 629.3 / 801.0 | 24 |
| reader: ocr | 2486.2 / 4741.6 / 5824.0 | 24 |
| read (whole, confirmations included) | 2791.8 / 5477.5 / 6161.0 | 24 |
| end to end (acquire + read) | 4257.6 / 6699.6 / 7709.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5844.3 / 8958.8 / 10930.5.
Whole run (both reads of every picture, stability reads): CPU 154.5 s (6436 ms per picture), wall 112.8 s, peak memory of the process so far 767 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read 'K', true '6'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read '6', true 'K'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_2.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 4', true '6'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308125; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 104 (72.22%) | 0 (0.00%) | 40 (27.78%) | - | - |
| stack | 144 | 95 (65.97%) | 0 (0.00%) | 49 (34.03%) | 0.92 | - |
| bet | 126 | 108 (85.71%) | 1 (0.79%) | 17 (13.49%) | 0.81 | 0.75 |
| in hand | 105 | 61 (58.10%) | 8 (7.62%) | 36 (34.29%) | 0.79 | 0.75 |
| position | 126 | 54 (42.86%) | 0 (0.00%) | 72 (57.14%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 0.89 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 750 | 505 (67.33%) | 9 (1.20%) | 236 (31.47%) |  |  |
| button (the button seat's position, counted above) | 21 | 9 (42.86%) | 0 (0.00%) | 12 (57.14%) |  |  |

Complete game states (every field correct): 4/24 (16.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.611 / 2.195 / 2.272 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.200 / 0.209 / 0.210 |
| residual | 0.174 / 0.175 / 0.175 |
| sharpness | 107.359 / 191.839 / 210.784 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 233 worse, 0 better, 517 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 72 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 233 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1006.2 / 2186.9 / 3174.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 84.3 / 371.5 / 394.5 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 6.4 / 12.3 / 13.3 | 24 |
| reader: cards | 61.0 / 237.0 / 505.2 | 24 |
| reader: layout | 336.2 / 838.7 / 993.8 | 24 |
| reader: ocr | 2115.3 / 3343.4 / 4001.8 | 24 |
| read (whole, confirmations included) | 2437.8 / 4036.3 / 4503.5 | 24 |
| end to end (acquire + read) | 3618.1 / 6182.1 / 6394.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5327.8 / 7840.9 / 7953.9.
Whole run (both reads of every picture, stability reads): CPU 132.1 s (5504 ms per picture), wall 97.5 s, peak memory of the process so far 767 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 8.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 4', true '6'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 192.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 192.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308125; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 94 (65.28%) | 0 (0.00%) | 50 (34.72%) | - | - |
| stack | 144 | 82 (56.94%) | 0 (0.00%) | 62 (43.06%) | 0.92 | - |
| bet | 126 | 98 (77.78%) | 3 (2.38%) | 25 (19.84%) | 0.79 | 0.75 |
| in hand | 105 | 53 (50.48%) | 5 (4.76%) | 47 (44.76%) | 0.79 | 0.75 |
| position | 126 | 14 (11.11%) | 6 (4.76%) | 106 (84.13%) | 0.83 | 0.83 |
| hero rank | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 7 (58.33%) | 1 (8.33%) | 4 (33.33%) | 0.87 | 0.85 |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 750 | 419 (55.87%) | 15 (2.00%) | 316 (42.13%) |  |  |
| button (the button seat's position, counted above) | 21 | 4 (19.05%) | 0 (0.00%) | 17 (80.95%) |  |  |

Complete game states (every field correct): 1/24 (4.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.723 / 2.374 / 2.441 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.200 / 0.209 / 0.210 |
| residual | 0.174 / 0.175 / 0.175 |
| sharpness | 237.808 / 347.513 / 383.782 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 319 worse, 0 better, 431 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 112 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 317 | 0 | 0 | 0 | 2 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1254.0 / 2423.2 / 2601.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 115.9 / 503.6 / 517.3 | 24 |
| camera path: tone | 8.8 / 29.8 / 37.2 | 24 |
| camera path: warp | 6.5 / 17.3 / 19.2 | 24 |
| reader: cards | 42.5 / 207.2 / 339.4 | 24 |
| reader: layout | 683.6 / 1301.0 / 1503.4 | 24 |
| reader: ocr | 1975.9 / 3529.2 / 3612.0 | 24 |
| read (whole, confirmations included) | 3038.0 / 5040.3 / 5213.1 | 24 |
| end to end (acquire + read) | 4441.1 / 5970.9 / 6590.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5450.8 / 7554.7 / 8237.5.
Whole run (both reads of every picture, stability reads): CPU 138.5 s (5771 ms per picture), wall 111.3 s, peak memory of the process so far 767 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess K', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read 1.0, true 11.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308125; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 94 (65.28%) | 0 (0.00%) | 50 (34.72%) | - | - |
| stack | 144 | 82 (56.94%) | 0 (0.00%) | 62 (43.06%) | 0.92 | - |
| bet | 126 | 98 (77.78%) | 3 (2.38%) | 25 (19.84%) | 0.79 | 0.75 |
| in hand | 105 | 53 (50.48%) | 5 (4.76%) | 47 (44.76%) | 0.79 | 0.75 |
| position | 126 | 14 (11.11%) | 6 (4.76%) | 106 (84.13%) | 0.83 | 0.83 |
| hero rank | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 7 (58.33%) | 1 (8.33%) | 4 (33.33%) | 0.87 | 0.85 |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 750 | 419 (55.87%) | 15 (2.00%) | 316 (42.13%) |  |  |
| button (the button seat's position, counted above) | 21 | 4 (19.05%) | 0 (0.00%) | 17 (80.95%) |  |  |

Complete game states (every field correct): 1/24 (4.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.723 / 2.374 / 2.441 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.200 / 0.209 / 0.210 |
| residual | 0.174 / 0.175 / 0.175 |
| sharpness | 237.808 / 347.513 / 383.782 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 319 worse, 0 better, 431 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 112 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 317 | 0 | 0 | 0 | 2 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1603.3 / 3335.8 / 3757.0 | 24 |
| camera path: capture | 0.0 / 0.0 / 3.1 | 24 |
| camera path: quality | 189.6 / 486.5 / 552.0 | 24 |
| camera path: tone | 12.0 / 31.2 / 33.0 | 24 |
| camera path: warp | 9.3 / 19.2 / 20.5 | 24 |
| reader: cards | 64.0 / 164.8 / 280.5 | 24 |
| reader: layout | 702.5 / 1412.5 / 1828.3 | 24 |
| reader: ocr | 1923.8 / 3490.3 / 3664.2 | 24 |
| read (whole, confirmations included) | 3198.9 / 4518.7 / 4719.2 | 24 |
| end to end (acquire + read) | 4949.7 / 6619.8 / 6748.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5462.0 / 7251.6 / 8527.6.
Whole run (both reads of every picture, stability reads): CPU 138.4 s (5767 ms per picture), wall 120.5 s, peak memory of the process so far 767 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true 'K'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess K', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read 1.0, true 11.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 198.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308125; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 38 (26.39%) | 0 (0.00%) | 106 (73.61%) | - | - |
| stack | 144 | 16 (11.11%) | 0 (0.00%) | 128 (88.89%) | 0.92 | - |
| bet | 126 | 83 (65.87%) | 1 (0.79%) | 42 (33.33%) | 0.79 | 0.75 |
| in hand | 105 | 6 (5.71%) | 2 (1.90%) | 97 (92.38%) | 0.79 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| hero suit | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 0 (0.00%) | 1 (8.33%) | 11 (91.67%) | - | 0.81 |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.83 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| **all fields** | 750 | 169 (22.53%) | 4 (0.53%) | 577 (76.93%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.589 / 6.063 / 6.468 |
| glare | 0.325 / 0.826 / 0.832 |
| exposure | 0.440 / 0.809 / 0.809 |
| residual | 0.066 / 0.070 / 0.070 |
| sharpness | 58.430 / 92.594 / 99.289 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 569 worse, 0 better, 181 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 128 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 43 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 99 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 18 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 18 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 569 | 0 | 0 | 0 | 12 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1269.3 / 2930.5 / 3290.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 3.1 | 24 |
| camera path: quality | 128.2 / 471.9 / 509.5 | 24 |
| camera path: tone | 12.8 / 31.1 / 37.5 | 24 |
| camera path: warp | 8.8 / 18.9 / 27.3 | 24 |
| reader: cards | 9.8 / 164.5 / 194.7 | 24 |
| reader: layout | 266.4 / 530.1 / 971.1 | 24 |
| reader: ocr | 1455.9 / 2703.3 / 4616.5 | 24 |
| read (whole, confirmations included) | 1637.5 / 3743.9 / 5051.6 | 24 |
| end to end (acquire + read) | 3089.2 / 5811.2 / 6707.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3567.1 / 5308.3 / 7582.2.
Whole run (both reads of every picture, stability reads): CPU 96.6 s (4027 ms per picture), wall 85.9 s, peak memory of the process so far 888 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '6'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'h'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 11.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 8.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308125; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 78 (61.90%) | 0 (0.00%) | 48 (38.10%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| hero suit | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | - | - |
| **all fields** | 750 | 99 (13.20%) | 0 (0.00%) | 651 (86.80%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (glare 12, blurred 12). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.589 / 6.063 / 6.468 |
| glare | 0.325 / 0.826 / 0.832 |
| exposure | 0.440 / 0.809 / 0.809 |
| residual | 0.066 / 0.070 / 0.070 |
| sharpness | 58.430 / 92.594 / 99.289 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 750 | 738 (98.40%) | 0 (0.00%) | 12 (1.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 639 worse, 0 better, 111 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 18 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 18 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 639 | 0 | 0 | 0 | 12 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1243.9 / 2102.2 / 3016.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 173.2 / 327.7 / 533.8 | 24 |
| camera path: tone | 13.6 / 41.1 / 62.7 | 24 |
| camera path: warp | 8.5 / 24.3 / 29.2 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 695.6 / 1415.6 / 1617.2.
Whole run (both reads of every picture, stability reads): CPU 20.7 s (862 ms per picture), wall 33.8 s, peak memory of the process so far 888 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 1002 (69.58%) | 0 (0.00%) | 438 (30.42%) | - | - |
| stack | 1440 | 902 (62.64%) | 0 (0.00%) | 538 (37.36%) | 0.92 | - |
| bet | 1260 | 1043 (82.78%) | 22 (1.75%) | 195 (15.48%) | 0.80 | 0.78 |
| in hand | 1050 | 611 (58.19%) | 57 (5.43%) | 382 (36.38%) | 0.79 | 0.75 |
| position | 1260 | 631 (50.08%) | 30 (2.38%) | 599 (47.54%) | 0.83 | 0.83 |
| hero rank | 240 | 133 (55.42%) | 4 (1.67%) | 103 (42.92%) | 1.00 | 1.00 |
| hero suit | 240 | 137 (57.08%) | 0 (0.00%) | 103 (42.92%) | 1.00 | - |
| board count | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 120 | 62 (51.67%) | 5 (4.17%) | 53 (44.17%) | 0.88 | 0.84 |
| acting seat | 180 | 120 (66.67%) | 0 (0.00%) | 60 (33.33%) | - | - |
| to call | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 0.89 | - |
| hero to act | 120 | 117 (97.50%) | 0 (0.00%) | 3 (2.50%) | 0.93 | - |
| **all fields** | 7500 | 4904 (65.39%) | 118 (1.57%) | 2478 (33.04%) |  |  |
| button (the button seat's position, counted above) | 210 | 113 (53.81%) | 0 (0.00%) | 97 (46.19%) |  |  |

Complete game states (every field correct): 62/240 (25.83%)
