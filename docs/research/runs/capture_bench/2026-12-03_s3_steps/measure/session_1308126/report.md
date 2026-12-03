# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: green, wide, levels
- hands per layout: 1
- seed: 1308126
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308126; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 138 (95.83%) | 3 (2.08%) | 3 (2.08%) | 0.77 | 0.78 |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.86 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 800 (97.68%) | 3 (0.37%) | 16 (1.95%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/27 (66.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 7 worse, 1 better, 811 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 4 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 2 | 0 | 0 | 0 | 0 | 12 | 5 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 756.2 / 2031.4 / 3324.0 | 27 |
| reader: cards | 10.0 / 147.6 / 171.3 | 27 |
| reader: layout | 522.8 / 834.8 / 923.2 | 27 |
| reader: ocr | 1999.1 / 3263.7 / 3424.0 | 27 |
| read (whole, confirmations included) | 2525.3 / 3805.5 / 4138.0 | 27 |
| end to end (acquire + read) | 3394.6 / 5434.4 / 6326.8 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4859.3 / 6011.2 / 6115.6.
Whole run (both reads of every picture, stability reads): CPU 263.6 s (9761 ms per picture), wall 185.0 s, peak memory of the process so far 728 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_0.png: read 0.0, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_raw/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 11.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308126; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 139 (96.53%) | 3 (2.08%) | 2 (1.39%) | 0.77 | 0.75 |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.86 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 3 (0.37%) | 11 (1.34%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.060 / 1.173 / 1.202 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.176 / 0.187 / 0.188 |
| residual | 0.069 / 0.078 / 0.078 |
| sharpness | 242.558 / 332.923 / 345.283 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 4 worse, 2 better, 813 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 3 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 2 | 0 | 0 | 0 | 0 | 8 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1207.9 / 1951.4 / 2349.3 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 86.6 / 213.9 / 228.1 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 8.6 / 17.1 / 17.7 | 27 |
| reader: cards | 10.0 / 136.7 / 150.1 | 27 |
| reader: layout | 533.2 / 1121.5 / 1189.3 | 27 |
| reader: ocr | 1902.1 / 3566.7 / 4184.1 | 27 |
| read (whole, confirmations included) | 2566.9 / 4695.6 / 4892.8 | 27 |
| end to end (acquire + read) | 3941.5 / 5604.7 / 5655.5 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4628.1 / 6315.9 / 6547.4.
Whole run (both reads of every picture, stability reads): CPU 133.3 s (4938 ms per picture), wall 107.9 s, peak memory of the process so far 751 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_0.png: read 0.0, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-nominal_geom/bet_reader_2.png: read 0.0, true 8.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 11.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308126; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 140 (97.22%) | 4 (2.78%) | 0 (0.00%) | 0.77 | 0.80 |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 0.99 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 0.99 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 802 (97.92%) | 4 (0.49%) | 13 (1.59%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.091 / 1.200 / 1.224 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.176 / 0.187 / 0.188 |
| residual | 0.069 / 0.078 / 0.078 |
| sharpness | 335.856 / 440.199 / 454.400 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 9 worse, 6 better, 804 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 5 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1142.5 / 2071.3 / 2474.3 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 126.5 / 234.8 / 249.5 | 27 |
| camera path: tone | 14.9 / 27.5 / 33.8 | 27 |
| camera path: warp | 10.2 / 18.6 / 21.2 | 27 |
| reader: cards | 16.2 / 110.3 / 129.0 | 27 |
| reader: layout | 855.4 / 1768.8 / 2017.1 | 27 |
| reader: ocr | 2423.1 / 3601.6 / 4152.5 | 27 |
| read (whole, confirmations included) | 3140.6 / 5296.3 / 5655.8 | 27 |
| end to end (acquire + read) | 4431.7 / 6589.1 / 6739.7 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5102.9 / 6940.7 / 7255.0.
Whole run (both reads of every picture, stability reads): CPU 145.6 s (5391 ms per picture), wall 129.6 s, peak memory of the process so far 751 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308126; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 140 (97.22%) | 4 (2.78%) | 0 (0.00%) | 0.77 | 0.80 |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 0.99 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 0.99 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.84 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 802 (97.92%) | 4 (0.49%) | 13 (1.59%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.091 / 1.200 / 1.224 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.176 / 0.187 / 0.188 |
| residual | 0.069 / 0.078 / 0.078 |
| sharpness | 335.856 / 440.199 / 454.400 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 9 worse, 6 better, 804 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 5 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 897.4 / 1834.4 / 2902.0 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 77.5 / 249.2 / 262.8 | 27 |
| camera path: tone | 8.7 / 19.1 / 25.4 | 27 |
| camera path: warp | 7.3 / 16.1 / 26.1 | 27 |
| reader: cards | 7.4 / 151.7 / 182.4 | 27 |
| reader: layout | 825.3 / 1656.8 / 1955.1 | 27 |
| reader: ocr | 2233.0 / 3314.8 / 3535.5 | 27 |
| read (whole, confirmations included) | 3231.6 / 4374.3 / 4760.5 | 27 |
| end to end (acquire + read) | 4231.1 / 6335.7 / 6903.5 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5160.8 / 6929.1 / 7071.5.
Whole run (both reads of every picture, stability reads): CPU 147.4 s (5460 ms per picture), wall 118.3 s, peak memory of the process so far 772 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308126; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 158 (97.53%) | 0 (0.00%) | 4 (2.47%) | - | - |
| stack | 162 | 148 (91.36%) | 0 (0.00%) | 14 (8.64%) | 0.91 | - |
| bet | 144 | 113 (78.47%) | 11 (7.64%) | 20 (13.89%) | 0.77 | 0.75 |
| in hand | 120 | 111 (92.50%) | 5 (4.17%) | 4 (3.33%) | 0.78 | 0.75 |
| position | 144 | 102 (70.83%) | 3 (2.08%) | 39 (27.08%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.83 | - |
| acting seat | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.81 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 698 (85.23%) | 19 (2.32%) | 102 (12.45%) |  |  |
| button (the button seat's position, counted above) | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) |  |  |

Complete game states (every field correct): 5/27 (18.52%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 110 worse, 0 better, 709 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 26 | 0 | 0 | 0 | 0 | 0 | 5 |
| in hand | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 103 | 0 | 0 | 0 | 0 | 12 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1061.2 / 2207.1 / 2626.9 | 27 |
| reader: cards | 8.3 / 547.1 / 654.4 | 27 |
| reader: layout | 404.6 / 603.0 / 697.4 | 27 |
| reader: ocr | 1879.0 / 3232.8 / 4835.1 | 27 |
| read (whole, confirmations included) | 2441.3 / 3663.3 / 5292.4 | 27 |
| end to end (acquire + read) | 3778.2 / 4681.5 / 6801.8 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4983.0 / 6285.9 / 9020.1.
Whole run (both reads of every picture, stability reads): CPU 138.3 s (5121 ms per picture), wall 103.4 s, peak memory of the process so far 772 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 5
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read 0.0, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess K', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 192.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_raw/to_call_capture_0.png: read None, true 8.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308126; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 159 (98.15%) | 0 (0.00%) | 3 (1.85%) | - | - |
| stack | 162 | 154 (95.06%) | 1 (0.62%) | 7 (4.32%) | 0.92 | 0.88 |
| bet | 144 | 115 (79.86%) | 14 (9.72%) | 15 (10.42%) | 0.77 | 0.76 |
| in hand | 120 | 117 (97.50%) | 0 (0.00%) | 3 (2.50%) | 0.78 | - |
| position | 144 | 66 (45.83%) | 0 (0.00%) | 78 (54.17%) | 0.83 | - |
| hero rank | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| hero suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 4 (44.44%) | 2 (22.22%) | 3 (33.33%) | 0.89 | 0.84 |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 677 (82.66%) | 17 (2.08%) | 125 (15.26%) |  |  |
| button (the button seat's position, counted above) | 24 | 11 (45.83%) | 0 (0.00%) | 13 (54.17%) |  |  |

Complete game states (every field correct): 8/27 (29.63%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.605 / 1.750 / 1.778 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.230 / 0.244 / 0.253 |
| residual | 0.180 / 0.183 / 0.183 |
| sharpness | 96.824 / 124.041 / 126.832 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 132 worse, 2 better, 685 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 26 | 0 | 0 | 0 | 0 | 0 | 3 |
| in hand | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 78 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 122 | 0 | 0 | 0 | 0 | 16 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1214.0 / 2153.0 / 2717.9 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 104.8 / 217.7 / 352.8 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 7.5 / 18.0 / 21.4 | 27 |
| reader: cards | 8.9 / 94.1 / 102.9 | 27 |
| reader: layout | 581.0 / 909.3 / 973.0 | 27 |
| reader: ocr | 2172.6 / 3853.3 / 4641.0 | 27 |
| read (whole, confirmations included) | 2901.4 / 4460.7 / 5094.1 | 27 |
| end to end (acquire + read) | 4304.6 / 6420.1 / 6581.6 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5421.4 / 7944.3 / 8072.0.
Whole run (both reads of every picture, stability reads): CPU 158.6 s (5874 ms per picture), wall 121.9 s, peak memory of the process so far 772 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_2.png: read 0.0, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 4', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read 1.0, true 11.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read 8.0, true 11.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 192.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read 792.0, true 192.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308126; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 132 (81.48%) | 0 (0.00%) | 30 (18.52%) | - | - |
| stack | 162 | 127 (78.40%) | 3 (1.85%) | 32 (19.75%) | 0.91 | 0.87 |
| bet | 144 | 105 (72.92%) | 6 (4.17%) | 33 (22.92%) | 0.78 | 0.75 |
| in hand | 120 | 93 (77.50%) | 3 (2.50%) | 24 (20.00%) | 0.79 | 0.77 |
| position | 144 | 79 (54.86%) | 1 (0.69%) | 64 (44.44%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.85 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 604 (73.75%) | 13 (1.59%) | 202 (24.66%) |  |  |
| button (the button seat's position, counted above) | 24 | 14 (58.33%) | 0 (0.00%) | 10 (41.67%) |  |  |

Complete game states (every field correct): 2/27 (7.41%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.735 / 2.101 / 2.141 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.230 / 0.244 / 0.253 |
| residual | 0.180 / 0.183 / 0.183 |
| sharpness | 239.350 / 264.957 / 273.964 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 201 worse, 0 better, 618 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 5 |
| in hand | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 65 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 197 | 0 | 0 | 0 | 0 | 12 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1107.0 / 1788.7 / 2169.8 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 115.7 / 232.2 / 257.7 | 27 |
| camera path: tone | 9.5 / 23.5 / 26.3 | 27 |
| camera path: warp | 7.0 / 14.5 / 17.3 | 27 |
| reader: cards | 9.3 / 152.4 / 217.1 | 27 |
| reader: layout | 881.6 / 1661.5 / 1938.2 | 27 |
| reader: ocr | 1870.2 / 2511.1 / 2604.6 | 27 |
| read (whole, confirmations included) | 2735.1 / 4082.9 / 4346.1 | 27 |
| end to end (acquire + read) | 3966.8 / 5244.6 / 5827.4 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5794.6 / 6716.4 / 7765.9.
Whole run (both reads of every picture, stability reads): CPU 152.5 s (5648 ms per picture), wall 115.3 s, peak memory of the process so far 772 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess J', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 8.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308126; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 132 (81.48%) | 0 (0.00%) | 30 (18.52%) | - | - |
| stack | 162 | 127 (78.40%) | 3 (1.85%) | 32 (19.75%) | 0.91 | 0.87 |
| bet | 144 | 105 (72.92%) | 6 (4.17%) | 33 (22.92%) | 0.78 | 0.75 |
| in hand | 120 | 93 (77.50%) | 3 (2.50%) | 24 (20.00%) | 0.79 | 0.77 |
| position | 144 | 79 (54.86%) | 1 (0.69%) | 64 (44.44%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 0 (0.00%) | 6 (66.67%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.85 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 604 (73.75%) | 13 (1.59%) | 202 (24.66%) |  |  |
| button (the button seat's position, counted above) | 24 | 14 (58.33%) | 0 (0.00%) | 10 (41.67%) |  |  |

Complete game states (every field correct): 2/27 (7.41%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.735 / 2.101 / 2.141 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.230 / 0.244 / 0.253 |
| residual | 0.180 / 0.183 / 0.183 |
| sharpness | 239.350 / 264.957 / 273.964 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 201 worse, 0 better, 618 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 5 |
| in hand | 27 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 65 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 197 | 0 | 0 | 0 | 0 | 12 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1192.2 / 2434.0 / 2853.0 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 134.7 / 308.0 / 323.5 | 27 |
| camera path: tone | 9.3 / 23.9 / 25.0 | 27 |
| camera path: warp | 7.5 / 17.2 / 20.0 | 27 |
| reader: cards | 14.4 / 136.7 / 141.4 | 27 |
| reader: layout | 1001.6 / 1998.8 / 2084.0 | 27 |
| reader: ocr | 2304.5 / 3602.0 / 3823.3 | 27 |
| read (whole, confirmations included) | 3661.2 / 4649.0 / 4957.3 | 27 |
| end to end (acquire + read) | 4883.8 / 6418.4 / 6564.1 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5582.9 / 7012.5 / 7157.9.
Whole run (both reads of every picture, stability reads): CPU 155.9 s (5772 ms per picture), wall 135.5 s, peak memory of the process so far 772 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess J', true 'K'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 8.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308126; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 48 (29.63%) | 0 (0.00%) | 114 (70.37%) | - | - |
| stack | 162 | 25 (15.43%) | 1 (0.62%) | 136 (83.95%) | 0.91 | 0.92 |
| bet | 144 | 92 (63.89%) | 1 (0.69%) | 51 (35.42%) | 0.78 | 0.75 |
| in hand | 120 | 13 (10.83%) | 2 (1.67%) | 105 (87.50%) | 0.79 | 0.75 |
| position | 144 | 8 (5.56%) | 2 (1.39%) | 134 (93.06%) | 0.83 | 0.83 |
| hero rank | 18 | 2 (11.11%) | 0 (0.00%) | 16 (88.89%) | 1.00 | - |
| hero suit | 18 | 2 (11.11%) | 0 (0.00%) | 16 (88.89%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 819 | 205 (25.03%) | 6 (0.73%) | 608 (74.24%) |  |  |
| button (the button seat's position, counted above) | 24 | 3 (12.50%) | 0 (0.00%) | 21 (87.50%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.036 / 6.399 / 7.108 |
| glare | 0.000 / 0.683 / 0.686 |
| exposure | 0.161 / 0.672 / 0.674 |
| residual | 0.068 / 0.072 / 0.072 |
| sharpness | 91.891 / 117.270 / 128.510 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 600 worse, 0 better, 219 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 114 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 137 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 47 | 0 | 0 | 0 | 0 | 0 | 5 |
| in hand | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 136 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 10 | 0 | 0 | 0 | 3 | 3 | 0 |
| hero suit | 10 | 0 | 0 | 0 | 3 | 3 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 596 | 0 | 0 | 0 | 6 | 6 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 975.3 / 2220.8 / 2356.3 | 27 |
| camera path: capture | 0.0 / 0.0 / 6.0 | 27 |
| camera path: quality | 155.5 / 268.1 / 299.1 | 27 |
| camera path: tone | 11.0 / 33.3 / 34.6 | 27 |
| camera path: warp | 7.8 / 18.8 / 19.8 | 27 |
| reader: cards | 24.4 / 209.3 / 252.8 | 27 |
| reader: layout | 627.6 / 1154.2 / 1363.1 | 27 |
| reader: ocr | 1660.3 / 2467.1 / 3378.5 | 27 |
| read (whole, confirmations included) | 2436.1 / 4117.6 / 5577.7 | 27 |
| end to end (acquire + read) | 3419.7 / 5676.3 / 6913.0 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4159.7 / 5998.4 / 9007.3.
Whole run (both reads of every picture, stability reads): CPU 119.7 s (4432 ms per picture), wall 104.7 s, peak memory of the process so far 784 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_1.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_2.png: read None, true 8.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'K'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'K'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true 'K'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess J', true '9'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess h', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'SB'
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
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 8.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 8.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 8.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308126; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 4 (2.47%) | 0 (0.00%) | 158 (97.53%) | - | - |
| stack | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| bet | 144 | 87 (60.42%) | 0 (0.00%) | 57 (39.58%) | - | - |
| in hand | 120 | 0 (0.00%) | 0 (0.00%) | 120 (100.00%) | - | - |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| hero suit | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 819 | 106 (12.94%) | 0 (0.00%) | 713 (87.06%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Pictures refused by the channel: 23/27 (blurred 14, glare 9). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 4 accepted pictures alone: 15.38% correct, 0 incorrect, 55 missing; complete game states 0/4.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.036 / 6.399 / 7.108 |
| glare | 0.000 / 0.683 / 0.686 |
| exposure | 0.161 / 0.672 / 0.674 |
| residual | 0.068 / 0.072 / 0.072 |
| sharpness | 91.891 / 117.270 / 128.510 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.77 | - |
| in hand | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 8 (88.89%) | 0 (0.00%) | 1 (11.11%) | 0.88 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 819 | 805 (98.29%) | 0 (0.00%) | 14 (1.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 699 worse, 0 better, 120 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 158 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 52 | 0 | 0 | 0 | 0 | 0 | 5 |
| in hand | 120 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 14 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 14 | 0 | 0 | 0 | 4 | 0 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 699 | 0 | 0 | 0 | 8 | 0 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1039.9 / 1904.8 / 2554.0 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 102.3 / 252.9 / 256.1 | 27 |
| camera path: tone | 10.5 / 24.9 / 28.5 | 27 |
| camera path: warp | 6.9 / 13.9 / 15.4 | 27 |
| reader: cards | 5.5 / 12.5 / 13.5 | 4 |
| reader: layout | 570.6 / 838.0 / 848.5 | 4 |
| reader: ocr | 1686.0 / 2515.0 / 2547.4 | 4 |
| read (whole, confirmations included) | 2246.1 / 3365.6 / 3409.6 | 4 |
| end to end (acquire + read) | 3545.8 / 5846.9 / 6123.2 | 4 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 701.3 / 4122.2 / 5241.9.
Whole run (both reads of every picture, stability reads): CPU 35.3 s (1306 ms per picture), wall 45.2 s, peak memory of the process so far 784 MB.

Examples (pictures as the channel delivered them):

- in hand | capture: examples/camera_bad/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_bad/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_bad/position_capture_2.png: read None, true 'SB'
- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1620 | 1281 (79.07%) | 0 (0.00%) | 339 (20.93%) | - | - |
| stack | 1620 | 1229 (75.86%) | 8 (0.49%) | 383 (23.64%) | 0.92 | 0.87 |
| bet | 1440 | 1174 (81.53%) | 52 (3.61%) | 214 (14.86%) | 0.77 | 0.76 |
| in hand | 1200 | 907 (75.58%) | 13 (1.08%) | 280 (23.33%) | 0.78 | 0.76 |
| position | 1440 | 910 (63.19%) | 7 (0.49%) | 523 (36.32%) | 0.83 | 0.83 |
| hero rank | 180 | 98 (54.44%) | 0 (0.00%) | 82 (45.56%) | 1.00 | - |
| hero suit | 180 | 98 (54.44%) | 0 (0.00%) | 82 (45.56%) | 1.00 | - |
| board count | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 90 | 45 (50.00%) | 2 (2.22%) | 43 (47.78%) | 0.86 | 0.84 |
| acting seat | 210 | 166 (79.05%) | 0 (0.00%) | 44 (20.95%) | - | - |
| to call | 30 | 21 (70.00%) | 0 (0.00%) | 9 (30.00%) | 0.87 | - |
| hero to act | 90 | 84 (93.33%) | 0 (0.00%) | 6 (6.67%) | 0.95 | - |
| **all fields** | 8190 | 6103 (74.52%) | 82 (1.00%) | 2005 (24.48%) |  |  |
| button (the button seat's position, counted above) | 240 | 156 (65.00%) | 0 (0.00%) | 84 (35.00%) |  |  |

Complete game states (every field correct): 101/270 (37.41%)
