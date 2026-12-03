# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: portrait, wireframe, tags
- hands per layout: 1
- seed: 1308009
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308009; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 135 (93.75%) | 0 (0.00%) | 9 (6.25%) | - | - |
| stack | 144 | 128 (88.89%) | 0 (0.00%) | 16 (11.11%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 3 (2.38%) | 3 (2.38%) | 0.79 | 0.85 |
| in hand | 105 | 82 (78.10%) | 12 (11.43%) | 11 (10.48%) | 0.79 | 0.75 |
| position | 126 | 99 (78.57%) | 1 (0.79%) | 26 (20.63%) | 0.83 | 0.83 |
| hero rank | 30 | 20 (66.67%) | 2 (6.67%) | 8 (26.67%) | 1.00 | 1.00 |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 3 (20.00%) | 2 (13.33%) | 0.90 | 0.85 |
| acting seat | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 664 (86.12%) | 21 (2.72%) | 86 (11.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 17 (80.95%) | 0 (0.00%) | 4 (19.05%) |  |  |

Complete game states (every field correct): 12/24 (50.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 95 worse, 0 better, 676 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 3 | 0 | 0 | 0 | 3 | 4 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 93 | 0 | 0 | 0 | 6 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 691.6 / 2349.3 / 2752.2 | 24 |
| reader: cards | 44.3 / 117.9 / 119.7 | 24 |
| reader: layout | 371.4 / 662.9 / 677.1 | 24 |
| reader: ocr | 2431.0 / 5628.8 / 5958.9 | 24 |
| read (whole, confirmations included) | 2956.8 / 5917.8 / 6518.8 | 24 |
| end to end (acquire + read) | 4079.8 / 7157.6 / 7401.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4587.2 / 10323.3 / 11274.6.
Whole run (both reads of every picture, stability reads): CPU 232.8 s (9700 ms per picture), wall 164.2 s, peak memory of the process so far 637 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_1.png: read 'A', true '9'
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_2.png: read '9', true 'A'
- hero rank | card recognition: examples/camera_phone-nominal_raw/hero_rank_card_0.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-nominal_raw/hero_rank_card_1.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-nominal_raw/hero_rank_card_2.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | capture: examples/camera_phone-nominal_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-nominal_raw/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-nominal_raw/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-nominal_raw/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read 7.0, true 9.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308009; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 136 (94.44%) | 0 (0.00%) | 8 (5.56%) | - | - |
| stack | 144 | 130 (90.28%) | 0 (0.00%) | 14 (9.72%) | 0.92 | - |
| bet | 126 | 121 (96.03%) | 0 (0.00%) | 5 (3.97%) | 0.80 | - |
| in hand | 105 | 78 (74.29%) | 10 (9.52%) | 17 (16.19%) | 0.79 | 0.75 |
| position | 126 | 99 (78.57%) | 1 (0.79%) | 26 (20.63%) | 0.83 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 2 (6.67%) | 6 (20.00%) | 1.00 | 1.00 |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.88 | - |
| acting seat | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 669 (86.77%) | 13 (1.69%) | 89 (11.54%) |  |  |
| button (the button seat's position, counted above) | 21 | 17 (80.95%) | 0 (0.00%) | 4 (19.05%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.148 / 1.532 / 1.563 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.178 / 0.179 |
| residual | 0.066 / 0.073 / 0.073 |
| sharpness | 185.351 / 301.515 / 316.383 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 90 worse, 0 better, 681 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 90 | 0 | 0 | 0 | 4 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 720.0 / 1620.5 / 2328.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 82.6 / 246.8 / 289.0 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 5.8 / 17.9 / 21.5 | 24 |
| reader: cards | 50.1 / 102.1 / 103.0 | 24 |
| reader: layout | 392.0 / 785.9 / 889.4 | 24 |
| reader: ocr | 1834.6 / 4334.9 / 5511.1 | 24 |
| read (whole, confirmations included) | 2337.1 / 4928.1 / 6267.4 | 24 |
| end to end (acquire + read) | 3108.3 / 5663.8 / 7015.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4421.2 / 8910.8 / 9038.6.
Whole run (both reads of every picture, stability reads): CPU 126.7 s (5277 ms per picture), wall 93.1 s, peak memory of the process so far 764 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-nominal_geom/hero_rank_capture_0.png: read 'A', true '9'
- hero rank | capture: examples/camera_phone-nominal_geom/hero_rank_capture_1.png: read '9', true 'A'
- hero rank | card recognition: examples/camera_phone-nominal_geom/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-nominal_geom/hero_rank_card_1.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess A', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | card recognition: examples/camera_phone-nominal_geom/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-nominal_geom/hero_suit_card_1.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308009; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 137 (95.14%) | 0 (0.00%) | 7 (4.86%) | - | - |
| stack | 144 | 134 (93.06%) | 0 (0.00%) | 10 (6.94%) | 0.92 | - |
| bet | 126 | 119 (94.44%) | 0 (0.00%) | 7 (5.56%) | 0.81 | - |
| in hand | 105 | 89 (84.76%) | 10 (9.52%) | 6 (5.71%) | 0.79 | 0.75 |
| position | 126 | 90 (71.43%) | 0 (0.00%) | 36 (28.57%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 678 (87.94%) | 10 (1.30%) | 83 (10.77%) |  |  |
| button (the button seat's position, counted above) | 21 | 15 (71.43%) | 0 (0.00%) | 6 (28.57%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.199 / 1.611 / 1.762 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.178 / 0.179 |
| residual | 0.066 / 0.073 / 0.073 |
| sharpness | 288.872 / 420.869 / 433.169 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 81 worse, 0 better, 690 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 81 | 0 | 0 | 0 | 4 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 793.8 / 2314.9 / 2561.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 98.4 / 276.1 / 328.9 | 24 |
| camera path: tone | 11.1 / 47.2 / 56.1 | 24 |
| camera path: warp | 6.6 / 20.7 / 29.9 | 24 |
| reader: cards | 61.1 / 142.4 / 165.3 | 24 |
| reader: layout | 417.2 / 1064.5 / 1224.4 | 24 |
| reader: ocr | 1767.9 / 5603.6 / 5835.3 | 24 |
| read (whole, confirmations included) | 2213.1 / 6309.6 / 6919.6 | 24 |
| end to end (acquire + read) | 3135.1 / 7629.4 / 7828.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4559.9 / 9836.7 / 10673.0.
Whole run (both reads of every picture, stability reads): CPU 133.0 s (5542 ms per picture), wall 99.5 s, peak memory of the process so far 764 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 2.0
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_1.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308009; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 137 (95.14%) | 0 (0.00%) | 7 (4.86%) | - | - |
| stack | 144 | 134 (93.06%) | 0 (0.00%) | 10 (6.94%) | 0.92 | - |
| bet | 126 | 119 (94.44%) | 0 (0.00%) | 7 (5.56%) | 0.81 | - |
| in hand | 105 | 89 (84.76%) | 10 (9.52%) | 6 (5.71%) | 0.79 | 0.75 |
| position | 126 | 90 (71.43%) | 0 (0.00%) | 36 (28.57%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 678 (87.94%) | 10 (1.30%) | 83 (10.77%) |  |  |
| button (the button seat's position, counted above) | 21 | 15 (71.43%) | 0 (0.00%) | 6 (28.57%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.199 / 1.611 / 1.762 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.178 / 0.179 |
| residual | 0.066 / 0.073 / 0.073 |
| sharpness | 288.872 / 420.869 / 433.169 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 81 worse, 0 better, 690 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 81 | 0 | 0 | 0 | 4 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 777.0 / 1254.9 / 1803.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 70.4 / 240.3 / 297.1 | 24 |
| camera path: tone | 7.1 / 25.0 / 30.2 | 24 |
| camera path: warp | 5.4 / 17.4 / 20.6 | 24 |
| reader: cards | 39.8 / 130.7 / 163.9 | 24 |
| reader: layout | 379.9 / 982.4 / 1285.4 | 24 |
| reader: ocr | 1873.6 / 4498.0 / 6685.6 | 24 |
| read (whole, confirmations included) | 2358.2 / 4906.5 / 7869.1 | 24 |
| end to end (acquire + read) | 2876.6 / 6129.8 / 8873.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4435.8 / 9208.3 / 11413.8.
Whole run (both reads of every picture, stability reads): CPU 127.7 s (5322 ms per picture), wall 93.2 s, peak memory of the process so far 764 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 2.0
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_1.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_1.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308009; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 104 (72.22%) | 0 (0.00%) | 40 (27.78%) | - | - |
| stack | 144 | 79 (54.86%) | 0 (0.00%) | 65 (45.14%) | 0.92 | - |
| bet | 126 | 98 (77.78%) | 9 (7.14%) | 19 (15.08%) | 0.78 | 0.76 |
| in hand | 105 | 59 (56.19%) | 11 (10.48%) | 35 (33.33%) | 0.79 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 16 (53.33%) | 2 (6.67%) | 12 (40.00%) | 1.00 | 1.00 |
| hero suit | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.89 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 1 (33.33%) | 1 (33.33%) | 1 (33.33%) | 0.84 | 0.71 |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 771 | 427 (55.38%) | 23 (2.98%) | 321 (41.63%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 332 worse, 0 better, 439 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 65 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 5 | 0 | 0 | 0 | 3 | 6 | 0 |
| hero suit | 3 | 0 | 0 | 0 | 3 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 326 | 0 | 0 | 0 | 6 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1055.2 / 1797.5 / 2457.2 | 24 |
| reader: cards | 92.7 / 575.0 / 704.5 | 24 |
| reader: layout | 352.0 / 527.6 / 597.3 | 24 |
| reader: ocr | 2722.7 / 5068.5 / 5984.3 | 24 |
| read (whole, confirmations included) | 3265.0 / 5680.3 / 6591.4 | 24 |
| end to end (acquire + read) | 4465.1 / 7025.9 / 7369.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5849.7 / 9488.9 / 10263.9.
Whole run (both reads of every picture, stability reads): CPU 144.9 s (6036 ms per picture), wall 110.2 s, peak memory of the process so far 764 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read None, true 'A'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_2.png: read 'A', true '9'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_1.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_2.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 5', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 4', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess J', true '9'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_1.png: read 6.0, true 5.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308009; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 104 (72.22%) | 0 (0.00%) | 40 (27.78%) | - | - |
| stack | 144 | 92 (63.89%) | 0 (0.00%) | 52 (36.11%) | 0.92 | - |
| bet | 126 | 110 (87.30%) | 0 (0.00%) | 16 (12.70%) | 0.80 | - |
| in hand | 105 | 61 (58.10%) | 9 (8.57%) | 35 (33.33%) | 0.80 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| hero suit | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.88 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.82 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| **all fields** | 771 | 457 (59.27%) | 9 (1.17%) | 305 (39.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.653 / 2.521 / 2.546 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.218 / 0.231 / 0.233 |
| residual | 0.185 / 0.187 / 0.187 |
| sharpness | 98.569 / 188.347 / 203.046 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 302 worse, 0 better, 469 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 3 | 7 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 3 | 7 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 294 | 0 | 0 | 0 | 6 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1255.6 / 2617.3 / 3202.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 118.5 / 385.7 / 401.3 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 7.7 / 21.7 / 23.0 | 24 |
| reader: cards | 42.4 / 132.2 / 144.5 | 24 |
| reader: layout | 256.5 / 628.6 / 783.1 | 24 |
| reader: ocr | 2294.3 / 4203.9 / 4372.3 | 24 |
| read (whole, confirmations included) | 2675.4 / 4774.0 / 5430.0 | 24 |
| end to end (acquire + read) | 4099.8 / 5981.4 / 6200.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5184.1 / 8437.3 / 9850.4.
Whole run (both reads of every picture, stability reads): CPU 136.4 s (5684 ms per picture), wall 103.5 s, peak memory of the process so far 944 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_1.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_2.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 7', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 4', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true '9'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_geom/to_call_capture_0.png: read None, true 5.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308009; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 94 (65.28%) | 0 (0.00%) | 50 (34.72%) | - | - |
| stack | 144 | 71 (49.31%) | 0 (0.00%) | 73 (50.69%) | 0.92 | - |
| bet | 126 | 88 (69.84%) | 10 (7.94%) | 28 (22.22%) | 0.77 | 0.75 |
| in hand | 105 | 47 (44.76%) | 11 (10.48%) | 47 (44.76%) | 0.78 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.87 | - |
| acting seat | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.85 | - |
| hero to act | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.95 | - |
| **all fields** | 771 | 395 (51.23%) | 21 (2.72%) | 355 (46.04%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.483 / 2.449 / 2.542 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.218 / 0.231 / 0.233 |
| residual | 0.185 / 0.187 / 0.187 |
| sharpness | 141.399 / 249.453 / 258.451 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 364 worse, 0 better, 407 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 73 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 58 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 362 | 0 | 0 | 0 | 2 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1353.8 / 2373.3 / 2712.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 136.8 / 425.8 / 450.1 | 24 |
| camera path: tone | 11.8 / 37.8 / 45.0 | 24 |
| camera path: warp | 10.4 / 16.3 / 18.2 | 24 |
| reader: cards | 57.8 / 192.0 / 194.6 | 24 |
| reader: layout | 335.2 / 857.6 / 871.6 | 24 |
| reader: ocr | 2888.1 / 4074.5 / 4344.9 | 24 |
| read (whole, confirmations included) | 3181.5 / 4840.0 / 6311.8 | 24 |
| end to end (acquire + read) | 4653.1 / 6650.2 / 7869.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5478.0 / 8998.0 / 11134.8.
Whole run (both reads of every picture, stability reads): CPU 144.5 s (6020 ms per picture), wall 118.2 s, peak memory of the process so far 944 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess J', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 4', true '9'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 5.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308009; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 94 (65.28%) | 0 (0.00%) | 50 (34.72%) | - | - |
| stack | 144 | 71 (49.31%) | 0 (0.00%) | 73 (50.69%) | 0.92 | - |
| bet | 126 | 88 (69.84%) | 10 (7.94%) | 28 (22.22%) | 0.77 | 0.75 |
| in hand | 105 | 47 (44.76%) | 11 (10.48%) | 47 (44.76%) | 0.78 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.87 | - |
| acting seat | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.85 | - |
| hero to act | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.95 | - |
| **all fields** | 771 | 395 (51.23%) | 21 (2.72%) | 355 (46.04%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.483 / 2.449 / 2.542 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.218 / 0.231 / 0.233 |
| residual | 0.185 / 0.187 / 0.187 |
| sharpness | 141.399 / 249.453 / 258.451 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 364 worse, 0 better, 407 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 73 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 58 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 362 | 0 | 0 | 0 | 2 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1181.6 / 2032.6 / 2110.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 113.6 / 409.4 / 453.1 | 24 |
| camera path: tone | 9.8 / 40.4 / 47.1 | 24 |
| camera path: warp | 6.6 / 18.4 / 35.3 | 24 |
| reader: cards | 62.3 / 142.8 / 159.1 | 24 |
| reader: layout | 322.3 / 617.5 / 770.5 | 24 |
| reader: ocr | 2541.6 / 3940.0 / 4454.6 | 24 |
| read (whole, confirmations included) | 2923.6 / 5153.0 / 7386.4 | 24 |
| end to end (acquire + read) | 4075.2 / 6420.5 / 8654.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5437.5 / 8147.4 / 12955.4.
Whole run (both reads of every picture, stability reads): CPU 143.9 s (5996 ms per picture), wall 107.8 s, peak memory of the process so far 944 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess J', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 4', true '9'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 5.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308009; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 46 (31.94%) | 0 (0.00%) | 98 (68.06%) | - | - |
| stack | 144 | 27 (18.75%) | 0 (0.00%) | 117 (81.25%) | 0.92 | - |
| bet | 126 | 82 (65.08%) | 4 (3.17%) | 40 (31.75%) | 0.79 | 0.75 |
| in hand | 105 | 11 (10.48%) | 3 (2.86%) | 91 (86.67%) | 0.79 | 0.75 |
| position | 126 | 6 (4.76%) | 2 (1.59%) | 118 (93.65%) | 0.83 | 0.83 |
| hero rank | 30 | 2 (6.67%) | 0 (0.00%) | 28 (93.33%) | 1.00 | - |
| hero suit | 30 | 2 (6.67%) | 0 (0.00%) | 28 (93.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 4 (26.67%) | 0 (0.00%) | 11 (73.33%) | 0.89 | - |
| acting seat | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 771 | 213 (27.63%) | 9 (1.17%) | 549 (71.21%) |  |  |
| button (the button seat's position, counted above) | 21 | 2 (9.52%) | 0 (0.00%) | 19 (90.48%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.688 / 7.782 / 8.524 |
| glare | 0.000 / 0.593 / 0.597 |
| exposure | 0.169 / 0.654 / 0.655 |
| residual | 0.062 / 0.065 / 0.065 |
| sharpness | 63.021 / 141.402 / 168.690 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 546 worse, 0 better, 225 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 98 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 117 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 94 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 120 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 20 | 0 | 0 | 0 | 6 | 2 | 0 |
| hero suit | 20 | 0 | 0 | 0 | 6 | 2 | 0 |
| pot | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 542 | 0 | 0 | 0 | 12 | 4 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 820.9 / 2227.2 / 2868.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 64.3 / 364.1 / 553.6 | 24 |
| camera path: tone | 7.6 / 47.7 / 52.7 | 24 |
| camera path: warp | 5.7 / 22.1 / 31.4 | 24 |
| reader: cards | 23.2 / 265.7 / 292.8 | 24 |
| reader: layout | 201.9 / 638.2 / 931.2 | 24 |
| reader: ocr | 1122.0 / 3939.5 / 5602.8 | 24 |
| read (whole, confirmations included) | 1432.7 / 4647.1 / 6045.6 | 24 |
| end to end (acquire + read) | 2198.3 / 6540.6 / 7132.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3432.2 / 7107.2 / 10389.9.
Whole run (both reads of every picture, stability reads): CPU 92.7 s (3861 ms per picture), wall 71.2 s, peak memory of the process so far 944 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read 0.0, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess T', true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true '9'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess c', true 'h'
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
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 5.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308009; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 78 (61.90%) | 0 (0.00%) | 48 (38.10%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| hero suit | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 771 | 105 (13.62%) | 0 (0.00%) | 666 (86.38%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (blurred 15, glare 9). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.688 / 7.782 / 8.524 |
| glare | 0.000 / 0.593 / 0.597 |
| exposure | 0.169 / 0.654 / 0.655 |
| residual | 0.062 / 0.065 / 0.065 |
| sharpness | 63.021 / 141.402 / 168.690 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 759 (98.44%) | 0 (0.00%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 654 worse, 0 better, 117 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 654 | 0 | 0 | 0 | 12 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 811.1 / 1562.5 / 1732.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 89.7 / 257.6 / 313.1 | 24 |
| camera path: tone | 12.2 / 30.9 / 31.6 | 24 |
| camera path: warp | 5.2 / 13.2 / 20.6 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 676.8 / 1168.2 / 1448.1.
Whole run (both reads of every picture, stability reads): CPU 18.3 s (763 ms per picture), wall 23.8 s, peak memory of the process so far 944 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 987 (68.54%) | 0 (0.00%) | 453 (31.46%) | - | - |
| stack | 1440 | 866 (60.14%) | 0 (0.00%) | 574 (39.86%) | 0.92 | - |
| bet | 1260 | 1023 (81.19%) | 36 (2.86%) | 201 (15.95%) | 0.79 | 0.76 |
| in hand | 1050 | 563 (53.62%) | 87 (8.29%) | 400 (38.10%) | 0.79 | 0.75 |
| position | 1260 | 384 (30.48%) | 4 (0.32%) | 872 (69.21%) | 0.83 | 0.83 |
| hero rank | 300 | 170 (56.67%) | 6 (2.00%) | 124 (41.33%) | 1.00 | 1.00 |
| hero suit | 300 | 176 (58.67%) | 0 (0.00%) | 124 (41.33%) | 1.00 | - |
| board count | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 150 | 84 (56.00%) | 3 (2.00%) | 63 (42.00%) | 0.88 | 0.85 |
| acting seat | 180 | 117 (65.00%) | 0 (0.00%) | 63 (35.00%) | - | - |
| to call | 30 | 19 (63.33%) | 1 (3.33%) | 10 (33.33%) | 0.87 | 0.71 |
| hero to act | 150 | 142 (94.67%) | 0 (0.00%) | 8 (5.33%) | 0.94 | - |
| **all fields** | 7710 | 4681 (60.71%) | 137 (1.78%) | 2892 (37.51%) |  |  |
| button (the button seat's position, counted above) | 210 | 66 (31.43%) | 0 (0.00%) | 144 (68.57%) |  |  |

Complete game states (every field correct): 49/240 (20.42%)
