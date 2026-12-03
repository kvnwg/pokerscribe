# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wide, levels, green
- hands per layout: 1
- seed: 1308130
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308130; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 179 (99.44%) | 0 (0.00%) | 1 (0.56%) | - | - |
| stack | 180 | 179 (99.44%) | 0 (0.00%) | 1 (0.56%) | 0.92 | - |
| bet | 162 | 144 (88.89%) | 16 (9.88%) | 2 (1.23%) | 0.78 | 0.76 |
| in hand | 135 | 134 (99.26%) | 0 (0.00%) | 1 (0.74%) | 0.78 | - |
| position | 162 | 159 (98.15%) | 2 (1.23%) | 1 (0.62%) | 0.83 | 0.83 |
| hero rank | 36 | 26 (72.22%) | 0 (0.00%) | 10 (27.78%) | 1.00 | - |
| hero suit | 36 | 26 (72.22%) | 0 (0.00%) | 10 (27.78%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 9 (50.00%) | 6 (33.33%) | 3 (16.67%) | 0.86 | 0.85 |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 919 (94.55%) | 24 (2.47%) | 29 (2.98%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/30 (60.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 43 worse, 6 better, 923 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 16 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 5 |
| **all** | 26 | 0 | 0 | 0 | 0 | 20 | 7 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 891.9 / 1757.9 / 2638.2 | 30 |
| reader: cards | 113.9 / 211.7 / 232.6 | 30 |
| reader: layout | 541.3 / 1031.7 / 1191.0 | 30 |
| reader: ocr | 2307.1 / 3130.0 / 4002.1 | 30 |
| read (whole, confirmations included) | 3058.3 / 4218.3 / 4867.2 | 30 |
| end to end (acquire + read) | 4005.9 / 5913.2 / 6572.2 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5082.0 / 7275.1 / 7458.0.
Whole run (both reads of every picture, stability reads): CPU 301.8 s (10060 ms per picture), wall 200.9 s, peak memory of the process so far 677 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_0.png: read 0.0, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_1.png: read 0.0, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 8', true '6'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read None, true False
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read 8.0, true 11.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 8.0, true 11.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read 16.0, true 19.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read 8.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read 8.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read 16.0, true 19.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 192.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308130; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 139 (85.80%) | 20 (12.35%) | 3 (1.85%) | 0.79 | 0.75 |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 26 (72.22%) | 0 (0.00%) | 10 (27.78%) | 1.00 | - |
| hero suit | 36 | 26 (72.22%) | 0 (0.00%) | 10 (27.78%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 8 (44.44%) | 8 (44.44%) | 2 (11.11%) | 0.86 | 0.85 |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 919 (94.55%) | 28 (2.88%) | 25 (2.57%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/30 (60.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.235 / 1.352 / 1.370 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.180 / 0.181 |
| residual | 0.058 / 0.061 / 0.061 |
| sharpness | 215.436 / 242.609 / 246.731 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 43 worse, 5 better, 924 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 20 | 0 | 0 | 0 | 0 | 0 | 3 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 5 |
| **all** | 25 | 0 | 0 | 0 | 0 | 20 | 8 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 779.2 / 1584.2 / 1906.3 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 77.2 / 193.8 / 230.7 | 30 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 30 |
| camera path: warp | 5.3 / 11.6 / 15.9 | 30 |
| reader: cards | 83.8 / 155.0 / 175.2 | 30 |
| reader: layout | 562.0 / 810.1 / 944.8 | 30 |
| reader: ocr | 2046.2 / 2957.3 / 3233.7 | 30 |
| read (whole, confirmations included) | 2630.5 / 3736.9 / 4127.6 | 30 |
| end to end (acquire + read) | 3681.6 / 4827.3 / 4987.7 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5059.3 / 6491.3 / 7019.6.
Whole run (both reads of every picture, stability reads): CPU 155.6 s (5186 ms per picture), wall 110.5 s, peak memory of the process so far 740 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_0.png: read 0.0, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_1.png: read 0.0, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read 8.0, true 11.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read 8.0, true 11.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read 16.0, true 19.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read 8.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read 8.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read 16.0, true 19.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308130; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 5 (3.09%) | 3 (1.85%) | 0.79 | 0.75 |
| in hand | 135 | 134 (99.26%) | 1 (0.74%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 1 (5.56%) | 4 (22.22%) | 0.87 | 0.85 |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 946 (97.33%) | 7 (0.72%) | 19 (1.95%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/30 (70.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.255 / 1.383 / 1.399 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.180 / 0.181 |
| residual | 0.058 / 0.061 / 0.061 |
| sharpness | 346.885 / 376.710 / 385.270 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 12 worse, 6 better, 954 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 7 | 0 | 0 | 0 | 0 | 12 | 7 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1237.0 / 1742.2 / 1882.7 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 142.1 / 285.3 / 307.0 | 30 |
| camera path: tone | 12.2 / 23.1 / 23.3 | 30 |
| camera path: warp | 8.9 / 15.6 / 20.3 | 30 |
| reader: cards | 120.9 / 182.9 / 246.5 | 30 |
| reader: layout | 1028.1 / 1698.4 / 1833.8 | 30 |
| reader: ocr | 2411.6 / 3461.2 / 3940.4 | 30 |
| read (whole, confirmations included) | 3500.5 / 5030.1 / 5793.7 | 30 |
| end to end (acquire + read) | 4684.3 / 6490.9 / 7429.3 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5340.7 / 7071.8 / 7341.5.
Whole run (both reads of every picture, stability reads): CPU 168.6 s (5620 ms per picture), wall 151.2 s, peak memory of the process so far 740 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 8.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 8', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 19.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read 9.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 19.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 19.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308130; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 5 (3.09%) | 3 (1.85%) | 0.79 | 0.75 |
| in hand | 135 | 134 (99.26%) | 1 (0.74%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 1 (5.56%) | 4 (22.22%) | 0.87 | 0.85 |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 946 (97.33%) | 7 (0.72%) | 19 (1.95%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/30 (70.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.255 / 1.383 / 1.399 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.174 / 0.180 / 0.181 |
| residual | 0.058 / 0.061 / 0.061 |
| sharpness | 346.885 / 376.710 / 385.270 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 12 worse, 6 better, 954 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 7 | 0 | 0 | 0 | 0 | 12 | 7 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1257.4 / 2245.0 / 3196.6 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 149.7 / 279.5 / 371.0 | 30 |
| camera path: tone | 12.8 / 35.3 / 49.8 | 30 |
| camera path: warp | 8.1 / 20.1 / 21.0 | 30 |
| reader: cards | 90.6 / 199.2 / 221.8 | 30 |
| reader: layout | 1116.2 / 1693.7 / 2037.7 | 30 |
| reader: ocr | 2147.9 / 3765.4 / 4278.7 | 30 |
| read (whole, confirmations included) | 3216.9 / 5353.9 / 6161.3 | 30 |
| end to end (acquire + read) | 4537.1 / 6846.9 / 7660.1 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5257.8 / 6952.4 / 7906.2.
Whole run (both reads of every picture, stability reads): CPU 166.3 s (5543 ms per picture), wall 144.6 s, peak memory of the process so far 740 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 8.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 8', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 19.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read 9.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 19.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 19.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308130; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 179 (99.44%) | 0 (0.00%) | 1 (0.56%) | - | - |
| stack | 180 | 169 (93.89%) | 1 (0.56%) | 10 (5.56%) | 0.91 | 0.89 |
| bet | 162 | 122 (75.31%) | 3 (1.85%) | 37 (22.84%) | 0.79 | 0.75 |
| in hand | 135 | 101 (74.81%) | 25 (18.52%) | 9 (6.67%) | 0.78 | 0.75 |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.88 | - |
| acting seat | 24 | 22 (91.67%) | 0 (0.00%) | 2 (8.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 860 (88.48%) | 29 (2.98%) | 83 (8.54%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 7/30 (23.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 91 worse, 0 better, 881 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 32 | 0 | 0 | 0 | 0 | 0 | 8 |
| in hand | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 4 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 4 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 89 | 0 | 0 | 0 | 2 | 8 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1208.2 / 2686.0 / 3876.8 | 30 |
| reader: cards | 436.7 / 736.8 / 823.0 | 30 |
| reader: layout | 436.4 / 630.8 / 920.9 | 30 |
| reader: ocr | 2305.8 / 3775.0 / 4264.3 | 30 |
| read (whole, confirmations included) | 3311.5 / 4685.0 / 5268.2 | 30 |
| end to end (acquire + read) | 4660.0 / 6547.7 / 6897.2 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6204.3 / 8075.7 / 8478.5.
Whole run (both reads of every picture, stability reads): CPU 188.4 s (6282 ms per picture), wall 146.8 s, peak memory of the process so far 740 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_2.png: read None, true 8.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 6', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 11.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 19.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308130; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 173 (96.11%) | 0 (0.00%) | 7 (3.89%) | 0.92 | - |
| bet | 162 | 123 (75.93%) | 7 (4.32%) | 32 (19.75%) | 0.78 | 0.76 |
| in hand | 135 | 122 (90.37%) | 13 (9.63%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| hero suit | 36 | 29 (80.56%) | 0 (0.00%) | 7 (19.44%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 2 (11.11%) | 10 (55.56%) | 0.87 | 0.85 |
| acting seat | 24 | 22 (91.67%) | 0 (0.00%) | 2 (8.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 885 (91.05%) | 22 (2.26%) | 65 (6.69%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 10/30 (33.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.791 / 2.080 / 2.249 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.191 / 0.200 / 0.202 |
| residual | 0.166 / 0.167 / 0.167 |
| sharpness | 103.837 / 119.673 / 120.786 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 66 worse, 0 better, 906 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 31 | 0 | 0 | 0 | 0 | 0 | 8 |
| in hand | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 60 | 0 | 0 | 0 | 2 | 12 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1584.7 / 2557.2 / 3291.3 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 161.7 / 275.6 / 319.8 | 30 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 30 |
| camera path: warp | 8.1 / 17.5 / 20.2 | 30 |
| reader: cards | 99.8 / 213.7 / 246.3 | 30 |
| reader: layout | 572.9 / 1034.8 / 1235.3 | 30 |
| reader: ocr | 2607.5 / 4273.9 / 4767.1 | 30 |
| read (whole, confirmations included) | 3342.2 / 7532.9 / 9712.5 | 30 |
| end to end (acquire + read) | 4551.0 / 8853.7 / 11200.9 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6017.3 / 11865.3 / 15369.7.
Whole run (both reads of every picture, stability reads): CPU 205.8 s (6860 ms per picture), wall 161.9 s, peak memory of the process so far 761 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_2.png: read None, true 8.0
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 11.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read 8.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 19.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 192.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308130; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 110 (61.11%) | 0 (0.00%) | 70 (38.89%) | - | - |
| stack | 180 | 104 (57.78%) | 2 (1.11%) | 74 (41.11%) | 0.91 | 0.92 |
| bet | 162 | 124 (76.54%) | 12 (7.41%) | 26 (16.05%) | 0.79 | 0.76 |
| in hand | 135 | 71 (52.59%) | 5 (3.70%) | 59 (43.70%) | 0.79 | 0.75 |
| position | 162 | 16 (9.88%) | 6 (3.70%) | 140 (86.42%) | 0.83 | 0.83 |
| hero rank | 36 | 28 (77.78%) | 0 (0.00%) | 8 (22.22%) | 1.00 | - |
| hero suit | 36 | 28 (77.78%) | 0 (0.00%) | 8 (22.22%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 3 (16.67%) | 9 (50.00%) | 0.90 | 0.85 |
| acting seat | 24 | 20 (83.33%) | 0 (0.00%) | 4 (16.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.96 | - |
| **all fields** | 972 | 546 (56.17%) | 28 (2.88%) | 398 (40.95%) |  |  |
| button (the button seat's position, counted above) | 27 | 5 (18.52%) | 0 (0.00%) | 22 (81.48%) |  |  |

Complete game states (every field correct): 1/30 (3.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.876 / 2.204 / 2.426 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.191 / 0.200 / 0.202 |
| residual | 0.166 / 0.167 / 0.167 |
| sharpness | 323.566 / 350.119 / 353.717 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 407 worse, 0 better, 565 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 70 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 76 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 8 |
| in hand | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 146 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 397 | 0 | 0 | 0 | 2 | 14 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1447.2 / 2507.4 / 3854.9 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 109.4 / 363.8 / 467.3 | 30 |
| camera path: tone | 9.7 / 27.8 / 32.7 | 30 |
| camera path: warp | 7.2 / 17.7 / 21.6 | 30 |
| reader: cards | 100.0 / 216.6 / 223.3 | 30 |
| reader: layout | 1215.3 / 2144.6 / 2245.7 | 30 |
| reader: ocr | 2833.6 / 4602.0 / 5287.7 | 30 |
| read (whole, confirmations included) | 4053.3 / 6664.8 / 6780.8 | 30 |
| end to end (acquire + read) | 5717.1 / 8431.2 / 8455.1 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7020.1 / 10005.6 / 10580.6.
Whole run (both reads of every picture, stability reads): CPU 223.7 s (7455 ms per picture), wall 185.9 s, peak memory of the process so far 761 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_2.png: read None, true 8.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 11.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read 8.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 19.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308130; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 110 (61.11%) | 0 (0.00%) | 70 (38.89%) | - | - |
| stack | 180 | 104 (57.78%) | 2 (1.11%) | 74 (41.11%) | 0.91 | 0.92 |
| bet | 162 | 124 (76.54%) | 12 (7.41%) | 26 (16.05%) | 0.79 | 0.76 |
| in hand | 135 | 71 (52.59%) | 5 (3.70%) | 59 (43.70%) | 0.79 | 0.75 |
| position | 162 | 16 (9.88%) | 6 (3.70%) | 140 (86.42%) | 0.83 | 0.83 |
| hero rank | 36 | 28 (77.78%) | 0 (0.00%) | 8 (22.22%) | 1.00 | - |
| hero suit | 36 | 28 (77.78%) | 0 (0.00%) | 8 (22.22%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 3 (16.67%) | 9 (50.00%) | 0.90 | 0.85 |
| acting seat | 24 | 20 (83.33%) | 0 (0.00%) | 4 (16.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.96 | - |
| **all fields** | 972 | 546 (56.17%) | 28 (2.88%) | 398 (40.95%) |  |  |
| button (the button seat's position, counted above) | 27 | 5 (18.52%) | 0 (0.00%) | 22 (81.48%) |  |  |

Complete game states (every field correct): 1/30 (3.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.876 / 2.204 / 2.426 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.191 / 0.200 / 0.202 |
| residual | 0.166 / 0.167 / 0.167 |
| sharpness | 323.566 / 350.119 / 353.717 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 407 worse, 0 better, 565 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 70 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 76 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 8 |
| in hand | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 146 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 7 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 397 | 0 | 0 | 0 | 2 | 14 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1443.6 / 2277.2 / 2522.3 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 138.5 / 295.4 / 347.2 | 30 |
| camera path: tone | 10.6 / 29.4 / 31.6 | 30 |
| camera path: warp | 8.9 / 16.8 / 19.3 | 30 |
| reader: cards | 103.4 / 194.7 / 222.7 | 30 |
| reader: layout | 1331.6 / 2346.7 / 2440.8 | 30 |
| reader: ocr | 2384.9 / 4366.5 / 4535.3 | 30 |
| read (whole, confirmations included) | 4073.9 / 6237.5 / 6991.0 | 30 |
| end to end (acquire + read) | 5709.5 / 7457.5 / 8195.9 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6763.8 / 9247.1 / 9414.5.
Whole run (both reads of every picture, stability reads): CPU 216.4 s (7212 ms per picture), wall 175.2 s, peak memory of the process so far 799 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_2.png: read None, true 8.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 11.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read 8.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 19.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308130; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 55 (30.56%) | 0 (0.00%) | 125 (69.44%) | - | - |
| stack | 180 | 29 (16.11%) | 0 (0.00%) | 151 (83.89%) | 0.91 | - |
| bet | 162 | 101 (62.35%) | 4 (2.47%) | 57 (35.19%) | 0.75 | 0.75 |
| in hand | 135 | 8 (5.93%) | 2 (1.48%) | 125 (92.59%) | 0.79 | 0.75 |
| position | 162 | 3 (1.85%) | 2 (1.23%) | 157 (96.91%) | 0.83 | 0.83 |
| hero rank | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| hero suit | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| to call | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.90 | - |
| hero to act | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) | 0.90 | - |
| **all fields** | 972 | 231 (23.77%) | 8 (0.82%) | 733 (75.41%) |  |  |
| button (the button seat's position, counted above) | 27 | 1 (3.70%) | 0 (0.00%) | 26 (96.30%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.225 / 7.003 / 7.627 |
| glare | 0.000 / 0.807 / 0.810 |
| exposure | 0.191 / 0.809 / 0.822 |
| residual | 0.069 / 0.069 / 0.069 |
| sharpness | 86.507 / 124.293 / 134.840 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 720 worse, 0 better, 252 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 125 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 151 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 53 | 0 | 0 | 0 | 0 | 0 | 8 |
| in hand | 127 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 159 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 30 | 0 | 0 | 0 | 4 | 2 | 0 |
| hero suit | 30 | 0 | 0 | 0 | 4 | 2 | 0 |
| pot | 13 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 716 | 0 | 0 | 0 | 8 | 4 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 987.0 / 1847.0 / 2363.6 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 87.1 / 290.6 / 332.3 | 30 |
| camera path: tone | 9.1 / 25.1 / 31.5 | 30 |
| camera path: warp | 6.7 / 20.0 / 21.5 | 30 |
| reader: cards | 20.5 / 115.8 / 145.3 | 30 |
| reader: layout | 518.5 / 1275.8 / 1297.0 | 30 |
| reader: ocr | 1513.9 / 2900.5 / 3575.2 | 30 |
| read (whole, confirmations included) | 2129.3 / 3658.7 / 3981.7 | 30 |
| end to end (acquire + read) | 3269.6 / 4718.9 / 4820.6 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4050.9 / 5215.0 / 6093.1.
Whole run (both reads of every picture, stability reads): CPU 131.1 s (4372 ms per picture), wall 106.9 s, peak memory of the process so far 799 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_2.png: read None, true 8.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess T', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true 'A'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess c', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 11.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 11.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 19.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 6.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 6.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308130; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 1 (0.56%) | 0 (0.00%) | 179 (99.44%) | - | - |
| stack | 180 | 0 (0.00%) | 0 (0.00%) | 180 (100.00%) | - | - |
| bet | 162 | 99 (61.11%) | 0 (0.00%) | 63 (38.89%) | - | - |
| in hand | 135 | 0 (0.00%) | 0 (0.00%) | 135 (100.00%) | - | - |
| position | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| hero rank | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| hero suit | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 972 | 133 (13.68%) | 0 (0.00%) | 839 (86.32%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Pictures refused by the channel: 29/30 (blurred 20, glare 9). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 1 accepted pictures alone: 8.33% correct, 0 incorrect, 11 missing; complete game states 0/1.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.225 / 7.003 / 7.627 |
| glare | 0.000 / 0.807 / 0.810 |
| exposure | 0.191 / 0.809 / 0.822 |
| residual | 0.069 / 0.069 / 0.069 |
| sharpness | 86.507 / 124.293 / 134.840 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 162 | 154 (95.06%) | 0 (0.00%) | 8 (4.94%) | 0.79 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 972 | 951 (97.84%) | 0 (0.00%) | 21 (2.16%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/30 (76.67%)

Paired, field by field against the read as drawn: 818 worse, 0 better, 154 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 179 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 180 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 55 | 0 | 0 | 0 | 0 | 0 | 8 |
| in hand | 135 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 32 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 32 | 0 | 0 | 0 | 4 | 0 | 0 |
| pot | 13 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 818 | 0 | 0 | 0 | 8 | 0 | 13 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1078.0 / 1810.8 / 2008.9 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 105.5 / 207.6 / 277.6 | 30 |
| camera path: tone | 10.5 / 25.1 / 32.3 | 30 |
| camera path: warp | 7.2 / 14.8 / 19.2 | 30 |
| reader: cards | 26.0 / 26.0 / 26.0 | 1 |
| reader: layout | 375.6 / 375.6 / 375.6 | 1 |
| reader: ocr | 1323.1 / 1323.1 / 1323.1 | 1 |
| read (whole, confirmations included) | 1724.9 / 1724.9 / 1724.9 | 1 |
| end to end (acquire + read) | 2898.7 / 2898.7 / 2898.7 | 1 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 734.0 / 1392.6 / 3009.6.
Whole run (both reads of every picture, stability reads): CPU 27.8 s (926 ms per picture), wall 37.2 s, peak memory of the process so far 799 MB.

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
| seat | 1800 | 1354 (75.22%) | 0 (0.00%) | 446 (24.78%) | - | - |
| stack | 1800 | 1298 (72.11%) | 5 (0.28%) | 497 (27.61%) | 0.91 | 0.91 |
| bet | 1620 | 1284 (79.26%) | 84 (5.19%) | 252 (15.56%) | 0.79 | 0.75 |
| in hand | 1350 | 910 (67.41%) | 52 (3.85%) | 388 (28.74%) | 0.78 | 0.75 |
| position | 1620 | 1004 (61.98%) | 16 (0.99%) | 600 (37.04%) | 0.83 | 0.83 |
| hero rank | 360 | 227 (63.06%) | 0 (0.00%) | 133 (36.94%) | 1.00 | - |
| hero suit | 360 | 227 (63.06%) | 0 (0.00%) | 133 (36.94%) | 1.00 | - |
| board count | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 180 | 67 (37.22%) | 24 (13.33%) | 89 (49.44%) | 0.87 | 0.85 |
| acting seat | 240 | 180 (75.00%) | 0 (0.00%) | 60 (25.00%) | - | - |
| to call | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 0.88 | - |
| hero to act | 180 | 175 (97.22%) | 0 (0.00%) | 5 (2.78%) | 0.95 | - |
| **all fields** | 9720 | 6931 (71.31%) | 181 (1.86%) | 2608 (26.83%) |  |  |
| button (the button seat's position, counted above) | 270 | 173 (64.07%) | 0 (0.00%) | 97 (35.93%) |  |  |

Complete game states (every field correct): 97/300 (32.33%)
