# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: compact, avatars, eight
- hands per layout: 1
- seed: 1308103
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308103; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 158 (97.53%) | 0 (0.00%) | 4 (2.47%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 2 (1.67%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 144 | 138 (95.83%) | 0 (0.00%) | 6 (4.17%) | 0.83 | - |
| hero rank | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| hero suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 7 (77.78%) | 0 (0.00%) | 2 (22.22%) | 0.85 | - |
| acting seat | 22 | 19 (86.36%) | 1 (4.55%) | 2 (9.09%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 820 | 787 (95.98%) | 3 (0.37%) | 30 (3.66%) |  |  |
| button (the button seat's position, counted above) | 24 | 23 (95.83%) | 0 (0.00%) | 1 (4.17%) |  |  |

Complete game states (every field correct): 18/27 (66.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 22 worse, 11 better, 786 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 16 | 0 | 0 | 0 | 0 | 16 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 928.5 / 1944.5 / 2578.5 | 27 |
| reader: cards | 14.1 / 124.9 / 151.7 | 27 |
| reader: layout | 533.6 / 995.7 / 1052.7 | 27 |
| reader: ocr | 2175.4 / 3962.8 / 4353.8 | 27 |
| read (whole, confirmations included) | 2588.4 / 4529.1 / 4702.3 | 27 |
| end to end (acquire + read) | 3752.0 / 5612.9 / 5801.4 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4280.8 / 6156.5 / 6384.0.
Whole run (both reads of every picture, stability reads): CPU 221.6 s (8206 ms per picture), wall 177.1 s, peak memory of the process so far 707 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 0, true None
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 5.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308103; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 156 (96.30%) | 0 (0.00%) | 6 (3.70%) | - | - |
| stack | 162 | 150 (92.59%) | 0 (0.00%) | 12 (7.41%) | 0.92 | - |
| bet | 144 | 135 (93.75%) | 5 (3.47%) | 4 (2.78%) | 0.81 | 0.75 |
| in hand | 120 | 107 (89.17%) | 3 (2.50%) | 10 (8.33%) | 0.79 | 0.75 |
| position | 144 | 126 (87.50%) | 1 (0.69%) | 17 (11.81%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 4 (44.44%) | 2 (22.22%) | 3 (33.33%) | 0.84 | 0.85 |
| acting seat | 22 | 20 (90.91%) | 1 (4.55%) | 1 (4.55%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 820 | 743 (90.61%) | 12 (1.46%) | 65 (7.93%) |  |  |
| button (the button seat's position, counted above) | 24 | 22 (91.67%) | 0 (0.00%) | 2 (8.33%) |  |  |

Complete game states (every field correct): 11/27 (40.74%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.039 / 1.150 / 1.155 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.248 / 0.250 |
| residual | 0.068 / 0.070 / 0.070 |
| sharpness | 265.252 / 505.148 / 561.052 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 66 worse, 11 better, 742 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 64 | 0 | 0 | 0 | 0 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 893.1 / 2208.6 / 2692.9 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 95.2 / 187.4 / 194.4 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 8.6 / 16.9 / 18.0 | 27 |
| reader: cards | 14.5 / 111.1 / 120.0 | 27 |
| reader: layout | 408.9 / 721.8 / 805.0 | 27 |
| reader: ocr | 1651.9 / 2581.3 / 3589.4 | 27 |
| read (whole, confirmations included) | 2144.4 / 3268.5 / 4231.5 | 27 |
| end to end (acquire + read) | 3133.4 / 5081.9 / 5432.9 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3915.0 / 5173.0 / 6426.9.
Whole run (both reads of every picture, stability reads): CPU 109.4 s (4054 ms per picture), wall 91.8 s, peak memory of the process so far 707 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 1, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 8', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_1.png: read None, true 205.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308103; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 137 (84.57%) | 0 (0.00%) | 25 (15.43%) | - | - |
| stack | 162 | 131 (80.86%) | 0 (0.00%) | 31 (19.14%) | 0.92 | - |
| bet | 129 | 125 (96.90%) | 4 (3.10%) | 0 (0.00%) | 0.81 | 0.75 |
| in hand | 120 | 91 (75.83%) | 6 (5.00%) | 23 (19.17%) | 0.79 | 0.75 |
| position | 144 | 96 (66.67%) | 7 (4.86%) | 41 (28.47%) | 0.83 | 0.83 |
| hero rank | 18 | 8 (44.44%) | 2 (11.11%) | 8 (44.44%) | 1.00 | 1.00 |
| hero suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 5 (55.56%) | 1 (11.11%) | 3 (33.33%) | 0.84 | 0.85 |
| acting seat | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 804 | 643 (79.98%) | 20 (2.49%) | 141 (17.54%) |  |  |
| button (the button seat's position, counted above) | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) |  |  |

Complete game states (every field correct): 6/27 (22.22%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.088 / 1.208 / 1.214 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.248 / 0.250 |
| residual | 0.068 / 0.070 / 0.070 |
| sharpness | 288.471 / 639.192 / 692.644 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 151 worse, 11 better, 642 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 3 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 147 | 0 | 0 | 0 | 2 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 668.4 / 1540.3 / 2402.2 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 61.6 / 160.1 / 175.0 | 27 |
| camera path: tone | 7.8 / 22.9 / 26.1 | 27 |
| camera path: warp | 5.9 / 10.8 / 11.8 | 27 |
| reader: cards | 7.6 / 121.9 / 140.1 | 27 |
| reader: layout | 572.5 / 997.6 / 1036.3 | 27 |
| reader: ocr | 1973.1 / 2859.0 / 3402.6 | 27 |
| read (whole, confirmations included) | 2575.8 / 3665.0 / 4272.2 | 27 |
| end to end (acquire + read) | 3408.8 / 4741.8 / 5039.7 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4138.9 / 6189.6 / 7285.1.
Whole run (both reads of every picture, stability reads): CPU 119.2 s (4416 ms per picture), wall 99.0 s, peak memory of the process so far 707 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 1
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 7.0
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_1.png: read '5', true '9'
- hero rank | capture: examples/camera_phone-nominal_tone/hero_rank_capture_2.png: read '9', true '5'
- hero rank | card recognition: examples/camera_phone-nominal_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | capture: examples/camera_phone-nominal_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-nominal_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308103; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 137 (84.57%) | 0 (0.00%) | 25 (15.43%) | - | - |
| stack | 162 | 131 (80.86%) | 0 (0.00%) | 31 (19.14%) | 0.92 | - |
| bet | 129 | 125 (96.90%) | 4 (3.10%) | 0 (0.00%) | 0.81 | 0.75 |
| in hand | 120 | 91 (75.83%) | 6 (5.00%) | 23 (19.17%) | 0.79 | 0.75 |
| position | 144 | 96 (66.67%) | 7 (4.86%) | 41 (28.47%) | 0.83 | 0.83 |
| hero rank | 18 | 8 (44.44%) | 2 (11.11%) | 8 (44.44%) | 1.00 | 1.00 |
| hero suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 5 (55.56%) | 1 (11.11%) | 3 (33.33%) | 0.84 | 0.85 |
| acting seat | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 804 | 643 (79.98%) | 20 (2.49%) | 141 (17.54%) |  |  |
| button (the button seat's position, counted above) | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) |  |  |

Complete game states (every field correct): 6/27 (22.22%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.088 / 1.208 / 1.214 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.248 / 0.250 |
| residual | 0.068 / 0.070 / 0.070 |
| sharpness | 288.471 / 639.192 / 692.644 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 151 worse, 11 better, 642 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 3 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 147 | 0 | 0 | 0 | 2 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 885.8 / 2137.8 / 2520.9 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 68.6 / 245.6 / 263.4 | 27 |
| camera path: tone | 8.6 / 24.0 / 31.3 | 27 |
| camera path: warp | 5.9 / 19.6 / 23.3 | 27 |
| reader: cards | 13.5 / 130.3 / 143.7 | 27 |
| reader: layout | 623.0 / 985.1 / 1259.3 | 27 |
| reader: ocr | 1800.6 / 4127.6 / 4230.8 | 27 |
| read (whole, confirmations included) | 2620.2 / 4620.2 / 5445.6 | 27 |
| end to end (acquire + read) | 3798.5 / 5891.7 / 6312.9 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4224.1 / 7599.2 / 8082.9.
Whole run (both reads of every picture, stability reads): CPU 125.9 s (4663 ms per picture), wall 103.1 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 1
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 7.0
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_0.png: read None, true '5'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_1.png: read '5', true '9'
- hero rank | capture: examples/camera_phone-nominal/hero_rank_capture_2.png: read '9', true '5'
- hero rank | card recognition: examples/camera_phone-nominal/hero_rank_card_0.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | capture: examples/camera_phone-nominal/hero_suit_capture_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-nominal/hero_suit_card_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308103; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 132 (81.48%) | 0 (0.00%) | 30 (18.52%) | - | - |
| stack | 162 | 110 (67.90%) | 2 (1.23%) | 50 (30.86%) | 0.92 | 0.88 |
| bet | 143 | 101 (70.63%) | 8 (5.59%) | 34 (23.78%) | 0.83 | 0.75 |
| in hand | 120 | 85 (70.83%) | 8 (6.67%) | 27 (22.50%) | 0.78 | 0.75 |
| position | 144 | 92 (63.89%) | 9 (6.25%) | 43 (29.86%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 1 (11.11%) | 5 (55.56%) | 0.87 | 0.85 |
| acting seat | 21 | 16 (76.19%) | 1 (4.76%) | 4 (19.05%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 818 | 584 (71.39%) | 29 (3.55%) | 205 (25.06%) |  |  |
| button (the button seat's position, counted above) | 24 | 18 (75.00%) | 2 (8.33%) | 4 (16.67%) |  |  |

Complete game states (every field correct): 5/27 (18.52%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 224 worse, 10 better, 584 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 41 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 52 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 221 | 0 | 0 | 0 | 0 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1009.7 / 2336.8 / 2897.6 | 27 |
| reader: cards | 12.0 / 583.0 / 709.9 | 27 |
| reader: layout | 373.0 / 694.2 / 749.9 | 27 |
| reader: ocr | 2306.4 / 4018.8 / 4634.5 | 27 |
| read (whole, confirmations included) | 3098.5 / 5097.6 / 8352.4 | 27 |
| end to end (acquire + read) | 3974.7 / 7279.8 / 10012.5 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4828.7 / 8141.6 / 13699.7.
Whole run (both reads of every picture, stability reads): CPU 148.1 s (5485 ms per picture), wall 121.2 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 8', true '9'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308103; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 142 (87.65%) | 0 (0.00%) | 20 (12.35%) | - | - |
| stack | 162 | 107 (66.05%) | 1 (0.62%) | 54 (33.33%) | 0.92 | 0.86 |
| bet | 137 | 97 (70.80%) | 19 (13.87%) | 21 (15.33%) | 0.80 | 0.75 |
| in hand | 120 | 93 (77.50%) | 8 (6.67%) | 19 (15.83%) | 0.78 | 0.76 |
| position | 144 | 90 (62.50%) | 6 (4.17%) | 48 (33.33%) | 0.83 | 0.78 |
| hero rank | 18 | 6 (33.33%) | 2 (11.11%) | 10 (55.56%) | 1.00 | 1.00 |
| hero suit | 18 | 8 (44.44%) | 0 (0.00%) | 10 (55.56%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 2 (22.22%) | 1 (11.11%) | 6 (66.67%) | 0.86 | 0.85 |
| acting seat | 22 | 18 (81.82%) | 2 (9.09%) | 2 (9.09%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 813 | 584 (71.83%) | 39 (4.80%) | 190 (23.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) |  |  |

Complete game states (every field correct): 5/27 (18.52%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.383 / 1.682 / 1.814 |
| glare | 0.000 / 0.005 / 0.006 |
| exposure | 0.195 / 0.255 / 0.265 |
| residual | 0.176 / 0.182 / 0.182 |
| sharpness | 121.293 / 279.448 / 332.158 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 217 worse, 9 better, 586 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 54 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 39 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 5 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 3 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 212 | 1 | 0 | 0 | 0 | 14 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 971.4 / 1570.0 / 2276.9 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 84.4 / 185.7 / 211.5 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 7.1 / 16.6 / 19.4 | 27 |
| reader: cards | 10.1 / 87.0 / 97.8 | 27 |
| reader: layout | 422.4 / 853.8 / 895.9 | 27 |
| reader: ocr | 2468.0 / 3972.0 / 4110.4 | 27 |
| read (whole, confirmations included) | 2851.7 / 4554.1 / 4875.5 | 27 |
| end to end (acquire + read) | 4027.4 / 5611.4 / 5674.2 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4668.6 / 7468.1 / 7739.0.
Whole run (both reads of every picture, stability reads): CPU 142.5 s (5276 ms per picture), wall 112.3 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read 2, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read 0.0, true 2.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read '5', true '9'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read '9', true '5'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_2.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess J', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 8', true '9'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 198.0
- stack | layout: examples/camera_phone-hard_geom/stack_layout_0.png: read None, true 198.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308103; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 113 (69.75%) | 0 (0.00%) | 49 (30.25%) | - | - |
| stack | 162 | 79 (48.77%) | 1 (0.62%) | 82 (50.62%) | 0.92 | 0.89 |
| bet | 122 | 80 (65.57%) | 11 (9.02%) | 31 (25.41%) | 0.76 | 0.75 |
| in hand | 120 | 56 (46.67%) | 9 (7.50%) | 55 (45.83%) | 0.78 | 0.76 |
| position | 144 | 52 (36.11%) | 7 (4.86%) | 85 (59.03%) | 0.83 | 0.74 |
| hero rank | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| hero suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 21 | 16 (76.19%) | 0 (0.00%) | 5 (23.81%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 797 | 437 (54.83%) | 28 (3.51%) | 332 (41.66%) |  |  |
| button (the button seat's position, counted above) | 24 | 9 (37.50%) | 0 (0.00%) | 15 (62.50%) |  |  |

Complete game states (every field correct): 1/27 (3.70%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.502 / 1.800 / 1.949 |
| glare | 0.000 / 0.006 / 0.006 |
| exposure | 0.195 / 0.255 / 0.265 |
| residual | 0.176 / 0.182 / 0.182 |
| sharpness | 239.307 / 525.325 / 557.835 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 348 worse, 9 better, 440 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 82 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 41 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 346 | 1 | 0 | 0 | 4 | 8 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1023.6 / 2194.8 / 2842.0 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 96.7 / 199.8 / 226.0 | 27 |
| camera path: tone | 7.3 / 29.4 / 34.6 | 27 |
| camera path: warp | 6.9 / 14.8 / 15.5 | 27 |
| reader: cards | 8.4 / 132.3 / 154.1 | 27 |
| reader: layout | 924.8 / 1395.4 / 1675.6 | 27 |
| reader: ocr | 2287.2 / 3839.6 / 4085.1 | 27 |
| read (whole, confirmations included) | 3441.4 / 4949.8 / 5075.2 | 27 |
| end to end (acquire + read) | 4712.0 / 5911.5 / 6557.6 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4817.4 / 7544.9 / 8422.6.
Whole run (both reads of every picture, stability reads): CPU 142.0 s (5259 ms per picture), wall 128.7 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_0.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_1.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 8', true '9'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- stack | layout: examples/camera_phone-hard_tone/stack_layout_0.png: read None, true 198.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308103; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 113 (69.75%) | 0 (0.00%) | 49 (30.25%) | - | - |
| stack | 162 | 79 (48.77%) | 1 (0.62%) | 82 (50.62%) | 0.92 | 0.89 |
| bet | 122 | 80 (65.57%) | 11 (9.02%) | 31 (25.41%) | 0.76 | 0.75 |
| in hand | 120 | 56 (46.67%) | 9 (7.50%) | 55 (45.83%) | 0.78 | 0.76 |
| position | 144 | 52 (36.11%) | 7 (4.86%) | 85 (59.03%) | 0.83 | 0.74 |
| hero rank | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| hero suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 21 | 16 (76.19%) | 0 (0.00%) | 5 (23.81%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 797 | 437 (54.83%) | 28 (3.51%) | 332 (41.66%) |  |  |
| button (the button seat's position, counted above) | 24 | 9 (37.50%) | 0 (0.00%) | 15 (62.50%) |  |  |

Complete game states (every field correct): 1/27 (3.70%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.502 / 1.800 / 1.949 |
| glare | 0.000 / 0.006 / 0.006 |
| exposure | 0.195 / 0.255 / 0.265 |
| residual | 0.176 / 0.182 / 0.182 |
| sharpness | 239.307 / 525.325 / 557.835 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 348 worse, 9 better, 440 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 82 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 41 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 346 | 1 | 0 | 0 | 4 | 8 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 870.7 / 1788.1 / 1934.8 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 102.9 / 203.1 / 231.1 | 27 |
| camera path: tone | 11.2 / 23.6 / 30.2 | 27 |
| camera path: warp | 8.1 / 15.5 / 17.0 | 27 |
| reader: cards | 9.9 / 144.0 / 208.2 | 27 |
| reader: layout | 958.8 / 1450.1 / 1508.3 | 27 |
| reader: ocr | 2036.7 / 3640.6 / 4005.3 | 27 |
| read (whole, confirmations included) | 3061.6 / 5230.4 / 6309.0 | 27 |
| end to end (acquire + read) | 3902.3 / 5914.8 / 6937.0 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4637.8 / 8133.4 / 8810.3.
Whole run (both reads of every picture, stability reads): CPU 135.8 s (5029 ms per picture), wall 113.3 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_0.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read None, true '5'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '9'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_1.png: read None, true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 8', true '9'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_1.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- stack | layout: examples/camera_phone-hard/stack_layout_0.png: read None, true 198.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308103; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 60 (37.04%) | 0 (0.00%) | 102 (62.96%) | - | - |
| stack | 162 | 44 (27.16%) | 0 (0.00%) | 118 (72.84%) | 0.92 | - |
| bet | 122 | 79 (64.75%) | 2 (1.64%) | 41 (33.61%) | 0.79 | 0.75 |
| in hand | 120 | 14 (11.67%) | 5 (4.17%) | 101 (84.17%) | 0.78 | 0.75 |
| position | 144 | 0 (0.00%) | 4 (2.78%) | 140 (97.22%) | - | 0.83 |
| hero rank | 18 | 2 (11.11%) | 1 (5.56%) | 15 (83.33%) | 1.00 | 1.00 |
| hero suit | 18 | 3 (16.67%) | 0 (0.00%) | 15 (83.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 21 | 2 (9.52%) | 0 (0.00%) | 19 (90.48%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 797 | 219 (27.48%) | 12 (1.51%) | 566 (71.02%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 1 (4.17%) | 23 (95.83%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.353 / 7.409 / 7.800 |
| glare | 0.000 / 0.676 / 0.691 |
| exposure | 0.233 / 0.709 / 0.722 |
| residual | 0.065 / 0.073 / 0.073 |
| sharpness | 88.887 / 174.559 / 313.774 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 559 worse, 3 better, 235 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 100 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 116 | 2 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 104 | 2 | 0 | 0 | 0 | 0 | 0 |
| position | 140 | 2 | 0 | 0 | 0 | 0 | 2 |
| hero rank | 11 | 0 | 0 | 0 | 4 | 1 | 0 |
| hero suit | 11 | 0 | 0 | 0 | 3 | 1 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 558 | 8 | 0 | 0 | 7 | 2 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 972.0 / 1885.3 / 2088.8 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 71.9 / 221.4 / 261.2 | 27 |
| camera path: tone | 9.3 / 27.2 / 38.4 | 27 |
| camera path: warp | 6.8 / 18.0 / 37.6 | 27 |
| reader: cards | 29.4 / 190.8 / 586.8 | 27 |
| reader: layout | 381.7 / 896.0 / 1144.7 | 27 |
| reader: ocr | 1136.8 / 2221.6 / 2994.5 | 27 |
| read (whole, confirmations included) | 1728.2 / 3488.7 / 5317.3 | 27 |
| end to end (acquire + read) | 2666.2 / 4527.4 / 6165.9 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3319.2 / 4671.9 / 7349.8.
Whole run (both reads of every picture, stability reads): CPU 95.4 s (3535 ms per picture), wall 85.9 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_0.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read 'J', true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 6', true '9'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | layout: examples/camera_bad_tone/in_hand_layout_0.png: read None, true False
- in hand | layout: examples/camera_bad_tone/in_hand_layout_1.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'SB'
- position | layout: examples/camera_bad_tone/position_layout_0.png: read None, true 'BB'
- position | layout: examples/camera_bad_tone/position_layout_1.png: read None, true 'BB'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/camera_bad_tone/position_reader_1.png: read None, true 'UTG'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_bad_tone/seat_layout_0.png: read None, true 'Jasper'
- seat | layout: examples/camera_bad_tone/seat_layout_1.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- stack | layout: examples/camera_bad_tone/stack_layout_0.png: read None, true 198.0
- stack | layout: examples/camera_bad_tone/stack_layout_1.png: read None, true 198.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308103; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| stack | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| bet | 122 | 78 (63.93%) | 0 (0.00%) | 44 (36.07%) | - | - |
| in hand | 120 | 0 (0.00%) | 0 (0.00%) | 120 (100.00%) | - | - |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| hero suit | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 797 | 93 (11.67%) | 0 (0.00%) | 704 (88.33%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Pictures refused by the channel: 27/27 (blurred 15, glare 12). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.353 / 7.409 / 7.800 |
| glare | 0.000 / 0.676 / 0.691 |
| exposure | 0.233 / 0.709 / 0.722 |
| residual | 0.065 / 0.073 / 0.073 |
| sharpness | 88.887 / 174.559 / 313.774 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | - | - |
| stack | 162 | 160 (98.77%) | 0 (0.00%) | 2 (1.23%) | 0.92 | - |
| bet | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.82 | - |
| in hand | 120 | 118 (98.33%) | 0 (0.00%) | 2 (1.67%) | 0.78 | - |
| position | 144 | 140 (97.22%) | 2 (1.39%) | 2 (1.39%) | 0.83 | 0.83 |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 798 (97.44%) | 2 (0.24%) | 19 (2.32%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 683 worse, 2 better, 112 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 160 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 160 | 2 | 0 | 0 | 0 | 0 | 0 |
| bet | 43 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 118 | 2 | 0 | 0 | 0 | 0 | 0 |
| position | 140 | 2 | 0 | 0 | 0 | 0 | 2 |
| hero rank | 13 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 13 | 0 | 0 | 0 | 5 | 0 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 683 | 8 | 0 | 0 | 10 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 868.5 / 1364.6 / 1897.4 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 61.8 / 138.5 / 162.0 | 27 |
| camera path: tone | 8.2 / 19.3 / 23.1 | 27 |
| camera path: warp | 5.4 / 11.9 / 16.1 | 27 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 557.4 / 1156.1 / 1186.8.
Whole run (both reads of every picture, stability reads): CPU 17.9 s (664 ms per picture), wall 26.0 s, peak memory of the process so far 744 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1620 | 1152 (71.11%) | 0 (0.00%) | 468 (28.89%) | - | - |
| stack | 1620 | 989 (61.05%) | 5 (0.31%) | 626 (38.64%) | 0.92 | 0.88 |
| bet | 1314 | 1044 (79.45%) | 64 (4.87%) | 206 (15.68%) | 0.81 | 0.75 |
| in hand | 1200 | 711 (59.25%) | 56 (4.67%) | 433 (36.08%) | 0.78 | 0.75 |
| position | 1440 | 742 (51.53%) | 48 (3.33%) | 650 (45.14%) | 0.83 | 0.80 |
| hero rank | 180 | 78 (43.33%) | 7 (3.89%) | 95 (52.78%) | 1.00 | 1.00 |
| hero suit | 180 | 85 (47.22%) | 0 (0.00%) | 95 (52.78%) | 1.00 | - |
| board count | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 90 | 26 (28.89%) | 6 (6.67%) | 58 (64.44%) | 0.85 | 0.85 |
| acting seat | 213 | 145 (68.08%) | 5 (2.35%) | 63 (29.58%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.87 | - |
| hero to act | 90 | 84 (93.33%) | 0 (0.00%) | 6 (6.67%) | 0.94 | - |
| **all fields** | 8067 | 5170 (64.09%) | 191 (2.37%) | 2706 (33.54%) |  |  |
| button (the button seat's position, counted above) | 240 | 135 (56.25%) | 3 (1.25%) | 102 (42.50%) |  |  |

Complete game states (every field correct): 53/270 (19.63%)
