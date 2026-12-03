# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: avatars, eight, compact
- hands per layout: 1
- seed: 1308107
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308107; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | - | - |
| stack | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.92 | - |
| bet | 126 | 115 (91.27%) | 5 (3.97%) | 6 (4.76%) | 0.81 | 0.75 |
| in hand | 105 | 86 (81.90%) | 4 (3.81%) | 15 (14.29%) | 0.78 | 0.75 |
| position | 126 | 123 (97.62%) | 2 (1.59%) | 1 (0.79%) | 0.83 | 0.83 |
| hero rank | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| hero suit | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 12 (57.14%) | 2 (9.52%) | 7 (33.33%) | 0.86 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 754 (93.09%) | 13 (1.60%) | 43 (5.31%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 28 worse, 0 better, 782 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 4 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 26 | 0 | 0 | 0 | 0 | 12 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 775.3 / 1498.5 / 2025.3 | 24 |
| reader: cards | 60.2 / 138.4 / 169.7 | 24 |
| reader: layout | 396.0 / 1146.2 / 1264.8 | 24 |
| reader: ocr | 1599.4 / 3003.2 / 3462.8 | 24 |
| read (whole, confirmations included) | 2014.1 / 4532.5 / 4959.9 | 24 |
| end to end (acquire + read) | 3012.0 / 5345.9 / 5989.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4200.5 / 6143.1 / 7914.3.
Whole run (both reads of every picture, stability reads): CPU 202.9 s (8452 ms per picture), wall 138.3 s, peak memory of the process so far 691 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308107; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 141 (97.92%) | 0 (0.00%) | 3 (2.08%) | - | - |
| stack | 144 | 141 (97.92%) | 0 (0.00%) | 3 (2.08%) | 0.92 | - |
| bet | 125 | 122 (97.60%) | 3 (2.40%) | 0 (0.00%) | 0.81 | 0.75 |
| in hand | 105 | 87 (82.86%) | 1 (0.95%) | 17 (16.19%) | 0.78 | 0.75 |
| position | 126 | 120 (95.24%) | 4 (3.17%) | 2 (1.59%) | 0.83 | 0.83 |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 16 (76.19%) | 1 (4.76%) | 4 (19.05%) | 0.84 | 0.85 |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 809 | 762 (94.19%) | 9 (1.11%) | 38 (4.70%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.021 / 1.110 / 1.159 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.138 / 0.201 / 0.203 |
| residual | 0.062 / 0.067 / 0.067 |
| sharpness | 288.016 / 506.769 / 545.296 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 21 worse, 2 better, 786 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 3 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 21 | 0 | 0 | 0 | 0 | 8 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 600.7 / 1677.7 / 1845.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 62.2 / 135.9 / 158.1 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 4.5 / 9.2 / 11.6 | 24 |
| reader: cards | 83.7 / 142.1 / 163.8 | 24 |
| reader: layout | 375.2 / 943.8 / 1209.8 | 24 |
| reader: ocr | 1333.1 / 3392.4 / 3602.1 | 24 |
| read (whole, confirmations included) | 1749.3 / 4448.0 / 4947.0 | 24 |
| end to end (acquire + read) | 2352.9 / 5239.8 / 5598.1 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4044.1 / 6613.5 / 6879.3.
Whole run (both reads of every picture, stability reads): CPU 105.9 s (4414 ms per picture), wall 72.1 s, peak memory of the process so far 717 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 3
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 8.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read 5.0, true 8.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308107; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 123 (85.42%) | 0 (0.00%) | 21 (14.58%) | - | - |
| stack | 144 | 121 (84.03%) | 0 (0.00%) | 23 (15.97%) | 0.92 | - |
| bet | 114 | 111 (97.37%) | 1 (0.88%) | 2 (1.75%) | 0.79 | 0.75 |
| in hand | 105 | 72 (68.57%) | 1 (0.95%) | 32 (30.48%) | 0.78 | 0.75 |
| position | 126 | 96 (76.19%) | 12 (9.52%) | 18 (14.29%) | 0.83 | 0.83 |
| hero rank | 42 | 35 (83.33%) | 0 (0.00%) | 7 (16.67%) | 1.00 | - |
| hero suit | 42 | 35 (83.33%) | 0 (0.00%) | 7 (16.67%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 11 (52.38%) | 1 (4.76%) | 9 (42.86%) | 0.85 | 0.85 |
| acting seat | 19 | 17 (89.47%) | 1 (5.26%) | 1 (5.26%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.92 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 799 | 662 (82.85%) | 16 (2.00%) | 121 (15.14%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 6/24 (25.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.060 / 1.136 / 1.166 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.138 / 0.201 / 0.203 |
| residual | 0.062 / 0.067 / 0.067 |
| sharpness | 390.691 / 790.513 / 832.829 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 110 worse, 2 better, 686 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 18 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 104 | 0 | 0 | 0 | 0 | 14 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 896.8 / 1746.5 / 1850.0 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 62.5 / 196.0 / 207.7 | 24 |
| camera path: tone | 7.9 / 32.5 / 35.2 | 24 |
| camera path: warp | 6.3 / 14.0 / 15.2 | 24 |
| reader: cards | 89.9 / 141.8 / 145.5 | 24 |
| reader: layout | 479.5 / 1027.7 / 1139.7 | 24 |
| reader: ocr | 1586.6 / 2771.3 / 3133.3 | 24 |
| read (whole, confirmations included) | 2223.9 / 3898.3 / 4078.6 | 24 |
| end to end (acquire + read) | 3230.3 / 4589.4 / 4641.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4256.1 / 5881.9 / 6136.9.
Whole run (both reads of every picture, stability reads): CPU 107.9 s (4494 ms per picture), wall 84.2 s, peak memory of the process so far 719 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess J', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-nominal_tone/to_call_capture_0.png: read None, true 2.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308107; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 123 (85.42%) | 0 (0.00%) | 21 (14.58%) | - | - |
| stack | 144 | 121 (84.03%) | 0 (0.00%) | 23 (15.97%) | 0.92 | - |
| bet | 114 | 111 (97.37%) | 1 (0.88%) | 2 (1.75%) | 0.79 | 0.75 |
| in hand | 105 | 72 (68.57%) | 1 (0.95%) | 32 (30.48%) | 0.78 | 0.75 |
| position | 126 | 96 (76.19%) | 12 (9.52%) | 18 (14.29%) | 0.83 | 0.83 |
| hero rank | 42 | 35 (83.33%) | 0 (0.00%) | 7 (16.67%) | 1.00 | - |
| hero suit | 42 | 35 (83.33%) | 0 (0.00%) | 7 (16.67%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 11 (52.38%) | 1 (4.76%) | 9 (42.86%) | 0.85 | 0.85 |
| acting seat | 19 | 17 (89.47%) | 1 (5.26%) | 1 (5.26%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.92 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 799 | 662 (82.85%) | 16 (2.00%) | 121 (15.14%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 6/24 (25.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.060 / 1.136 / 1.166 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.138 / 0.201 / 0.203 |
| residual | 0.062 / 0.067 / 0.067 |
| sharpness | 390.691 / 790.513 / 832.829 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 110 worse, 2 better, 686 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 18 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 104 | 0 | 0 | 0 | 0 | 14 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 921.2 / 2125.2 / 2481.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 66.1 / 233.0 / 265.0 | 24 |
| camera path: tone | 8.3 / 25.5 / 42.0 | 24 |
| camera path: warp | 5.3 / 16.3 / 20.4 | 24 |
| reader: cards | 105.1 / 189.5 / 197.7 | 24 |
| reader: layout | 532.9 / 884.4 / 1296.3 | 24 |
| reader: ocr | 2151.8 / 3046.8 / 3338.2 | 24 |
| read (whole, confirmations included) | 2929.4 / 3958.8 / 4066.4 | 24 |
| end to end (acquire + read) | 3930.2 / 5321.7 / 5583.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4922.5 / 5548.3 / 5817.2.
Whole run (both reads of every picture, stability reads): CPU 114.7 s (4780 ms per picture), wall 95.2 s, peak memory of the process so far 720 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess J', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-nominal/to_call_capture_0.png: read None, true 2.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308107; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 120 (83.33%) | 0 (0.00%) | 24 (16.67%) | - | - |
| stack | 144 | 92 (63.89%) | 3 (2.08%) | 49 (34.03%) | 0.92 | 0.89 |
| bet | 125 | 96 (76.80%) | 7 (5.60%) | 22 (17.60%) | 0.78 | 0.75 |
| in hand | 105 | 64 (60.95%) | 3 (2.86%) | 38 (36.19%) | 0.77 | 0.75 |
| position | 126 | 53 (42.06%) | 7 (5.56%) | 66 (52.38%) | 0.83 | 0.83 |
| hero rank | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| hero suit | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 5 (23.81%) | 0 (0.00%) | 16 (76.19%) | 0.86 | - |
| acting seat | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 809 | 557 (68.85%) | 20 (2.47%) | 232 (28.68%) |  |  |
| button (the button seat's position, counted above) | 21 | 10 (47.62%) | 0 (0.00%) | 11 (52.38%) |  |  |

Complete game states (every field correct): 3/24 (12.50%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 224 worse, 0 better, 585 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 26 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 73 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 13 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 222 | 0 | 0 | 0 | 0 | 12 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1277.2 / 2522.5 / 2964.9 | 24 |
| reader: cards | 290.3 / 652.6 / 671.3 | 24 |
| reader: layout | 374.4 / 679.1 / 791.4 | 24 |
| reader: ocr | 2206.9 / 4173.4 / 4369.1 | 24 |
| read (whole, confirmations included) | 2995.2 / 4961.4 / 5182.6 | 24 |
| end to end (acquire + read) | 4374.7 / 6495.1 / 6816.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5719.7 / 8089.2 / 8888.4.
Whole run (both reads of every picture, stability reads): CPU 145.8 s (6075 ms per picture), wall 113.9 s, peak memory of the process so far 721 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read 'BTN/SB', true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308107; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 133 (92.36%) | 0 (0.00%) | 11 (7.64%) | - | - |
| stack | 144 | 96 (66.67%) | 2 (1.39%) | 46 (31.94%) | 0.92 | 0.89 |
| bet | 125 | 106 (84.80%) | 5 (4.00%) | 14 (11.20%) | 0.79 | 0.77 |
| in hand | 105 | 79 (75.24%) | 4 (3.81%) | 22 (20.95%) | 0.78 | 0.75 |
| position | 126 | 99 (78.57%) | 2 (1.59%) | 25 (19.84%) | 0.83 | 0.83 |
| hero rank | 42 | 35 (83.33%) | 0 (0.00%) | 7 (16.67%) | 1.00 | - |
| hero suit | 42 | 35 (83.33%) | 0 (0.00%) | 7 (16.67%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 9 (42.86%) | 1 (4.76%) | 11 (52.38%) | 0.86 | 0.85 |
| acting seat | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 809 | 649 (80.22%) | 14 (1.73%) | 146 (18.05%) |  |  |
| button (the button seat's position, counted above) | 21 | 17 (80.95%) | 0 (0.00%) | 4 (19.05%) |  |  |

Complete game states (every field correct): 7/24 (29.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.577 / 1.806 / 1.860 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.182 / 0.236 / 0.236 |
| residual | 0.179 / 0.185 / 0.185 |
| sharpness | 111.110 / 231.712 / 257.806 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 132 worse, 0 better, 677 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 11 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 128 | 0 | 0 | 0 | 0 | 14 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1095.1 / 2303.4 / 2532.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 91.3 / 283.8 / 306.5 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 8.4 / 19.3 / 25.5 | 24 |
| reader: cards | 82.3 / 174.8 / 191.0 | 24 |
| reader: layout | 458.0 / 840.6 / 919.0 | 24 |
| reader: ocr | 2378.7 / 5502.0 / 5904.3 | 24 |
| read (whole, confirmations included) | 2980.6 / 6407.5 / 6885.2 | 24 |
| end to end (acquire + read) | 4540.6 / 7133.7 / 8322.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5433.5 / 10150.5 / 10579.8.
Whole run (both reads of every picture, stability reads): CPU 147.4 s (6141 ms per picture), wall 116.8 s, peak memory of the process so far 733 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308107; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 146 | 86 (58.90%) | 2 (1.37%) | 58 (39.73%) | - | - |
| stack | 144 | 49 (34.03%) | 2 (1.39%) | 93 (64.58%) | 0.91 | 0.92 |
| bet | 112 | 87 (77.68%) | 5 (4.46%) | 20 (17.86%) | 0.76 | 0.75 |
| in hand | 105 | 38 (36.19%) | 6 (5.71%) | 61 (58.10%) | 0.78 | 0.75 |
| position | 126 | 21 (16.67%) | 18 (14.29%) | 87 (69.05%) | 0.83 | 0.83 |
| hero rank | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| hero suit | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 2 (9.52%) | 19 (90.48%) | - | 0.85 |
| acting seat | 20 | 6 (30.00%) | 3 (15.00%) | 11 (55.00%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| hero to act | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.90 | - |
| **all fields** | 800 | 399 (49.88%) | 38 (4.75%) | 363 (45.38%) |  |  |
| button (the button seat's position, counted above) | 21 | 6 (28.57%) | 2 (9.52%) | 13 (61.90%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.570 / 1.805 / 1.813 |
| glare | 0.000 / 0.007 / 0.008 |
| exposure | 0.182 / 0.236 / 0.236 |
| residual | 0.179 / 0.185 / 0.185 |
| sharpness | 338.488 / 625.564 / 666.359 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 369 worse, 0 better, 427 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 58 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 52 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 2 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 367 | 2 | 0 | 0 | 0 | 12 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1065.3 / 2127.3 / 2316.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 94.0 / 212.6 / 251.3 | 24 |
| camera path: tone | 8.8 / 20.3 / 24.8 | 24 |
| camera path: warp | 6.3 / 12.4 / 19.8 | 24 |
| reader: cards | 74.9 / 166.9 / 168.4 | 24 |
| reader: layout | 1637.8 / 5096.7 / 5274.5 | 24 |
| reader: ocr | 2037.2 / 5207.7 / 5558.3 | 24 |
| read (whole, confirmations included) | 4719.3 / 7343.4 / 9492.4 | 24 |
| end to end (acquire + read) | 6019.8 / 8052.7 / 10941.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7819.2 / 11426.0 / 13153.6.
Whole run (both reads of every picture, stability reads): CPU 192.3 s (8014 ms per picture), wall 154.3 s, peak memory of the process so far 966 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read 4, true 3
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read 4, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess J', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 's'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read 'CHECKFOLD', true None
- seat | layout: examples/camera_phone-hard_tone/seat_layout_1.png: read '10S', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 2.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308107; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 146 | 86 (58.90%) | 2 (1.37%) | 58 (39.73%) | - | - |
| stack | 144 | 49 (34.03%) | 2 (1.39%) | 93 (64.58%) | 0.91 | 0.92 |
| bet | 112 | 87 (77.68%) | 5 (4.46%) | 20 (17.86%) | 0.76 | 0.75 |
| in hand | 105 | 38 (36.19%) | 6 (5.71%) | 61 (58.10%) | 0.78 | 0.75 |
| position | 126 | 21 (16.67%) | 18 (14.29%) | 87 (69.05%) | 0.83 | 0.83 |
| hero rank | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| hero suit | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 2 (9.52%) | 19 (90.48%) | - | 0.85 |
| acting seat | 20 | 6 (30.00%) | 3 (15.00%) | 11 (55.00%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| hero to act | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.90 | - |
| **all fields** | 800 | 399 (49.88%) | 38 (4.75%) | 363 (45.38%) |  |  |
| button (the button seat's position, counted above) | 21 | 6 (28.57%) | 2 (9.52%) | 13 (61.90%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.570 / 1.805 / 1.813 |
| glare | 0.000 / 0.007 / 0.008 |
| exposure | 0.182 / 0.236 / 0.236 |
| residual | 0.179 / 0.185 / 0.185 |
| sharpness | 338.488 / 625.564 / 666.359 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 369 worse, 0 better, 427 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 58 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 52 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 2 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 367 | 2 | 0 | 0 | 0 | 12 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1250.7 / 2649.1 / 3606.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 111.5 / 278.1 / 333.2 | 24 |
| camera path: tone | 12.4 / 26.3 / 42.4 | 24 |
| camera path: warp | 10.5 / 16.7 / 17.6 | 24 |
| reader: cards | 76.6 / 138.1 / 147.8 | 24 |
| reader: layout | 1536.4 / 5058.7 / 5168.0 | 24 |
| reader: ocr | 2248.6 / 4458.0 / 4585.7 | 24 |
| read (whole, confirmations included) | 5141.8 / 7550.8 / 9106.6 | 24 |
| end to end (acquire + read) | 6631.6 / 8865.8 / 10870.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7977.7 / 12168.0 / 14321.5.
Whole run (both reads of every picture, stability reads): CPU 204.3 s (8511 ms per picture), wall 161.3 s, peak memory of the process so far 1127 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read 4, true 3
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read 4, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess J', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 's'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read 'CHECKFOLD', true None
- seat | layout: examples/camera_phone-hard/seat_layout_1.png: read '10S', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 2.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308107; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 39 (27.08%) | 0 (0.00%) | 105 (72.92%) | - | - |
| stack | 144 | 18 (12.50%) | 2 (1.39%) | 124 (86.11%) | 0.92 | 0.92 |
| bet | 112 | 84 (75.00%) | 0 (0.00%) | 28 (25.00%) | - | - |
| in hand | 105 | 15 (14.29%) | 0 (0.00%) | 90 (85.71%) | 0.78 | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| hero suit | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| acting seat | 18 | 2 (11.11%) | 0 (0.00%) | 16 (88.89%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 796 | 194 (24.37%) | 2 (0.25%) | 600 (75.38%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.677 / 7.622 / 7.784 |
| glare | 0.000 / 0.635 / 0.648 |
| exposure | 0.204 / 0.673 / 0.690 |
| residual | 0.066 / 0.074 / 0.074 |
| sharpness | 75.444 / 174.645 / 237.862 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 574 worse, 0 better, 222 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 75 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 31 | 0 | 0 | 0 | 5 | 6 | 0 |
| hero suit | 31 | 0 | 0 | 0 | 5 | 6 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 562 | 0 | 0 | 0 | 10 | 12 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 957.2 / 2003.4 / 2149.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 67.7 / 328.9 / 371.4 | 24 |
| camera path: tone | 11.1 / 34.6 / 44.4 | 24 |
| camera path: warp | 6.2 / 12.6 / 15.0 | 24 |
| reader: cards | 36.9 / 243.8 / 392.0 | 24 |
| reader: layout | 371.7 / 803.8 / 954.1 | 24 |
| reader: ocr | 1152.3 / 2281.6 / 3025.4 | 24 |
| read (whole, confirmations included) | 1679.4 / 2729.3 / 3795.5 | 24 |
| end to end (acquire + read) | 2773.0 / 4452.7 / 5886.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3278.7 / 4612.4 / 5177.6.
Whole run (both reads of every picture, stability reads): CPU 85.3 s (3552 ms per picture), wall 74.5 s, peak memory of the process so far 1127 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 9', true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 9', true '2'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 's'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308107; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 1 (0.69%) | 0 (0.00%) | 143 (99.31%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 112 | 84 (75.00%) | 0 (0.00%) | 28 (25.00%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| hero suit | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 796 | 121 (15.20%) | 0 (0.00%) | 675 (84.80%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 23/24 (blurred 17, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 1 accepted pictures alone: 8.33% correct, 0 incorrect, 11 missing; complete game states 0/1.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.677 / 7.622 / 7.784 |
| glare | 0.000 / 0.635 / 0.648 |
| exposure | 0.204 / 0.673 / 0.690 |
| residual | 0.066 / 0.074 / 0.074 |
| sharpness | 75.444 / 174.645 / 237.862 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| hero suit | 42 | 37 (88.10%) | 0 (0.00%) | 5 (11.90%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 782 (96.54%) | 0 (0.00%) | 28 (3.46%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/24 (75.00%)

Paired, field by field against the read as drawn: 647 worse, 0 better, 149 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 143 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 37 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 37 | 0 | 0 | 0 | 5 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 647 | 0 | 0 | 0 | 10 | 0 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 714.1 / 1946.4 / 2402.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 61.5 / 145.4 / 196.9 | 24 |
| camera path: tone | 7.8 / 27.4 / 31.3 | 24 |
| camera path: warp | 4.9 / 11.5 / 12.2 | 24 |
| reader: cards | 3.6 / 3.6 / 3.6 | 1 |
| reader: layout | 815.9 / 815.9 / 815.9 | 1 |
| reader: ocr | 1899.6 / 1899.6 / 1899.6 | 1 |
| read (whole, confirmations included) | 2719.3 / 2719.3 / 2719.3 | 1 |
| end to end (acquire + read) | 5227.8 / 5227.8 / 5227.8 | 1 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 581.1 / 1137.5 / 3635.2.
Whole run (both reads of every picture, stability reads): CPU 19.9 s (829 ms per picture), wall 27.2 s, peak memory of the process so far 1127 MB.

Examples (pictures as the channel delivered them):

- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1444 | 995 (68.91%) | 4 (0.28%) | 445 (30.82%) | - | - |
| stack | 1440 | 830 (57.64%) | 11 (0.76%) | 599 (41.60%) | 0.92 | 0.91 |
| bet | 1177 | 1003 (85.22%) | 32 (2.72%) | 142 (12.06%) | 0.79 | 0.75 |
| in hand | 1050 | 551 (52.48%) | 26 (2.48%) | 473 (45.05%) | 0.78 | 0.75 |
| position | 1260 | 629 (49.92%) | 75 (5.95%) | 556 (44.13%) | 0.83 | 0.83 |
| hero rank | 420 | 287 (68.33%) | 0 (0.00%) | 133 (31.67%) | 1.00 | - |
| hero suit | 420 | 287 (68.33%) | 0 (0.00%) | 133 (31.67%) | 1.00 | - |
| board count | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 210 | 64 (30.48%) | 10 (4.76%) | 136 (64.76%) | 0.85 | 0.85 |
| acting seat | 186 | 111 (59.68%) | 8 (4.30%) | 67 (36.02%) | - | - |
| to call | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 0.89 | - |
| hero to act | 180 | 172 (95.56%) | 0 (0.00%) | 8 (4.44%) | 0.93 | - |
| **all fields** | 8027 | 5159 (64.27%) | 166 (2.07%) | 2702 (33.66%) |  |  |
| button (the button seat's position, counted above) | 210 | 123 (58.57%) | 4 (1.90%) | 83 (39.52%) |  |  |

Complete game states (every field correct): 47/240 (19.58%)
