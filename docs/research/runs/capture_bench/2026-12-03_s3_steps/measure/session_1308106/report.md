# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wide, levels, green
- hands per layout: 1
- seed: 1308106
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308106; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 228 (90.48%) | 4 (1.59%) | 20 (7.94%) | 0.82 | 0.75 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 78 (92.86%) | 0 (0.00%) | 6 (7.14%) | 1.00 | - |
| hero suit | 84 | 78 (92.86%) | 0 (0.00%) | 6 (7.14%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 27 (64.29%) | 3 (7.14%) | 12 (28.57%) | 0.88 | 0.85 |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1743 (97.16%) | 7 (0.39%) | 44 (2.45%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/45 (64.44%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 42 worse, 0 better, 1752 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 36 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 753.8 / 1549.9 / 2282.2 | 45 |
| reader: cards | 156.7 / 416.8 / 431.9 | 45 |
| reader: layout | 521.9 / 911.5 / 1192.2 | 45 |
| reader: ocr | 1967.2 / 3182.6 / 3749.6 | 45 |
| read (whole, confirmations included) | 2984.4 / 5856.6 / 7554.9 | 45 |
| end to end (acquire + read) | 3766.6 / 7200.6 / 8907.2 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4920.1 / 9567.7 / 11396.4.
Whole run (both reads of every picture, stability reads): CPU 499.5 s (11101 ms per picture), wall 350.8 s, peak memory of the process so far 705 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308106; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 226 (89.68%) | 4 (1.59%) | 22 (8.73%) | 0.82 | 0.75 |
| in hand | 210 | 209 (99.52%) | 1 (0.48%) | 0 (0.00%) | 0.77 | 0.75 |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 27 (64.29%) | 2 (4.76%) | 13 (30.95%) | 0.88 | 0.85 |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1742 (97.10%) | 7 (0.39%) | 45 (2.51%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/45 (64.44%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.341 / 1.410 / 1.440 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.155 / 0.163 / 0.165 |
| residual | 0.055 / 0.066 / 0.066 |
| sharpness | 210.688 / 236.091 / 250.227 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 43 worse, 0 better, 1751 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 39 | 0 | 0 | 0 | 0 | 10 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 722.9 / 1162.6 / 1913.8 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 74.8 / 151.8 / 154.8 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 6.7 / 13.4 / 17.9 | 45 |
| reader: cards | 169.9 / 471.4 / 535.9 | 45 |
| reader: layout | 516.8 / 870.3 / 915.1 | 45 |
| reader: ocr | 2097.6 / 3222.1 / 3478.4 | 45 |
| read (whole, confirmations included) | 3216.9 / 5815.8 / 6737.9 | 45 |
| end to end (acquire + read) | 3948.0 / 6641.8 / 7531.3 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5627.4 / 9262.2 / 10707.1.
Whole run (both reads of every picture, stability reads): CPU 265.5 s (5901 ms per picture), wall 189.4 s, peak memory of the process so far 755 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess K', true 'K'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308106; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 249 (98.81%) | 2 (0.79%) | 1 (0.40%) | 0.81 | 0.75 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 37 (88.10%) | 1 (2.38%) | 4 (9.52%) | 0.87 | 0.85 |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1776 (99.00%) | 3 (0.17%) | 15 (0.84%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.333 / 1.420 / 1.477 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.155 / 0.163 / 0.165 |
| residual | 0.055 / 0.066 / 0.066 |
| sharpness | 291.962 / 320.105 / 325.258 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 9 worse, 0 better, 1785 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 5 | 0 | 0 | 0 | 0 | 10 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 870.1 / 1483.3 / 1836.1 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 45 |
| camera path: quality | 97.4 / 202.8 / 214.0 | 45 |
| camera path: tone | 11.3 / 23.3 / 25.0 | 45 |
| camera path: warp | 6.7 / 16.3 / 18.5 | 45 |
| reader: cards | 156.9 / 426.2 / 473.3 | 45 |
| reader: layout | 723.3 / 1091.7 / 1231.4 | 45 |
| reader: ocr | 2200.2 / 3436.1 / 3746.1 | 45 |
| read (whole, confirmations included) | 3081.6 / 6557.2 / 7468.6 | 45 |
| end to end (acquire + read) | 4128.3 / 7522.3 / 8366.6 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5005.7 / 9110.1 / 9406.3.
Whole run (both reads of every picture, stability reads): CPU 251.8 s (5596 ms per picture), wall 201.7 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read 2.0, true 5.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308106; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 249 (98.81%) | 2 (0.79%) | 1 (0.40%) | 0.81 | 0.75 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| hero suit | 84 | 79 (94.05%) | 0 (0.00%) | 5 (5.95%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 37 (88.10%) | 1 (2.38%) | 4 (9.52%) | 0.87 | 0.85 |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1776 (99.00%) | 3 (0.17%) | 15 (0.84%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/45 (84.44%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.333 / 1.420 / 1.477 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.155 / 0.163 / 0.165 |
| residual | 0.055 / 0.066 / 0.066 |
| sharpness | 291.962 / 320.105 / 325.258 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 9 worse, 0 better, 1785 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 5 | 0 | 0 | 0 | 0 | 10 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 916.4 / 1412.5 / 1916.9 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 102.1 / 182.7 / 251.1 | 45 |
| camera path: tone | 10.7 / 24.3 / 37.5 | 45 |
| camera path: warp | 7.2 / 15.9 / 18.8 | 45 |
| reader: cards | 150.7 / 493.0 / 517.9 | 45 |
| reader: layout | 621.2 / 1145.2 / 1312.6 | 45 |
| reader: ocr | 2130.6 / 3238.1 / 3695.0 | 45 |
| read (whole, confirmations included) | 3410.8 / 5668.8 / 6596.2 | 45 |
| end to end (acquire + read) | 4219.1 / 6655.1 / 7405.5 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4956.1 / 8972.0 / 9312.1.
Whole run (both reads of every picture, stability reads): CPU 254.9 s (5664 ms per picture), wall 200.3 s, peak memory of the process so far 764 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read 2.0, true 5.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308106; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 265 (98.15%) | 0 (0.00%) | 5 (1.85%) | - | - |
| stack | 270 | 228 (84.44%) | 7 (2.59%) | 35 (12.96%) | 0.91 | 0.88 |
| bet | 252 | 219 (86.90%) | 7 (2.78%) | 26 (10.32%) | 0.83 | 0.82 |
| in hand | 210 | 188 (89.52%) | 8 (3.81%) | 14 (6.67%) | 0.77 | 0.76 |
| position | 252 | 245 (97.22%) | 2 (0.79%) | 5 (1.98%) | 0.83 | 0.83 |
| hero rank | 84 | 70 (83.33%) | 0 (0.00%) | 14 (16.67%) | 1.00 | - |
| hero suit | 84 | 70 (83.33%) | 0 (0.00%) | 14 (16.67%) | 1.00 | - |
| board rank | 102 | 82 (80.39%) | 0 (0.00%) | 20 (19.61%) | 1.00 | - |
| board suit | 102 | 82 (80.39%) | 0 (0.00%) | 20 (19.61%) | 1.00 | - |
| board count | 42 | 36 (85.71%) | 6 (14.29%) | 0 (0.00%) | - | - |
| pot | 42 | 19 (45.24%) | 2 (4.76%) | 21 (50.00%) | 0.88 | 0.84 |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1588 (88.52%) | 32 (1.78%) | 174 (9.70%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 9/45 (20.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 197 worse, 0 better, 1597 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 0 | 13 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 0 | 13 | 0 |
| board rank | 6 | 0 | 0 | 0 | 0 | 14 | 0 |
| board suit | 6 | 0 | 0 | 0 | 0 | 14 | 0 |
| board count | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 20 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 149 | 0 | 0 | 0 | 0 | 54 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 829.5 / 1782.9 / 2140.9 | 45 |
| reader: cards | 423.7 / 927.1 / 1044.7 | 45 |
| reader: layout | 328.3 / 570.6 / 723.5 | 45 |
| reader: ocr | 2282.1 / 3598.0 / 4538.9 | 45 |
| read (whole, confirmations included) | 3224.1 / 8925.8 / 10781.9 | 45 |
| end to end (acquire + read) | 4359.4 / 9512.8 / 11647.2 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5853.9 / 14905.5 / 15661.5.
Whole run (both reads of every picture, stability reads): CPU 321.4 s (7141 ms per picture), wall 222.6 s, peak memory of the process so far 810 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 3.5, true 0.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 3.5, true 0.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 3.5, true 0.0
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_0.png: read 3, true 4
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_1.png: read 3, true 4
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_2.png: read 4, true 5
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_1.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_raw/board_rank_capture_2.png: read None, true '2'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess K', true 'K'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess J', true 'J'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_0.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard_raw/board_suit_capture_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308106; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 268 (99.26%) | 0 (0.00%) | 2 (0.74%) | - | - |
| stack | 270 | 247 (91.48%) | 6 (2.22%) | 17 (6.30%) | 0.91 | 0.85 |
| bet | 252 | 218 (86.51%) | 8 (3.17%) | 26 (10.32%) | 0.82 | 0.82 |
| in hand | 210 | 192 (91.43%) | 6 (2.86%) | 12 (5.71%) | 0.77 | 0.75 |
| position | 252 | 247 (98.02%) | 3 (1.19%) | 2 (0.79%) | 0.83 | 0.83 |
| hero rank | 84 | 74 (88.10%) | 0 (0.00%) | 10 (11.90%) | 1.00 | - |
| hero suit | 84 | 74 (88.10%) | 0 (0.00%) | 10 (11.90%) | 1.00 | - |
| board rank | 102 | 85 (83.33%) | 3 (2.94%) | 14 (13.73%) | 1.00 | 1.00 |
| board suit | 102 | 88 (86.27%) | 0 (0.00%) | 14 (13.73%) | 1.00 | - |
| board count | 42 | 33 (78.57%) | 9 (21.43%) | 0 (0.00%) | - | - |
| pot | 42 | 20 (47.62%) | 1 (2.38%) | 21 (50.00%) | 0.89 | 0.89 |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1629 (90.80%) | 36 (2.01%) | 129 (7.19%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 13/45 (28.89%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.058 / 2.310 / 2.407 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.179 / 0.189 / 0.190 |
| residual | 0.162 / 0.164 / 0.164 |
| sharpness | 83.461 / 95.606 / 98.557 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 156 worse, 0 better, 1638 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 0 | 9 | 0 |
| board rank | 12 | 0 | 0 | 0 | 0 | 5 | 0 |
| board suit | 9 | 0 | 0 | 0 | 0 | 5 | 0 |
| board count | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 19 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 134 | 0 | 0 | 0 | 0 | 28 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1094.9 / 1977.0 / 2875.2 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 102.0 / 264.9 / 349.8 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 9.1 / 18.7 / 20.4 | 45 |
| reader: cards | 135.5 / 409.4 / 528.8 | 45 |
| reader: layout | 569.6 / 954.4 / 980.9 | 45 |
| reader: ocr | 2374.1 / 3621.3 / 4367.6 | 45 |
| read (whole, confirmations included) | 3452.8 / 6541.3 / 7313.3 | 45 |
| end to end (acquire + read) | 4583.7 / 7474.9 / 8469.0 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6520.4 / 11111.6 / 11676.7.
Whole run (both reads of every picture, stability reads): CPU 310.4 s (6897 ms per picture), wall 224.7 s, peak memory of the process so far 837 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 5
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 3.5, true 0.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 3.5, true 0.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 3.5, true 0.0
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_0.png: read 3, true 4
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_1.png: read 3, true 4
- board count | capture: examples/camera_phone-hard_geom/board_count_capture_2.png: read 4, true 5
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_0.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_1.png: read None, true '9'
- board rank | capture: examples/camera_phone-hard_geom/board_rank_capture_2.png: read None, true '2'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess K', true 'K'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess 9', true '9'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_0.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard_geom/board_suit_capture_2.png: read None, true 'c'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess c', true 'c'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read 1200.0, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308106; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 87 (32.22%) | 0 (0.00%) | 183 (67.78%) | - | - |
| stack | 270 | 71 (26.30%) | 5 (1.85%) | 194 (71.85%) | 0.91 | 0.92 |
| bet | 252 | 214 (84.92%) | 0 (0.00%) | 38 (15.08%) | 0.79 | - |
| in hand | 210 | 14 (6.67%) | 4 (1.90%) | 192 (91.43%) | 0.79 | 0.80 |
| position | 252 | 1 (0.40%) | 2 (0.79%) | 249 (98.81%) | 0.83 | 0.83 |
| hero rank | 84 | 72 (85.71%) | 0 (0.00%) | 12 (14.29%) | 1.00 | - |
| hero suit | 84 | 72 (85.71%) | 0 (0.00%) | 12 (14.29%) | 1.00 | - |
| board rank | 102 | 91 (89.22%) | 0 (0.00%) | 11 (10.78%) | 1.00 | - |
| board suit | 102 | 91 (89.22%) | 0 (0.00%) | 11 (10.78%) | 1.00 | - |
| board count | 42 | 41 (97.62%) | 1 (2.38%) | 0 (0.00%) | - | - |
| pot | 42 | 11 (26.19%) | 1 (2.38%) | 30 (71.43%) | 0.89 | 0.88 |
| acting seat | 36 | 13 (36.11%) | 1 (2.78%) | 22 (61.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1794 | 826 (46.04%) | 14 (0.78%) | 954 (53.18%) |  |  |
| button (the button seat's position, counted above) | 42 | 1 (2.38%) | 0 (0.00%) | 41 (97.62%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.115 / 2.459 / 2.541 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.179 / 0.189 / 0.190 |
| residual | 0.162 / 0.164 / 0.164 |
| sharpness | 396.708 / 424.593 / 444.713 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 959 worse, 0 better, 835 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 183 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 199 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 196 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 251 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 3 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 3 | 0 | 0 | 0 | 0 | 9 | 0 |
| board rank | 4 | 0 | 0 | 0 | 0 | 7 | 0 |
| board suit | 4 | 0 | 0 | 0 | 0 | 7 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 28 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 933 | 0 | 0 | 0 | 0 | 32 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1256.9 / 1957.6 / 2252.8 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 123.1 / 259.3 / 363.5 | 45 |
| camera path: tone | 9.9 / 24.7 / 32.7 | 45 |
| camera path: warp | 7.1 / 19.9 / 23.9 | 45 |
| reader: cards | 120.3 / 454.7 / 555.1 | 45 |
| reader: layout | 5299.1 / 16721.9 / 20768.4 | 45 |
| reader: ocr | 2650.8 / 4595.9 / 5396.4 | 45 |
| read (whole, confirmations included) | 9703.8 / 24353.1 / 25759.2 | 45 |
| end to end (acquire + read) | 10893.6 / 25975.2 / 27803.2 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 15686.3 / 34949.3 / 39647.9.
Whole run (both reads of every picture, stability reads): CPU 816.1 s (18135 ms per picture), wall 586.5 s, peak memory of the process so far 1039 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_0.png: read 0, true 4
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_0.png: read None, true 'K'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_2.png: read None, true 'J'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess K', true 'K'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess J', true 'J'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_0.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard_tone/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read None, true 'J'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 5.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308106; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 87 (32.22%) | 0 (0.00%) | 183 (67.78%) | - | - |
| stack | 270 | 71 (26.30%) | 5 (1.85%) | 194 (71.85%) | 0.91 | 0.92 |
| bet | 252 | 214 (84.92%) | 0 (0.00%) | 38 (15.08%) | 0.79 | - |
| in hand | 210 | 14 (6.67%) | 4 (1.90%) | 192 (91.43%) | 0.79 | 0.80 |
| position | 252 | 1 (0.40%) | 2 (0.79%) | 249 (98.81%) | 0.83 | 0.83 |
| hero rank | 84 | 72 (85.71%) | 0 (0.00%) | 12 (14.29%) | 1.00 | - |
| hero suit | 84 | 72 (85.71%) | 0 (0.00%) | 12 (14.29%) | 1.00 | - |
| board rank | 102 | 91 (89.22%) | 0 (0.00%) | 11 (10.78%) | 1.00 | - |
| board suit | 102 | 91 (89.22%) | 0 (0.00%) | 11 (10.78%) | 1.00 | - |
| board count | 42 | 41 (97.62%) | 1 (2.38%) | 0 (0.00%) | - | - |
| pot | 42 | 11 (26.19%) | 1 (2.38%) | 30 (71.43%) | 0.89 | 0.88 |
| acting seat | 36 | 13 (36.11%) | 1 (2.78%) | 22 (61.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1794 | 826 (46.04%) | 14 (0.78%) | 954 (53.18%) |  |  |
| button (the button seat's position, counted above) | 42 | 1 (2.38%) | 0 (0.00%) | 41 (97.62%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.115 / 2.459 / 2.541 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.179 / 0.189 / 0.190 |
| residual | 0.162 / 0.164 / 0.164 |
| sharpness | 396.708 / 424.593 / 444.713 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 959 worse, 0 better, 835 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 183 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 199 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 196 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 251 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 3 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 3 | 0 | 0 | 0 | 0 | 9 | 0 |
| board rank | 4 | 0 | 0 | 0 | 0 | 7 | 0 |
| board suit | 4 | 0 | 0 | 0 | 0 | 7 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 28 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 933 | 0 | 0 | 0 | 0 | 32 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1125.2 / 1960.9 / 3076.2 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 132.7 / 301.2 / 379.5 | 45 |
| camera path: tone | 10.0 / 27.3 / 46.0 | 45 |
| camera path: warp | 9.1 / 17.5 / 20.7 | 45 |
| reader: cards | 142.7 / 541.1 / 607.1 | 45 |
| reader: layout | 5389.4 / 16775.1 / 20370.6 | 45 |
| reader: ocr | 2780.6 / 4743.0 / 5382.0 | 45 |
| read (whole, confirmations included) | 9941.4 / 23668.7 / 27908.7 | 45 |
| end to end (acquire + read) | 10899.8 / 24841.5 / 29679.6 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 15599.6 / 35746.0 / 40937.0.
Whole run (both reads of every picture, stability reads): CPU 802.9 s (17843 ms per picture), wall 584.4 s, peak memory of the process so far 1045 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard/board_count_capture_0.png: read 0, true 4
- board rank | capture: examples/camera_phone-hard/board_rank_capture_0.png: read None, true 'K'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_phone-hard/board_rank_capture_2.png: read None, true 'J'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess K', true 'K'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess Q', true 'Q'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess J', true 'J'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_0.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_phone-hard/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess s', true 's'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read None, true 'J'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 5.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308106; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 82 (30.37%) | 0 (0.00%) | 188 (69.63%) | - | - |
| stack | 270 | 42 (15.56%) | 2 (0.74%) | 226 (83.70%) | 0.92 | 0.92 |
| bet | 252 | 208 (82.54%) | 0 (0.00%) | 44 (17.46%) | 0.79 | - |
| in hand | 210 | 13 (6.19%) | 1 (0.48%) | 196 (93.33%) | 0.79 | 0.75 |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 84 | 20 (23.81%) | 0 (0.00%) | 64 (76.19%) | 1.00 | - |
| hero suit | 84 | 20 (23.81%) | 0 (0.00%) | 64 (76.19%) | 1.00 | - |
| board rank | 102 | 5 (4.90%) | 3 (2.94%) | 94 (92.16%) | 1.00 | 1.00 |
| board suit | 102 | 6 (5.88%) | 2 (1.96%) | 94 (92.16%) | 1.00 | 1.00 |
| board count | 42 | 19 (45.24%) | 23 (54.76%) | 0 (0.00%) | - | - |
| pot | 42 | 0 (0.00%) | 1 (2.38%) | 41 (97.62%) | - | 0.85 |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 12 | 1 (8.33%) | 0 (0.00%) | 11 (91.67%) | 0.92 | - |
| hero to act | 36 | 25 (69.44%) | 0 (0.00%) | 11 (30.56%) | 0.92 | - |
| **all fields** | 1794 | 441 (24.58%) | 32 (1.78%) | 1321 (73.63%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.902 / 7.057 / 7.796 |
| glare | 0.000 / 0.790 / 0.906 |
| exposure | 0.181 / 0.768 / 0.837 |
| residual | 0.070 / 0.075 / 0.075 |
| sharpness | 128.572 / 166.984 / 212.181 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 1344 worse, 0 better, 450 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 188 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 228 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 197 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 52 | 0 | 0 | 0 | 3 | 9 | 0 |
| hero suit | 52 | 0 | 0 | 0 | 3 | 9 | 0 |
| board rank | 90 | 0 | 0 | 0 | 0 | 7 | 0 |
| board suit | 89 | 0 | 0 | 0 | 0 | 7 | 0 |
| board count | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 39 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1312 | 0 | 0 | 0 | 6 | 32 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 969.0 / 1775.5 / 2012.1 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 98.5 / 232.6 / 320.3 | 45 |
| camera path: tone | 10.8 / 33.7 / 35.3 | 45 |
| camera path: warp | 6.3 / 18.6 / 21.9 | 45 |
| reader: cards | 58.3 / 470.9 / 878.1 | 45 |
| reader: layout | 553.9 / 1238.0 / 1285.2 | 45 |
| reader: ocr | 1417.3 / 2837.0 / 3084.9 | 45 |
| read (whole, confirmations included) | 2262.3 / 4432.0 / 5258.0 | 45 |
| end to end (acquire + read) | 3372.6 / 5552.0 / 6630.2 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3785.1 / 5997.8 / 8324.9.
Whole run (both reads of every picture, stability reads): CPU 193.2 s (4294 ms per picture), wall 164.1 s, peak memory of the process so far 1045 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- board count | capture: examples/camera_bad_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_2.png: read 3, true 4
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true 'K'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true 'Q'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true 'J'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_0.png: read 'guess J', true 'Q'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_1.png: read 'guess J', true 'J'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_2.png: read 'guess T', true 'K'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 'c'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 's'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_0.png: read 'guess s', true 'c'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_1.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_2.png: read 'guess d', true 'c'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'J'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'J'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess A', true 'J'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 6', true 'J'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess h', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'd'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 198.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 0.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 0.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308106; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| stack | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| bet | 252 | 207 (82.14%) | 0 (0.00%) | 45 (17.86%) | - | - |
| in hand | 210 | 0 (0.00%) | 0 (0.00%) | 210 (100.00%) | - | - |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 84 | 0 (0.00%) | 0 (0.00%) | 84 (100.00%) | - | - |
| hero suit | 84 | 0 (0.00%) | 0 (0.00%) | 84 (100.00%) | - | - |
| board rank | 102 | 0 (0.00%) | 0 (0.00%) | 102 (100.00%) | - | - |
| board suit | 102 | 0 (0.00%) | 0 (0.00%) | 102 (100.00%) | - | - |
| board count | 42 | 18 (42.86%) | 0 (0.00%) | 24 (57.14%) | - | - |
| pot | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) | - | - |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero to act | 36 | 24 (66.67%) | 0 (0.00%) | 12 (33.33%) | - | - |
| **all fields** | 1794 | 249 (13.88%) | 0 (0.00%) | 1545 (86.12%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Pictures refused by the channel: 45/45 (blurred 30, glare 15). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.902 / 7.057 / 7.796 |
| glare | 0.000 / 0.790 / 0.906 |
| exposure | 0.181 / 0.768 / 0.837 |
| residual | 0.070 / 0.075 / 0.075 |
| sharpness | 128.572 / 166.984 / 212.181 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| hero suit | 84 | 81 (96.43%) | 0 (0.00%) | 3 (3.57%) | 1.00 | - |
| board rank | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board suit | 102 | 102 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 42 | 39 (92.86%) | 0 (0.00%) | 3 (7.14%) | 0.88 | - |
| acting seat | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1794 | 1785 (99.50%) | 0 (0.00%) | 9 (0.50%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 40/45 (88.89%)

Paired, field by field against the read as drawn: 1536 worse, 0 better, 258 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 210 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 81 | 0 | 0 | 0 | 3 | 0 | 0 |
| hero suit | 81 | 0 | 0 | 0 | 3 | 0 | 0 |
| board rank | 102 | 0 | 0 | 0 | 0 | 0 | 0 |
| board suit | 102 | 0 | 0 | 0 | 0 | 0 | 0 |
| board count | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 39 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1536 | 0 | 0 | 0 | 6 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 909.4 / 1614.2 / 2170.1 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 101.9 / 182.4 / 277.7 | 45 |
| camera path: tone | 11.8 / 30.0 / 34.7 | 45 |
| camera path: warp | 8.0 / 17.6 / 24.6 | 45 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 613.7 / 766.8 / 1215.7.
Whole run (both reads of every picture, stability reads): CPU 29.6 s (658 ms per picture), wall 45.7 s, peak memory of the process so far 1045 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2700 | 1869 (69.22%) | 0 (0.00%) | 831 (30.78%) | - | - |
| stack | 2700 | 1739 (64.41%) | 25 (0.93%) | 936 (34.67%) | 0.92 | 0.89 |
| bet | 2520 | 2232 (88.57%) | 27 (1.07%) | 261 (10.36%) | 0.82 | 0.79 |
| in hand | 2100 | 1260 (60.00%) | 24 (1.14%) | 816 (38.86%) | 0.77 | 0.77 |
| position | 2520 | 1502 (59.60%) | 9 (0.36%) | 1009 (40.04%) | 0.83 | 0.83 |
| hero rank | 840 | 623 (74.17%) | 0 (0.00%) | 217 (25.83%) | 1.00 | - |
| hero suit | 840 | 623 (74.17%) | 0 (0.00%) | 217 (25.83%) | 1.00 | - |
| board rank | 1020 | 762 (74.71%) | 6 (0.59%) | 252 (24.71%) | 1.00 | 1.00 |
| board suit | 1020 | 766 (75.10%) | 2 (0.20%) | 252 (24.71%) | 1.00 | 1.00 |
| board count | 420 | 356 (84.76%) | 40 (9.52%) | 24 (5.71%) | - | - |
| pot | 420 | 189 (45.00%) | 13 (3.10%) | 218 (51.90%) | 0.88 | 0.86 |
| acting seat | 360 | 241 (66.94%) | 2 (0.56%) | 117 (32.50%) | - | - |
| to call | 120 | 97 (80.83%) | 0 (0.00%) | 23 (19.17%) | 0.86 | - |
| hero to act | 360 | 337 (93.61%) | 0 (0.00%) | 23 (6.39%) | 0.94 | - |
| **all fields** | 17940 | 12596 (70.21%) | 148 (0.82%) | 5196 (28.96%) |  |  |
| button (the button seat's position, counted above) | 420 | 254 (60.48%) | 0 (0.00%) | 166 (39.52%) |  |  |

Complete game states (every field correct): 156/450 (34.67%)
