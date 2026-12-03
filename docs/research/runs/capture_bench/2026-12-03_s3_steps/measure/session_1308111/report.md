# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: eight, compact, avatars
- hands per layout: 1
- seed: 1308111
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308111; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 161 (99.38%) | 0 (0.00%) | 1 (0.62%) | - | - |
| stack | 162 | 157 (96.91%) | 0 (0.00%) | 5 (3.09%) | 0.92 | - |
| bet | 144 | 136 (94.44%) | 8 (5.56%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 120 | 114 (95.00%) | 6 (5.00%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 144 | 132 (91.67%) | 6 (4.17%) | 6 (4.17%) | 0.83 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 9 (60.00%) | 2 (13.33%) | 4 (26.67%) | 0.86 | 0.85 |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 807 (93.73%) | 22 (2.56%) | 32 (3.72%) |  |  |
| button (the button seat's position, counted above) | 24 | 22 (91.67%) | 1 (4.17%) | 1 (4.17%) |  |  |

Complete game states (every field correct): 13/27 (48.15%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 46 worse, 0 better, 815 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 38 | 0 | 0 | 0 | 0 | 16 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 877.4 / 1496.0 / 1584.4 | 27 |
| reader: cards | 33.9 / 157.9 / 258.6 | 27 |
| reader: layout | 379.6 / 831.8 / 1140.2 | 27 |
| reader: ocr | 2016.3 / 3475.6 / 3698.8 | 27 |
| read (whole, confirmations included) | 2609.5 / 3906.6 / 4242.8 | 27 |
| end to end (acquire + read) | 3495.6 / 5117.4 / 5601.8 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4324.1 / 5944.8 / 6249.3.
Whole run (both reads of every picture, stability reads): CPU 228.0 s (8446 ms per picture), wall 168.3 s, peak memory of the process so far 676 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 7.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read 7.0, true 10.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 31.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read 29.0, true 31.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308111; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 149 (91.98%) | 0 (0.00%) | 13 (8.02%) | 0.92 | - |
| bet | 144 | 139 (96.53%) | 5 (3.47%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 120 | 115 (95.83%) | 3 (2.50%) | 2 (1.67%) | 0.78 | 0.78 |
| position | 144 | 114 (79.17%) | 18 (12.50%) | 12 (8.33%) | 0.83 | 0.83 |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 7 (46.67%) | 0 (0.00%) | 8 (53.33%) | 0.87 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 787 (91.41%) | 26 (3.02%) | 48 (5.57%) |  |  |
| button (the button seat's position, counted above) | 24 | 19 (79.17%) | 3 (12.50%) | 2 (8.33%) |  |  |

Complete game states (every field correct): 10/27 (37.04%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.091 / 1.208 / 1.219 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.236 / 0.236 |
| residual | 0.065 / 0.066 / 0.066 |
| sharpness | 240.720 / 476.776 / 479.390 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 66 worse, 0 better, 795 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 64 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 806.6 / 1767.1 / 2242.1 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 63.7 / 171.6 / 211.4 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 5.7 / 16.4 / 16.4 | 27 |
| reader: cards | 58.5 / 157.7 / 196.8 | 27 |
| reader: layout | 441.4 / 1050.4 / 1124.0 | 27 |
| reader: ocr | 2332.7 / 3645.7 / 3763.8 | 27 |
| read (whole, confirmations included) | 2793.8 / 4825.9 / 4856.0 | 27 |
| end to end (acquire + read) | 3826.2 / 5935.5 / 6915.9 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4654.7 / 6256.2 / 7290.1.
Whole run (both reads of every picture, stability reads): CPU 130.3 s (4826 ms per picture), wall 109.6 s, peak memory of the process so far 720 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 1
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 7.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 31.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 31.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 31.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308111; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 130 (80.25%) | 0 (0.00%) | 32 (19.75%) | - | - |
| stack | 162 | 114 (70.37%) | 2 (1.23%) | 46 (28.40%) | 0.91 | 0.92 |
| bet | 119 | 113 (94.96%) | 5 (4.20%) | 1 (0.84%) | 0.81 | 0.75 |
| in hand | 120 | 90 (75.00%) | 2 (1.67%) | 28 (23.33%) | 0.79 | 0.75 |
| position | 144 | 78 (54.17%) | 14 (9.72%) | 52 (36.11%) | 0.83 | 0.83 |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 2 (13.33%) | 0 (0.00%) | 13 (86.67%) | 0.85 | - |
| acting seat | 21 | 17 (80.95%) | 0 (0.00%) | 4 (19.05%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 836 | 627 (75.00%) | 23 (2.75%) | 186 (22.25%) |  |  |
| button (the button seat's position, counted above) | 24 | 15 (62.50%) | 1 (4.17%) | 8 (33.33%) |  |  |

Complete game states (every field correct): 5/27 (18.52%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.134 / 1.253 / 1.269 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.236 / 0.236 |
| residual | 0.065 / 0.066 / 0.066 |
| sharpness | 298.608 / 651.268 / 658.873 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 201 worse, 0 better, 635 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 66 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 199 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 983.3 / 1978.9 / 2248.8 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 82.5 / 222.0 / 230.1 | 27 |
| camera path: tone | 14.9 / 28.6 / 30.0 | 27 |
| camera path: warp | 9.8 / 17.2 / 19.9 | 27 |
| reader: cards | 70.6 / 158.7 / 206.8 | 27 |
| reader: layout | 567.1 / 1015.1 / 1067.5 | 27 |
| reader: ocr | 2055.9 / 3416.9 / 4075.6 | 27 |
| read (whole, confirmations included) | 2734.9 / 4256.4 / 4904.7 | 27 |
| end to end (acquire + read) | 3756.2 / 5319.3 / 5807.1 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4770.8 / 6333.7 / 6941.7.
Whole run (both reads of every picture, stability reads): CPU 130.8 s (4845 ms per picture), wall 107.8 s, peak memory of the process so far 720 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 7.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 31.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 31.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 31.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308111; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 130 (80.25%) | 0 (0.00%) | 32 (19.75%) | - | - |
| stack | 162 | 114 (70.37%) | 2 (1.23%) | 46 (28.40%) | 0.91 | 0.92 |
| bet | 119 | 113 (94.96%) | 5 (4.20%) | 1 (0.84%) | 0.81 | 0.75 |
| in hand | 120 | 90 (75.00%) | 2 (1.67%) | 28 (23.33%) | 0.79 | 0.75 |
| position | 144 | 78 (54.17%) | 14 (9.72%) | 52 (36.11%) | 0.83 | 0.83 |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 2 (13.33%) | 0 (0.00%) | 13 (86.67%) | 0.85 | - |
| acting seat | 21 | 17 (80.95%) | 0 (0.00%) | 4 (19.05%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 836 | 627 (75.00%) | 23 (2.75%) | 186 (22.25%) |  |  |
| button (the button seat's position, counted above) | 24 | 15 (62.50%) | 1 (4.17%) | 8 (33.33%) |  |  |

Complete game states (every field correct): 5/27 (18.52%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.134 / 1.253 / 1.269 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.236 / 0.236 |
| residual | 0.065 / 0.066 / 0.066 |
| sharpness | 298.608 / 651.268 / 658.873 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 201 worse, 0 better, 635 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 66 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 199 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1057.4 / 1990.9 / 2798.0 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 68.1 / 172.2 / 218.1 | 27 |
| camera path: tone | 9.4 / 32.0 / 37.4 | 27 |
| camera path: warp | 6.0 / 16.5 / 20.1 | 27 |
| reader: cards | 55.0 / 167.4 / 181.4 | 27 |
| reader: layout | 552.8 / 974.2 / 1072.1 | 27 |
| reader: ocr | 2153.3 / 3669.5 / 4287.6 | 27 |
| read (whole, confirmations included) | 2773.8 / 4296.4 / 4959.9 | 27 |
| end to end (acquire + read) | 3973.8 / 5392.6 / 6016.2 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4443.4 / 6927.7 / 7529.4.
Whole run (both reads of every picture, stability reads): CPU 129.4 s (4793 ms per picture), wall 107.6 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 7.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 7.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 31.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 31.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 31.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308111; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 132 (81.48%) | 0 (0.00%) | 30 (18.52%) | - | - |
| stack | 162 | 99 (61.11%) | 3 (1.85%) | 60 (37.04%) | 0.92 | 0.88 |
| bet | 141 | 95 (67.38%) | 23 (16.31%) | 23 (16.31%) | 0.82 | 0.76 |
| in hand | 120 | 69 (57.50%) | 21 (17.50%) | 30 (25.00%) | 0.78 | 0.76 |
| position | 144 | 50 (34.72%) | 8 (5.56%) | 86 (59.72%) | 0.83 | 0.83 |
| hero rank | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| hero suit | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 4 (26.67%) | 3 (20.00%) | 8 (53.33%) | 0.87 | 0.85 |
| acting seat | 21 | 16 (76.19%) | 0 (0.00%) | 5 (23.81%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 858 | 538 (62.70%) | 58 (6.76%) | 262 (30.54%) |  |  |
| button (the button seat's position, counted above) | 24 | 10 (41.67%) | 2 (8.33%) | 12 (50.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 312 worse, 0 better, 546 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 94 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| pot | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 300 | 0 | 0 | 0 | 0 | 20 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 884.9 / 1973.2 / 2406.6 | 27 |
| reader: cards | 221.4 / 672.1 / 680.1 | 27 |
| reader: layout | 299.6 / 494.6 / 931.4 | 27 |
| reader: ocr | 2171.9 / 3970.9 / 4333.7 | 27 |
| read (whole, confirmations included) | 2974.5 / 5205.1 / 6421.2 | 27 |
| end to end (acquire + read) | 4142.3 / 6241.4 / 7187.6 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5852.1 / 8828.2 / 12344.1.
Whole run (both reads of every picture, stability reads): CPU 167.6 s (6207 ms per picture), wall 117.6 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess J', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read 21.0, true 31.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308111; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 144 (88.89%) | 0 (0.00%) | 18 (11.11%) | - | - |
| stack | 162 | 102 (62.96%) | 0 (0.00%) | 60 (37.04%) | 0.92 | - |
| bet | 143 | 102 (71.33%) | 25 (17.48%) | 16 (11.19%) | 0.81 | 0.76 |
| in hand | 120 | 91 (75.83%) | 12 (10.00%) | 17 (14.17%) | 0.78 | 0.76 |
| position | 144 | 44 (30.56%) | 2 (1.39%) | 98 (68.06%) | 0.83 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 5 (33.33%) | 3 (20.00%) | 7 (46.67%) | 0.88 | 0.85 |
| acting seat | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 860 | 583 (67.79%) | 42 (4.88%) | 235 (27.33%) |  |  |
| button (the button seat's position, counted above) | 24 | 8 (33.33%) | 0 (0.00%) | 16 (66.67%) |  |  |

Complete game states (every field correct): 2/27 (7.41%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.653 / 2.050 / 2.066 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.189 / 0.243 / 0.245 |
| residual | 0.181 / 0.188 / 0.188 |
| sharpness | 87.493 / 195.504 / 198.829 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 269 worse, 0 better, 591 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 41 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 261 | 0 | 0 | 0 | 0 | 16 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 881.7 / 2032.9 / 2595.4 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 81.1 / 162.5 / 284.6 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 6.1 / 14.3 / 16.1 | 27 |
| reader: cards | 53.4 / 147.1 / 223.9 | 27 |
| reader: layout | 416.6 / 938.1 / 1079.5 | 27 |
| reader: ocr | 2369.7 / 4773.2 / 5135.1 | 27 |
| read (whole, confirmations included) | 2816.1 / 5516.1 / 6146.9 | 27 |
| end to end (acquire + read) | 4103.2 / 6307.9 / 7011.0 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5758.0 / 8202.4 / 8548.6.
Whole run (both reads of every picture, stability reads): CPU 157.7 s (5842 ms per picture), wall 119.4 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess J', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 9', true '5'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read 21.0, true 31.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308111; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 83 (51.23%) | 0 (0.00%) | 79 (48.77%) | - | - |
| stack | 162 | 48 (29.63%) | 1 (0.62%) | 113 (69.75%) | 0.91 | 0.92 |
| bet | 119 | 75 (63.03%) | 18 (15.13%) | 26 (21.85%) | 0.78 | 0.76 |
| in hand | 120 | 34 (28.33%) | 11 (9.17%) | 75 (62.50%) | 0.79 | 0.75 |
| position | 144 | 2 (1.39%) | 1 (0.69%) | 141 (97.92%) | 0.83 | 0.83 |
| hero rank | 30 | 19 (63.33%) | 4 (13.33%) | 7 (23.33%) | 1.00 | 1.00 |
| hero suit | 30 | 19 (63.33%) | 4 (13.33%) | 7 (23.33%) | 1.00 | 1.00 |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 1 (6.67%) | 14 (93.33%) | - | 0.85 |
| acting seat | 21 | 12 (57.14%) | 0 (0.00%) | 9 (42.86%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 836 | 325 (38.88%) | 40 (4.78%) | 471 (56.34%) |  |  |
| button (the button seat's position, counted above) | 24 | 1 (4.17%) | 0 (0.00%) | 23 (95.83%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.738 / 2.140 / 2.206 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.189 / 0.243 / 0.245 |
| residual | 0.181 / 0.188 / 0.188 |
| sharpness | 306.837 / 571.023 / 573.082 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 503 worse, 0 better, 333 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 79 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 114 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 86 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 142 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 4 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 497 | 0 | 0 | 0 | 0 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1319.7 / 2572.5 / 2862.9 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 97.4 / 307.5 / 334.8 | 27 |
| camera path: tone | 9.6 / 26.7 / 32.2 | 27 |
| camera path: warp | 6.8 / 19.9 / 21.1 | 27 |
| reader: cards | 59.5 / 203.0 / 237.2 | 27 |
| reader: layout | 1252.4 / 3667.7 / 3686.8 | 27 |
| reader: ocr | 2546.2 / 5311.5 / 5877.8 | 27 |
| read (whole, confirmations included) | 4421.6 / 7299.9 / 7471.1 | 27 |
| end to end (acquire + read) | 5866.9 / 8648.6 / 9020.7 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7252.1 / 9765.2 / 10919.7.
Whole run (both reads of every picture, stability reads): CPU 201.7 s (7469 ms per picture), wall 167.0 s, peak memory of the process so far 832 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read 0.0, true 1.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read 'Q', true '5'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read '5', true 'Q'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_2.png: read 'Q', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 4', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read 'h', true 's'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read 's', true 'h'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_2.png: read 'h', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read 21.0, true 31.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308111; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 83 (51.23%) | 0 (0.00%) | 79 (48.77%) | - | - |
| stack | 162 | 48 (29.63%) | 1 (0.62%) | 113 (69.75%) | 0.91 | 0.92 |
| bet | 119 | 75 (63.03%) | 18 (15.13%) | 26 (21.85%) | 0.78 | 0.76 |
| in hand | 120 | 34 (28.33%) | 11 (9.17%) | 75 (62.50%) | 0.79 | 0.75 |
| position | 144 | 2 (1.39%) | 1 (0.69%) | 141 (97.92%) | 0.83 | 0.83 |
| hero rank | 30 | 19 (63.33%) | 4 (13.33%) | 7 (23.33%) | 1.00 | 1.00 |
| hero suit | 30 | 19 (63.33%) | 4 (13.33%) | 7 (23.33%) | 1.00 | 1.00 |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 1 (6.67%) | 14 (93.33%) | - | 0.85 |
| acting seat | 21 | 12 (57.14%) | 0 (0.00%) | 9 (42.86%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 836 | 325 (38.88%) | 40 (4.78%) | 471 (56.34%) |  |  |
| button (the button seat's position, counted above) | 24 | 1 (4.17%) | 0 (0.00%) | 23 (95.83%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.738 / 2.140 / 2.206 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.189 / 0.243 / 0.245 |
| residual | 0.181 / 0.188 / 0.188 |
| sharpness | 306.837 / 571.023 / 573.082 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 503 worse, 0 better, 333 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 79 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 114 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 86 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 142 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 4 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 497 | 0 | 0 | 0 | 0 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1152.3 / 2140.1 / 2277.6 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 107.3 / 269.4 / 327.6 | 27 |
| camera path: tone | 10.8 / 35.6 / 46.3 | 27 |
| camera path: warp | 5.7 / 15.8 / 17.4 | 27 |
| reader: cards | 50.9 / 155.4 / 177.2 | 27 |
| reader: layout | 1250.2 / 3247.2 / 3376.3 | 27 |
| reader: ocr | 2124.2 / 5212.3 / 5466.2 | 27 |
| read (whole, confirmations included) | 4137.1 / 6620.1 / 6772.0 | 27 |
| end to end (acquire + read) | 5143.3 / 7934.3 / 8330.9 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7217.4 / 10115.5 / 10782.1.
Whole run (both reads of every picture, stability reads): CPU 200.7 s (7435 ms per picture), wall 150.6 s, peak memory of the process so far 973 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read 0.0, true 1.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read 'Q', true '5'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read '5', true 'Q'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_2.png: read 'Q', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 4', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read 'h', true 's'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read 's', true 'h'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_2.png: read 'h', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read 21.0, true 31.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308111; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 37 (22.84%) | 0 (0.00%) | 125 (77.16%) | - | - |
| stack | 162 | 10 (6.17%) | 1 (0.62%) | 151 (93.21%) | 0.92 | 0.92 |
| bet | 119 | 69 (57.98%) | 0 (0.00%) | 50 (42.02%) | - | - |
| in hand | 120 | 1 (0.83%) | 0 (0.00%) | 119 (99.17%) | 0.75 | - |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 30 | 6 (20.00%) | 0 (0.00%) | 24 (80.00%) | 1.00 | - |
| hero suit | 30 | 6 (20.00%) | 0 (0.00%) | 24 (80.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 836 | 156 (18.66%) | 1 (0.12%) | 679 (81.22%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.878 / 7.134 / 7.368 |
| glare | 0.000 / 0.775 / 0.787 |
| exposure | 0.170 / 0.790 / 0.796 |
| residual | 0.069 / 0.071 / 0.071 |
| sharpness | 64.059 / 172.317 / 243.555 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 672 worse, 0 better, 164 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 125 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 152 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 119 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 18 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 18 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 668 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 979.2 / 2022.0 / 2436.7 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 112.8 / 198.2 / 208.8 | 27 |
| camera path: tone | 13.4 / 31.9 / 33.7 | 27 |
| camera path: warp | 8.9 / 15.8 / 25.1 | 27 |
| reader: cards | 31.6 / 331.3 / 706.7 | 27 |
| reader: layout | 399.1 / 999.2 / 1314.5 | 27 |
| reader: ocr | 1241.3 / 2000.5 / 2762.0 | 27 |
| read (whole, confirmations included) | 1868.3 / 2994.2 / 3481.4 | 27 |
| end to end (acquire + read) | 3000.2 / 4176.6 / 4605.5 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3129.2 / 4895.6 / 5216.7.
Whole run (both reads of every picture, stability reads): CPU 92.3 s (3419 ms per picture), wall 86.1 s, peak memory of the process so far 973 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'Q'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'Q'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 6', true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess J', true 'Q'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 31.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 20.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 20.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 20.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308111; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| stack | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| bet | 119 | 69 (57.98%) | 0 (0.00%) | 50 (42.02%) | - | - |
| in hand | 120 | 0 (0.00%) | 0 (0.00%) | 120 (100.00%) | - | - |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| hero suit | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 836 | 96 (11.48%) | 0 (0.00%) | 740 (88.52%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Pictures refused by the channel: 27/27 (blurred 21, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.878 / 7.134 / 7.368 |
| glare | 0.000 / 0.775 / 0.787 |
| exposure | 0.170 / 0.790 / 0.796 |
| residual | 0.069 / 0.071 / 0.071 |
| sharpness | 64.059 / 172.317 / 243.555 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 861 | 853 (99.07%) | 0 (0.00%) | 8 (0.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/27 (92.59%)

Paired, field by field against the read as drawn: 732 worse, 0 better, 104 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 120 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 26 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 26 | 0 | 0 | 0 | 4 | 0 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 732 | 0 | 0 | 0 | 8 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1133.8 / 2135.8 / 2795.1 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 105.9 / 190.9 / 305.1 | 27 |
| camera path: tone | 14.1 / 28.0 / 35.7 | 27 |
| camera path: warp | 7.4 / 17.2 / 19.8 | 27 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 562.2 / 1162.8 / 1267.9.
Whole run (both reads of every picture, stability reads): CPU 17.9 s (664 ms per picture), wall 33.4 s, peak memory of the process so far 973 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1620 | 1060 (65.43%) | 0 (0.00%) | 560 (34.57%) | - | - |
| stack | 1620 | 841 (51.91%) | 10 (0.62%) | 769 (47.47%) | 0.92 | 0.91 |
| bet | 1286 | 986 (76.67%) | 107 (8.32%) | 193 (15.01%) | 0.81 | 0.76 |
| in hand | 1200 | 638 (53.17%) | 68 (5.67%) | 494 (41.17%) | 0.78 | 0.76 |
| position | 1440 | 500 (34.72%) | 64 (4.44%) | 876 (60.83%) | 0.83 | 0.83 |
| hero rank | 300 | 183 (61.00%) | 8 (2.67%) | 109 (36.33%) | 1.00 | 1.00 |
| hero suit | 300 | 183 (61.00%) | 8 (2.67%) | 109 (36.33%) | 1.00 | 1.00 |
| board count | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 150 | 29 (19.33%) | 10 (6.67%) | 111 (74.00%) | 0.87 | 0.85 |
| acting seat | 210 | 133 (63.33%) | 0 (0.00%) | 77 (36.67%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.84 | - |
| hero to act | 150 | 144 (96.00%) | 0 (0.00%) | 6 (4.00%) | 0.93 | - |
| **all fields** | 8456 | 4871 (57.60%) | 275 (3.25%) | 3310 (39.14%) |  |  |
| button (the button seat's position, counted above) | 240 | 91 (37.92%) | 8 (3.33%) | 141 (58.75%) |  |  |

Complete game states (every field correct): 35/270 (12.96%)
