# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: levels, green, wide
- hands per layout: 1
- seed: 1308134
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308134; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 105 (83.33%) | 2 (1.59%) | 19 (15.08%) | 0.77 | 0.75 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 7 (38.89%) | 1 (5.56%) | 10 (55.56%) | 0.88 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 748 (94.44%) | 3 (0.38%) | 41 (5.18%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 36 worse, 0 better, 756 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 20 | 0 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 30 | 0 | 0 | 0 | 0 | 12 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 958.9 / 1661.4 / 2264.1 | 24 |
| reader: cards | 69.4 / 172.4 / 230.7 | 24 |
| reader: layout | 598.1 / 990.7 / 1046.5 | 24 |
| reader: ocr | 1906.3 / 3174.4 / 3859.9 | 24 |
| read (whole, confirmations included) | 2541.1 / 4585.3 / 6659.7 | 24 |
| end to end (acquire + read) | 3580.9 / 5990.8 / 7707.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4909.0 / 6964.9 / 10468.9.
Whole run (both reads of every picture, stability reads): CPU 232.2 s (9676 ms per picture), wall 161.5 s, peak memory of the process so far 722 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_0.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 10.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308134; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 105 (83.33%) | 1 (0.79%) | 20 (15.87%) | 0.77 | 0.75 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 7 (38.89%) | 1 (5.56%) | 10 (55.56%) | 0.89 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 750 (94.70%) | 2 (0.25%) | 40 (5.05%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.201 / 1.327 / 1.336 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.176 / 0.177 |
| residual | 0.058 / 0.062 / 0.062 |
| sharpness | 170.045 / 211.490 / 218.821 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 34 worse, 0 better, 758 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 20 | 0 | 0 | 0 | 0 | 0 | 1 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 30 | 0 | 0 | 0 | 0 | 10 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1011.2 / 1679.3 / 1944.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 3.1 | 24 |
| camera path: quality | 109.4 / 211.7 / 242.1 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 8.4 / 16.3 / 16.4 | 24 |
| reader: cards | 83.8 / 168.8 / 178.4 | 24 |
| reader: layout | 488.7 / 985.0 / 1035.9 | 24 |
| reader: ocr | 2123.4 / 3519.0 / 4104.0 | 24 |
| read (whole, confirmations included) | 2795.4 / 4663.5 / 4853.0 | 24 |
| end to end (acquire + read) | 3810.2 / 5664.0 / 6132.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4885.9 / 6479.7 / 7076.0.
Whole run (both reads of every picture, stability reads): CPU 124.8 s (5199 ms per picture), wall 97.7 s, peak memory of the process so far 758 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_0.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 10.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308134; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 138 (95.83%) | 0 (0.00%) | 6 (4.17%) | - | - |
| stack | 144 | 138 (95.83%) | 0 (0.00%) | 6 (4.17%) | 0.92 | - |
| bet | 126 | 119 (94.44%) | 3 (2.38%) | 4 (3.17%) | 0.77 | 0.75 |
| in hand | 105 | 100 (95.24%) | 0 (0.00%) | 5 (4.76%) | 0.78 | - |
| position | 126 | 117 (92.86%) | 4 (3.17%) | 5 (3.97%) | 0.83 | 0.83 |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 2 (11.11%) | 3 (16.67%) | 0.87 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 744 (93.94%) | 9 (1.14%) | 39 (4.92%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.239 / 1.355 / 1.362 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.176 / 0.177 |
| residual | 0.058 / 0.062 / 0.062 |
| sharpness | 316.814 / 361.384 / 368.528 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 41 worse, 0 better, 751 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 36 | 0 | 0 | 0 | 0 | 10 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1104.6 / 2505.1 / 2765.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 101.4 / 260.5 / 295.7 | 24 |
| camera path: tone | 9.9 / 32.3 / 33.6 | 24 |
| camera path: warp | 7.7 / 24.4 / 26.3 | 24 |
| reader: cards | 88.5 / 158.2 / 216.1 | 24 |
| reader: layout | 777.3 / 1627.3 / 1662.5 | 24 |
| reader: ocr | 1708.1 / 3472.5 / 4022.5 | 24 |
| read (whole, confirmations included) | 2806.1 / 4900.4 / 6201.9 | 24 |
| end to end (acquire + read) | 4138.7 / 6706.7 / 7840.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4901.1 / 7264.5 / 9272.0.
Whole run (both reads of every picture, stability reads): CPU 130.9 s (5452 ms per picture), wall 108.7 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_tone/bet_reader_0.png: read 0.0, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read 1.0, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 10.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308134; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 138 (95.83%) | 0 (0.00%) | 6 (4.17%) | - | - |
| stack | 144 | 138 (95.83%) | 0 (0.00%) | 6 (4.17%) | 0.92 | - |
| bet | 126 | 119 (94.44%) | 3 (2.38%) | 4 (3.17%) | 0.77 | 0.75 |
| in hand | 105 | 100 (95.24%) | 0 (0.00%) | 5 (4.76%) | 0.78 | - |
| position | 126 | 117 (92.86%) | 4 (3.17%) | 5 (3.97%) | 0.83 | 0.83 |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 13 (72.22%) | 2 (11.11%) | 3 (16.67%) | 0.87 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 744 (93.94%) | 9 (1.14%) | 39 (4.92%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 13/24 (54.17%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.239 / 1.355 / 1.362 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.168 / 0.176 / 0.177 |
| residual | 0.058 / 0.062 / 0.062 |
| sharpness | 316.814 / 361.384 / 368.528 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 41 worse, 0 better, 751 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 36 | 0 | 0 | 0 | 0 | 10 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1036.8 / 2331.6 / 3196.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 94.8 / 271.5 / 295.0 | 24 |
| camera path: tone | 10.4 / 29.4 / 31.2 | 24 |
| camera path: warp | 6.9 / 15.0 / 15.6 | 24 |
| reader: cards | 88.9 / 164.5 / 192.1 | 24 |
| reader: layout | 871.6 / 1438.3 / 1603.9 | 24 |
| reader: ocr | 1967.0 / 3212.6 / 3329.1 | 24 |
| read (whole, confirmations included) | 2939.2 / 5055.4 / 5855.4 | 24 |
| end to end (acquire + read) | 3802.2 / 5868.8 / 6984.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4966.2 / 6972.4 / 8760.8.
Whole run (both reads of every picture, stability reads): CPU 126.5 s (5270 ms per picture), wall 105.3 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal/bet_reader_0.png: read 0.0, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read 1.0, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 10.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308134; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | - | - |
| stack | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.91 | - |
| bet | 126 | 107 (84.92%) | 1 (0.79%) | 18 (14.29%) | 0.78 | 0.75 |
| in hand | 105 | 77 (73.33%) | 22 (20.95%) | 6 (5.71%) | 0.77 | 0.76 |
| position | 126 | 120 (95.24%) | 0 (0.00%) | 6 (4.76%) | 0.83 | - |
| hero rank | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | 1.00 | - |
| hero suit | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 8 (44.44%) | 1 (5.56%) | 9 (50.00%) | 0.88 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 792 | 705 (89.02%) | 24 (3.03%) | 63 (7.95%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 9/24 (37.50%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 79 worse, 0 better, 713 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 18 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 67 | 0 | 0 | 0 | 0 | 18 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1132.2 / 2942.5 / 3357.6 | 24 |
| reader: cards | 395.6 / 963.2 / 1231.3 | 24 |
| reader: layout | 482.0 / 695.8 / 797.8 | 24 |
| reader: ocr | 1967.4 / 3258.9 / 3488.2 | 24 |
| read (whole, confirmations included) | 3027.0 / 4264.9 / 5119.2 | 24 |
| end to end (acquire + read) | 4259.5 / 5971.0 / 6685.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5458.3 / 7827.9 / 8673.2.
Whole run (both reads of every picture, stability reads): CPU 137.0 s (5708 ms per picture), wall 106.1 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308134; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.91 | - |
| bet | 126 | 105 (83.33%) | 1 (0.79%) | 20 (15.87%) | 0.77 | 0.75 |
| in hand | 105 | 64 (60.95%) | 16 (15.24%) | 25 (23.81%) | 0.77 | 0.75 |
| position | 126 | 114 (90.48%) | 0 (0.00%) | 12 (9.52%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 0.99 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 0.99 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 7 (38.89%) | 1 (5.56%) | 10 (55.56%) | 0.88 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 696 (87.88%) | 18 (2.27%) | 78 (9.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) |  |  |

Complete game states (every field correct): 9/24 (37.50%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.450 / 1.721 / 1.830 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.201 / 0.209 / 0.212 |
| residual | 0.183 / 0.183 / 0.183 |
| sharpness | 120.463 / 152.824 / 161.806 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 88 worse, 0 better, 704 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 20 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 41 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 84 | 0 | 0 | 0 | 0 | 10 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1297.7 / 2318.3 / 2512.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 133.5 / 261.1 / 325.8 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 9.0 / 18.9 / 21.1 | 24 |
| reader: cards | 75.8 / 144.9 / 159.2 | 24 |
| reader: layout | 588.9 / 1154.3 / 1211.2 | 24 |
| reader: ocr | 2432.5 / 3949.9 / 4556.8 | 24 |
| read (whole, confirmations included) | 3193.1 / 4864.9 / 5683.2 | 24 |
| end to end (acquire + read) | 4549.9 / 6122.2 / 6551.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5423.2 / 7514.9 / 7712.8.
Whole run (both reads of every picture, stability reads): CPU 137.4 s (5725 ms per picture), wall 114.4 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 10.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308134; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 118 (81.94%) | 0 (0.00%) | 26 (18.06%) | - | - |
| stack | 144 | 115 (79.86%) | 2 (1.39%) | 27 (18.75%) | 0.91 | 0.74 |
| bet | 126 | 103 (81.75%) | 1 (0.79%) | 22 (17.46%) | 0.77 | 0.75 |
| in hand | 105 | 61 (58.10%) | 7 (6.67%) | 37 (35.24%) | 0.78 | 0.75 |
| position | 126 | 71 (56.35%) | 2 (1.59%) | 53 (42.06%) | 0.83 | 0.83 |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 1 (5.56%) | 11 (61.11%) | 0.90 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 595 (75.13%) | 13 (1.64%) | 184 (23.23%) |  |  |
| button (the button seat's position, counted above) | 21 | 13 (61.90%) | 0 (0.00%) | 8 (38.10%) |  |  |

Complete game states (every field correct): 4/24 (16.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.580 / 1.843 / 1.976 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.201 / 0.209 / 0.212 |
| residual | 0.183 / 0.183 / 0.183 |
| sharpness | 264.990 / 304.447 / 312.365 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 189 worse, 0 better, 603 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 22 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 11 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 187 | 0 | 0 | 0 | 0 | 8 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1366.8 / 2398.8 / 2940.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 161.6 / 274.0 / 334.2 | 24 |
| camera path: tone | 12.3 / 29.9 / 33.2 | 24 |
| camera path: warp | 9.3 / 13.6 / 19.7 | 24 |
| reader: cards | 85.2 / 156.6 / 174.0 | 24 |
| reader: layout | 862.2 / 2266.9 / 2515.5 | 24 |
| reader: ocr | 2230.4 / 3735.3 / 4301.5 | 24 |
| read (whole, confirmations included) | 3364.5 / 5326.3 / 6272.1 | 24 |
| end to end (acquire + read) | 5011.3 / 7122.0 / 7506.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6123.2 / 8355.6 / 9089.9.
Whole run (both reads of every picture, stability reads): CPU 153.9 s (6413 ms per picture), wall 128.8 s, peak memory of the process so far 784 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_0.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 4', true '4'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read 5200.0, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read 0.0, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308134; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 118 (81.94%) | 0 (0.00%) | 26 (18.06%) | - | - |
| stack | 144 | 115 (79.86%) | 2 (1.39%) | 27 (18.75%) | 0.91 | 0.74 |
| bet | 126 | 103 (81.75%) | 1 (0.79%) | 22 (17.46%) | 0.77 | 0.75 |
| in hand | 105 | 61 (58.10%) | 7 (6.67%) | 37 (35.24%) | 0.78 | 0.75 |
| position | 126 | 71 (56.35%) | 2 (1.59%) | 53 (42.06%) | 0.83 | 0.83 |
| hero rank | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| hero suit | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 1 (5.56%) | 11 (61.11%) | 0.90 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 595 (75.13%) | 13 (1.64%) | 184 (23.23%) |  |  |
| button (the button seat's position, counted above) | 21 | 13 (61.90%) | 0 (0.00%) | 8 (38.10%) |  |  |

Complete game states (every field correct): 4/24 (16.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.580 / 1.843 / 1.976 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.201 / 0.209 / 0.212 |
| residual | 0.183 / 0.183 / 0.183 |
| sharpness | 264.990 / 304.447 / 312.365 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 189 worse, 0 better, 603 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 22 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 11 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 187 | 0 | 0 | 0 | 0 | 8 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1326.6 / 2364.4 / 4017.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 124.6 / 287.7 / 297.8 | 24 |
| camera path: tone | 8.7 / 22.9 / 24.3 | 24 |
| camera path: warp | 8.6 / 20.0 / 23.9 | 24 |
| reader: cards | 59.6 / 160.8 / 170.6 | 24 |
| reader: layout | 1212.0 / 1960.7 / 2347.5 | 24 |
| reader: ocr | 2224.3 / 3961.8 / 4103.1 | 24 |
| read (whole, confirmations included) | 3699.9 / 5600.9 / 6014.1 | 24 |
| end to end (acquire + read) | 5044.7 / 7542.7 / 8442.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6234.6 / 8673.8 / 9071.3.
Whole run (both reads of every picture, stability reads): CPU 150.8 s (6283 ms per picture), wall 132.1 s, peak memory of the process so far 784 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_0.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 4', true '4'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read 5200.0, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read 0.0, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308134; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 48 (33.33%) | 0 (0.00%) | 96 (66.67%) | - | - |
| stack | 144 | 25 (17.36%) | 3 (2.08%) | 116 (80.56%) | 0.92 | 0.92 |
| bet | 126 | 92 (73.02%) | 2 (1.59%) | 32 (25.40%) | 0.76 | 0.75 |
| in hand | 105 | 10 (9.52%) | 1 (0.95%) | 94 (89.52%) | 0.78 | 0.75 |
| position | 126 | 3 (2.38%) | 0 (0.00%) | 123 (97.62%) | 0.83 | - |
| hero rank | 36 | 2 (5.56%) | 0 (0.00%) | 34 (94.44%) | 1.00 | - |
| hero suit | 36 | 2 (5.56%) | 0 (0.00%) | 34 (94.44%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 1 (5.56%) | 17 (94.44%) | - | 0.83 |
| acting seat | 18 | 2 (11.11%) | 0 (0.00%) | 16 (88.89%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.85 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| **all fields** | 792 | 222 (28.03%) | 7 (0.88%) | 563 (71.09%) |  |  |
| button (the button seat's position, counted above) | 21 | 1 (4.76%) | 0 (0.00%) | 20 (95.24%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.653 / 6.673 / 7.349 |
| glare | 0.000 / 0.710 / 0.786 |
| exposure | 0.186 / 0.744 / 0.796 |
| residual | 0.069 / 0.073 / 0.073 |
| sharpness | 91.702 / 133.115 / 137.660 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 562 worse, 0 better, 230 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 119 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 33 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 123 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 29 | 0 | 0 | 0 | 3 | 2 | 0 |
| hero suit | 29 | 0 | 0 | 0 | 3 | 2 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 558 | 0 | 0 | 0 | 6 | 4 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1079.9 / 1606.3 / 2055.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 98.1 / 289.1 / 306.8 | 24 |
| camera path: tone | 8.7 / 22.1 / 25.9 | 24 |
| camera path: warp | 6.6 / 10.8 / 16.7 | 24 |
| reader: cards | 28.1 / 169.4 / 182.6 | 24 |
| reader: layout | 609.7 / 1177.4 / 1270.1 | 24 |
| reader: ocr | 1577.1 / 2671.7 / 3688.7 | 24 |
| read (whole, confirmations included) | 2308.5 / 3726.5 / 4312.7 | 24 |
| end to end (acquire + read) | 3320.3 / 4550.3 / 5039.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3780.4 / 5398.1 / 5808.2.
Whole run (both reads of every picture, stability reads): CPU 98.9 s (4122 ms per picture), wall 87.9 s, peak memory of the process so far 784 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_0.png: read None, true 8.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '4'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'J'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '4'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '4'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'J'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '4'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true '4'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 6', true '4'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess c', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 'd'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 10.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 6.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308134; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 4 (2.78%) | 0 (0.00%) | 140 (97.22%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 90 (71.43%) | 0 (0.00%) | 36 (28.57%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| hero suit | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 792 | 127 (16.04%) | 0 (0.00%) | 665 (83.96%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 20/24 (blurred 11, glare 9). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 4 accepted pictures alone: 19.51% correct, 0 incorrect, 66 missing; complete game states 0/4.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.653 / 6.673 / 7.349 |
| glare | 0.000 / 0.710 / 0.786 |
| exposure | 0.186 / 0.744 / 0.796 |
| residual | 0.069 / 0.073 / 0.073 |
| sharpness | 91.702 / 133.115 / 137.660 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| hero suit | 36 | 33 (91.67%) | 0 (0.00%) | 3 (8.33%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 784 (98.99%) | 0 (0.00%) | 8 (1.01%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 657 worse, 0 better, 135 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 140 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 35 | 0 | 0 | 0 | 0 | 0 | 1 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 33 | 0 | 0 | 0 | 3 | 0 | 0 |
| hero suit | 33 | 0 | 0 | 0 | 3 | 0 | 0 |
| pot | 17 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 657 | 0 | 0 | 0 | 6 | 0 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1208.5 / 1820.7 / 1851.5 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 128.0 / 286.8 / 304.1 | 24 |
| camera path: tone | 11.4 / 23.4 / 24.6 | 24 |
| camera path: warp | 9.4 / 17.1 / 24.3 | 24 |
| reader: cards | 12.3 / 14.9 / 15.2 | 4 |
| reader: layout | 496.5 / 619.5 / 625.8 | 4 |
| reader: ocr | 1794.7 / 2232.7 / 2252.0 | 4 |
| read (whole, confirmations included) | 2277.5 / 2722.6 / 2735.5 | 4 |
| end to end (acquire + read) | 3848.8 / 4278.3 / 4329.5 | 4 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 761.3 / 4847.9 / 5001.2.
Whole run (both reads of every picture, stability reads): CPU 35.6 s (1484 ms per picture), wall 39.6 s, peak memory of the process so far 784 MB.

Examples (pictures as the channel delivered them):

- in hand | capture: examples/camera_bad/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_bad/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad/position_capture_2.png: read None, true 'HJ'
- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 1139 (79.10%) | 0 (0.00%) | 301 (20.90%) | - | - |
| stack | 1440 | 1101 (76.46%) | 7 (0.49%) | 332 (23.06%) | 0.92 | 0.81 |
| bet | 1260 | 1048 (83.17%) | 15 (1.19%) | 197 (15.63%) | 0.77 | 0.75 |
| in hand | 1050 | 683 (65.05%) | 53 (5.05%) | 314 (29.90%) | 0.77 | 0.75 |
| position | 1260 | 865 (68.65%) | 12 (0.95%) | 383 (30.40%) | 0.83 | 0.83 |
| hero rank | 360 | 247 (68.61%) | 0 (0.00%) | 113 (31.39%) | 1.00 | - |
| hero suit | 360 | 247 (68.61%) | 0 (0.00%) | 113 (31.39%) | 1.00 | - |
| board count | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 180 | 67 (37.22%) | 11 (6.11%) | 102 (56.67%) | 0.88 | 0.85 |
| acting seat | 180 | 146 (81.11%) | 0 (0.00%) | 34 (18.89%) | - | - |
| to call | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 0.88 | - |
| hero to act | 180 | 177 (98.33%) | 0 (0.00%) | 3 (1.67%) | 0.94 | - |
| **all fields** | 7920 | 5926 (74.82%) | 98 (1.24%) | 1896 (23.94%) |  |  |
| button (the button seat's position, counted above) | 210 | 150 (71.43%) | 0 (0.00%) | 60 (28.57%) |  |  |

Complete game states (every field correct): 74/240 (30.83%)
