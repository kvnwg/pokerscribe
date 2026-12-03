# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: green, wide, levels
- hands per layout: 1
- seed: 1308114
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308114; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 103 (81.75%) | 10 (7.94%) | 13 (10.32%) | 0.78 | 0.75 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 1 (16.67%) | 1 (16.67%) | 0.85 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 673 (95.06%) | 11 (1.55%) | 24 (3.39%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 12/24 (50.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 29 worse, 0 better, 679 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 25 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 831.0 / 2688.1 / 2939.0 | 24 |
| reader: cards | 12.4 / 139.0 / 147.3 | 24 |
| reader: layout | 465.5 / 1115.7 / 1129.6 | 24 |
| reader: ocr | 2160.8 / 3723.8 / 4406.2 | 24 |
| read (whole, confirmations included) | 2900.8 / 4663.2 / 4886.5 | 24 |
| end to end (acquire + read) | 3871.6 / 5544.4 / 6545.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4741.1 / 6129.2 / 7762.6.
Whole run (both reads of every picture, stability reads): CPU 227.5 s (9481 ms per picture), wall 174.0 s, peak memory of the process so far 682 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read 8.0, true 10.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308114; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 96 (76.19%) | 5 (3.97%) | 25 (19.84%) | 0.77 | 0.75 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 667 (94.21%) | 5 (0.71%) | 36 (5.08%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.084 / 1.184 / 1.250 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.161 / 0.171 / 0.175 |
| residual | 0.070 / 0.087 / 0.087 |
| sharpness | 216.863 / 309.489 / 315.187 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 35 worse, 0 better, 673 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 33 | 0 | 0 | 0 | 0 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1118.7 / 2344.9 / 2826.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 110.4 / 261.8 / 274.2 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 6.9 / 24.6 / 25.9 | 24 |
| reader: cards | 16.0 / 123.6 / 199.3 | 24 |
| reader: layout | 693.9 / 1527.6 / 1582.1 | 24 |
| reader: ocr | 2807.8 / 3467.3 / 3578.7 | 24 |
| read (whole, confirmations included) | 3532.8 / 4594.7 / 4696.7 | 24 |
| end to end (acquire + read) | 4926.5 / 6060.6 / 7032.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4948.8 / 6271.4 / 6452.5.
Whole run (both reads of every picture, stability reads): CPU 125.5 s (5229 ms per picture), wall 114.0 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess s', true 's'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 10.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308114; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 112 (88.89%) | 11 (8.73%) | 3 (2.38%) | 0.77 | 0.77 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 685 (96.75%) | 11 (1.55%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.118 / 1.217 / 1.249 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.161 / 0.171 / 0.175 |
| residual | 0.070 / 0.087 / 0.087 |
| sharpness | 338.183 / 444.964 / 451.828 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 17 worse, 0 better, 691 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 15 | 0 | 0 | 0 | 0 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1079.1 / 2559.2 / 3229.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 129.5 / 270.1 / 328.8 | 24 |
| camera path: tone | 13.6 / 32.3 / 32.9 | 24 |
| camera path: warp | 9.1 / 14.4 / 16.2 | 24 |
| reader: cards | 12.7 / 128.4 / 152.4 | 24 |
| reader: layout | 884.2 / 1683.4 / 1713.0 | 24 |
| reader: ocr | 2083.3 / 3271.4 / 3292.3 | 24 |
| read (whole, confirmations included) | 3346.2 / 4879.3 / 6691.1 | 24 |
| end to end (acquire + read) | 4756.9 / 6155.4 / 7478.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4972.6 / 6270.5 / 9622.6.
Whole run (both reads of every picture, stability reads): CPU 128.4 s (5350 ms per picture), wall 119.3 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess s', true 's'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308114; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 112 (88.89%) | 11 (8.73%) | 3 (2.38%) | 0.77 | 0.77 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 685 (96.75%) | 11 (1.55%) | 12 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.118 / 1.217 / 1.249 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.161 / 0.171 / 0.175 |
| residual | 0.070 / 0.087 / 0.087 |
| sharpness | 338.183 / 444.964 / 451.828 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 17 worse, 0 better, 691 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 15 | 0 | 0 | 0 | 0 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 983.4 / 2217.2 / 2816.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 85.0 / 290.2 / 377.2 | 24 |
| camera path: tone | 9.0 / 26.7 / 27.1 | 24 |
| camera path: warp | 6.4 / 18.9 / 26.8 | 24 |
| reader: cards | 10.4 / 161.0 / 252.6 | 24 |
| reader: layout | 588.8 / 1948.6 / 2037.5 | 24 |
| reader: ocr | 1516.5 / 2177.1 / 2297.9 | 24 |
| read (whole, confirmations included) | 2300.2 / 3919.8 / 4104.1 | 24 |
| end to end (acquire + read) | 3707.6 / 5164.6 / 5439.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4648.5 / 5785.5 / 7085.8.
Whole run (both reads of every picture, stability reads): CPU 113.2 s (4718 ms per picture), wall 90.7 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess s', true 's'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308114; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.92 | - |
| bet | 126 | 92 (73.02%) | 0 (0.00%) | 34 (26.98%) | 0.80 | - |
| in hand | 105 | 83 (79.05%) | 17 (16.19%) | 5 (4.76%) | 0.78 | 0.75 |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 2 (33.33%) | 0 (0.00%) | 4 (66.67%) | 0.82 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 708 | 635 (89.69%) | 17 (2.40%) | 56 (7.91%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 9/24 (37.50%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 67 worse, 0 better, 641 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 61 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1156.5 / 1824.4 / 2940.5 | 24 |
| reader: cards | 9.6 / 338.7 / 390.4 | 24 |
| reader: layout | 320.9 / 629.8 / 654.8 | 24 |
| reader: ocr | 2056.0 / 3602.0 / 4189.5 | 24 |
| read (whole, confirmations included) | 2505.0 / 4457.8 / 4810.5 | 24 |
| end to end (acquire + read) | 4113.6 / 5525.9 / 6153.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5024.2 / 6891.1 / 7615.4.
Whole run (both reads of every picture, stability reads): CPU 124.9 s (5205 ms per picture), wall 96.5 s, peak memory of the process so far 759 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 198.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308114; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | 0.92 | - |
| bet | 126 | 95 (75.40%) | 6 (4.76%) | 25 (19.84%) | 0.79 | 0.75 |
| in hand | 105 | 102 (97.14%) | 3 (2.86%) | 0 (0.00%) | 0.79 | 0.75 |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 2 (33.33%) | 0 (0.00%) | 4 (66.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 661 (93.36%) | 9 (1.27%) | 38 (5.37%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.453 / 1.581 / 1.585 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.227 / 0.234 / 0.237 |
| residual | 0.159 / 0.168 / 0.168 |
| sharpness | 100.636 / 137.172 / 140.825 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 41 worse, 0 better, 667 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 39 | 0 | 0 | 0 | 0 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1040.8 / 2452.7 / 3193.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 102.6 / 255.3 / 282.6 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 5.8 / 17.0 / 17.6 | 24 |
| reader: cards | 9.0 / 172.5 / 178.4 | 24 |
| reader: layout | 531.4 / 1098.2 / 1157.7 | 24 |
| reader: ocr | 2062.1 / 3741.6 / 4836.1 | 24 |
| read (whole, confirmations included) | 2636.3 / 4518.8 / 5325.4 | 24 |
| end to end (acquire + read) | 4109.3 / 6654.8 / 7081.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5041.6 / 7642.6 / 8807.1.
Whole run (both reads of every picture, stability reads): CPU 136.4 s (5685 ms per picture), wall 108.4 s, peak memory of the process so far 789 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess J', true 'J'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 198.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308114; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 90 (62.50%) | 0 (0.00%) | 54 (37.50%) | - | - |
| stack | 144 | 84 (58.33%) | 1 (0.69%) | 59 (40.97%) | 0.92 | 0.88 |
| bet | 126 | 89 (70.63%) | 6 (4.76%) | 31 (24.60%) | 0.78 | 0.75 |
| in hand | 105 | 56 (53.33%) | 2 (1.90%) | 47 (44.76%) | 0.79 | 0.78 |
| position | 126 | 27 (21.43%) | 1 (0.79%) | 98 (77.78%) | 0.83 | 0.83 |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 2 (33.33%) | 0 (0.00%) | 4 (66.67%) | 0.81 | - |
| acting seat | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 390 (55.08%) | 10 (1.41%) | 308 (43.50%) |  |  |
| button (the button seat's position, counted above) | 21 | 5 (23.81%) | 0 (0.00%) | 16 (76.19%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.433 / 1.530 / 1.593 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.227 / 0.234 / 0.237 |
| residual | 0.159 / 0.168 / 0.168 |
| sharpness | 300.556 / 362.110 / 379.653 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 312 worse, 0 better, 396 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 99 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 308 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1546.4 / 2237.2 / 2254.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 129.1 / 304.6 / 358.6 | 24 |
| camera path: tone | 9.0 / 17.1 / 19.9 | 24 |
| camera path: warp | 7.4 / 13.0 / 13.5 | 24 |
| reader: cards | 6.8 / 139.3 / 175.7 | 24 |
| reader: layout | 2440.0 / 5759.2 / 7656.2 | 24 |
| reader: ocr | 1873.3 / 3445.9 / 3681.3 | 24 |
| read (whole, confirmations included) | 4700.0 / 8293.4 / 9661.6 | 24 |
| end to end (acquire + read) | 6080.9 / 9682.4 / 11713.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7073.4 / 13332.1 / 16234.6.
Whole run (both reads of every picture, stability reads): CPU 197.5 s (8228 ms per picture), wall 160.4 s, peak memory of the process so far 789 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308114; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 90 (62.50%) | 0 (0.00%) | 54 (37.50%) | - | - |
| stack | 144 | 84 (58.33%) | 1 (0.69%) | 59 (40.97%) | 0.92 | 0.88 |
| bet | 126 | 89 (70.63%) | 6 (4.76%) | 31 (24.60%) | 0.78 | 0.75 |
| in hand | 105 | 56 (53.33%) | 2 (1.90%) | 47 (44.76%) | 0.79 | 0.78 |
| position | 126 | 27 (21.43%) | 1 (0.79%) | 98 (77.78%) | 0.83 | 0.83 |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 2 (33.33%) | 0 (0.00%) | 4 (66.67%) | 0.81 | - |
| acting seat | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 390 (55.08%) | 10 (1.41%) | 308 (43.50%) |  |  |
| button (the button seat's position, counted above) | 21 | 5 (23.81%) | 0 (0.00%) | 16 (76.19%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.433 / 1.530 / 1.593 |
| glare | 0.000 / 0.001 / 0.001 |
| exposure | 0.227 / 0.234 / 0.237 |
| residual | 0.159 / 0.168 / 0.168 |
| sharpness | 300.556 / 362.110 / 379.653 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 312 worse, 0 better, 396 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 60 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 37 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 99 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 308 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1544.6 / 2681.4 / 2773.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 138.0 / 338.8 / 389.6 | 24 |
| camera path: tone | 8.7 / 24.6 / 26.2 | 24 |
| camera path: warp | 6.5 / 16.1 / 23.3 | 24 |
| reader: cards | 10.1 / 150.1 / 163.1 | 24 |
| reader: layout | 2466.6 / 5335.2 / 7493.1 | 24 |
| reader: ocr | 2257.5 / 4302.6 / 4524.4 | 24 |
| read (whole, confirmations included) | 5309.1 / 7941.2 / 9895.4 | 24 |
| end to end (acquire + read) | 6723.7 / 9867.5 / 12466.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7606.4 / 14135.9 / 16446.1.
Whole run (both reads of every picture, stability reads): CPU 202.5 s (8437 ms per picture), wall 171.6 s, peak memory of the process so far 790 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308114; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 30 (20.83%) | 0 (0.00%) | 114 (79.17%) | - | - |
| stack | 144 | 6 (4.17%) | 0 (0.00%) | 138 (95.83%) | 0.92 | - |
| bet | 126 | 77 (61.11%) | 0 (0.00%) | 49 (38.89%) | 0.85 | - |
| in hand | 105 | 6 (5.71%) | 0 (0.00%) | 99 (94.29%) | 0.80 | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| **all fields** | 708 | 134 (18.93%) | 0 (0.00%) | 574 (81.07%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.088 / 6.198 / 6.991 |
| glare | 0.000 / 0.719 / 0.723 |
| exposure | 0.159 / 0.723 / 0.724 |
| residual | 0.065 / 0.067 / 0.067 |
| sharpness | 87.067 / 110.538 / 112.843 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 568 worse, 0 better, 140 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 114 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 138 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 99 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 8 | 0 | 0 | 0 | 3 | 1 | 0 |
| hero suit | 8 | 0 | 0 | 0 | 3 | 1 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 566 | 0 | 0 | 0 | 6 | 2 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1230.7 / 1921.5 / 2251.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 135.4 / 246.3 / 285.8 | 24 |
| camera path: tone | 11.0 / 24.9 / 25.0 | 24 |
| camera path: warp | 8.8 / 18.9 / 21.1 | 24 |
| reader: cards | 12.2 / 233.4 / 281.1 | 24 |
| reader: layout | 698.5 / 1083.3 / 1091.2 | 24 |
| reader: ocr | 1420.9 / 2348.4 / 3058.1 | 24 |
| read (whole, confirmations included) | 2206.8 / 3048.8 / 3450.3 | 24 |
| end to end (acquire + read) | 3472.0 / 4333.9 / 4660.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4039.9 / 4977.8 / 5062.1.
Whole run (both reads of every picture, stability reads): CPU 98.7 s (4112 ms per picture), wall 89.0 s, peak memory of the process so far 790 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'J'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'J'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'J'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 's'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308114; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 75 (59.52%) | 0 (0.00%) | 51 (40.48%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | - | - |
| **all fields** | 708 | 84 (11.86%) | 0 (0.00%) | 624 (88.14%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (blurred 21, glare 3). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.088 / 6.198 / 6.991 |
| glare | 0.000 / 0.719 / 0.723 |
| exposure | 0.159 / 0.723 / 0.724 |
| residual | 0.065 / 0.067 / 0.067 |
| sharpness | 87.067 / 110.538 / 112.843 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| hero suit | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 708 | 702 (99.15%) | 0 (0.00%) | 6 (0.85%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/24 (91.67%)

Paired, field by field against the read as drawn: 618 worse, 0 better, 90 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 9 | 0 | 0 | 0 | 3 | 0 | 0 |
| hero suit | 9 | 0 | 0 | 0 | 3 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 618 | 0 | 0 | 0 | 6 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1344.0 / 2929.7 / 3530.5 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 140.9 / 267.7 / 298.4 | 24 |
| camera path: tone | 14.2 / 25.3 / 34.3 | 24 |
| camera path: warp | 9.5 / 29.0 / 32.3 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 732.5 / 1420.1 / 1441.9.
Whole run (both reads of every picture, stability reads): CPU 20.7 s (861 ms per picture), wall 38.7 s, peak memory of the process so far 790 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 1074 (74.58%) | 0 (0.00%) | 366 (25.42%) | - | - |
| stack | 1440 | 1036 (71.94%) | 2 (0.14%) | 402 (27.92%) | 0.92 | 0.88 |
| bet | 1260 | 940 (74.60%) | 55 (4.37%) | 265 (21.03%) | 0.78 | 0.76 |
| in hand | 1050 | 723 (68.86%) | 24 (2.29%) | 303 (28.86%) | 0.79 | 0.75 |
| position | 1260 | 810 (64.29%) | 2 (0.16%) | 448 (35.56%) | 0.83 | 0.83 |
| hero rank | 120 | 59 (49.17%) | 0 (0.00%) | 61 (50.83%) | 1.00 | - |
| hero suit | 120 | 59 (49.17%) | 0 (0.00%) | 61 (50.83%) | 1.00 | - |
| board count | 60 | 60 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 60 | 25 (41.67%) | 1 (1.67%) | 34 (56.67%) | 0.85 | 0.85 |
| acting seat | 180 | 134 (74.44%) | 0 (0.00%) | 46 (25.56%) | - | - |
| to call | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.85 | - |
| hero to act | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 0.94 | - |
| **all fields** | 7080 | 5004 (70.68%) | 84 (1.19%) | 1992 (28.14%) |  |  |
| button (the button seat's position, counted above) | 210 | 136 (64.76%) | 0 (0.00%) | 74 (35.24%) |  |  |

Complete game states (every field correct): 71/240 (29.58%)
