# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wireframe, tags, portrait
- hands per layout: 1
- seed: 1308113
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308113; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 135 (93.75%) | 0 (0.00%) | 9 (6.25%) | - | - |
| stack | 144 | 134 (93.06%) | 0 (0.00%) | 10 (6.94%) | 0.92 | - |
| bet | 126 | 121 (96.03%) | 0 (0.00%) | 5 (3.97%) | 0.79 | - |
| in hand | 105 | 84 (80.00%) | 12 (11.43%) | 9 (8.57%) | 0.79 | 0.75 |
| position | 126 | 110 (87.30%) | 3 (2.38%) | 13 (10.32%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.88 | - |
| acting seat | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 632 (89.27%) | 15 (2.12%) | 61 (8.62%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 64 worse, 0 better, 644 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 64 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 889.0 / 2529.6 / 2646.4 | 24 |
| reader: cards | 12.9 / 141.0 / 151.2 | 24 |
| reader: layout | 335.6 / 613.0 / 690.6 | 24 |
| reader: ocr | 2262.2 / 3437.3 / 3612.6 | 24 |
| read (whole, confirmations included) | 2850.1 / 4098.1 / 4802.5 | 24 |
| end to end (acquire + read) | 3897.3 / 5439.1 / 5744.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4788.7 / 6612.6 / 8728.7.
Whole run (both reads of every picture, stability reads): CPU 214.7 s (8947 ms per picture), wall 156.7 s, peak memory of the process so far 717 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308113; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 135 (93.75%) | 0 (0.00%) | 9 (6.25%) | - | - |
| stack | 144 | 128 (88.89%) | 0 (0.00%) | 16 (11.11%) | 0.92 | - |
| bet | 126 | 123 (97.62%) | 0 (0.00%) | 3 (2.38%) | 0.79 | - |
| in hand | 105 | 87 (82.86%) | 10 (9.52%) | 8 (7.62%) | 0.79 | 0.75 |
| position | 126 | 99 (78.57%) | 0 (0.00%) | 27 (21.43%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 621 (87.71%) | 10 (1.41%) | 77 (10.88%) |  |  |
| button (the button seat's position, counted above) | 21 | 17 (80.95%) | 0 (0.00%) | 4 (19.05%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.123 / 1.580 / 1.621 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.170 / 0.178 / 0.180 |
| residual | 0.067 / 0.071 / 0.071 |
| sharpness | 193.585 / 339.938 / 369.652 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 75 worse, 0 better, 633 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 75 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 697.4 / 1200.4 / 1333.5 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 54.0 / 216.4 / 246.1 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 5.1 / 18.7 / 20.6 | 24 |
| reader: cards | 5.4 / 84.6 / 85.9 | 24 |
| reader: layout | 287.5 / 644.9 / 686.2 | 24 |
| reader: ocr | 2000.6 / 4884.8 / 5787.8 | 24 |
| read (whole, confirmations included) | 2329.8 / 5394.8 / 6148.8 | 24 |
| end to end (acquire + read) | 3031.4 / 6455.3 / 7061.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4455.3 / 9075.6 / 11001.2.
Whole run (both reads of every picture, stability reads): CPU 132.5 s (5522 ms per picture), wall 90.9 s, peak memory of the process so far 748 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 8.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- hero rank | card recognition: examples/camera_phone-nominal_geom/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | card recognition: examples/camera_phone-nominal_geom/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'BTN'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308113; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 134 (93.06%) | 0 (0.00%) | 10 (6.94%) | - | - |
| stack | 144 | 131 (90.97%) | 0 (0.00%) | 13 (9.03%) | 0.92 | - |
| bet | 126 | 121 (96.03%) | 1 (0.79%) | 4 (3.17%) | 0.80 | 0.75 |
| in hand | 105 | 90 (85.71%) | 6 (5.71%) | 9 (8.57%) | 0.79 | 0.75 |
| position | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.87 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 609 (86.02%) | 7 (0.99%) | 92 (12.99%) |  |  |
| button (the button seat's position, counted above) | 21 | 14 (66.67%) | 0 (0.00%) | 7 (33.33%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.140 / 1.671 / 1.777 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.170 / 0.178 / 0.180 |
| residual | 0.067 / 0.071 / 0.071 |
| sharpness | 253.221 / 402.288 / 436.557 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 87 worse, 0 better, 621 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 87 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 607.1 / 1477.5 / 2126.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 62.9 / 285.0 / 341.8 | 24 |
| camera path: tone | 6.9 / 31.7 / 83.5 | 24 |
| camera path: warp | 5.2 / 20.4 / 21.8 | 24 |
| reader: cards | 6.2 / 99.7 / 156.6 | 24 |
| reader: layout | 296.5 / 685.9 / 768.5 | 24 |
| reader: ocr | 1618.4 / 5757.4 / 7238.5 | 24 |
| read (whole, confirmations included) | 2035.9 / 6517.7 / 7958.8 | 24 |
| end to end (acquire + read) | 2865.1 / 7910.0 / 8938.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4535.1 / 9953.3 / 11131.9.
Whole run (both reads of every picture, stability reads): CPU 124.1 s (5169 ms per picture), wall 84.2 s, peak memory of the process so far 748 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 8.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308113; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 134 (93.06%) | 0 (0.00%) | 10 (6.94%) | - | - |
| stack | 144 | 131 (90.97%) | 0 (0.00%) | 13 (9.03%) | 0.92 | - |
| bet | 126 | 121 (96.03%) | 1 (0.79%) | 4 (3.17%) | 0.80 | 0.75 |
| in hand | 105 | 90 (85.71%) | 6 (5.71%) | 9 (8.57%) | 0.79 | 0.75 |
| position | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.87 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 609 (86.02%) | 7 (0.99%) | 92 (12.99%) |  |  |
| button (the button seat's position, counted above) | 21 | 14 (66.67%) | 0 (0.00%) | 7 (33.33%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.140 / 1.671 / 1.777 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.170 / 0.178 / 0.180 |
| residual | 0.067 / 0.071 / 0.071 |
| sharpness | 253.221 / 402.288 / 436.557 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 87 worse, 0 better, 621 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 87 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 889.6 / 1689.2 / 1949.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 100.3 / 234.3 / 283.4 | 24 |
| camera path: tone | 11.1 / 25.1 / 25.4 | 24 |
| camera path: warp | 8.1 / 17.8 / 23.8 | 24 |
| reader: cards | 6.4 / 145.4 / 159.1 | 24 |
| reader: layout | 449.0 / 988.9 / 1004.6 | 24 |
| reader: ocr | 2351.6 / 4477.8 / 5527.7 | 24 |
| read (whole, confirmations included) | 2976.7 / 4996.4 / 5971.3 | 24 |
| end to end (acquire + read) | 4036.8 / 6191.1 / 7553.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4286.8 / 9064.8 / 10410.9.
Whole run (both reads of every picture, stability reads): CPU 121.8 s (5074 ms per picture), wall 97.1 s, peak memory of the process so far 748 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 8.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308113; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 102 (70.83%) | 0 (0.00%) | 42 (29.17%) | - | - |
| stack | 144 | 83 (57.64%) | 1 (0.69%) | 60 (41.67%) | 0.92 | 0.85 |
| bet | 126 | 97 (76.98%) | 7 (5.56%) | 22 (17.46%) | 0.79 | 0.75 |
| in hand | 105 | 42 (40.00%) | 18 (17.14%) | 45 (42.86%) | 0.80 | 0.75 |
| position | 126 | 77 (61.11%) | 0 (0.00%) | 49 (38.89%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.90 | - |
| acting seat | 18 | 7 (38.89%) | 1 (5.56%) | 10 (55.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 708 | 439 (62.01%) | 27 (3.81%) | 242 (34.18%) |  |  |
| button (the button seat's position, counted above) | 21 | 13 (61.90%) | 0 (0.00%) | 8 (38.10%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 257 worse, 0 better, 451 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 4 | 2 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 4 | 2 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 257 | 0 | 0 | 0 | 8 | 4 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 935.7 / 1966.1 / 2210.3 | 24 |
| reader: cards | 7.1 / 334.8 / 484.7 | 24 |
| reader: layout | 227.9 / 438.3 / 565.6 | 24 |
| reader: ocr | 1899.4 / 3136.7 / 3434.4 | 24 |
| read (whole, confirmations included) | 2282.8 / 5565.3 / 6223.9 | 24 |
| end to end (acquire + read) | 3249.4 / 6740.3 / 7133.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4551.7 / 9901.8 / 11921.8.
Whole run (both reads of every picture, stability reads): CPU 120.5 s (5022 ms per picture), wall 88.7 s, peak memory of the process so far 748 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read 3, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_2.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308113; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 101 (70.14%) | 0 (0.00%) | 43 (29.86%) | - | - |
| stack | 144 | 84 (58.33%) | 1 (0.69%) | 59 (40.97%) | 0.92 | 0.92 |
| bet | 126 | 99 (78.57%) | 2 (1.59%) | 25 (19.84%) | 0.78 | 0.75 |
| in hand | 105 | 47 (44.76%) | 15 (14.29%) | 43 (40.95%) | 0.80 | 0.75 |
| position | 126 | 70 (55.56%) | 0 (0.00%) | 56 (44.44%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.88 | - |
| acting seat | 18 | 8 (44.44%) | 0 (0.00%) | 10 (55.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 708 | 440 (62.15%) | 18 (2.54%) | 250 (35.31%) |  |  |
| button (the button seat's position, counted above) | 21 | 12 (57.14%) | 0 (0.00%) | 9 (42.86%) |  |  |

Complete game states (every field correct): 1/24 (4.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.507 / 2.248 / 2.327 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.178 / 0.180 |
| residual | 0.162 / 0.163 / 0.163 |
| sharpness | 90.720 / 141.334 / 163.637 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 256 worse, 0 better, 452 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 43 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 58 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 56 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 4 | 2 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 4 | 2 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 256 | 0 | 0 | 0 | 8 | 4 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 856.0 / 2448.9 / 3354.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 80.4 / 415.5 / 481.4 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 7.7 / 22.2 / 25.1 | 24 |
| reader: cards | 8.0 / 83.8 / 184.0 | 24 |
| reader: layout | 305.8 / 577.6 / 585.2 | 24 |
| reader: ocr | 1885.2 / 3116.6 / 3443.4 | 24 |
| read (whole, confirmations included) | 2431.9 / 3997.8 / 5653.1 | 24 |
| end to end (acquire + read) | 3773.2 / 4710.0 / 7118.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4603.8 / 7162.1 / 10424.8.
Whole run (both reads of every picture, stability reads): CPU 122.5 s (5106 ms per picture), wall 92.7 s, peak memory of the process so far 755 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_2.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308113; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 56 (38.89%) | 0 (0.00%) | 88 (61.11%) | - | - |
| stack | 144 | 39 (27.08%) | 1 (0.69%) | 104 (72.22%) | 0.92 | 0.85 |
| bet | 126 | 90 (71.43%) | 4 (3.17%) | 32 (25.40%) | 0.81 | 0.82 |
| in hand | 105 | 25 (23.81%) | 3 (2.86%) | 77 (73.33%) | 0.80 | 0.75 |
| position | 126 | 18 (14.29%) | 7 (5.56%) | 101 (80.16%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.87 | - |
| acting seat | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| **all fields** | 708 | 268 (37.85%) | 15 (2.12%) | 425 (60.03%) |  |  |
| button (the button seat's position, counted above) | 21 | 7 (33.33%) | 0 (0.00%) | 14 (66.67%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.606 / 2.444 / 2.524 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.178 / 0.180 |
| residual | 0.162 / 0.163 / 0.163 |
| sharpness | 364.479 / 498.278 / 509.630 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 428 worse, 0 better, 280 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 88 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 80 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 428 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1083.7 / 1684.9 / 3137.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 110.1 / 341.6 / 350.0 | 24 |
| camera path: tone | 10.2 / 39.3 / 43.8 | 24 |
| camera path: warp | 8.4 / 17.5 / 19.6 | 24 |
| reader: cards | 12.6 / 250.8 / 273.7 | 24 |
| reader: layout | 1031.4 / 1903.8 / 2496.2 | 24 |
| reader: ocr | 2417.5 / 3240.1 / 3396.9 | 24 |
| read (whole, confirmations included) | 3258.3 / 5317.1 / 5415.6 | 24 |
| end to end (acquire + read) | 4519.8 / 6144.5 / 6340.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5499.3 / 7876.6 / 8513.6.
Whole run (both reads of every picture, stability reads): CPU 140.3 s (5845 ms per picture), wall 113.2 s, peak memory of the process so far 840 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read 1.0, true 0.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 4', true '6'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 2.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308113; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 56 (38.89%) | 0 (0.00%) | 88 (61.11%) | - | - |
| stack | 144 | 39 (27.08%) | 1 (0.69%) | 104 (72.22%) | 0.92 | 0.85 |
| bet | 126 | 90 (71.43%) | 4 (3.17%) | 32 (25.40%) | 0.81 | 0.82 |
| in hand | 105 | 25 (23.81%) | 3 (2.86%) | 77 (73.33%) | 0.80 | 0.75 |
| position | 126 | 18 (14.29%) | 7 (5.56%) | 101 (80.16%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.87 | - |
| acting seat | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| **all fields** | 708 | 268 (37.85%) | 15 (2.12%) | 425 (60.03%) |  |  |
| button (the button seat's position, counted above) | 21 | 7 (33.33%) | 0 (0.00%) | 14 (66.67%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.606 / 2.444 / 2.524 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.178 / 0.180 |
| residual | 0.162 / 0.163 / 0.163 |
| sharpness | 364.479 / 498.278 / 509.630 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 428 worse, 0 better, 280 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 88 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 80 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 428 | 0 | 0 | 0 | 2 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1375.8 / 2482.0 / 2695.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 112.4 / 276.5 / 298.1 | 24 |
| camera path: tone | 8.8 / 25.2 / 26.4 | 24 |
| camera path: warp | 7.5 / 15.7 / 18.8 | 24 |
| reader: cards | 11.5 / 249.0 / 308.8 | 24 |
| reader: layout | 918.4 / 1842.5 / 2035.4 | 24 |
| reader: ocr | 1957.0 / 3872.3 / 4316.4 | 24 |
| read (whole, confirmations included) | 2999.3 / 5283.8 / 5617.1 | 24 |
| end to end (acquire + read) | 4738.9 / 6293.8 / 6623.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5809.8 / 8026.7 / 8243.8.
Whole run (both reads of every picture, stability reads): CPU 142.1 s (5920 ms per picture), wall 115.6 s, peak memory of the process so far 840 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 1.0, true 0.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read 1.0, true 0.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 4', true '6'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 2.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308113; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 24 (16.67%) | 0 (0.00%) | 120 (83.33%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | - | - |
| **all fields** | 708 | 117 (16.53%) | 0 (0.00%) | 591 (83.47%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.767 / 7.525 / 8.683 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.176 / 0.184 / 0.185 |
| residual | 0.061 / 0.061 / 0.061 |
| sharpness | 82.895 / 152.968 / 177.170 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 579 worse, 0 better, 129 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 120 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 5 | 1 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 5 | 1 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 579 | 0 | 0 | 0 | 10 | 2 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1105.6 / 1679.9 / 2623.0 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 79.4 / 219.5 / 281.2 | 24 |
| camera path: tone | 11.6 / 31.8 / 33.0 | 24 |
| camera path: warp | 6.0 / 16.8 / 20.3 | 24 |
| reader: cards | 4.6 / 30.3 / 82.2 | 24 |
| reader: layout | 421.6 / 851.0 / 897.7 | 24 |
| reader: ocr | 1028.2 / 1900.3 / 2366.3 | 24 |
| read (whole, confirmations included) | 1487.4 / 2726.4 / 3026.0 | 24 |
| end to end (acquire + read) | 2544.2 / 4445.6 / 4987.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3068.8 / 4144.4 / 4203.7.
Whole run (both reads of every picture, stability reads): CPU 80.3 s (3344 ms per picture), wall 70.9 s, peak memory of the process so far 840 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 4', true 'T'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 'h'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BTN'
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

## Channel: camera:bad (camera_sim profile bad, rig seed 1308113; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | - | - |
| **all fields** | 708 | 93 (13.14%) | 0 (0.00%) | 615 (86.86%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (blurred 24). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.767 / 7.525 / 8.683 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.176 / 0.184 / 0.185 |
| residual | 0.061 / 0.061 / 0.061 |
| sharpness | 82.895 / 152.968 / 177.170 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 696 (98.31%) | 0 (0.00%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 603 worse, 0 better, 105 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 603 | 0 | 0 | 0 | 12 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1122.6 / 1712.2 / 2995.5 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 100.5 / 238.0 / 257.5 | 24 |
| camera path: tone | 15.4 / 35.7 / 37.4 | 24 |
| camera path: warp | 7.7 / 21.7 / 22.7 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 640.1 / 1250.0 / 1502.8.
Whole run (both reads of every picture, stability reads): CPU 18.2 s (758 ms per picture), wall 27.9 s, peak memory of the process so far 840 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 877 (60.90%) | 0 (0.00%) | 563 (39.10%) | - | - |
| stack | 1440 | 769 (53.40%) | 4 (0.28%) | 667 (46.32%) | 0.92 | 0.87 |
| bet | 1260 | 1030 (81.75%) | 19 (1.51%) | 211 (16.75%) | 0.79 | 0.78 |
| in hand | 1050 | 490 (46.67%) | 73 (6.95%) | 487 (46.38%) | 0.79 | 0.75 |
| position | 1260 | 560 (44.44%) | 17 (1.35%) | 683 (54.21%) | 0.83 | 0.83 |
| hero rank | 120 | 48 (40.00%) | 0 (0.00%) | 72 (60.00%) | 1.00 | - |
| hero suit | 120 | 48 (40.00%) | 0 (0.00%) | 72 (60.00%) | 1.00 | - |
| board count | 60 | 60 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 60 | 37 (61.67%) | 0 (0.00%) | 23 (38.33%) | 0.88 | - |
| acting seat | 180 | 101 (56.11%) | 1 (0.56%) | 78 (43.33%) | - | - |
| to call | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 0.86 | - |
| hero to act | 60 | 54 (90.00%) | 0 (0.00%) | 6 (10.00%) | 0.92 | - |
| **all fields** | 7080 | 4096 (57.85%) | 114 (1.61%) | 2870 (40.54%) |  |  |
| button (the button seat's position, counted above) | 210 | 104 (49.52%) | 0 (0.00%) | 106 (50.48%) |  |  |

Complete game states (every field correct): 55/240 (22.92%)
