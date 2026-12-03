# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: portrait, wireframe, tags
- hands per layout: 1
- seed: 1308133
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308133; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 137 (95.14%) | 0 (0.00%) | 7 (4.86%) | - | - |
| stack | 144 | 132 (91.67%) | 0 (0.00%) | 12 (8.33%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 0 (0.00%) | 6 (4.76%) | 0.80 | - |
| in hand | 105 | 81 (77.14%) | 11 (10.48%) | 13 (12.38%) | 0.79 | 0.75 |
| position | 126 | 102 (80.95%) | 0 (0.00%) | 24 (19.05%) | 0.83 | - |
| hero rank | 30 | 20 (66.67%) | 2 (6.67%) | 8 (26.67%) | 1.00 | 1.00 |
| hero suit | 30 | 20 (66.67%) | 2 (6.67%) | 8 (26.67%) | 1.00 | 1.00 |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.90 | - |
| acting seat | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 671 (87.03%) | 15 (1.95%) | 85 (11.02%) |  |  |
| button (the button seat's position, counted above) | 21 | 17 (80.95%) | 0 (0.00%) | 4 (19.05%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 88 worse, 1 better, 682 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 3 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 3 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 86 | 0 | 0 | 0 | 2 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 881.7 / 2720.8 / 3213.2 | 24 |
| reader: cards | 44.2 / 146.9 / 164.9 | 24 |
| reader: layout | 466.2 / 1073.8 / 1139.2 | 24 |
| reader: ocr | 2560.7 / 5600.9 / 6149.2 | 24 |
| read (whole, confirmations included) | 3200.2 / 6117.7 / 6617.7 | 24 |
| end to end (acquire + read) | 4129.6 / 7801.6 / 8290.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5114.2 / 10622.1 / 10889.8.
Whole run (both reads of every picture, stability reads): CPU 253.0 s (10541 ms per picture), wall 177.0 s, peak memory of the process so far 672 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 1
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_1.png: read '5', true '8'
- hero rank | capture: examples/camera_phone-nominal_raw/hero_rank_capture_2.png: read '8', true '5'
- hero rank | card recognition: examples/camera_phone-nominal_raw/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess J', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | capture: examples/camera_phone-nominal_raw/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-nominal_raw/hero_suit_capture_1.png: read 'c', true 'h'
- hero suit | capture: examples/camera_phone-nominal_raw/hero_suit_capture_2.png: read 'h', true 'c'
- hero suit | card recognition: examples/camera_phone-nominal_raw/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308133; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 140 (97.22%) | 0 (0.00%) | 4 (2.78%) | - | - |
| stack | 144 | 134 (93.06%) | 0 (0.00%) | 10 (6.94%) | 0.92 | - |
| bet | 126 | 121 (96.03%) | 0 (0.00%) | 5 (3.97%) | 0.80 | - |
| in hand | 105 | 94 (89.52%) | 8 (7.62%) | 3 (2.86%) | 0.79 | 0.75 |
| position | 126 | 112 (88.89%) | 1 (0.79%) | 13 (10.32%) | 0.83 | 0.83 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.86 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 709 (91.96%) | 9 (1.17%) | 53 (6.87%) |  |  |
| button (the button seat's position, counted above) | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.111 / 1.495 / 1.517 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.157 / 0.163 / 0.164 |
| residual | 0.060 / 0.062 / 0.062 |
| sharpness | 223.649 / 364.641 / 389.950 |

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 50 worse, 1 better, 720 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 50 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 955.6 / 1520.2 / 1770.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 100.1 / 345.5 / 402.3 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 7.1 / 21.9 / 23.1 | 24 |
| reader: cards | 62.3 / 145.8 / 172.2 | 24 |
| reader: layout | 321.7 / 985.0 / 1050.4 | 24 |
| reader: ocr | 1872.2 / 4359.1 / 4524.4 | 24 |
| read (whole, confirmations included) | 2247.5 / 5082.0 / 5558.3 | 24 |
| end to end (acquire + read) | 3423.0 / 6379.8 / 6441.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4719.6 / 9420.1 / 9975.8.
Whole run (both reads of every picture, stability reads): CPU 140.2 s (5844 ms per picture), wall 96.9 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 5
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308133; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | - | - |
| stack | 144 | 136 (94.44%) | 0 (0.00%) | 8 (5.56%) | 0.92 | - |
| bet | 126 | 118 (93.65%) | 3 (2.38%) | 5 (3.97%) | 0.79 | 0.82 |
| in hand | 105 | 89 (84.76%) | 9 (8.57%) | 7 (6.67%) | 0.79 | 0.75 |
| position | 126 | 104 (82.54%) | 3 (2.38%) | 19 (15.08%) | 0.83 | 0.83 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 1 (6.67%) | 4 (26.67%) | 0.85 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 695 (90.14%) | 16 (2.08%) | 60 (7.78%) |  |  |
| button (the button seat's position, counted above) | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.137 / 1.576 / 1.645 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.157 / 0.163 / 0.164 |
| residual | 0.060 / 0.062 / 0.062 |
| sharpness | 296.251 / 451.700 / 473.755 |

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 64 worse, 1 better, 706 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 64 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 726.8 / 1932.9 / 2193.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 24 |
| camera path: quality | 73.6 / 214.6 / 350.7 | 24 |
| camera path: tone | 9.1 / 24.4 / 34.8 | 24 |
| camera path: warp | 5.6 / 13.9 / 16.4 | 24 |
| reader: cards | 39.1 / 94.4 / 100.7 | 24 |
| reader: layout | 402.2 / 921.4 / 946.7 | 24 |
| reader: ocr | 2308.9 / 3843.3 / 4173.7 | 24 |
| read (whole, confirmations included) | 2701.6 / 5188.0 / 6717.8 | 24 |
| end to end (acquire + read) | 3810.5 / 6437.9 / 7599.1 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5416.4 / 7964.4 / 11572.2.
Whole run (both reads of every picture, stability reads): CPU 144.9 s (6038 ms per picture), wall 99.7 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 2.0
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 192.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308133; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | - | - |
| stack | 144 | 136 (94.44%) | 0 (0.00%) | 8 (5.56%) | 0.92 | - |
| bet | 126 | 118 (93.65%) | 3 (2.38%) | 5 (3.97%) | 0.79 | 0.82 |
| in hand | 105 | 89 (84.76%) | 9 (8.57%) | 7 (6.67%) | 0.79 | 0.75 |
| position | 126 | 104 (82.54%) | 3 (2.38%) | 19 (15.08%) | 0.83 | 0.83 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 1 (6.67%) | 4 (26.67%) | 0.85 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 695 (90.14%) | 16 (2.08%) | 60 (7.78%) |  |  |
| button (the button seat's position, counted above) | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.137 / 1.576 / 1.645 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.157 / 0.163 / 0.164 |
| residual | 0.060 / 0.062 / 0.062 |
| sharpness | 296.251 / 451.700 / 473.755 |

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 64 worse, 1 better, 706 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 64 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1205.6 / 2753.7 / 3131.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 120.8 / 290.8 / 383.4 | 24 |
| camera path: tone | 13.1 / 33.0 / 40.7 | 24 |
| camera path: warp | 7.5 / 15.4 / 16.2 | 24 |
| reader: cards | 45.7 / 113.6 / 138.8 | 24 |
| reader: layout | 563.6 / 1033.7 / 1076.6 | 24 |
| reader: ocr | 2280.6 / 4345.6 / 5381.4 | 24 |
| read (whole, confirmations included) | 2993.6 / 6457.8 / 7194.3 | 24 |
| end to end (acquire + read) | 4692.5 / 7692.2 / 8065.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5078.2 / 9834.4 / 12344.1.
Whole run (both reads of every picture, stability reads): CPU 145.2 s (6050 ms per picture), wall 112.9 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 2.0
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 192.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308133; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 108 (75.00%) | 0 (0.00%) | 36 (25.00%) | - | - |
| stack | 144 | 92 (63.89%) | 1 (0.69%) | 51 (35.42%) | 0.92 | 0.91 |
| bet | 126 | 112 (88.89%) | 0 (0.00%) | 14 (11.11%) | 0.83 | - |
| in hand | 105 | 67 (63.81%) | 7 (6.67%) | 31 (29.52%) | 0.79 | 0.75 |
| position | 126 | 82 (65.08%) | 1 (0.79%) | 43 (34.13%) | 0.83 | 0.83 |
| hero rank | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | 1.00 | - |
| hero suit | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.89 | - |
| acting seat | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 771 | 553 (71.73%) | 9 (1.17%) | 209 (27.11%) |  |  |
| button (the button seat's position, counted above) | 21 | 14 (66.67%) | 0 (0.00%) | 7 (33.33%) |  |  |

Complete game states (every field correct): 6/24 (25.00%)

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 206 worse, 1 better, 564 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 2 | 5 | 0 |
| hero suit | 4 | 0 | 0 | 0 | 2 | 5 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 204 | 0 | 0 | 0 | 4 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1143.9 / 3601.0 / 3762.1 | 24 |
| reader: cards | 138.9 / 823.8 / 1003.9 | 24 |
| reader: layout | 323.3 / 667.1 / 831.7 | 24 |
| reader: ocr | 1869.0 / 4317.7 / 5097.8 | 24 |
| read (whole, confirmations included) | 2707.3 / 4892.9 / 5338.3 | 24 |
| end to end (acquire + read) | 3967.5 / 6309.4 / 6535.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5444.0 / 8654.9 / 9266.7.
Whole run (both reads of every picture, stability reads): CPU 139.3 s (5803 ms per picture), wall 104.3 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '8'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_2.png: read None, true '8'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_1.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 6', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 6', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_1.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308133; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 105 (72.92%) | 0 (0.00%) | 39 (27.08%) | - | - |
| stack | 144 | 90 (62.50%) | 0 (0.00%) | 54 (37.50%) | 0.92 | - |
| bet | 126 | 112 (88.89%) | 1 (0.79%) | 13 (10.32%) | 0.81 | 0.92 |
| in hand | 105 | 58 (55.24%) | 12 (11.43%) | 35 (33.33%) | 0.80 | 0.75 |
| position | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | 0.83 | - |
| hero rank | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| hero suit | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.84 | - |
| acting seat | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 771 | 544 (70.56%) | 13 (1.69%) | 214 (27.76%) |  |  |
| button (the button seat's position, counted above) | 21 | 14 (66.67%) | 0 (0.00%) | 7 (33.33%) |  |  |

Complete game states (every field correct): 5/24 (20.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.555 / 2.029 / 2.302 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.182 / 0.183 |
| residual | 0.163 / 0.167 / 0.167 |
| sharpness | 98.504 / 165.585 / 168.033 |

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 215 worse, 1 better, 555 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 4 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 215 | 0 | 0 | 0 | 4 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1245.7 / 2129.5 / 2773.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 135.9 / 296.1 / 318.9 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 9.5 / 22.8 / 24.4 | 24 |
| reader: cards | 46.5 / 175.5 / 265.8 | 24 |
| reader: layout | 360.9 / 813.3 / 828.9 | 24 |
| reader: ocr | 2457.7 / 4450.2 / 4628.9 | 24 |
| read (whole, confirmations included) | 3121.4 / 5204.2 / 5215.9 | 24 |
| end to end (acquire + read) | 4533.4 / 6683.2 / 6738.1 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5131.9 / 7854.9 / 8030.7.
Whole run (both reads of every picture, stability reads): CPU 136.1 s (5672 ms per picture), wall 111.5 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '8'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true '8'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_1.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 9', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 6', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true '8'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_1.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308133; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 40 (27.78%) | 0 (0.00%) | 104 (72.22%) | - | - |
| stack | 144 | 26 (18.06%) | 0 (0.00%) | 118 (81.94%) | 0.91 | - |
| bet | 126 | 81 (64.29%) | 0 (0.00%) | 45 (35.71%) | - | - |
| in hand | 105 | 8 (7.62%) | 0 (0.00%) | 97 (92.38%) | 0.81 | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.87 | - |
| acting seat | 18 | 4 (22.22%) | 0 (0.00%) | 14 (77.78%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 771 | 245 (31.78%) | 0 (0.00%) | 526 (68.22%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.651 / 2.228 / 2.516 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.182 / 0.183 |
| residual | 0.163 / 0.167 / 0.167 |
| sharpness | 510.746 / 711.234 / 724.889 |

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 514 worse, 1 better, 256 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 118 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 97 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 512 | 0 | 0 | 0 | 6 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1146.6 / 2840.7 / 3003.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 110.9 / 311.4 / 348.2 | 24 |
| camera path: tone | 10.3 / 20.0 / 30.4 | 24 |
| camera path: warp | 9.5 / 19.9 / 21.3 | 24 |
| reader: cards | 41.2 / 176.8 / 212.4 | 24 |
| reader: layout | 2663.0 / 9818.7 / 10384.7 | 24 |
| reader: ocr | 1920.5 / 3701.1 / 4309.0 | 24 |
| read (whole, confirmations included) | 4745.4 / 11337.4 / 12480.4 | 24 |
| end to end (acquire + read) | 6445.3 / 12723.5 / 13332.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8797.4 / 17814.7 / 19027.8.
Whole run (both reads of every picture, stability reads): CPU 233.9 s (9746 ms per picture), wall 173.2 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '8'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_1.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_2.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 6', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 7.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308133; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 40 (27.78%) | 0 (0.00%) | 104 (72.22%) | - | - |
| stack | 144 | 26 (18.06%) | 0 (0.00%) | 118 (81.94%) | 0.91 | - |
| bet | 126 | 81 (64.29%) | 0 (0.00%) | 45 (35.71%) | - | - |
| in hand | 105 | 8 (7.62%) | 0 (0.00%) | 97 (92.38%) | 0.81 | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | 0.87 | - |
| acting seat | 18 | 4 (22.22%) | 0 (0.00%) | 14 (77.78%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 771 | 245 (31.78%) | 0 (0.00%) | 526 (68.22%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.651 / 2.228 / 2.516 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.182 / 0.183 |
| residual | 0.163 / 0.167 / 0.167 |
| sharpness | 510.746 / 711.234 / 724.889 |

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 514 worse, 1 better, 256 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 118 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 97 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 512 | 0 | 0 | 0 | 6 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1236.2 / 2139.2 / 2268.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 24 |
| camera path: quality | 109.8 / 476.1 / 541.6 | 24 |
| camera path: tone | 10.0 / 40.7 / 42.4 | 24 |
| camera path: warp | 7.5 / 21.7 / 31.3 | 24 |
| reader: cards | 64.1 / 221.7 / 301.9 | 24 |
| reader: layout | 2890.4 / 9533.7 / 10121.9 | 24 |
| reader: ocr | 1941.4 / 3642.2 / 3790.2 | 24 |
| read (whole, confirmations included) | 4948.3 / 11600.6 / 12089.3 | 24 |
| end to end (acquire + read) | 6475.3 / 12696.4 / 13147.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8747.0 / 17446.2 / 19438.9.
Whole run (both reads of every picture, stability reads): CPU 233.5 s (9727 ms per picture), wall 180.2 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '8'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_1.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_2.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true '8'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 6', true '8'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 7.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308133; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 48 (33.33%) | 0 (0.00%) | 96 (66.67%) | - | - |
| stack | 144 | 27 (18.75%) | 0 (0.00%) | 117 (81.25%) | 0.92 | - |
| bet | 126 | 84 (66.67%) | 1 (0.79%) | 41 (32.54%) | 0.78 | 0.75 |
| in hand | 105 | 15 (14.29%) | 4 (3.81%) | 86 (81.90%) | 0.80 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 2 (6.67%) | 0 (0.00%) | 28 (93.33%) | 1.00 | - |
| hero suit | 30 | 2 (6.67%) | 0 (0.00%) | 28 (93.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 1 (6.67%) | 14 (93.33%) | - | 0.85 |
| acting seat | 18 | 2 (11.11%) | 0 (0.00%) | 16 (88.89%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 771 | 207 (26.85%) | 6 (0.78%) | 558 (72.37%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 3.927 / 7.117 / 7.282 |
| glare | 0.000 / 0.662 / 0.666 |
| exposure | 0.172 / 0.680 / 0.680 |
| residual | 0.068 / 0.068 / 0.068 |
| sharpness | 69.270 / 178.710 / 207.402 |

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 551 worse, 0 better, 220 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 117 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 16 | 0 | 0 | 0 | 6 | 6 | 0 |
| hero suit | 16 | 0 | 0 | 0 | 6 | 6 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 539 | 0 | 0 | 0 | 12 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1051.6 / 2154.1 / 2775.5 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 100.9 / 291.6 / 328.9 | 24 |
| camera path: tone | 9.1 / 37.0 / 47.1 | 24 |
| camera path: warp | 5.7 / 15.8 / 25.9 | 24 |
| reader: cards | 29.9 / 221.0 / 376.2 | 24 |
| reader: layout | 284.5 / 786.7 / 806.7 | 24 |
| reader: ocr | 1198.4 / 3235.7 / 6443.7 | 24 |
| read (whole, confirmations included) | 1481.1 / 3540.6 / 7253.0 | 24 |
| end to end (acquire + read) | 2808.3 / 4825.4 / 8568.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3277.8 / 7821.1 / 11708.9.
Whole run (both reads of every picture, stability reads): CPU 98.4 s (4101 ms per picture), wall 80.4 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '8'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '8'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '8'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '8'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 7', true '8'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'h'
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
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 7.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 7.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 7.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308133; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 1 (0.69%) | 0 (0.00%) | 143 (99.31%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 81 (64.29%) | 0 (0.00%) | 45 (35.71%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| hero suit | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 771 | 109 (14.14%) | 0 (0.00%) | 662 (85.86%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 23/24 (blurred 14, glare 9). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 1 accepted pictures alone: 24.14% correct, 0 incorrect, 22 missing; complete game states 0/1.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 3.927 / 7.117 / 7.282 |
| glare | 0.000 / 0.662 / 0.666 |
| exposure | 0.172 / 0.680 / 0.680 |
| residual | 0.068 / 0.068 / 0.068 |
| sharpness | 69.270 / 178.710 / 207.402 |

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
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 649 worse, 0 better, 122 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 143 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 24 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 649 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 998.3 / 2141.8 / 2262.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 75.7 / 436.7 / 516.1 | 24 |
| camera path: tone | 10.2 / 31.1 / 31.6 | 24 |
| camera path: warp | 7.0 / 18.4 / 19.8 | 24 |
| reader: cards | 2.8 / 2.8 / 2.8 | 1 |
| reader: layout | 370.7 / 370.7 / 370.7 | 1 |
| reader: ocr | 1177.2 / 1177.2 / 1177.2 | 1 |
| read (whole, confirmations included) | 1550.8 / 1550.8 / 1550.8 | 1 |
| end to end (acquire + read) | 2859.1 / 2859.1 / 2859.1 | 1 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 712.5 / 1708.2 / 3209.8.
Whole run (both reads of every picture, stability reads): CPU 24.2 s (1010 ms per picture), wall 30.6 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- in hand | capture: examples/camera_bad/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_bad/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_bad/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_bad/position_capture_2.png: read None, true 'UTG'
- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 897 (62.29%) | 0 (0.00%) | 543 (37.71%) | - | - |
| stack | 1440 | 799 (55.49%) | 1 (0.07%) | 640 (44.44%) | 0.92 | 0.91 |
| bet | 1260 | 1028 (81.59%) | 8 (0.63%) | 224 (17.78%) | 0.80 | 0.82 |
| in hand | 1050 | 509 (48.48%) | 60 (5.71%) | 481 (45.81%) | 0.79 | 0.75 |
| position | 1260 | 588 (46.67%) | 8 (0.63%) | 664 (52.70%) | 0.83 | 0.83 |
| hero rank | 300 | 177 (59.00%) | 2 (0.67%) | 121 (40.33%) | 1.00 | 1.00 |
| hero suit | 300 | 177 (59.00%) | 2 (0.67%) | 121 (40.33%) | 1.00 | 1.00 |
| board count | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 150 | 80 (53.33%) | 3 (2.00%) | 67 (44.67%) | 0.86 | 0.85 |
| acting seat | 180 | 102 (56.67%) | 0 (0.00%) | 78 (43.33%) | - | - |
| to call | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 0.87 | - |
| hero to act | 150 | 144 (96.00%) | 0 (0.00%) | 6 (4.00%) | 0.93 | - |
| **all fields** | 7710 | 4673 (60.61%) | 84 (1.09%) | 2953 (38.30%) |  |  |
| button (the button seat's position, counted above) | 210 | 100 (47.62%) | 0 (0.00%) | 110 (52.38%) |  |  |

Complete game states (every field correct): 64/240 (26.67%)
