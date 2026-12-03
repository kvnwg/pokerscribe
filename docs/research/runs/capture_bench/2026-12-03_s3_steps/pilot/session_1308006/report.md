# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wide, levels, green
- hands per layout: 1
- seed: 1308006
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308006; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 125 (99.21%) | 1 (0.79%) | 0 (0.00%) | 0.77 | 0.75 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 1 (0.13%) | 12 (1.56%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 5 worse, 3 better, 763 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| **all** | 1 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 708.9 / 1352.4 / 2285.2 | 24 |
| reader: cards | 66.0 / 125.7 / 145.3 | 24 |
| reader: layout | 505.8 / 984.7 / 1028.3 | 24 |
| reader: ocr | 1866.8 / 3174.5 / 3724.1 | 24 |
| read (whole, confirmations included) | 2600.5 / 4147.8 / 4381.2 | 24 |
| end to end (acquire + read) | 3509.2 / 5247.8 / 5941.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4440.1 / 6144.1 / 6207.6.
Whole run (both reads of every picture, stability reads): CPU 207.9 s (8662 ms per picture), wall 144.8 s, peak memory of the process so far 687 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess s', true 's'

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308006; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.86 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 758 (98.31%) | 0 (0.00%) | 13 (1.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 21/24 (87.50%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.119 / 1.216 / 1.241 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.197 / 0.198 |
| residual | 0.067 / 0.072 / 0.072 |
| sharpness | 249.927 / 314.237 / 318.266 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 5 worse, 3 better, 763 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 3 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 780.5 / 2099.9 / 2282.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 94.2 / 202.4 / 238.6 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 6.3 / 15.8 / 16.3 | 24 |
| reader: cards | 86.5 / 139.2 / 143.5 | 24 |
| reader: layout | 406.9 / 754.0 / 822.5 | 24 |
| reader: ocr | 1912.0 / 3115.7 / 3284.3 | 24 |
| read (whole, confirmations included) | 2549.3 / 3801.7 / 3983.5 | 24 |
| end to end (acquire + read) | 3657.4 / 5305.3 / 5559.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4489.0 / 6286.6 / 6575.8.
Whole run (both reads of every picture, stability reads): CPU 110.5 s (4605 ms per picture), wall 87.4 s, peak memory of the process so far 737 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308006; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 4 (3.17%) | 2 (1.59%) | 0.77 | 0.80 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| hero suit | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 11 (73.33%) | 3 (20.00%) | 1 (6.67%) | 0.85 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 747 (96.89%) | 7 (0.91%) | 17 (2.20%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 16/24 (66.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.167 / 1.288 / 1.312 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.197 / 0.198 |
| residual | 0.067 / 0.072 / 0.072 |
| sharpness | 305.651 / 353.728 / 367.324 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 16 worse, 3 better, 752 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 10 | 0 | 0 | 0 | 0 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 643.5 / 1484.1 / 1491.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 66.8 / 174.5 / 198.4 | 24 |
| camera path: tone | 7.1 / 23.7 / 30.4 | 24 |
| camera path: warp | 4.3 / 13.3 / 15.8 | 24 |
| reader: cards | 62.8 / 141.8 / 151.9 | 24 |
| reader: layout | 476.6 / 1091.5 / 1262.9 | 24 |
| reader: ocr | 1593.0 / 2733.4 / 3168.4 | 24 |
| read (whole, confirmations included) | 2336.7 / 4223.1 / 5662.4 | 24 |
| end to end (acquire + read) | 3295.2 / 5255.5 / 7044.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4698.6 / 7530.5 / 9458.2.
Whole run (both reads of every picture, stability reads): CPU 117.6 s (4900 ms per picture), wall 82.8 s, peak memory of the process so far 737 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read 9.0, true 11.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308006; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 120 (95.24%) | 4 (3.17%) | 2 (1.59%) | 0.77 | 0.80 |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| hero suit | 30 | 23 (76.67%) | 0 (0.00%) | 7 (23.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 11 (73.33%) | 3 (20.00%) | 1 (6.67%) | 0.85 | 0.85 |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 747 (96.89%) | 7 (0.91%) | 17 (2.20%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 16/24 (66.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.167 / 1.288 / 1.312 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.197 / 0.198 |
| residual | 0.067 / 0.072 / 0.072 |
| sharpness | 305.651 / 353.728 / 367.324 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 16 worse, 3 better, 752 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 10 | 0 | 0 | 0 | 0 | 14 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 998.2 / 1430.0 / 1556.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 109.6 / 181.7 / 217.5 | 24 |
| camera path: tone | 10.4 / 27.1 / 32.4 | 24 |
| camera path: warp | 6.4 / 19.9 / 24.4 | 24 |
| reader: cards | 74.9 / 118.9 / 134.5 | 24 |
| reader: layout | 684.8 / 1271.0 / 1350.0 | 24 |
| reader: ocr | 2194.9 / 2989.2 / 3328.6 | 24 |
| read (whole, confirmations included) | 3006.9 / 5115.2 / 5327.0 | 24 |
| end to end (acquire + read) | 4114.2 / 5753.9 / 6266.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4617.2 / 8143.7 / 8547.8.
Whole run (both reads of every picture, stability reads): CPU 121.8 s (5077 ms per picture), wall 100.2 s, peak memory of the process so far 748 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read 9.0, true 11.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308006; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 140 (97.22%) | 0 (0.00%) | 4 (2.78%) | - | - |
| stack | 144 | 133 (92.36%) | 1 (0.69%) | 10 (6.94%) | 0.91 | 0.92 |
| bet | 126 | 98 (77.78%) | 9 (7.14%) | 19 (15.08%) | 0.79 | 0.75 |
| in hand | 105 | 85 (80.95%) | 9 (8.57%) | 11 (10.48%) | 0.78 | 0.75 |
| position | 126 | 112 (88.89%) | 1 (0.79%) | 13 (10.32%) | 0.83 | 0.83 |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 5 (33.33%) | 0 (0.00%) | 10 (66.67%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 672 (87.16%) | 20 (2.59%) | 79 (10.25%) |  |  |
| button (the button seat's position, counted above) | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) |  |  |

Complete game states (every field correct): 4/24 (16.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 89 worse, 0 better, 682 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 11 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 26 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 84 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1078.2 / 1584.3 / 2523.2 | 24 |
| reader: cards | 177.1 / 487.1 / 636.8 | 24 |
| reader: layout | 502.9 / 715.6 / 783.1 | 24 |
| reader: ocr | 2648.5 / 4459.6 / 4775.2 | 24 |
| read (whole, confirmations included) | 3116.0 / 5191.9 / 5586.8 | 24 |
| end to end (acquire + read) | 4761.6 / 6358.1 / 6645.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5498.1 / 7319.7 / 7547.5.
Whole run (both reads of every picture, stability reads): CPU 133.7 s (5573 ms per picture), wall 110.6 s, peak memory of the process so far 748 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_0.png: read 0.0, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_raw/bet_reader_1.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308006; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 143 (99.31%) | 0 (0.00%) | 1 (0.69%) | - | - |
| stack | 144 | 138 (95.83%) | 1 (0.69%) | 5 (3.47%) | 0.91 | 0.85 |
| bet | 126 | 99 (78.57%) | 5 (3.97%) | 22 (17.46%) | 0.77 | 0.75 |
| in hand | 105 | 92 (87.62%) | 8 (7.62%) | 5 (4.76%) | 0.78 | 0.75 |
| position | 126 | 114 (90.48%) | 0 (0.00%) | 12 (9.52%) | 0.83 | - |
| hero rank | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| hero suit | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 5 (33.33%) | 0 (0.00%) | 10 (66.67%) | 0.90 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 690 (89.49%) | 14 (1.82%) | 67 (8.69%) |  |  |
| button (the button seat's position, counted above) | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) |  |  |

Complete game states (every field correct): 5/24 (20.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.678 / 1.873 / 1.935 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.148 / 0.154 / 0.154 |
| residual | 0.165 / 0.172 / 0.172 |
| sharpness | 107.510 / 124.958 / 129.834 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 70 worse, 0 better, 701 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 25 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 66 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1050.1 / 2176.9 / 3687.6 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 109.0 / 264.8 / 340.6 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 7.1 / 22.4 / 25.2 | 24 |
| reader: cards | 53.7 / 137.8 / 150.7 | 24 |
| reader: layout | 529.7 / 1233.3 / 1384.9 | 24 |
| reader: ocr | 2762.3 / 3872.5 / 3984.3 | 24 |
| read (whole, confirmations included) | 3370.8 / 4656.9 / 4986.4 | 24 |
| end to end (acquire + read) | 4437.1 / 6639.7 / 7447.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5562.2 / 6663.0 / 6971.1.
Whole run (both reads of every picture, stability reads): CPU 137.0 s (5710 ms per picture), wall 114.9 s, peak memory of the process so far 748 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_geom/bet_reader_1.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308006; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 49 (34.03%) | 0 (0.00%) | 95 (65.97%) | - | - |
| stack | 144 | 44 (30.56%) | 2 (1.39%) | 98 (68.06%) | 0.92 | 0.85 |
| bet | 126 | 89 (70.63%) | 2 (1.59%) | 35 (27.78%) | 0.77 | 0.75 |
| in hand | 105 | 15 (14.29%) | 1 (0.95%) | 89 (84.76%) | 0.79 | 0.75 |
| position | 126 | 7 (5.56%) | 3 (2.38%) | 116 (92.06%) | 0.83 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 5 (33.33%) | 1 (6.67%) | 9 (60.00%) | 0.89 | 0.85 |
| acting seat | 18 | 6 (33.33%) | 1 (5.56%) | 11 (61.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 771 | 292 (37.87%) | 10 (1.30%) | 469 (60.83%) |  |  |
| button (the button seat's position, counted above) | 21 | 3 (14.29%) | 0 (0.00%) | 18 (85.71%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.741 / 1.922 / 1.947 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.148 / 0.154 / 0.154 |
| residual | 0.165 / 0.172 / 0.172 |
| sharpness | 397.645 / 443.874 / 445.901 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 468 worse, 0 better, 303 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 35 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 119 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 460 | 0 | 0 | 0 | 0 | 16 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1445.9 / 2060.4 / 3128.0 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 165.0 / 288.5 / 321.1 | 24 |
| camera path: tone | 15.2 / 26.7 / 49.7 | 24 |
| camera path: warp | 7.6 / 20.9 / 21.6 | 24 |
| reader: cards | 75.6 / 164.9 / 180.2 | 24 |
| reader: layout | 5657.6 / 9735.7 / 15639.9 | 24 |
| reader: ocr | 2163.7 / 3979.1 / 4144.2 | 24 |
| read (whole, confirmations included) | 7841.9 / 19224.1 / 21226.6 | 24 |
| end to end (acquire + read) | 9332.6 / 20135.2 / 22489.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 10993.8 / 27167.5 / 30529.0.
Whole run (both reads of every picture, stability reads): CPU 323.1 s (13462 ms per picture), wall 257.3 s, peak memory of the process so far 754 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard_tone/bet_reader_1.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 's'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308006; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 49 (34.03%) | 0 (0.00%) | 95 (65.97%) | - | - |
| stack | 144 | 44 (30.56%) | 2 (1.39%) | 98 (68.06%) | 0.92 | 0.85 |
| bet | 126 | 89 (70.63%) | 2 (1.59%) | 35 (27.78%) | 0.77 | 0.75 |
| in hand | 105 | 15 (14.29%) | 1 (0.95%) | 89 (84.76%) | 0.79 | 0.75 |
| position | 126 | 7 (5.56%) | 3 (2.38%) | 116 (92.06%) | 0.83 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 5 (33.33%) | 1 (6.67%) | 9 (60.00%) | 0.89 | 0.85 |
| acting seat | 18 | 6 (33.33%) | 1 (5.56%) | 11 (61.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 771 | 292 (37.87%) | 10 (1.30%) | 469 (60.83%) |  |  |
| button (the button seat's position, counted above) | 21 | 3 (14.29%) | 0 (0.00%) | 18 (85.71%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.741 / 1.922 / 1.947 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.148 / 0.154 / 0.154 |
| residual | 0.165 / 0.172 / 0.172 |
| sharpness | 397.645 / 443.874 / 445.901 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 468 worse, 0 better, 303 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 35 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 119 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 460 | 0 | 0 | 0 | 0 | 16 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1292.7 / 1782.1 / 2214.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 112.6 / 280.4 / 328.7 | 24 |
| camera path: tone | 9.5 / 26.6 / 32.6 | 24 |
| camera path: warp | 8.9 / 13.6 / 14.2 | 24 |
| reader: cards | 64.8 / 163.3 / 198.0 | 24 |
| reader: layout | 4776.5 / 10747.0 / 14310.5 | 24 |
| reader: ocr | 2090.9 / 4003.3 / 4112.5 | 24 |
| read (whole, confirmations included) | 7280.2 / 17296.7 / 21487.6 | 24 |
| end to end (acquire + read) | 8330.1 / 18440.6 / 22533.6 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 10651.3 / 27643.6 / 31029.3.
Whole run (both reads of every picture, stability reads): CPU 320.8 s (13368 ms per picture), wall 244.4 s, peak memory of the process so far 754 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_phone-hard/bet_reader_1.png: read None, true 8.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 's'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308006; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 47 (32.64%) | 0 (0.00%) | 97 (67.36%) | - | - |
| stack | 144 | 27 (18.75%) | 0 (0.00%) | 117 (81.25%) | 0.92 | - |
| bet | 126 | 85 (67.46%) | 1 (0.79%) | 40 (31.75%) | 0.74 | 0.75 |
| in hand | 105 | 10 (9.52%) | 0 (0.00%) | 95 (90.48%) | 0.77 | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 6 (20.00%) | 0 (0.00%) | 24 (80.00%) | 1.00 | - |
| hero suit | 30 | 6 (20.00%) | 0 (0.00%) | 24 (80.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 18 | 2 (11.11%) | 0 (0.00%) | 16 (88.89%) | - | - |
| to call | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.92 | - |
| hero to act | 15 | 13 (86.67%) | 0 (0.00%) | 2 (13.33%) | 0.92 | - |
| **all fields** | 771 | 212 (27.50%) | 1 (0.13%) | 558 (72.37%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.138 / 6.055 / 6.690 |
| glare | 0.000 / 0.782 / 0.797 |
| exposure | 0.178 / 0.772 / 0.789 |
| residual | 0.063 / 0.063 / 0.063 |
| sharpness | 95.791 / 116.432 / 127.155 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 548 worse, 0 better, 223 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 97 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 117 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 39 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 95 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 19 | 0 | 0 | 0 | 3 | 2 | 0 |
| hero suit | 19 | 0 | 0 | 0 | 3 | 2 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 546 | 0 | 0 | 0 | 6 | 4 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 759.4 / 1576.8 / 1865.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 61.3 / 195.9 / 220.9 | 24 |
| camera path: tone | 8.1 / 19.4 / 23.3 | 24 |
| camera path: warp | 5.3 / 11.4 / 12.1 | 24 |
| reader: cards | 27.5 / 764.7 / 1297.2 | 24 |
| reader: layout | 499.9 / 1086.9 / 1169.3 | 24 |
| reader: ocr | 1199.9 / 2575.3 / 3009.5 | 24 |
| read (whole, confirmations included) | 1850.3 / 4257.4 / 4614.9 | 24 |
| end to end (acquire + read) | 2701.0 / 5629.7 / 5972.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3958.8 / 6957.5 / 7537.4.
Whole run (both reads of every picture, stability reads): CPU 106.7 s (4447 ms per picture), wall 78.0 s, peak memory of the process so far 767 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_0.png: read None, true 8.0
- bet | reader (not isolated): examples/camera_bad_tone/bet_reader_1.png: read None, true 8.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '7'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '7'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '7'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '7'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true 'A'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess c', true 's'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 11.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 7.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 7.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308006; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| hero suit | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 771 | 111 (14.40%) | 0 (0.00%) | 660 (85.60%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 24/24 (blurred 16, glare 8). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.138 / 6.055 / 6.690 |
| glare | 0.000 / 0.782 / 0.797 |
| exposure | 0.178 / 0.772 / 0.789 |
| residual | 0.063 / 0.063 / 0.063 |
| sharpness | 95.791 / 116.432 / 127.155 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 126 | 124 (98.41%) | 0 (0.00%) | 2 (1.59%) | 0.77 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| hero suit | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.88 | - |
| acting seat | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 771 | 760 (98.57%) | 0 (0.00%) | 11 (1.43%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/24 (83.33%)

Paired, field by field against the read as drawn: 649 worse, 0 better, 122 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 40 | 0 | 0 | 0 | 0 | 0 | 2 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 26 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 26 | 0 | 0 | 0 | 4 | 0 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 1 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 649 | 0 | 0 | 0 | 8 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 830.7 / 1490.6 / 2089.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 88.0 / 218.2 / 248.9 | 24 |
| camera path: tone | 9.5 / 27.1 / 32.5 | 24 |
| camera path: warp | 6.6 / 13.8 / 15.7 | 24 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 606.0 / 1132.3 / 1325.6.
Whole run (both reads of every picture, stability reads): CPU 16.7 s (698 ms per picture), wall 24.3 s, peak memory of the process so far 767 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 1004 (69.72%) | 0 (0.00%) | 436 (30.28%) | - | - |
| stack | 1440 | 962 (66.81%) | 6 (0.42%) | 472 (32.78%) | 0.92 | 0.86 |
| bet | 1260 | 1033 (81.98%) | 28 (2.22%) | 199 (15.79%) | 0.77 | 0.76 |
| in hand | 1050 | 637 (60.67%) | 19 (1.81%) | 394 (37.52%) | 0.78 | 0.75 |
| position | 1260 | 744 (59.05%) | 7 (0.56%) | 509 (40.40%) | 0.83 | 0.83 |
| hero rank | 300 | 193 (64.33%) | 0 (0.00%) | 107 (35.67%) | 1.00 | - |
| hero suit | 300 | 193 (64.33%) | 0 (0.00%) | 107 (35.67%) | 1.00 | - |
| board count | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 150 | 71 (47.33%) | 8 (5.33%) | 71 (47.33%) | 0.87 | 0.85 |
| acting seat | 180 | 122 (67.78%) | 2 (1.11%) | 56 (31.11%) | - | - |
| to call | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 0.90 | - |
| hero to act | 150 | 145 (96.67%) | 0 (0.00%) | 5 (3.33%) | 0.94 | - |
| **all fields** | 7710 | 5279 (68.47%) | 70 (0.91%) | 2361 (30.62%) |  |  |
| button (the button seat's position, counted above) | 210 | 128 (60.95%) | 0 (0.00%) | 82 (39.05%) |  |  |

Complete game states (every field correct): 82/240 (34.17%)
