# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: green, wide, levels
- hands per layout: 1
- seed: 1308102
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308102; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 93 (73.81%) | 4 (3.17%) | 29 (23.02%) | 0.78 | 0.75 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 735 (92.80%) | 4 (0.51%) | 53 (6.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 47 worse, 0 better, 745 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 45 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 732.9 / 1572.2 / 1711.5 | 24 |
| reader: cards | 76.2 / 172.4 / 183.3 | 24 |
| reader: layout | 444.9 / 884.1 / 912.7 | 24 |
| reader: ocr | 2031.1 / 3240.1 / 3307.6 | 24 |
| read (whole, confirmations included) | 2507.1 / 3900.1 / 4062.4 | 24 |
| end to end (acquire + read) | 3529.1 / 5406.6 / 5433.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4272.1 / 5861.1 / 6034.3.
Whole run (both reads of every picture, stability reads): CPU 203.4 s (8475 ms per picture), wall 150.3 s, peak memory of the process so far 738 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 10.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308102; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 92 (73.02%) | 0 (0.00%) | 34 (26.98%) | 0.78 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 736 (92.93%) | 0 (0.00%) | 56 (7.07%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.194 / 1.311 / 1.327 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.176 / 0.177 |
| residual | 0.063 / 0.063 / 0.063 |
| sharpness | 205.513 / 234.904 / 236.834 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 46 worse, 0 better, 746 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 46 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1039.3 / 1836.3 / 2099.5 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 142.9 / 238.6 / 247.0 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 9.2 / 15.0 / 25.6 | 24 |
| reader: cards | 96.2 / 161.2 / 169.6 | 24 |
| reader: layout | 516.7 / 855.7 / 872.6 | 24 |
| reader: ocr | 2150.5 / 3044.0 / 3247.1 | 24 |
| read (whole, confirmations included) | 2865.1 / 4009.2 / 4232.7 | 24 |
| end to end (acquire + read) | 3821.3 / 5653.5 / 5884.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4704.6 / 5467.0 / 5994.4.
Whole run (both reads of every picture, stability reads): CPU 110.9 s (4620 ms per picture), wall 95.6 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 10.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308102; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 142 (98.61%) | 0 (0.00%) | 2 (1.39%) | - | - |
| stack | 144 | 142 (98.61%) | 0 (0.00%) | 2 (1.39%) | 0.91 | - |
| bet | 126 | 119 (94.44%) | 4 (3.17%) | 3 (2.38%) | 0.77 | 0.75 |
| in hand | 105 | 103 (98.10%) | 0 (0.00%) | 2 (1.90%) | 0.78 | - |
| position | 126 | 122 (96.83%) | 2 (1.59%) | 2 (1.59%) | 0.83 | 0.83 |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 762 (96.21%) | 6 (0.76%) | 24 (3.03%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 16/24 (66.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.226 / 1.348 / 1.359 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.176 / 0.177 |
| residual | 0.063 / 0.063 / 0.063 |
| sharpness | 331.097 / 373.916 / 380.471 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 20 worse, 0 better, 772 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 20 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 859.2 / 2368.0 / 2739.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 83.7 / 213.5 / 248.5 | 24 |
| camera path: tone | 9.7 / 25.6 / 35.4 | 24 |
| camera path: warp | 6.3 / 14.3 / 15.4 | 24 |
| reader: cards | 97.6 / 159.1 / 163.8 | 24 |
| reader: layout | 619.6 / 1132.5 / 1462.7 | 24 |
| reader: ocr | 1927.2 / 3543.4 / 4152.6 | 24 |
| read (whole, confirmations included) | 2733.8 / 4918.0 / 5255.2 | 24 |
| end to end (acquire + read) | 3624.0 / 5711.0 / 5945.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4640.2 / 5951.1 / 6716.5.
Whole run (both reads of every picture, stability reads): CPU 113.9 s (4748 ms per picture), wall 97.1 s, peak memory of the process so far 774 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 7.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read 'HJ', true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308102; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 142 (98.61%) | 0 (0.00%) | 2 (1.39%) | - | - |
| stack | 144 | 142 (98.61%) | 0 (0.00%) | 2 (1.39%) | 0.91 | - |
| bet | 126 | 119 (94.44%) | 4 (3.17%) | 3 (2.38%) | 0.77 | 0.75 |
| in hand | 105 | 103 (98.10%) | 0 (0.00%) | 2 (1.90%) | 0.78 | - |
| position | 126 | 122 (96.83%) | 2 (1.59%) | 2 (1.59%) | 0.83 | 0.83 |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | 0.85 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 762 (96.21%) | 6 (0.76%) | 24 (3.03%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 16/24 (66.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.226 / 1.348 / 1.359 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.169 / 0.176 / 0.177 |
| residual | 0.063 / 0.063 / 0.063 |
| sharpness | 331.097 / 373.916 / 380.471 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 20 worse, 0 better, 772 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 20 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 776.5 / 1283.4 / 1411.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 70.3 / 216.7 / 238.3 | 24 |
| camera path: tone | 8.7 / 24.7 / 27.7 | 24 |
| camera path: warp | 4.0 / 14.2 / 16.9 | 24 |
| reader: cards | 73.4 / 146.4 / 158.8 | 24 |
| reader: layout | 833.3 / 1225.7 / 1314.8 | 24 |
| reader: ocr | 1910.9 / 2887.3 / 3197.7 | 24 |
| read (whole, confirmations included) | 2834.0 / 3969.1 / 4058.5 | 24 |
| end to end (acquire + read) | 3774.4 / 4760.3 / 4783.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4544.0 / 6079.0 / 6242.1.
Whole run (both reads of every picture, stability reads): CPU 113.2 s (4716 ms per picture), wall 92.5 s, peak memory of the process so far 775 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 7.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read 'HJ', true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308102; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | - | - |
| stack | 144 | 129 (89.58%) | 0 (0.00%) | 15 (10.42%) | 0.91 | - |
| bet | 126 | 92 (73.02%) | 3 (2.38%) | 31 (24.60%) | 0.84 | 0.75 |
| in hand | 105 | 100 (95.24%) | 4 (3.81%) | 1 (0.95%) | 0.78 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.87 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 586 (73.99%) | 7 (0.88%) | 199 (25.13%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 2/24 (8.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 196 worse, 0 better, 596 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 194 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 756.3 / 1644.1 / 1928.9 | 24 |
| reader: cards | 59.4 / 137.1 / 142.0 | 24 |
| reader: layout | 407.0 / 808.2 / 830.6 | 24 |
| reader: ocr | 1846.4 / 3240.8 / 3647.4 | 24 |
| read (whole, confirmations included) | 2521.7 / 3901.2 / 4167.4 | 24 |
| end to end (acquire + read) | 3523.0 / 4923.0 / 5957.2 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4976.1 / 6115.7 / 7083.8.
Whole run (both reads of every picture, stability reads): CPU 118.0 s (4916 ms per picture), wall 85.2 s, peak memory of the process so far 775 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 2
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess Q', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308102; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 138 (95.83%) | 1 (0.69%) | 5 (3.47%) | 0.92 | 0.90 |
| bet | 126 | 92 (73.02%) | 8 (6.35%) | 26 (20.63%) | 0.78 | 0.75 |
| in hand | 105 | 103 (98.10%) | 2 (1.90%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.89 | - |
| acting seat | 18 | 16 (88.89%) | 0 (0.00%) | 2 (11.11%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.87 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 599 (75.63%) | 11 (1.39%) | 182 (22.98%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 2/24 (8.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.588 / 1.742 / 1.815 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.138 / 0.144 / 0.146 |
| residual | 0.163 / 0.163 / 0.163 |
| sharpness | 111.839 / 125.720 / 126.830 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 183 worse, 0 better, 609 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 183 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 676.3 / 1675.7 / 1876.7 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 67.5 / 289.4 / 340.0 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 4.6 / 14.7 / 16.9 | 24 |
| reader: cards | 69.8 / 198.5 / 232.2 | 24 |
| reader: layout | 461.7 / 1215.3 / 1393.2 | 24 |
| reader: ocr | 2226.6 / 3946.0 / 4061.1 | 24 |
| read (whole, confirmations included) | 3063.1 / 4549.5 / 5131.8 | 24 |
| end to end (acquire + read) | 3722.2 / 5943.1 / 6176.9 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5269.5 / 7404.2 / 7478.7.
Whole run (both reads of every picture, stability reads): CPU 128.4 s (5351 ms per picture), wall 97.1 s, peak memory of the process so far 780 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 2
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 8', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 10.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read 5200.0, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_geom/to_call_capture_0.png: read None, true 5.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308102; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 46 (31.94%) | 0 (0.00%) | 98 (68.06%) | - | - |
| stack | 144 | 37 (25.69%) | 5 (3.47%) | 102 (70.83%) | 0.91 | 0.89 |
| bet | 126 | 81 (64.29%) | 2 (1.59%) | 43 (34.13%) | 0.79 | 0.73 |
| in hand | 105 | 13 (12.38%) | 0 (0.00%) | 92 (87.62%) | 0.78 | - |
| position | 126 | 1 (0.79%) | 1 (0.79%) | 124 (98.41%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.88 | - |
| acting seat | 18 | 5 (27.78%) | 0 (0.00%) | 13 (72.22%) | - | - |
| to call | 3 | 1 (33.33%) | 1 (33.33%) | 1 (33.33%) | 0.83 | 0.71 |
| hero to act | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.95 | - |
| **all fields** | 792 | 285 (35.98%) | 9 (1.14%) | 498 (62.88%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 1 (4.76%) | 20 (95.24%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.662 / 1.814 / 1.878 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.138 / 0.144 / 0.146 |
| residual | 0.163 / 0.163 / 0.163 |
| sharpness | 523.634 / 573.373 / 590.274 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 497 worse, 0 better, 295 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 98 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 125 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 495 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 953.2 / 1803.1 / 1972.0 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 144.3 / 269.9 / 314.7 | 24 |
| camera path: tone | 12.0 / 31.7 / 36.3 | 24 |
| camera path: warp | 6.2 / 15.5 / 19.3 | 24 |
| reader: cards | 81.7 / 152.4 / 177.5 | 24 |
| reader: layout | 8949.4 / 16565.4 / 21420.6 | 24 |
| reader: ocr | 2315.6 / 3780.2 / 4236.3 | 24 |
| read (whole, confirmations included) | 12108.1 / 18445.7 / 23017.5 | 24 |
| end to end (acquire + read) | 12795.0 / 19391.9 / 24153.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 18196.7 / 28796.6 / 34079.4.
Whole run (both reads of every picture, stability reads): CPU 442.3 s (18428 ms per picture), wall 319.1 s, peak memory of the process so far 797 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read 0.0, true 5.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308102; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 46 (31.94%) | 0 (0.00%) | 98 (68.06%) | - | - |
| stack | 144 | 37 (25.69%) | 5 (3.47%) | 102 (70.83%) | 0.91 | 0.89 |
| bet | 126 | 81 (64.29%) | 2 (1.59%) | 43 (34.13%) | 0.79 | 0.73 |
| in hand | 105 | 13 (12.38%) | 0 (0.00%) | 92 (87.62%) | 0.78 | - |
| position | 126 | 1 (0.79%) | 1 (0.79%) | 124 (98.41%) | 0.83 | 0.83 |
| hero rank | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| hero suit | 36 | 30 (83.33%) | 0 (0.00%) | 6 (16.67%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 0.88 | - |
| acting seat | 18 | 5 (27.78%) | 0 (0.00%) | 13 (72.22%) | - | - |
| to call | 3 | 1 (33.33%) | 1 (33.33%) | 1 (33.33%) | 0.83 | 0.71 |
| hero to act | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | 0.95 | - |
| **all fields** | 792 | 285 (35.98%) | 9 (1.14%) | 498 (62.88%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 1 (4.76%) | 20 (95.24%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.662 / 1.814 / 1.878 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.138 / 0.144 / 0.146 |
| residual | 0.163 / 0.163 / 0.163 |
| sharpness | 523.634 / 573.373 / 590.274 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 497 worse, 0 better, 295 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 98 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 92 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 125 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 495 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1207.8 / 2066.8 / 2269.3 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 101.0 / 243.3 / 251.1 | 24 |
| camera path: tone | 9.8 / 23.8 / 32.4 | 24 |
| camera path: warp | 7.1 / 12.4 / 13.5 | 24 |
| reader: cards | 76.3 / 146.0 / 152.2 | 24 |
| reader: layout | 8889.6 / 18144.8 / 20771.2 | 24 |
| reader: ocr | 2134.1 / 3574.9 / 3867.7 | 24 |
| read (whole, confirmations included) | 11198.3 / 21877.6 / 23511.2 | 24 |
| end to end (acquire + read) | 11931.4 / 22818.6 / 24252.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 16919.3 / 29083.4 / 33386.4.
Whole run (both reads of every picture, stability reads): CPU 443.5 s (18480 ms per picture), wall 333.1 s, peak memory of the process so far 797 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 3', true '3'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read 0.0, true 5.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308102; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 47 (32.64%) | 0 (0.00%) | 97 (67.36%) | - | - |
| stack | 144 | 26 (18.06%) | 0 (0.00%) | 118 (81.94%) | 0.91 | - |
| bet | 126 | 76 (60.32%) | 2 (1.59%) | 48 (38.10%) | 0.79 | 0.75 |
| in hand | 105 | 9 (8.57%) | 2 (1.90%) | 94 (89.52%) | 0.79 | 0.75 |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 2 (5.56%) | 0 (0.00%) | 34 (94.44%) | 1.00 | - |
| hero suit | 36 | 2 (5.56%) | 0 (0.00%) | 34 (94.44%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 18 | 3 (16.67%) | 0 (0.00%) | 15 (83.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 792 | 204 (25.76%) | 4 (0.51%) | 584 (73.74%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.339 / 7.124 / 7.362 |
| glare | 0.000 / 0.716 / 0.719 |
| exposure | 0.165 / 0.738 / 0.738 |
| residual | 0.062 / 0.063 / 0.063 |
| sharpness | 100.323 / 126.514 / 131.620 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 578 worse, 0 better, 214 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 97 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 118 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 26 | 0 | 0 | 0 | 5 | 3 | 0 |
| hero suit | 26 | 0 | 0 | 0 | 5 | 3 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 572 | 0 | 0 | 0 | 10 | 6 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 925.2 / 2497.1 / 2822.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 89.5 / 244.9 / 333.8 | 24 |
| camera path: tone | 8.7 / 31.8 / 36.8 | 24 |
| camera path: warp | 6.2 / 12.2 / 17.9 | 24 |
| reader: cards | 48.1 / 478.7 / 683.7 | 24 |
| reader: layout | 514.3 / 1009.3 / 1130.4 | 24 |
| reader: ocr | 1135.9 / 2360.0 / 3707.3 | 24 |
| read (whole, confirmations included) | 1901.8 / 3369.8 / 4479.2 | 24 |
| end to end (acquire + read) | 3236.6 / 4945.4 / 6191.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3589.0 / 5055.8 / 6384.6.
Whole run (both reads of every picture, stability reads): CPU 92.5 s (3854 ms per picture), wall 85.1 s, peak memory of the process so far 797 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '3'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '3'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'T'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true 'T'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 7', true 'T'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 10.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308102; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 75 (59.52%) | 0 (0.00%) | 51 (40.48%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| hero suit | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| **all fields** | 792 | 108 (13.64%) | 0 (0.00%) | 684 (86.36%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (blurred 15, glare 9). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.339 / 7.124 / 7.362 |
| glare | 0.000 / 0.716 / 0.719 |
| exposure | 0.165 / 0.738 / 0.738 |
| residual | 0.062 / 0.063 / 0.063 |
| sharpness | 100.323 / 126.514 / 131.620 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| hero suit | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | 1.00 | - |
| board count | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 792 | 782 (98.74%) | 0 (0.00%) | 10 (1.26%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Paired, field by field against the read as drawn: 674 worse, 0 better, 118 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 31 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 31 | 0 | 0 | 0 | 5 | 0 | 0 |
| pot | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 674 | 0 | 0 | 0 | 10 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 892.4 / 2528.7 / 2578.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 100.9 / 281.4 / 368.4 | 24 |
| camera path: tone | 12.2 / 34.0 / 35.9 | 24 |
| camera path: warp | 6.8 / 20.8 / 21.9 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 569.8 / 1255.4 / 1317.4.
Whole run (both reads of every picture, stability reads): CPU 16.5 s (689 ms per picture), wall 29.0 s, peak memory of the process so far 797 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 998 (69.31%) | 0 (0.00%) | 442 (30.69%) | - | - |
| stack | 1440 | 939 (65.21%) | 11 (0.76%) | 490 (34.03%) | 0.91 | 0.90 |
| bet | 1260 | 920 (73.02%) | 29 (2.30%) | 311 (24.68%) | 0.78 | 0.75 |
| in hand | 1050 | 654 (62.29%) | 8 (0.76%) | 388 (36.95%) | 0.78 | 0.75 |
| position | 1260 | 498 (39.52%) | 6 (0.48%) | 756 (60.00%) | 0.83 | 0.83 |
| hero rank | 360 | 246 (68.33%) | 0 (0.00%) | 114 (31.67%) | 1.00 | - |
| hero suit | 360 | 246 (68.33%) | 0 (0.00%) | 114 (31.67%) | 1.00 | - |
| board count | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 180 | 66 (36.67%) | 0 (0.00%) | 114 (63.33%) | 0.87 | - |
| acting seat | 180 | 118 (65.56%) | 0 (0.00%) | 62 (34.44%) | - | - |
| to call | 30 | 22 (73.33%) | 2 (6.67%) | 6 (20.00%) | 0.89 | 0.71 |
| hero to act | 180 | 175 (97.22%) | 0 (0.00%) | 5 (2.78%) | 0.94 | - |
| **all fields** | 7920 | 5062 (63.91%) | 56 (0.71%) | 2802 (35.38%) |  |  |
| button (the button seat's position, counted above) | 210 | 84 (40.00%) | 2 (0.95%) | 124 (59.05%) |  |  |

Complete game states (every field correct): 58/240 (24.17%)
