# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: levels, green, wide
- hands per layout: 1
- seed: 1308110
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308110; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 175 (97.22%) | 4 (2.22%) | 1 (0.56%) | 0.78 | 0.75 |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 55 (91.67%) | 0 (0.00%) | 5 (8.33%) | 1.00 | - |
| hero suit | 60 | 55 (91.67%) | 0 (0.00%) | 5 (8.33%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 23 (76.67%) | 2 (6.67%) | 5 (16.67%) | 0.87 | 0.85 |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1163 (96.92%) | 6 (0.50%) | 31 (2.58%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/33 (69.70%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 13 worse, 0 better, 1187 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 9 | 0 | 0 | 0 | 0 | 10 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 809.1 / 1536.3 / 2213.2 | 33 |
| reader: cards | 121.7 / 253.7 / 273.6 | 33 |
| reader: layout | 474.4 / 923.2 / 1103.1 | 33 |
| reader: ocr | 2328.9 / 3243.6 / 3532.6 | 33 |
| read (whole, confirmations included) | 3031.4 / 6376.1 / 7495.8 | 33 |
| end to end (acquire + read) | 3968.9 / 7547.3 / 8088.3 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4802.4 / 8551.9 / 10605.9.
Whole run (both reads of every picture, stability reads): CPU 340.8 s (10328 ms per picture), wall 250.7 s, peak memory of the process so far 763 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 6.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 9.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 30.0, true 32.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read 30.0, true 32.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308110; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 177 (98.33%) | 3 (1.67%) | 0 (0.00%) | 0.78 | 0.78 |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 52 (86.67%) | 0 (0.00%) | 8 (13.33%) | 1.00 | - |
| hero suit | 60 | 52 (86.67%) | 0 (0.00%) | 8 (13.33%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 25 (83.33%) | 1 (3.33%) | 4 (13.33%) | 0.87 | 0.85 |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1161 (96.75%) | 4 (0.33%) | 35 (2.92%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/33 (75.76%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.148 / 1.240 / 1.257 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.190 / 0.197 / 0.199 |
| residual | 0.062 / 0.065 / 0.065 |
| sharpness | 272.333 / 320.521 / 327.443 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 15 worse, 0 better, 1185 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 5 | 0 | 0 | 0 | 0 | 16 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 842.8 / 1414.1 / 1672.9 | 33 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 33 |
| camera path: quality | 87.5 / 216.6 / 220.7 | 33 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 33 |
| camera path: warp | 6.1 / 13.4 / 14.7 | 33 |
| reader: cards | 122.0 / 282.5 / 305.0 | 33 |
| reader: layout | 380.1 / 776.2 / 870.1 | 33 |
| reader: ocr | 1984.5 / 3185.8 / 3471.1 | 33 |
| read (whole, confirmations included) | 2702.2 / 4765.9 / 5980.9 | 33 |
| end to end (acquire + read) | 3484.8 / 5720.6 / 6559.3 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4526.0 / 8124.1 / 9319.6.
Whole run (both reads of every picture, stability reads): CPU 165.6 s (5019 ms per picture), wall 124.8 s, peak memory of the process so far 776 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read 6.0, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308110; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 180 | 178 (98.89%) | 2 (1.11%) | 0 (0.00%) | 0.78 | 0.80 |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 54 (90.00%) | 0 (0.00%) | 6 (10.00%) | 1.00 | - |
| hero suit | 60 | 54 (90.00%) | 0 (0.00%) | 6 (10.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 26 (86.67%) | 1 (3.33%) | 3 (10.00%) | 0.87 | 0.85 |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1167 (97.25%) | 3 (0.25%) | 30 (2.50%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 26/33 (78.79%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.192 / 1.296 / 1.303 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.190 / 0.197 / 0.199 |
| residual | 0.062 / 0.065 / 0.065 |
| sharpness | 361.830 / 408.864 / 422.181 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 9 worse, 0 better, 1191 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 3 | 0 | 0 | 0 | 0 | 12 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 926.3 / 1612.4 / 1899.6 | 33 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 33 |
| camera path: quality | 93.5 / 211.4 / 243.8 | 33 |
| camera path: tone | 9.8 / 26.3 / 44.3 | 33 |
| camera path: warp | 5.8 / 12.7 / 13.3 | 33 |
| reader: cards | 107.7 / 213.2 / 266.6 | 33 |
| reader: layout | 578.4 / 1820.3 / 1950.7 | 33 |
| reader: ocr | 1817.2 / 4203.3 / 4349.4 | 33 |
| read (whole, confirmations included) | 2627.6 / 6041.5 / 8382.1 | 33 |
| end to end (acquire + read) | 3429.4 / 7276.4 / 9488.6 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4964.6 / 9686.1 / 11841.9.
Whole run (both reads of every picture, stability reads): CPU 182.0 s (5515 ms per picture), wall 138.5 s, peak memory of the process so far 781 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read 6.0, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308110; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 180 | 178 (98.89%) | 2 (1.11%) | 0 (0.00%) | 0.78 | 0.80 |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 54 (90.00%) | 0 (0.00%) | 6 (10.00%) | 1.00 | - |
| hero suit | 60 | 54 (90.00%) | 0 (0.00%) | 6 (10.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 26 (86.67%) | 1 (3.33%) | 3 (10.00%) | 0.87 | 0.85 |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1167 (97.25%) | 3 (0.25%) | 30 (2.50%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 26/33 (78.79%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.192 / 1.296 / 1.303 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.190 / 0.197 / 0.199 |
| residual | 0.062 / 0.065 / 0.065 |
| sharpness | 361.830 / 408.864 / 422.181 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 9 worse, 0 better, 1191 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 3 | 0 | 0 | 0 | 0 | 12 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 856.6 / 1696.2 / 1823.6 | 33 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 33 |
| camera path: quality | 93.6 / 223.5 / 248.6 | 33 |
| camera path: tone | 10.6 / 26.6 / 30.2 | 33 |
| camera path: warp | 8.0 / 18.9 / 20.6 | 33 |
| reader: cards | 116.5 / 332.4 / 431.8 | 33 |
| reader: layout | 635.8 / 1143.5 / 1507.0 | 33 |
| reader: ocr | 1849.0 / 2875.3 / 3562.8 | 33 |
| read (whole, confirmations included) | 2848.6 / 4910.1 / 7431.2 | 33 |
| end to end (acquire + read) | 3728.4 / 5763.2 / 8189.1 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4804.8 / 8066.6 / 10552.4.
Whole run (both reads of every picture, stability reads): CPU 168.1 s (5094 ms per picture), wall 136.4 s, peak memory of the process so far 781 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read 6.0, true 9.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308110; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 196 (98.99%) | 0 (0.00%) | 2 (1.01%) | - | - |
| stack | 198 | 174 (87.88%) | 1 (0.51%) | 23 (11.62%) | 0.92 | 0.83 |
| bet | 180 | 127 (70.56%) | 23 (12.78%) | 30 (16.67%) | 0.78 | 0.76 |
| in hand | 150 | 120 (80.00%) | 14 (9.33%) | 16 (10.67%) | 0.77 | 0.75 |
| position | 180 | 176 (97.78%) | 2 (1.11%) | 2 (1.11%) | 0.83 | 0.83 |
| hero rank | 60 | 50 (83.33%) | 0 (0.00%) | 10 (16.67%) | 1.00 | - |
| hero suit | 60 | 50 (83.33%) | 0 (0.00%) | 10 (16.67%) | 1.00 | - |
| board rank | 27 | 21 (77.78%) | 0 (0.00%) | 6 (22.22%) | 1.00 | - |
| board suit | 27 | 21 (77.78%) | 0 (0.00%) | 6 (22.22%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 10 (33.33%) | 1 (3.33%) | 19 (63.33%) | 0.89 | 0.89 |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1035 (86.25%) | 41 (3.42%) | 124 (10.33%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 2/33 (6.06%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 141 worse, 0 better, 1059 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 15 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 10 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 115 | 0 | 0 | 0 | 0 | 32 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 980.9 / 1844.6 / 2190.5 | 33 |
| reader: cards | 550.4 / 1542.1 / 1945.1 | 33 |
| reader: layout | 352.2 / 630.2 / 702.6 | 33 |
| reader: ocr | 2214.9 / 3801.6 / 4140.1 | 33 |
| read (whole, confirmations included) | 3367.7 / 7696.0 / 10743.2 | 33 |
| end to end (acquire + read) | 4427.7 / 8752.6 / 11989.8 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6145.4 / 13900.1 / 18485.4.
Whole run (both reads of every picture, stability reads): CPU 230.8 s (6994 ms per picture), wall 162.6 s, peak memory of the process so far 781 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 1.0
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess 5', true '5'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess T', true 'T'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess J', true 'J'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess c', true 'c'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308110; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 197 (99.49%) | 0 (0.00%) | 1 (0.51%) | - | - |
| stack | 198 | 190 (95.96%) | 0 (0.00%) | 8 (4.04%) | 0.91 | - |
| bet | 180 | 148 (82.22%) | 8 (4.44%) | 24 (13.33%) | 0.79 | 0.75 |
| in hand | 150 | 131 (87.33%) | 3 (2.00%) | 16 (10.67%) | 0.78 | 0.75 |
| position | 180 | 178 (98.89%) | 1 (0.56%) | 1 (0.56%) | 0.83 | 0.83 |
| hero rank | 60 | 46 (76.67%) | 0 (0.00%) | 14 (23.33%) | 1.00 | - |
| hero suit | 60 | 46 (76.67%) | 0 (0.00%) | 14 (23.33%) | 1.00 | - |
| board rank | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 1.00 | - |
| board suit | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 12 (40.00%) | 1 (3.33%) | 17 (56.67%) | 0.90 | 0.85 |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1086 (90.50%) | 13 (1.08%) | 101 (8.42%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/33 (33.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.717 / 1.962 / 2.052 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.196 / 0.203 / 0.205 |
| residual | 0.171 / 0.171 / 0.171 |
| sharpness | 103.538 / 128.219 / 132.200 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 90 worse, 0 better, 1110 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 4 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 62 | 0 | 0 | 0 | 0 | 34 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 980.7 / 1856.7 / 2429.0 | 33 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 33 |
| camera path: quality | 95.0 / 230.4 / 253.9 | 33 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 33 |
| camera path: warp | 5.9 / 12.9 / 13.4 | 33 |
| reader: cards | 110.8 / 216.8 / 284.5 | 33 |
| reader: layout | 492.4 / 943.8 / 1262.1 | 33 |
| reader: ocr | 1939.1 / 3104.9 / 3938.8 | 33 |
| read (whole, confirmations included) | 2473.7 / 6138.0 / 7859.6 | 33 |
| end to end (acquire + read) | 3874.6 / 6832.6 / 8781.4 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4922.1 / 9981.6 / 11300.5.
Whole run (both reads of every picture, stability reads): CPU 183.9 s (5572 ms per picture), wall 139.0 s, peak memory of the process so far 781 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess 4', true '5'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess T', true 'T'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess 4', true 'J'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess c', true 'c'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 194.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308110; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 66 (33.33%) | 0 (0.00%) | 132 (66.67%) | - | - |
| stack | 198 | 48 (24.24%) | 9 (4.55%) | 141 (71.21%) | 0.91 | 0.88 |
| bet | 180 | 135 (75.00%) | 6 (3.33%) | 39 (21.67%) | 0.81 | 0.76 |
| in hand | 150 | 22 (14.67%) | 3 (2.00%) | 125 (83.33%) | 0.79 | 0.77 |
| position | 180 | 0 (0.00%) | 0 (0.00%) | 180 (100.00%) | - | - |
| hero rank | 60 | 47 (78.33%) | 0 (0.00%) | 13 (21.67%) | 1.00 | - |
| hero suit | 60 | 47 (78.33%) | 0 (0.00%) | 13 (21.67%) | 1.00 | - |
| board rank | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 1.00 | - |
| board suit | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 1.00 | - |
| board count | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | - | - |
| pot | 30 | 9 (30.00%) | 2 (6.67%) | 19 (63.33%) | 0.91 | 0.85 |
| acting seat | 27 | 8 (29.63%) | 0 (0.00%) | 19 (70.37%) | - | - |
| to call | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | 0.87 | - |
| hero to act | 27 | 25 (92.59%) | 0 (0.00%) | 2 (7.41%) | 0.87 | - |
| **all fields** | 1200 | 487 (40.58%) | 21 (1.75%) | 692 (57.67%) |  |  |
| button (the button seat's position, counted above) | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) |  |  |

Complete game states (every field correct): 0/33 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.551 / 1.702 / 1.779 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.196 / 0.203 / 0.205 |
| residual | 0.171 / 0.171 / 0.171 |
| sharpness | 414.035 / 463.596 / 479.437 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 689 worse, 0 better, 511 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 132 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 150 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 113 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 180 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board rank | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| board suit | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 669 | 0 | 0 | 0 | 0 | 26 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1082.4 / 1851.6 / 2020.4 | 33 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 33 |
| camera path: quality | 146.7 / 354.1 / 381.2 | 33 |
| camera path: tone | 11.0 / 29.9 / 35.3 | 33 |
| camera path: warp | 7.3 / 21.0 / 23.8 | 33 |
| reader: cards | 109.3 / 278.0 / 360.5 | 33 |
| reader: layout | 5985.1 / 16388.4 / 17148.4 | 33 |
| reader: ocr | 2611.5 / 5143.4 / 5261.9 | 33 |
| read (whole, confirmations included) | 8517.1 / 20540.1 / 34314.8 | 33 |
| end to end (acquire + read) | 9434.6 / 21652.5 / 35453.4 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 13524.8 / 31374.5 / 54211.4.
Whole run (both reads of every picture, stability reads): CPU 565.1 s (17124 ms per picture), wall 409.7 s, peak memory of the process so far 819 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_0.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_0.png: read None, true '5'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_1.png: read None, true 'T'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_2.png: read None, true 'J'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_0.png: read None, true 'h'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_2.png: read None, true 'c'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_1.png: read None, true True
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
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_2.png: read None, true 0.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308110; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 66 (33.33%) | 0 (0.00%) | 132 (66.67%) | - | - |
| stack | 198 | 48 (24.24%) | 9 (4.55%) | 141 (71.21%) | 0.91 | 0.88 |
| bet | 180 | 135 (75.00%) | 6 (3.33%) | 39 (21.67%) | 0.81 | 0.76 |
| in hand | 150 | 22 (14.67%) | 3 (2.00%) | 125 (83.33%) | 0.79 | 0.77 |
| position | 180 | 0 (0.00%) | 0 (0.00%) | 180 (100.00%) | - | - |
| hero rank | 60 | 47 (78.33%) | 0 (0.00%) | 13 (21.67%) | 1.00 | - |
| hero suit | 60 | 47 (78.33%) | 0 (0.00%) | 13 (21.67%) | 1.00 | - |
| board rank | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 1.00 | - |
| board suit | 27 | 24 (88.89%) | 0 (0.00%) | 3 (11.11%) | 1.00 | - |
| board count | 30 | 29 (96.67%) | 1 (3.33%) | 0 (0.00%) | - | - |
| pot | 30 | 9 (30.00%) | 2 (6.67%) | 19 (63.33%) | 0.91 | 0.85 |
| acting seat | 27 | 8 (29.63%) | 0 (0.00%) | 19 (70.37%) | - | - |
| to call | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | 0.87 | - |
| hero to act | 27 | 25 (92.59%) | 0 (0.00%) | 2 (7.41%) | 0.87 | - |
| **all fields** | 1200 | 487 (40.58%) | 21 (1.75%) | 692 (57.67%) |  |  |
| button (the button seat's position, counted above) | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) |  |  |

Complete game states (every field correct): 0/33 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.551 / 1.702 / 1.779 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.196 / 0.203 / 0.205 |
| residual | 0.171 / 0.171 / 0.171 |
| sharpness | 414.035 / 463.596 / 479.437 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 689 worse, 0 better, 511 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 132 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 150 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 113 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 180 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board rank | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| board suit | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 669 | 0 | 0 | 0 | 0 | 26 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 822.8 / 1930.1 / 2776.3 | 33 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 33 |
| camera path: quality | 98.3 / 247.8 / 380.8 | 33 |
| camera path: tone | 8.1 / 16.2 / 23.8 | 33 |
| camera path: warp | 5.6 / 15.9 / 17.2 | 33 |
| reader: cards | 76.4 / 246.4 / 312.3 | 33 |
| reader: layout | 5718.2 / 15637.2 / 19231.7 | 33 |
| reader: ocr | 2335.9 / 4247.1 / 4419.7 | 33 |
| read (whole, confirmations included) | 9081.2 / 20318.2 / 39192.0 | 33 |
| end to end (acquire + read) | 10079.1 / 21430.7 / 40052.6 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 13108.5 / 31876.2 / 54775.9.
Whole run (both reads of every picture, stability reads): CPU 554.4 s (16799 ms per picture), wall 399.7 s, peak memory of the process so far 819 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard/board_count_capture_0.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard/board_rank_capture_0.png: read None, true '5'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_1.png: read None, true 'T'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_2.png: read None, true 'J'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_0.png: read None, true 'h'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_2.png: read None, true 'c'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_1.png: read None, true True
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
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_phone-hard/to_call_capture_2.png: read None, true 0.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308110; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 51 (25.76%) | 0 (0.00%) | 147 (74.24%) | - | - |
| stack | 198 | 24 (12.12%) | 0 (0.00%) | 174 (87.88%) | 0.92 | - |
| bet | 180 | 117 (65.00%) | 2 (1.11%) | 61 (33.89%) | 0.75 | 0.75 |
| in hand | 150 | 9 (6.00%) | 4 (2.67%) | 137 (91.33%) | 0.80 | 0.75 |
| position | 180 | 2 (1.11%) | 2 (1.11%) | 176 (97.78%) | 0.83 | 0.83 |
| hero rank | 60 | 8 (13.33%) | 0 (0.00%) | 52 (86.67%) | 1.00 | - |
| hero suit | 60 | 8 (13.33%) | 0 (0.00%) | 52 (86.67%) | 1.00 | - |
| board rank | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| board suit | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| board count | 30 | 22 (73.33%) | 8 (26.67%) | 0 (0.00%) | - | - |
| pot | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| acting seat | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| to call | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero to act | 27 | 21 (77.78%) | 0 (0.00%) | 6 (22.22%) | - | - |
| **all fields** | 1200 | 262 (21.83%) | 16 (1.33%) | 922 (76.83%) |  |  |
| button (the button seat's position, counted above) | 30 | 1 (3.33%) | 0 (0.00%) | 29 (96.67%) |  |  |

Complete game states (every field correct): 0/33 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.843 / 7.381 / 7.804 |
| glare | 0.000 / 0.650 / 0.782 |
| exposure | 0.170 / 0.677 / 0.732 |
| residual | 0.063 / 0.063 / 0.063 |
| sharpness | 94.921 / 137.139 / 141.300 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 914 worse, 0 better, 286 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 147 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 174 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 126 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 178 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 44 | 0 | 0 | 0 | 3 | 5 | 0 |
| hero suit | 44 | 0 | 0 | 0 | 3 | 5 | 0 |
| board rank | 24 | 0 | 0 | 0 | 0 | 3 | 0 |
| board suit | 24 | 0 | 0 | 0 | 0 | 3 | 0 |
| board count | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 27 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 898 | 0 | 0 | 0 | 6 | 16 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1087.7 / 1588.7 / 1703.5 | 33 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 33 |
| camera path: quality | 123.6 / 187.0 / 237.6 | 33 |
| camera path: tone | 12.6 / 27.2 / 30.6 | 33 |
| camera path: warp | 8.3 / 15.9 / 19.8 | 33 |
| reader: cards | 41.7 / 179.2 / 354.5 | 33 |
| reader: layout | 492.8 / 891.7 / 1155.1 | 33 |
| reader: ocr | 1391.8 / 2578.7 / 2823.2 | 33 |
| read (whole, confirmations included) | 2094.2 / 3307.4 / 4106.4 | 33 |
| end to end (acquire + read) | 3177.3 / 4345.5 / 4897.8 | 33 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3588.0 / 4978.6 / 5986.1.
Whole run (both reads of every picture, stability reads): CPU 125.2 s (3793 ms per picture), wall 111.4 s, peak memory of the process so far 819 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_bad_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true '5'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true 'T'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true 'J'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_0.png: read 'guess J', true '5'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_1.png: read 'guess T', true 'T'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_2.png: read 'guess T', true 'J'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 'h'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_0.png: read 'guess h', true 'h'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_2.png: read 'guess c', true 'c'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'Q'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'Q'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'Q'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true 'Q'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 7', true 'Q'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess J', true 'K'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 9.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 5.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308110; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 0 (0.00%) | 0 (0.00%) | 198 (100.00%) | - | - |
| stack | 198 | 0 (0.00%) | 0 (0.00%) | 198 (100.00%) | - | - |
| bet | 180 | 117 (65.00%) | 0 (0.00%) | 63 (35.00%) | - | - |
| in hand | 150 | 0 (0.00%) | 0 (0.00%) | 150 (100.00%) | - | - |
| position | 180 | 0 (0.00%) | 0 (0.00%) | 180 (100.00%) | - | - |
| hero rank | 60 | 0 (0.00%) | 0 (0.00%) | 60 (100.00%) | - | - |
| hero suit | 60 | 0 (0.00%) | 0 (0.00%) | 60 (100.00%) | - | - |
| board rank | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| board suit | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| board count | 30 | 21 (70.00%) | 0 (0.00%) | 9 (30.00%) | - | - |
| pot | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| acting seat | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) | - | - |
| to call | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero to act | 27 | 21 (77.78%) | 0 (0.00%) | 6 (22.22%) | - | - |
| **all fields** | 1200 | 159 (13.25%) | 0 (0.00%) | 1041 (86.75%) |  |  |
| button (the button seat's position, counted above) | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) |  |  |

Complete game states (every field correct): 0/33 (0.00%)

Pictures refused by the channel: 33/33 (blurred 27, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.843 / 7.381 / 7.804 |
| glare | 0.000 / 0.650 / 0.782 |
| exposure | 0.170 / 0.677 / 0.732 |
| residual | 0.063 / 0.063 / 0.063 |
| sharpness | 94.921 / 137.139 / 141.300 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 198 | 198 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 150 | 135 (90.00%) | 0 (0.00%) | 15 (10.00%) | 0.78 | - |
| position | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| hero suit | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 1.00 | - |
| board rank | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.87 | - |
| acting seat | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1200 | 1176 (98.00%) | 0 (0.00%) | 24 (2.00%) |  |  |
| button (the button seat's position, counted above) | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 28/33 (84.85%)

Paired, field by field against the read as drawn: 1017 worse, 0 better, 183 the same.
Reads as drawn shared with an earlier channel: 33; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 198 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 198 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 135 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 180 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 57 | 0 | 0 | 0 | 3 | 0 | 0 |
| hero suit | 57 | 0 | 0 | 0 | 3 | 0 | 0 |
| board rank | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| board suit | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| board count | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 27 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1017 | 0 | 0 | 0 | 6 | 0 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 847.8 / 1794.7 / 2267.9 | 33 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 33 |
| camera path: quality | 67.9 / 294.5 / 324.3 | 33 |
| camera path: tone | 8.6 / 34.1 / 40.5 | 33 |
| camera path: warp | 6.0 / 19.2 / 20.8 | 33 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 578.2 / 904.1 / 1257.7.
Whole run (both reads of every picture, stability reads): CPU 21.7 s (656 ms per picture), wall 34.5 s, peak memory of the process so far 819 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1980 | 1368 (69.09%) | 0 (0.00%) | 612 (30.91%) | - | - |
| stack | 1980 | 1276 (64.44%) | 19 (0.96%) | 685 (34.60%) | 0.91 | 0.87 |
| bet | 1800 | 1487 (82.61%) | 56 (3.11%) | 257 (14.28%) | 0.79 | 0.76 |
| in hand | 1500 | 844 (56.27%) | 27 (1.80%) | 629 (41.93%) | 0.78 | 0.75 |
| position | 1800 | 1076 (59.78%) | 5 (0.28%) | 719 (39.94%) | 0.83 | 0.83 |
| hero rank | 600 | 413 (68.83%) | 0 (0.00%) | 187 (31.17%) | 1.00 | - |
| hero suit | 600 | 413 (68.83%) | 0 (0.00%) | 187 (31.17%) | 1.00 | - |
| board rank | 270 | 201 (74.44%) | 0 (0.00%) | 69 (25.56%) | 1.00 | - |
| board suit | 270 | 201 (74.44%) | 0 (0.00%) | 69 (25.56%) | 1.00 | - |
| board count | 300 | 281 (93.67%) | 10 (3.33%) | 9 (3.00%) | - | - |
| pot | 300 | 140 (46.67%) | 11 (3.67%) | 149 (49.67%) | 0.88 | 0.85 |
| acting seat | 270 | 178 (65.93%) | 0 (0.00%) | 92 (34.07%) | - | - |
| to call | 60 | 42 (70.00%) | 0 (0.00%) | 18 (30.00%) | 0.86 | - |
| hero to act | 270 | 254 (94.07%) | 0 (0.00%) | 16 (5.93%) | 0.94 | - |
| **all fields** | 12000 | 8174 (68.12%) | 128 (1.07%) | 3698 (30.82%) |  |  |
| button (the button seat's position, counted above) | 300 | 181 (60.33%) | 0 (0.00%) | 119 (39.67%) |  |  |

Complete game states (every field correct): 113/330 (34.24%)
