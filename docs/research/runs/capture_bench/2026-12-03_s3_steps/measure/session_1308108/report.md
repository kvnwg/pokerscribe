# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: stock, lvtext, ninemax
- hands per layout: 1
- seed: 1308108
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308108; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | - | - |
| stack | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | 0.92 | - |
| bet | 108 | 104 (96.30%) | 4 (3.70%) | 0 (0.00%) | 0.77 | 0.75 |
| in hand | 90 | 73 (81.11%) | 1 (1.11%) | 16 (17.78%) | 0.78 | 0.75 |
| position | 108 | 105 (97.22%) | 2 (1.85%) | 1 (0.93%) | 0.83 | 0.83 |
| hero rank | 36 | 26 (72.22%) | 0 (0.00%) | 10 (27.78%) | 1.00 | - |
| hero suit | 36 | 26 (72.22%) | 0 (0.00%) | 10 (27.78%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 11 (61.11%) | 3 (16.67%) | 4 (22.22%) | 0.85 | 0.85 |
| acting seat | 17 | 13 (76.47%) | 2 (11.76%) | 2 (11.76%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 698 | 638 (91.40%) | 12 (1.72%) | 48 (6.88%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 5/21 (23.81%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 30 worse, 2 better, 664 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 20 | 0 | 0 | 0 | 0 | 20 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 992.6 / 2303.9 / 2333.2 | 21 |
| reader: cards | 103.3 / 694.6 / 916.0 | 21 |
| reader: layout | 652.5 / 1135.3 / 1357.2 | 21 |
| reader: ocr | 2251.8 / 6502.1 / 6721.9 | 21 |
| read (whole, confirmations included) | 3321.7 / 7444.7 / 7725.5 | 21 |
| end to end (acquire + read) | 4016.7 / 8895.5 / 9578.0 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5702.1 / 10915.3 / 11398.4.
Whole run (both reads of every picture, stability reads): CPU 225.5 s (10740 ms per picture), wall 162.4 s, peak memory of the process so far 692 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 3, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read 3, true None
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 4', true '4'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read 1.0, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308108; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.92 | - |
| bet | 108 | 102 (94.44%) | 6 (5.56%) | 0 (0.00%) | 0.77 | 0.77 |
| in hand | 90 | 78 (86.67%) | 2 (2.22%) | 10 (11.11%) | 0.78 | 0.75 |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| hero suit | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 10 (55.56%) | 3 (16.67%) | 5 (27.78%) | 0.85 | 0.85 |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 654 (93.97%) | 11 (1.58%) | 31 (4.45%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 9/21 (42.86%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.231 / 1.360 / 1.360 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.162 / 0.223 / 0.226 |
| residual | 0.069 / 0.072 / 0.072 |
| sharpness | 249.950 / 402.916 / 439.044 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 19 worse, 6 better, 671 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 11 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 14 | 0 | 0 | 0 | 0 | 14 | 14 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 996.7 / 1588.6 / 2142.0 | 21 |
| camera path: capture | 0.0 / 0.0 / 1.3 | 21 |
| camera path: quality | 87.6 / 153.8 / 154.0 | 21 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 21 |
| camera path: warp | 7.7 / 19.1 / 19.7 | 21 |
| reader: cards | 117.2 / 489.7 / 654.9 | 21 |
| reader: layout | 480.9 / 1101.1 / 1116.5 | 21 |
| reader: ocr | 2305.0 / 3346.5 / 4374.2 | 21 |
| read (whole, confirmations included) | 3147.4 / 4278.0 / 5788.0 | 21 |
| end to end (acquire + read) | 4035.2 / 5644.5 / 6938.2 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5355.6 / 7923.9 / 9363.6.
Whole run (both reads of every picture, stability reads): CPU 118.9 s (5661 ms per picture), wall 90.6 s, peak memory of the process so far 712 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 4', true '4'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read True, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read 1.0, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308108; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | - | - |
| stack | 126 | 118 (93.65%) | 0 (0.00%) | 8 (6.35%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 70 (77.78%) | 1 (1.11%) | 19 (21.11%) | 0.78 | 0.75 |
| position | 108 | 93 (86.11%) | 1 (0.93%) | 14 (12.96%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 16 | 14 (87.50%) | 1 (6.25%) | 1 (6.25%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 697 | 633 (90.82%) | 3 (0.43%) | 61 (8.75%) |  |  |
| button (the button seat's position, counted above) | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) |  |  |

Complete game states (every field correct): 10/21 (47.62%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.238 / 1.350 / 1.360 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.162 / 0.223 / 0.226 |
| residual | 0.069 / 0.072 / 0.072 |
| sharpness | 335.727 / 436.411 / 472.413 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 33 worse, 0 better, 663 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 33 | 0 | 0 | 0 | 0 | 12 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 780.5 / 1650.5 / 1926.0 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 73.1 / 176.9 / 211.1 | 21 |
| camera path: tone | 7.5 / 24.4 / 34.0 | 21 |
| camera path: warp | 8.2 / 20.8 / 20.9 | 21 |
| reader: cards | 100.0 / 954.6 / 955.3 | 21 |
| reader: layout | 781.5 / 1307.2 / 1375.6 | 21 |
| reader: ocr | 2302.2 / 4378.5 / 6298.7 | 21 |
| read (whole, confirmations included) | 3267.0 / 6000.4 / 7853.7 | 21 |
| end to end (acquire + read) | 4355.9 / 7637.2 / 8924.4 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4974.1 / 8200.7 / 11429.8.
Whole run (both reads of every picture, stability reads): CPU 126.6 s (6027 ms per picture), wall 101.5 s, peak memory of the process so far 736 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'CO', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308108; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 122 (96.83%) | 0 (0.00%) | 4 (3.17%) | - | - |
| stack | 126 | 118 (93.65%) | 0 (0.00%) | 8 (6.35%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 70 (77.78%) | 1 (1.11%) | 19 (21.11%) | 0.78 | 0.75 |
| position | 108 | 93 (86.11%) | 1 (0.93%) | 14 (12.96%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 16 | 14 (87.50%) | 1 (6.25%) | 1 (6.25%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 697 | 633 (90.82%) | 3 (0.43%) | 61 (8.75%) |  |  |
| button (the button seat's position, counted above) | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) |  |  |

Complete game states (every field correct): 10/21 (47.62%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.238 / 1.350 / 1.360 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.162 / 0.223 / 0.226 |
| residual | 0.069 / 0.072 / 0.072 |
| sharpness | 335.727 / 436.411 / 472.413 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 33 worse, 0 better, 663 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 33 | 0 | 0 | 0 | 0 | 12 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 871.4 / 1566.7 / 2391.7 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 67.8 / 172.3 / 175.8 | 21 |
| camera path: tone | 10.2 / 23.1 / 23.6 | 21 |
| camera path: warp | 7.4 / 16.2 / 20.6 | 21 |
| reader: cards | 106.4 / 764.6 / 824.3 | 21 |
| reader: layout | 696.3 / 1194.6 / 1311.1 | 21 |
| reader: ocr | 1982.7 / 4642.9 / 6504.0 | 21 |
| read (whole, confirmations included) | 2867.9 / 6576.5 / 8245.5 | 21 |
| end to end (acquire + read) | 3898.8 / 7374.0 / 9020.0 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4935.8 / 8721.4 / 11213.0.
Whole run (both reads of every picture, stability reads): CPU 121.6 s (5791 ms per picture), wall 97.8 s, peak memory of the process so far 736 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'CO', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308108; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 109 (86.51%) | 0 (0.00%) | 17 (13.49%) | - | - |
| stack | 126 | 92 (73.02%) | 4 (3.17%) | 30 (23.81%) | 0.92 | 0.91 |
| bet | 108 | 94 (87.04%) | 4 (3.70%) | 10 (9.26%) | 0.77 | 0.77 |
| in hand | 90 | 39 (43.33%) | 14 (15.56%) | 37 (41.11%) | 0.78 | 0.76 |
| position | 108 | 77 (71.30%) | 10 (9.26%) | 21 (19.44%) | 0.83 | 0.83 |
| hero rank | 36 | 21 (58.33%) | 0 (0.00%) | 15 (41.67%) | 1.00 | - |
| hero suit | 36 | 21 (58.33%) | 0 (0.00%) | 15 (41.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 3 (16.67%) | 9 (50.00%) | 0.85 | 0.87 |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 506 (72.70%) | 35 (5.03%) | 155 (22.27%) |  |  |
| button (the button seat's position, counted above) | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) |  |  |

Complete game states (every field correct): 2/21 (9.52%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 160 worse, 0 better, 536 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 36 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 15 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 15 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 142 | 0 | 0 | 0 | 0 | 30 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1098.0 / 2866.5 / 3020.2 | 21 |
| reader: cards | 505.7 / 825.6 / 1177.6 | 21 |
| reader: layout | 467.4 / 1080.0 / 1320.8 | 21 |
| reader: ocr | 2459.0 / 5006.1 / 5581.3 | 21 |
| read (whole, confirmations included) | 3215.6 / 6457.0 / 6702.0 | 21 |
| end to end (acquire + read) | 4659.5 / 7743.0 / 9007.4 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6059.8 / 11941.3 / 12038.5.
Whole run (both reads of every picture, stability reads): CPU 149.6 s (7125 ms per picture), wall 111.7 s, peak memory of the process so far 736 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 4
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308108; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 120 (95.24%) | 0 (0.00%) | 6 (4.76%) | - | - |
| stack | 126 | 99 (78.57%) | 3 (2.38%) | 24 (19.05%) | 0.92 | 0.89 |
| bet | 108 | 104 (96.30%) | 2 (1.85%) | 2 (1.85%) | 0.78 | 0.75 |
| in hand | 90 | 47 (52.22%) | 15 (16.67%) | 28 (31.11%) | 0.78 | 0.75 |
| position | 108 | 87 (80.56%) | 10 (9.26%) | 11 (10.19%) | 0.83 | 0.83 |
| hero rank | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| hero suit | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 8 (44.44%) | 2 (11.11%) | 8 (44.44%) | 0.85 | 0.85 |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 571 (82.04%) | 32 (4.60%) | 93 (13.36%) |  |  |
| button (the button seat's position, counted above) | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) |  |  |

Complete game states (every field correct): 2/21 (9.52%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.489 / 1.572 / 1.607 |
| glare | 0.000 / 0.012 / 0.013 |
| exposure | 0.219 / 0.282 / 0.285 |
| residual | 0.175 / 0.183 / 0.183 |
| sharpness | 153.981 / 305.096 / 329.419 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 95 worse, 0 better, 601 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 28 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 93 | 0 | 0 | 0 | 0 | 14 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1401.2 / 2299.0 / 3786.6 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 115.3 / 219.0 / 223.7 | 21 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 21 |
| camera path: warp | 9.0 / 20.8 / 23.8 | 21 |
| reader: cards | 93.4 / 561.7 / 654.4 | 21 |
| reader: layout | 572.1 / 1408.8 / 1565.5 | 21 |
| reader: ocr | 1987.1 / 4926.8 / 5197.9 | 21 |
| read (whole, confirmations included) | 2704.9 / 6110.0 / 6484.0 | 21 |
| end to end (acquire + read) | 4349.7 / 7538.3 / 8184.2 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5665.4 / 10563.8 / 10882.5.
Whole run (both reads of every picture, stability reads): CPU 133.1 s (6338 ms per picture), wall 106.0 s, peak memory of the process so far 739 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess T', true '4'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308108; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 82 (65.08%) | 0 (0.00%) | 44 (34.92%) | - | - |
| stack | 126 | 62 (49.21%) | 0 (0.00%) | 64 (50.79%) | 0.92 | - |
| bet | 108 | 97 (89.81%) | 3 (2.78%) | 8 (7.41%) | 0.78 | 0.76 |
| in hand | 90 | 31 (34.44%) | 12 (13.33%) | 47 (52.22%) | 0.78 | 0.75 |
| position | 108 | 47 (43.52%) | 10 (9.26%) | 51 (47.22%) | 0.83 | 0.83 |
| hero rank | 36 | 28 (77.78%) | 0 (0.00%) | 8 (22.22%) | 1.00 | - |
| hero suit | 36 | 28 (77.78%) | 0 (0.00%) | 8 (22.22%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 4 (22.22%) | 1 (5.56%) | 13 (72.22%) | 0.85 | 0.85 |
| acting seat | 16 | 11 (68.75%) | 1 (6.25%) | 4 (25.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 697 | 423 (60.69%) | 27 (3.87%) | 247 (35.44%) |  |  |
| button (the button seat's position, counted above) | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.639 / 1.697 / 1.712 |
| glare | 0.000 / 0.003 / 0.004 |
| exposure | 0.219 / 0.282 / 0.285 |
| residual | 0.175 / 0.183 / 0.183 |
| sharpness | 299.957 / 391.314 / 395.416 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 248 worse, 3 better, 445 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 47 | 0 | 0 | 0 | 0 | 0 | 12 |
| position | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| pot | 11 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 242 | 0 | 0 | 0 | 2 | 14 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1368.3 / 2614.7 / 2994.0 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 120.2 / 175.8 / 223.5 | 21 |
| camera path: tone | 10.4 / 23.3 / 24.5 | 21 |
| camera path: warp | 9.1 / 20.6 / 21.6 | 21 |
| reader: cards | 92.6 / 622.8 / 652.0 | 21 |
| reader: layout | 1324.2 / 2854.4 / 3477.3 | 21 |
| reader: ocr | 2309.6 / 4291.3 / 4547.7 | 21 |
| read (whole, confirmations included) | 3964.7 / 6148.4 / 6235.6 | 21 |
| end to end (acquire + read) | 5462.3 / 7625.7 / 8485.8 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7074.6 / 9212.5 / 10809.8.
Whole run (both reads of every picture, stability reads): CPU 152.8 s (7277 ms per picture), wall 124.7 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '4'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 4', true '4'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_1.png: read True, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read 'BB', true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308108; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 82 (65.08%) | 0 (0.00%) | 44 (34.92%) | - | - |
| stack | 126 | 62 (49.21%) | 0 (0.00%) | 64 (50.79%) | 0.92 | - |
| bet | 108 | 97 (89.81%) | 3 (2.78%) | 8 (7.41%) | 0.78 | 0.76 |
| in hand | 90 | 31 (34.44%) | 12 (13.33%) | 47 (52.22%) | 0.78 | 0.75 |
| position | 108 | 47 (43.52%) | 10 (9.26%) | 51 (47.22%) | 0.83 | 0.83 |
| hero rank | 36 | 28 (77.78%) | 0 (0.00%) | 8 (22.22%) | 1.00 | - |
| hero suit | 36 | 28 (77.78%) | 0 (0.00%) | 8 (22.22%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 4 (22.22%) | 1 (5.56%) | 13 (72.22%) | 0.85 | 0.85 |
| acting seat | 16 | 11 (68.75%) | 1 (6.25%) | 4 (25.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 697 | 423 (60.69%) | 27 (3.87%) | 247 (35.44%) |  |  |
| button (the button seat's position, counted above) | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.639 / 1.697 / 1.712 |
| glare | 0.000 / 0.003 / 0.004 |
| exposure | 0.219 / 0.282 / 0.285 |
| residual | 0.175 / 0.183 / 0.183 |
| sharpness | 299.957 / 391.314 / 395.416 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 248 worse, 3 better, 445 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 47 | 0 | 0 | 0 | 0 | 0 | 12 |
| position | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| pot | 11 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 242 | 0 | 0 | 0 | 2 | 14 | 16 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1583.5 / 3013.4 / 3611.5 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 118.7 / 239.9 / 266.9 | 21 |
| camera path: tone | 14.0 / 22.2 / 30.4 | 21 |
| camera path: warp | 7.8 / 19.0 / 21.6 | 21 |
| reader: cards | 111.7 / 469.1 / 502.3 | 21 |
| reader: layout | 1000.2 / 3271.8 / 3595.0 | 21 |
| reader: ocr | 2453.3 / 3575.6 / 3609.3 | 21 |
| read (whole, confirmations included) | 4149.6 / 5609.5 / 5689.5 | 21 |
| end to end (acquire + read) | 5793.8 / 7507.0 / 7594.7 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6747.3 / 8519.3 / 10350.8.
Whole run (both reads of every picture, stability reads): CPU 144.3 s (6870 ms per picture), wall 123.1 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '4'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 4', true '4'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_1.png: read True, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read 'BB', true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308108; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 40 (31.75%) | 0 (0.00%) | 86 (68.25%) | - | - |
| stack | 126 | 24 (19.05%) | 0 (0.00%) | 102 (80.95%) | 0.92 | - |
| bet | 108 | 78 (72.22%) | 1 (0.93%) | 29 (26.85%) | 0.75 | 0.75 |
| in hand | 90 | 0 (0.00%) | 1 (1.11%) | 89 (98.89%) | - | 0.75 |
| position | 108 | 0 (0.00%) | 0 (0.00%) | 108 (100.00%) | - | - |
| hero rank | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| hero suit | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 15 | 1 (6.67%) | 0 (0.00%) | 14 (93.33%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 176 (25.29%) | 2 (0.29%) | 518 (74.43%) |  |  |
| button (the button seat's position, counted above) | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.912 / 7.128 / 7.129 |
| glare | 0.000 / 0.835 / 0.840 |
| exposure | 0.238 / 0.816 / 0.821 |
| residual | 0.070 / 0.071 / 0.071 |
| sharpness | 85.176 / 203.290 / 208.295 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 490 worse, 0 better, 206 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 86 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 102 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 75 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 29 | 0 | 0 | 0 | 5 | 2 | 0 |
| hero suit | 29 | 0 | 0 | 0 | 5 | 2 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 488 | 0 | 0 | 0 | 10 | 4 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1062.6 / 2243.8 / 2810.8 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 96.4 / 234.0 / 280.6 | 21 |
| camera path: tone | 11.0 / 24.7 / 31.1 | 21 |
| camera path: warp | 7.8 / 12.4 / 22.1 | 21 |
| reader: cards | 28.0 / 243.1 / 354.3 | 21 |
| reader: layout | 481.3 / 946.2 / 1146.9 | 21 |
| reader: ocr | 1328.7 / 2882.7 / 3826.7 | 21 |
| read (whole, confirmations included) | 1910.8 / 3739.3 / 4920.3 | 21 |
| end to end (acquire + read) | 3027.4 / 5142.4 / 6179.9 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3504.5 / 5284.7 / 6439.3.
Whole run (both reads of every picture, stability reads): CPU 79.5 s (3788 ms per picture), wall 74.4 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '4'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '4'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '4'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true 'A'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess c', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess c', true 's'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'HJ'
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

## Channel: camera:bad (camera_sim profile bad, rig seed 1308108; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| stack | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| bet | 108 | 78 (72.22%) | 0 (0.00%) | 30 (27.78%) | - | - |
| in hand | 90 | 0 (0.00%) | 0 (0.00%) | 90 (100.00%) | - | - |
| position | 108 | 0 (0.00%) | 0 (0.00%) | 108 (100.00%) | - | - |
| hero rank | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| hero suit | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 111 (15.95%) | 0 (0.00%) | 585 (84.05%) |  |  |
| button (the button seat's position, counted above) | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Pictures refused by the channel: 21/21 (blurred 12, glare 9). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.912 / 7.128 / 7.129 |
| glare | 0.000 / 0.835 / 0.840 |
| exposure | 0.238 / 0.816 / 0.821 |
| residual | 0.070 / 0.071 / 0.071 |
| sharpness | 85.176 / 203.290 / 208.295 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 75 (83.33%) | 0 (0.00%) | 15 (16.67%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 696 | 666 (95.69%) | 0 (0.00%) | 30 (4.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Paired, field by field against the read as drawn: 555 worse, 0 better, 141 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 75 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 30 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 30 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 555 | 0 | 0 | 0 | 12 | 0 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1053.4 / 1945.2 / 1994.0 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 106.8 / 221.6 / 236.5 | 21 |
| camera path: tone | 10.1 / 28.8 / 31.0 | 21 |
| camera path: warp | 7.7 / 14.9 / 14.9 | 21 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 612.9 / 1232.4 / 1378.5.
Whole run (both reads of every picture, stability reads): CPU 15.4 s (735 ms per picture), wall 25.5 s, peak memory of the process so far 742 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1260 | 928 (73.65%) | 0 (0.00%) | 332 (26.35%) | - | - |
| stack | 1260 | 822 (65.24%) | 7 (0.56%) | 431 (34.21%) | 0.92 | 0.90 |
| bet | 1080 | 970 (89.81%) | 23 (2.13%) | 87 (8.06%) | 0.78 | 0.76 |
| in hand | 900 | 439 (48.78%) | 59 (6.56%) | 402 (44.67%) | 0.78 | 0.75 |
| position | 1080 | 657 (60.83%) | 44 (4.07%) | 379 (35.09%) | 0.83 | 0.83 |
| hero rank | 360 | 221 (61.39%) | 0 (0.00%) | 139 (38.61%) | 1.00 | - |
| hero suit | 360 | 221 (61.39%) | 0 (0.00%) | 139 (38.61%) | 1.00 | - |
| board count | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 180 | 73 (40.56%) | 13 (7.22%) | 94 (52.22%) | 0.85 | 0.85 |
| acting seat | 156 | 107 (68.59%) | 6 (3.85%) | 43 (27.56%) | - | - |
| hero to act | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| **all fields** | 6966 | 4768 (68.45%) | 152 (2.18%) | 2046 (29.37%) |  |  |
| button (the button seat's position, counted above) | 180 | 123 (68.33%) | 0 (0.00%) | 57 (31.67%) |  |  |

Complete game states (every field correct): 38/210 (18.10%)
