# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: eight, compact, avatars
- hands per layout: 1
- seed: 1308011
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308011; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | - | - |
| stack | 144 | 140 (97.22%) | 0 (0.00%) | 4 (2.78%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 86 (81.90%) | 3 (2.86%) | 16 (15.24%) | 0.78 | 0.75 |
| position | 126 | 120 (95.24%) | 0 (0.00%) | 6 (4.76%) | 0.83 | - |
| hero rank | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| hero suit | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 765 (94.44%) | 3 (0.37%) | 42 (5.19%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 19 worse, 0 better, 791 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 4 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 15 | 0 | 0 | 0 | 0 | 12 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 928.7 / 1892.4 / 2054.2 | 24 |
| reader: cards | 96.4 / 166.1 / 204.1 | 24 |
| reader: layout | 680.1 / 964.6 / 979.6 | 24 |
| reader: ocr | 2387.8 / 3053.5 / 3132.6 | 24 |
| read (whole, confirmations included) | 3095.1 / 3971.3 / 4166.8 | 24 |
| end to end (acquire + read) | 3863.5 / 5194.6 / 5352.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4504.1 / 5279.7 / 5459.6.
Whole run (both reads of every picture, stability reads): CPU 206.3 s (8598 ms per picture), wall 164.1 s, peak memory of the process so far 684 MB.

Examples (pictures as the channel delivered them):

- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'UTG'
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308011; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 142 (98.61%) | 0 (0.00%) | 2 (1.39%) | - | - |
| stack | 144 | 138 (95.83%) | 0 (0.00%) | 6 (4.17%) | 0.92 | - |
| bet | 126 | 125 (99.21%) | 1 (0.79%) | 0 (0.00%) | 0.80 | 0.85 |
| in hand | 105 | 91 (86.67%) | 2 (1.90%) | 12 (11.43%) | 0.77 | 0.75 |
| position | 126 | 117 (92.86%) | 2 (1.59%) | 7 (5.56%) | 0.83 | 0.83 |
| hero rank | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| hero suit | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 17 (80.95%) | 1 (4.76%) | 3 (14.29%) | 0.84 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 762 (94.07%) | 6 (0.74%) | 42 (5.19%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.010 / 1.126 / 1.134 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.155 / 0.225 / 0.226 |
| residual | 0.064 / 0.067 / 0.067 |
| sharpness | 309.567 / 543.904 / 591.168 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 27 worse, 4 better, 779 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 3 | 0 | 0 | 0 | 0 | 0 | 11 |
| position | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 22 | 0 | 0 | 0 | 0 | 12 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 738.9 / 2038.6 / 2190.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 70.7 / 147.7 / 159.2 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 5.6 / 11.9 / 12.7 | 24 |
| reader: cards | 86.8 / 144.9 / 157.0 | 24 |
| reader: layout | 408.8 / 881.4 / 986.8 | 24 |
| reader: ocr | 1729.5 / 3127.5 / 3200.8 | 24 |
| read (whole, confirmations included) | 2373.4 / 3972.4 / 4836.1 | 24 |
| end to end (acquire + read) | 3405.3 / 4948.4 / 5807.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4287.7 / 5855.3 / 7250.1.
Whole run (both reads of every picture, stability reads): CPU 107.9 s (4495 ms per picture), wall 85.2 s, peak memory of the process so far 692 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read 1.0, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308011; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 127 (88.19%) | 0 (0.00%) | 17 (11.81%) | - | - |
| stack | 144 | 122 (84.72%) | 0 (0.00%) | 22 (15.28%) | 0.92 | - |
| bet | 114 | 112 (98.25%) | 2 (1.75%) | 0 (0.00%) | 0.78 | 0.75 |
| in hand | 105 | 78 (74.29%) | 1 (0.95%) | 26 (24.76%) | 0.78 | 0.75 |
| position | 126 | 90 (71.43%) | 10 (7.94%) | 26 (20.63%) | 0.83 | 0.83 |
| hero rank | 42 | 34 (80.95%) | 0 (0.00%) | 8 (19.05%) | 1.00 | - |
| hero suit | 42 | 34 (80.95%) | 0 (0.00%) | 8 (19.05%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 11 (52.38%) | 0 (0.00%) | 10 (47.62%) | 0.85 | - |
| acting seat | 19 | 16 (84.21%) | 1 (5.26%) | 2 (10.53%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 799 | 666 (83.35%) | 14 (1.75%) | 119 (14.89%) |  |  |
| button (the button seat's position, counted above) | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) |  |  |

Complete game states (every field correct): 7/24 (29.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.033 / 1.170 / 1.185 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.155 / 0.225 / 0.226 |
| residual | 0.064 / 0.067 / 0.067 |
| sharpness | 335.892 / 696.502 / 739.078 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 111 worse, 4 better, 683 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 11 |
| position | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 102 | 0 | 0 | 0 | 0 | 16 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 848.7 / 2272.3 / 2340.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 85.7 / 186.8 / 209.0 | 24 |
| camera path: tone | 9.3 / 22.0 / 22.2 | 24 |
| camera path: warp | 6.6 / 15.2 / 19.9 | 24 |
| reader: cards | 102.7 / 180.3 / 260.0 | 24 |
| reader: layout | 450.7 / 878.5 / 1107.6 | 24 |
| reader: ocr | 1880.5 / 2672.7 / 2831.9 | 24 |
| read (whole, confirmations included) | 2483.0 / 3315.7 / 3351.0 | 24 |
| end to end (acquire + read) | 3546.4 / 4016.9 / 4238.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4340.3 / 5346.3 / 5463.1.
Whole run (both reads of every picture, stability reads): CPU 107.6 s (4485 ms per picture), wall 87.1 s, peak memory of the process so far 692 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 9', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308011; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 127 (88.19%) | 0 (0.00%) | 17 (11.81%) | - | - |
| stack | 144 | 122 (84.72%) | 0 (0.00%) | 22 (15.28%) | 0.92 | - |
| bet | 114 | 112 (98.25%) | 2 (1.75%) | 0 (0.00%) | 0.78 | 0.75 |
| in hand | 105 | 78 (74.29%) | 1 (0.95%) | 26 (24.76%) | 0.78 | 0.75 |
| position | 126 | 90 (71.43%) | 10 (7.94%) | 26 (20.63%) | 0.83 | 0.83 |
| hero rank | 42 | 34 (80.95%) | 0 (0.00%) | 8 (19.05%) | 1.00 | - |
| hero suit | 42 | 34 (80.95%) | 0 (0.00%) | 8 (19.05%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 11 (52.38%) | 0 (0.00%) | 10 (47.62%) | 0.85 | - |
| acting seat | 19 | 16 (84.21%) | 1 (5.26%) | 2 (10.53%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 799 | 666 (83.35%) | 14 (1.75%) | 119 (14.89%) |  |  |
| button (the button seat's position, counted above) | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) |  |  |

Complete game states (every field correct): 7/24 (29.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.033 / 1.170 / 1.185 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.155 / 0.225 / 0.226 |
| residual | 0.064 / 0.067 / 0.067 |
| sharpness | 335.892 / 696.502 / 739.078 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 111 worse, 4 better, 683 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 11 |
| position | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 102 | 0 | 0 | 0 | 0 | 16 | 15 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 966.2 / 2281.8 / 2536.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 71.8 / 224.6 / 247.9 | 24 |
| camera path: tone | 8.0 / 25.1 / 30.5 | 24 |
| camera path: warp | 6.2 / 20.8 / 24.6 | 24 |
| reader: cards | 77.7 / 178.7 / 284.5 | 24 |
| reader: layout | 439.5 / 996.4 / 1162.2 | 24 |
| reader: ocr | 1670.2 / 2402.7 / 2537.3 | 24 |
| read (whole, confirmations included) | 2377.7 / 3257.5 / 3341.3 | 24 |
| end to end (acquire + read) | 3359.8 / 4785.5 / 4925.1 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4258.6 / 5420.7 / 5780.0.
Whole run (both reads of every picture, stability reads): CPU 106.5 s (4438 ms per picture), wall 86.7 s, peak memory of the process so far 695 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 9', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308011; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 117 (81.25%) | 0 (0.00%) | 27 (18.75%) | - | - |
| stack | 144 | 93 (64.58%) | 2 (1.39%) | 49 (34.03%) | 0.92 | 0.86 |
| bet | 118 | 91 (77.12%) | 4 (3.39%) | 23 (19.49%) | 0.75 | 0.75 |
| in hand | 105 | 66 (62.86%) | 4 (3.81%) | 35 (33.33%) | 0.77 | 0.78 |
| position | 126 | 58 (46.03%) | 3 (2.38%) | 65 (51.59%) | 0.82 | 0.83 |
| hero rank | 42 | 30 (71.43%) | 0 (0.00%) | 12 (28.57%) | 1.00 | - |
| hero suit | 42 | 30 (71.43%) | 0 (0.00%) | 12 (28.57%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| acting seat | 18 | 14 (77.78%) | 2 (11.11%) | 2 (11.11%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.83 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 802 | 540 (67.33%) | 15 (1.87%) | 247 (30.80%) |  |  |
| button (the button seat's position, counted above) | 21 | 11 (52.38%) | 0 (0.00%) | 10 (47.62%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 239 worse, 2 better, 561 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 26 | 0 | 0 | 0 | 0 | 0 | 13 |
| position | 68 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 234 | 0 | 0 | 0 | 2 | 10 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 755.1 / 2148.5 / 2384.7 | 24 |
| reader: cards | 274.5 / 478.5 / 591.1 | 24 |
| reader: layout | 351.2 / 639.4 / 707.7 | 24 |
| reader: ocr | 2130.0 / 3623.7 / 3795.8 | 24 |
| read (whole, confirmations included) | 2798.5 / 4283.9 / 4560.8 | 24 |
| end to end (acquire + read) | 3664.5 / 5310.5 / 5489.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4693.0 / 6616.3 / 7558.4.
Whole run (both reads of every picture, stability reads): CPU 122.8 s (5117 ms per picture), wall 96.0 s, peak memory of the process so far 695 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read 1, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read 1, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess A', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess K', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read 1200.0, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_0.png: read None, true 1.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308011; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 125 (86.81%) | 0 (0.00%) | 19 (13.19%) | - | - |
| stack | 144 | 94 (65.28%) | 1 (0.69%) | 49 (34.03%) | 0.92 | 0.83 |
| bet | 118 | 94 (79.66%) | 8 (6.78%) | 16 (13.56%) | 0.76 | 0.75 |
| in hand | 105 | 72 (68.57%) | 7 (6.67%) | 26 (24.76%) | 0.78 | 0.77 |
| position | 126 | 82 (65.08%) | 6 (4.76%) | 38 (30.16%) | 0.83 | 0.83 |
| hero rank | 42 | 28 (66.67%) | 0 (0.00%) | 14 (33.33%) | 1.00 | - |
| hero suit | 42 | 28 (66.67%) | 0 (0.00%) | 14 (33.33%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 1 (4.76%) | 2 (9.52%) | 18 (85.71%) | 0.85 | 0.85 |
| acting seat | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) | - | - |
| to call | 3 | 2 (66.67%) | 1 (33.33%) | 0 (0.00%) | 0.84 | 0.71 |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 802 | 581 (72.44%) | 25 (3.12%) | 196 (24.44%) |  |  |
| button (the button seat's position, counted above) | 21 | 16 (76.19%) | 0 (0.00%) | 5 (23.81%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.704 / 1.916 / 1.944 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.147 / 0.203 / 0.204 |
| residual | 0.162 / 0.165 / 0.165 |
| sharpness | 99.912 / 207.354 / 217.459 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 199 worse, 1 better, 602 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 19 | 0 | 0 | 0 | 0 | 0 | 14 |
| position | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 8 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 8 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 192 | 0 | 0 | 0 | 4 | 8 | 17 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1074.3 / 2186.5 / 2558.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 78.7 / 302.6 / 307.4 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 6.5 / 16.3 / 17.0 | 24 |
| reader: cards | 65.6 / 404.0 / 552.1 | 24 |
| reader: layout | 442.5 / 1157.6 / 1354.5 | 24 |
| reader: ocr | 2186.4 / 3227.5 / 3753.7 | 24 |
| read (whole, confirmations included) | 2997.5 / 4412.6 / 5595.3 | 24 |
| end to end (acquire + read) | 4229.6 / 5429.9 / 6657.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4983.4 / 7232.2 / 9180.4.
Whole run (both reads of every picture, stability reads): CPU 130.8 s (5449 ms per picture), wall 102.9 s, peak memory of the process so far 702 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_1.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess K', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_1.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read 4200.0, true 200.0
- to call | capture: examples/camera_phone-hard_geom/to_call_capture_0.png: read 0.0, true 1.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308011; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 48 (33.33%) | 0 (0.00%) | 96 (66.67%) | - | - |
| stack | 144 | 23 (15.97%) | 1 (0.69%) | 120 (83.33%) | 0.91 | 0.92 |
| bet | 114 | 90 (78.95%) | 1 (0.88%) | 23 (20.18%) | 0.75 | 0.75 |
| in hand | 105 | 9 (8.57%) | 5 (4.76%) | 91 (86.67%) | 0.79 | 0.75 |
| position | 126 | 6 (4.76%) | 2 (1.59%) | 118 (93.65%) | 0.80 | 0.80 |
| hero rank | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| hero suit | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| acting seat | 18 | 4 (22.22%) | 0 (0.00%) | 14 (77.78%) | - | - |
| to call | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.86 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| **all fields** | 798 | 292 (36.59%) | 9 (1.13%) | 497 (62.28%) |  |  |
| button (the button seat's position, counted above) | 21 | 2 (9.52%) | 0 (0.00%) | 19 (90.48%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.683 / 1.971 / 2.083 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.147 / 0.203 / 0.204 |
| residual | 0.162 / 0.165 / 0.165 |
| sharpness | 411.472 / 676.424 / 686.305 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 482 worse, 1 better, 315 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 121 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 82 | 0 | 0 | 0 | 0 | 0 | 14 |
| position | 120 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 477 | 0 | 0 | 0 | 2 | 10 | 17 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1192.1 / 2208.3 / 2568.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 100.8 / 269.5 / 327.7 | 24 |
| camera path: tone | 9.3 / 24.5 / 25.8 | 24 |
| camera path: warp | 9.1 / 17.7 / 20.2 | 24 |
| reader: cards | 76.2 / 177.0 / 197.0 | 24 |
| reader: layout | 1609.1 / 6198.0 / 6504.0 | 24 |
| reader: ocr | 2592.7 / 6632.5 / 7607.0 | 24 |
| read (whole, confirmations included) | 5553.8 / 8733.0 / 9888.7 | 24 |
| end to end (acquire + read) | 6563.4 / 10145.6 / 11285.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 9749.4 / 12463.0 / 14149.0.
Whole run (both reads of every picture, stability reads): CPU 217.3 s (9055 ms per picture), wall 169.8 s, peak memory of the process so far 954 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 1.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 1.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308011; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 48 (33.33%) | 0 (0.00%) | 96 (66.67%) | - | - |
| stack | 144 | 23 (15.97%) | 1 (0.69%) | 120 (83.33%) | 0.91 | 0.92 |
| bet | 114 | 90 (78.95%) | 1 (0.88%) | 23 (20.18%) | 0.75 | 0.75 |
| in hand | 105 | 9 (8.57%) | 5 (4.76%) | 91 (86.67%) | 0.79 | 0.75 |
| position | 126 | 6 (4.76%) | 2 (1.59%) | 118 (93.65%) | 0.80 | 0.80 |
| hero rank | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| hero suit | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| acting seat | 18 | 4 (22.22%) | 0 (0.00%) | 14 (77.78%) | - | - |
| to call | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.86 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| **all fields** | 798 | 292 (36.59%) | 9 (1.13%) | 497 (62.28%) |  |  |
| button (the button seat's position, counted above) | 21 | 2 (9.52%) | 0 (0.00%) | 19 (90.48%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.683 / 1.971 / 2.083 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.147 / 0.203 / 0.204 |
| residual | 0.162 / 0.165 / 0.165 |
| sharpness | 411.472 / 676.424 / 686.305 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 482 worse, 1 better, 315 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 121 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 82 | 0 | 0 | 0 | 0 | 0 | 14 |
| position | 120 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 477 | 0 | 0 | 0 | 2 | 10 | 17 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1100.6 / 1793.2 / 2573.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 94.0 / 245.3 / 341.0 | 24 |
| camera path: tone | 8.4 / 30.8 / 32.6 | 24 |
| camera path: warp | 6.7 / 16.8 / 17.4 | 24 |
| reader: cards | 82.1 / 170.6 / 220.1 | 24 |
| reader: layout | 1823.8 / 5956.7 / 5990.8 | 24 |
| reader: ocr | 2173.5 / 5507.6 / 6148.4 | 24 |
| read (whole, confirmations included) | 5826.2 / 7907.1 / 8345.3 | 24 |
| end to end (acquire + read) | 6892.1 / 9546.2 / 9808.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 9289.4 / 11571.9 / 13218.7.
Whole run (both reads of every picture, stability reads): CPU 210.4 s (8765 ms per picture), wall 161.8 s, peak memory of the process so far 1059 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 1.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 1.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308011; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 24 (16.67%) | 0 (0.00%) | 120 (83.33%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 114 | 90 (78.95%) | 0 (0.00%) | 24 (21.05%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 42 | 8 (19.05%) | 0 (0.00%) | 34 (80.95%) | 1.00 | - |
| hero suit | 42 | 8 (19.05%) | 0 (0.00%) | 34 (80.95%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 798 | 166 (20.80%) | 0 (0.00%) | 632 (79.20%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.667 / 7.635 / 7.917 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.146 / 0.212 / 0.214 |
| residual | 0.063 / 0.064 / 0.064 |
| sharpness | 98.946 / 247.415 / 258.696 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 606 worse, 0 better, 192 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 120 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 23 | 0 | 0 | 0 | 4 | 7 | 0 |
| hero suit | 23 | 0 | 0 | 0 | 4 | 7 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 592 | 0 | 0 | 0 | 8 | 14 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1243.1 / 1693.6 / 1787.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 82.1 / 194.5 / 219.2 | 24 |
| camera path: tone | 10.8 / 26.8 / 43.2 | 24 |
| camera path: warp | 6.5 / 19.7 / 27.6 | 24 |
| reader: cards | 39.0 / 711.6 / 808.2 | 24 |
| reader: layout | 472.9 / 931.5 / 1087.1 | 24 |
| reader: ocr | 950.0 / 1855.8 / 2055.5 | 24 |
| read (whole, confirmations included) | 1714.7 / 2659.0 / 2863.6 | 24 |
| end to end (acquire + read) | 2708.9 / 4333.6 / 4411.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3254.4 / 4377.7 / 5065.2.
Whole run (both reads of every picture, stability reads): CPU 85.5 s (3564 ms per picture), wall 76.9 s, peak memory of the process so far 1059 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess T', true '5'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'UTG'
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
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 1.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 1.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 1.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308011; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 1 (0.69%) | 0 (0.00%) | 143 (99.31%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 114 | 90 (78.95%) | 0 (0.00%) | 24 (21.05%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| hero suit | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 798 | 127 (15.91%) | 0 (0.00%) | 671 (84.09%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 23/24 (blurred 23). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 1 accepted pictures alone: 8.33% correct, 0 incorrect, 11 missing; complete game states 0/1.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.667 / 7.635 / 7.917 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.146 / 0.212 / 0.214 |
| residual | 0.063 / 0.064 / 0.064 |
| sharpness | 98.946 / 247.415 / 258.696 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 105 | 90 (85.71%) | 0 (0.00%) | 15 (14.29%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| hero suit | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) | 1.00 | - |
| board count | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 810 | 784 (96.79%) | 0 (0.00%) | 26 (3.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 19/24 (79.17%)

Paired, field by field against the read as drawn: 645 worse, 0 better, 153 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 143 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 38 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 38 | 0 | 0 | 0 | 4 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 645 | 0 | 0 | 0 | 8 | 0 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1124.9 / 1915.5 / 2130.5 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 91.4 / 182.7 / 211.9 | 24 |
| camera path: tone | 14.7 / 26.5 / 32.0 | 24 |
| camera path: warp | 8.6 / 15.9 / 17.5 | 24 |
| reader: cards | 12.5 / 12.5 / 12.5 | 1 |
| reader: layout | 443.3 / 443.3 / 443.3 | 1 |
| reader: ocr | 1606.1 / 1606.1 / 1606.1 | 1 |
| read (whole, confirmations included) | 2061.9 / 2061.9 / 2061.9 | 1 |
| end to end (acquire + read) | 4249.6 / 4249.6 / 4249.6 | 1 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 656.1 / 1226.8 / 3274.0.
Whole run (both reads of every picture, stability reads): CPU 21.3 s (889 ms per picture), wall 32.6 s, peak memory of the process so far 1059 MB.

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
| seat | 1440 | 902 (62.64%) | 0 (0.00%) | 538 (37.36%) | - | - |
| stack | 1440 | 755 (52.43%) | 5 (0.35%) | 680 (47.22%) | 0.92 | 0.88 |
| bet | 1172 | 1020 (87.03%) | 19 (1.62%) | 133 (11.35%) | 0.79 | 0.76 |
| in hand | 1050 | 489 (46.57%) | 28 (2.67%) | 533 (50.76%) | 0.78 | 0.76 |
| position | 1260 | 569 (45.16%) | 35 (2.78%) | 656 (52.06%) | 0.83 | 0.83 |
| hero rank | 420 | 278 (66.19%) | 0 (0.00%) | 142 (33.81%) | 1.00 | - |
| hero suit | 420 | 278 (66.19%) | 0 (0.00%) | 142 (33.81%) | 1.00 | - |
| board count | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 210 | 58 (27.62%) | 3 (1.43%) | 149 (70.95%) | 0.85 | 0.85 |
| acting seat | 182 | 106 (58.24%) | 4 (2.20%) | 72 (39.56%) | - | - |
| to call | 30 | 18 (60.00%) | 1 (3.33%) | 11 (36.67%) | 0.87 | 0.71 |
| hero to act | 180 | 174 (96.67%) | 0 (0.00%) | 6 (3.33%) | 0.92 | - |
| **all fields** | 8014 | 4857 (60.61%) | 95 (1.19%) | 3062 (38.21%) |  |  |
| button (the button seat's position, counted above) | 210 | 107 (50.95%) | 0 (0.00%) | 103 (49.05%) |  |  |

Complete game states (every field correct): 39/240 (16.25%)
