# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: levels, green, wide
- hands per layout: 1
- seed: 1308122
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308122; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1146 (98.96%) | 0 (0.00%) | 12 (1.04%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 36/39 (92.31%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 4 worse, 0 better, 1154 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| **all** | 0 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1081.9 / 1802.3 / 2048.5 | 39 |
| reader: cards | 17.4 / 147.1 / 172.0 | 39 |
| reader: layout | 636.9 / 1173.1 / 1510.5 | 39 |
| reader: ocr | 2170.5 / 3099.6 / 4267.2 | 39 |
| read (whole, confirmations included) | 2974.7 / 4005.1 / 5138.6 | 39 |
| end to end (acquire + read) | 4132.9 / 5824.2 / 6417.1 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5016.4 / 6344.1 / 6906.4.
Whole run (both reads of every picture, stability reads): CPU 395.9 s (10150 ms per picture), wall 285.9 s, peak memory of the process so far 735 MB.

Examples (pictures as the channel delivered them):

- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308122; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 208 (96.30%) | 7 (3.24%) | 1 (0.46%) | 0.79 | 0.75 |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 1 (16.67%) | 0 (0.00%) | 0.86 | 0.85 |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1139 (98.36%) | 8 (0.69%) | 11 (0.95%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/39 (74.36%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.096 / 1.225 / 1.249 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.183 / 0.191 / 0.197 |
| residual | 0.070 / 0.070 / 0.070 |
| sharpness | 245.446 / 347.868 / 354.616 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 11 worse, 0 better, 1147 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 9 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 946.3 / 1738.5 / 2013.5 | 39 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 39 |
| camera path: quality | 79.5 / 223.2 / 275.6 | 39 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 39 |
| camera path: warp | 6.2 / 17.0 / 18.5 | 39 |
| reader: cards | 14.4 / 176.4 / 211.3 | 39 |
| reader: layout | 565.1 / 1065.9 / 1154.0 | 39 |
| reader: ocr | 2289.8 / 3415.8 / 3822.9 | 39 |
| read (whole, confirmations included) | 3046.2 / 4336.5 / 4888.6 | 39 |
| end to end (acquire + read) | 3864.5 / 5404.4 / 6080.2 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5117.3 / 6088.4 / 7345.4.
Whole run (both reads of every picture, stability reads): CPU 195.6 s (5015 ms per picture), wall 154.8 s, peak memory of the process so far 771 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 6.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 6.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 6.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read 7.0, true 9.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308122; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 207 (95.83%) | 8 (3.70%) | 1 (0.46%) | 0.78 | 0.76 |
| in hand | 180 | 179 (99.44%) | 1 (0.56%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 1 (16.67%) | 0 (0.00%) | 0.85 | 0.85 |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1137 (98.19%) | 10 (0.86%) | 11 (0.95%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/39 (74.36%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.127 / 1.283 / 1.300 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.183 / 0.191 / 0.197 |
| residual | 0.070 / 0.070 / 0.070 |
| sharpness | 326.813 / 427.779 / 445.083 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 13 worse, 0 better, 1145 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 11 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1065.2 / 1780.0 / 1858.3 | 39 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 39 |
| camera path: quality | 84.9 / 205.5 / 214.4 | 39 |
| camera path: tone | 8.6 / 19.5 / 27.7 | 39 |
| camera path: warp | 7.8 / 15.6 / 17.4 | 39 |
| reader: cards | 16.2 / 203.7 / 217.6 | 39 |
| reader: layout | 864.2 / 1425.8 / 1469.5 | 39 |
| reader: ocr | 2052.3 / 3565.8 / 3836.2 | 39 |
| read (whole, confirmations included) | 3196.1 / 4407.5 / 4846.6 | 39 |
| end to end (acquire + read) | 4318.5 / 5538.5 / 6098.8 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4844.8 / 6898.6 / 7369.3.
Whole run (both reads of every picture, stability reads): CPU 197.0 s (5051 ms per picture), wall 163.7 s, peak memory of the process so far 771 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read 7.0, true 9.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308122; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 207 (95.83%) | 8 (3.70%) | 1 (0.46%) | 0.78 | 0.76 |
| in hand | 180 | 179 (99.44%) | 1 (0.56%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| hero suit | 12 | 7 (58.33%) | 0 (0.00%) | 5 (41.67%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 1 (16.67%) | 0 (0.00%) | 0.85 | 0.85 |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1137 (98.19%) | 10 (0.86%) | 11 (0.95%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/39 (74.36%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.127 / 1.283 / 1.300 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.183 / 0.191 / 0.197 |
| residual | 0.070 / 0.070 / 0.070 |
| sharpness | 326.813 / 427.779 / 445.083 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 13 worse, 0 better, 1145 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 11 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 830.3 / 1971.5 / 2318.3 | 39 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 39 |
| camera path: quality | 86.8 / 223.7 / 242.2 | 39 |
| camera path: tone | 9.5 / 23.2 / 28.5 | 39 |
| camera path: warp | 7.0 / 13.6 / 15.8 | 39 |
| reader: cards | 21.2 / 192.9 / 220.8 | 39 |
| reader: layout | 760.1 / 1392.3 / 1708.4 | 39 |
| reader: ocr | 2006.4 / 3652.3 / 3795.5 | 39 |
| read (whole, confirmations included) | 2843.4 / 5491.3 / 6216.1 | 39 |
| end to end (acquire + read) | 3777.2 / 6294.8 / 7023.8 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4937.4 / 7368.2 / 8533.3.
Whole run (both reads of every picture, stability reads): CPU 199.0 s (5103 ms per picture), wall 164.2 s, peak memory of the process so far 771 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read 7.0, true 9.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308122; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 232 (99.15%) | 0 (0.00%) | 2 (0.85%) | - | - |
| stack | 234 | 224 (95.73%) | 2 (0.85%) | 8 (3.42%) | 0.92 | 0.84 |
| bet | 216 | 163 (75.46%) | 25 (11.57%) | 28 (12.96%) | 0.80 | 0.75 |
| in hand | 180 | 161 (89.44%) | 17 (9.44%) | 2 (1.11%) | 0.78 | 0.75 |
| position | 216 | 213 (98.61%) | 1 (0.46%) | 2 (0.93%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | 0.88 | - |
| acting seat | 33 | 28 (84.85%) | 0 (0.00%) | 5 (15.15%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1158 | 1051 (90.76%) | 45 (3.89%) | 62 (5.35%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 9/39 (23.08%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 99 worse, 0 better, 1059 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 53 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 95 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 783.5 / 1580.0 / 2125.5 | 39 |
| reader: cards | 12.8 / 1049.5 / 1261.8 | 39 |
| reader: layout | 309.4 / 684.6 / 896.5 | 39 |
| reader: ocr | 2035.5 / 3276.3 / 4038.2 | 39 |
| read (whole, confirmations included) | 2893.0 / 3979.1 / 5370.8 | 39 |
| end to end (acquire + read) | 3955.0 / 5518.4 / 6517.8 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5511.7 / 8263.1 / 8788.6.
Whole run (both reads of every picture, stability reads): CPU 220.9 s (5665 ms per picture), wall 154.4 s, peak memory of the process so far 771 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read 20.0, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308122; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 233 (99.57%) | 0 (0.00%) | 1 (0.43%) | - | - |
| stack | 234 | 228 (97.44%) | 0 (0.00%) | 6 (2.56%) | 0.91 | - |
| bet | 216 | 167 (77.31%) | 32 (14.81%) | 17 (7.87%) | 0.80 | 0.75 |
| in hand | 180 | 176 (97.78%) | 3 (1.67%) | 1 (0.56%) | 0.78 | 0.75 |
| position | 216 | 215 (99.54%) | 0 (0.00%) | 1 (0.46%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | 0.87 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1082 (93.44%) | 35 (3.02%) | 41 (3.54%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/39 (43.59%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.469 / 1.688 / 1.793 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.228 / 0.240 / 0.244 |
| residual | 0.181 / 0.181 / 0.181 |
| sharpness | 112.299 / 148.598 / 156.310 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 68 worse, 0 better, 1090 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 64 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1375.0 / 2339.2 / 2968.2 | 39 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 39 |
| camera path: quality | 144.4 / 345.4 / 404.8 | 39 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 39 |
| camera path: warp | 10.4 / 21.9 / 30.5 | 39 |
| reader: cards | 17.4 / 185.7 / 205.8 | 39 |
| reader: layout | 658.8 / 941.9 / 1260.5 | 39 |
| reader: ocr | 2578.5 / 4388.5 / 4604.4 | 39 |
| read (whole, confirmations included) | 3364.4 / 4892.7 / 5554.7 | 39 |
| end to end (acquire + read) | 4725.7 / 6783.9 / 7115.5 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5806.5 / 8125.7 / 9541.1.
Whole run (both reads of every picture, stability reads): CPU 241.6 s (6195 ms per picture), wall 192.8 s, peak memory of the process so far 787 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 5', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess J', true '7'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 9.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 194.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 146.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 194.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308122; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 168 (71.79%) | 0 (0.00%) | 66 (28.21%) | - | - |
| stack | 234 | 158 (67.52%) | 1 (0.43%) | 75 (32.05%) | 0.91 | 0.82 |
| bet | 216 | 152 (70.37%) | 17 (7.87%) | 47 (21.76%) | 0.81 | 0.75 |
| in hand | 180 | 117 (65.00%) | 4 (2.22%) | 59 (32.78%) | 0.79 | 0.75 |
| position | 216 | 50 (23.15%) | 23 (10.65%) | 143 (66.20%) | 0.81 | 0.76 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 2 (33.33%) | 0 (0.00%) | 4 (66.67%) | 0.86 | - |
| acting seat | 33 | 28 (84.85%) | 0 (0.00%) | 5 (15.15%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 702 (60.62%) | 45 (3.89%) | 411 (35.49%) |  |  |
| button (the button seat's position, counted above) | 36 | 9 (25.00%) | 0 (0.00%) | 27 (75.00%) |  |  |

Complete game states (every field correct): 2/39 (5.13%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.570 / 1.977 / 2.155 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.228 / 0.240 / 0.244 |
| residual | 0.181 / 0.181 / 0.181 |
| sharpness | 311.709 / 355.799 / 388.389 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 448 worse, 0 better, 710 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 66 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 76 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 166 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 444 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1444.1 / 2766.7 / 3671.2 | 39 |
| camera path: capture | 0.0 / 0.0 / 0.2 | 39 |
| camera path: quality | 195.6 / 482.0 / 503.0 | 39 |
| camera path: tone | 14.8 / 33.2 / 38.9 | 39 |
| camera path: warp | 10.1 / 24.4 / 30.4 | 39 |
| reader: cards | 16.9 / 193.7 / 223.6 | 39 |
| reader: layout | 1775.6 / 7020.7 / 8873.0 | 39 |
| reader: ocr | 2548.5 / 3938.7 / 4090.1 | 39 |
| read (whole, confirmations included) | 4681.9 / 10892.7 / 11846.2 | 39 |
| end to end (acquire + read) | 6082.6 / 13120.3 / 13473.5 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7663.1 / 13945.1 / 17974.7.
Whole run (both reads of every picture, stability reads): CPU 317.7 s (8145 ms per picture), wall 271.3 s, peak memory of the process so far 787 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 9', true '5'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308122; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 168 (71.79%) | 0 (0.00%) | 66 (28.21%) | - | - |
| stack | 234 | 158 (67.52%) | 1 (0.43%) | 75 (32.05%) | 0.91 | 0.82 |
| bet | 216 | 152 (70.37%) | 17 (7.87%) | 47 (21.76%) | 0.81 | 0.75 |
| in hand | 180 | 117 (65.00%) | 4 (2.22%) | 59 (32.78%) | 0.79 | 0.75 |
| position | 216 | 50 (23.15%) | 23 (10.65%) | 143 (66.20%) | 0.81 | 0.76 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 2 (33.33%) | 0 (0.00%) | 4 (66.67%) | 0.86 | - |
| acting seat | 33 | 28 (84.85%) | 0 (0.00%) | 5 (15.15%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 702 (60.62%) | 45 (3.89%) | 411 (35.49%) |  |  |
| button (the button seat's position, counted above) | 36 | 9 (25.00%) | 0 (0.00%) | 27 (75.00%) |  |  |

Complete game states (every field correct): 2/39 (5.13%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.570 / 1.977 / 2.155 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.228 / 0.240 / 0.244 |
| residual | 0.181 / 0.181 / 0.181 |
| sharpness | 311.709 / 355.799 / 388.389 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 448 worse, 0 better, 710 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 66 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 76 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 64 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 166 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 444 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1398.0 / 2144.9 / 2943.8 | 39 |
| camera path: capture | 0.0 / 0.0 / 5.0 | 39 |
| camera path: quality | 191.3 / 332.4 / 513.7 | 39 |
| camera path: tone | 11.8 / 22.9 / 38.1 | 39 |
| camera path: warp | 11.1 / 18.9 / 20.2 | 39 |
| reader: cards | 20.6 / 189.7 / 232.8 | 39 |
| reader: layout | 1775.6 / 6836.7 / 9197.9 | 39 |
| reader: ocr | 2474.6 / 4215.4 / 5547.3 | 39 |
| read (whole, confirmations included) | 4574.5 / 8998.5 / 11461.8 | 39 |
| end to end (acquire + read) | 6186.7 / 11057.5 / 13020.1 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7463.0 / 13821.5 / 18412.8.
Whole run (both reads of every picture, stability reads): CPU 326.5 s (8372 ms per picture), wall 262.3 s, peak memory of the process so far 824 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 9', true '5'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308122; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 75 (32.05%) | 0 (0.00%) | 159 (67.95%) | - | - |
| stack | 234 | 44 (18.80%) | 0 (0.00%) | 190 (81.20%) | 0.91 | - |
| bet | 216 | 128 (59.26%) | 2 (0.93%) | 86 (39.81%) | 0.79 | 0.75 |
| in hand | 180 | 27 (15.00%) | 3 (1.67%) | 150 (83.33%) | 0.79 | 0.75 |
| position | 216 | 12 (5.56%) | 4 (1.85%) | 200 (92.59%) | 0.83 | 0.83 |
| hero rank | 12 | 2 (16.67%) | 0 (0.00%) | 10 (83.33%) | 1.00 | - |
| hero suit | 12 | 2 (16.67%) | 0 (0.00%) | 10 (83.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 33 | 9 (27.27%) | 0 (0.00%) | 24 (72.73%) | - | - |
| to call | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.88 | - |
| hero to act | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.95 | - |
| **all fields** | 1158 | 312 (26.94%) | 9 (0.78%) | 837 (72.28%) |  |  |
| button (the button seat's position, counted above) | 36 | 4 (11.11%) | 0 (0.00%) | 32 (88.89%) |  |  |

Complete game states (every field correct): 0/39 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.644 / 6.474 / 7.276 |
| glare | 0.000 / 0.666 / 0.808 |
| exposure | 0.185 / 0.683 / 0.774 |
| residual | 0.064 / 0.069 / 0.069 |
| sharpness | 108.892 / 207.012 / 256.418 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 838 worse, 0 better, 320 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 159 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 190 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 88 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 153 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 204 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 5 | 0 | 0 | 0 | 3 | 2 | 0 |
| hero suit | 5 | 0 | 0 | 0 | 3 | 2 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 836 | 0 | 0 | 0 | 6 | 4 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 933.3 / 1869.4 / 2585.2 | 39 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 39 |
| camera path: quality | 90.8 / 209.6 / 218.6 | 39 |
| camera path: tone | 8.2 / 23.6 / 32.3 | 39 |
| camera path: warp | 5.7 / 19.5 / 27.1 | 39 |
| reader: cards | 18.1 / 150.6 / 179.6 | 39 |
| reader: layout | 597.1 / 1149.7 / 1431.4 | 39 |
| reader: ocr | 1416.1 / 3221.9 / 3953.6 | 39 |
| read (whole, confirmations included) | 2025.8 / 4453.0 / 4801.9 | 39 |
| end to end (acquire + read) | 3189.0 / 5364.3 / 6229.8 | 39 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3750.1 / 6259.3 / 8211.0.
Whole run (both reads of every picture, stability reads): CPU 168.7 s (4325 ms per picture), wall 136.6 s, peak memory of the process so far 824 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '7'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '5'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '7'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '5'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 6', true '7'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 4', true '7'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 9.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 6.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308122; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 0 (0.00%) | 0 (0.00%) | 234 (100.00%) | - | - |
| stack | 234 | 0 (0.00%) | 0 (0.00%) | 234 (100.00%) | - | - |
| bet | 216 | 117 (54.17%) | 0 (0.00%) | 99 (45.83%) | - | - |
| in hand | 180 | 0 (0.00%) | 0 (0.00%) | 180 (100.00%) | - | - |
| position | 216 | 0 (0.00%) | 0 (0.00%) | 216 (100.00%) | - | - |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 33 | 0 (0.00%) | 0 (0.00%) | 33 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | - | - |
| **all fields** | 1158 | 126 (10.88%) | 0 (0.00%) | 1032 (89.12%) |  |  |
| button (the button seat's position, counted above) | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) |  |  |

Complete game states (every field correct): 0/39 (0.00%)

Pictures refused by the channel: 39/39 (blurred 27, glare 12). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.644 / 6.474 / 7.276 |
| glare | 0.000 / 0.666 / 0.808 |
| exposure | 0.185 / 0.683 / 0.774 |
| residual | 0.064 / 0.069 / 0.069 |
| sharpness | 108.892 / 207.012 / 256.418 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 216 | 216 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| hero suit | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 33 | 33 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1158 | 1150 (99.31%) | 0 (0.00%) | 8 (0.69%) |  |  |
| button (the button seat's position, counted above) | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/39 (94.87%)

Paired, field by field against the read as drawn: 1024 worse, 0 better, 134 the same.
Reads as drawn shared with an earlier channel: 39; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 99 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 180 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 216 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 8 | 0 | 0 | 0 | 4 | 0 | 0 |
| hero suit | 8 | 0 | 0 | 0 | 4 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1024 | 0 | 0 | 0 | 8 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 752.3 / 1415.8 / 2148.6 | 39 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 39 |
| camera path: quality | 77.1 / 188.3 / 202.0 | 39 |
| camera path: tone | 7.5 / 23.4 / 24.4 | 39 |
| camera path: warp | 5.1 / 15.8 / 17.1 | 39 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 723.0 / 960.9 / 1446.1.
Whole run (both reads of every picture, stability reads): CPU 30.8 s (790 ms per picture), wall 37.1 s, peak memory of the process so far 824 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2340 | 1812 (77.44%) | 0 (0.00%) | 528 (22.56%) | - | - |
| stack | 2340 | 1748 (74.70%) | 4 (0.17%) | 588 (25.13%) | 0.92 | 0.83 |
| bet | 2160 | 1717 (79.49%) | 116 (5.37%) | 327 (15.14%) | 0.79 | 0.75 |
| in hand | 1800 | 1316 (73.11%) | 33 (1.83%) | 451 (25.06%) | 0.78 | 0.75 |
| position | 2160 | 1404 (65.00%) | 51 (2.36%) | 705 (32.64%) | 0.83 | 0.77 |
| hero rank | 120 | 53 (44.17%) | 0 (0.00%) | 67 (55.83%) | 1.00 | - |
| hero suit | 120 | 53 (44.17%) | 0 (0.00%) | 67 (55.83%) | 1.00 | - |
| board count | 60 | 60 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 60 | 31 (51.67%) | 3 (5.00%) | 26 (43.33%) | 0.86 | 0.85 |
| acting seat | 330 | 258 (78.18%) | 0 (0.00%) | 72 (21.82%) | - | - |
| to call | 30 | 26 (86.67%) | 0 (0.00%) | 4 (13.33%) | 0.87 | - |
| hero to act | 60 | 56 (93.33%) | 0 (0.00%) | 4 (6.67%) | 0.95 | - |
| **all fields** | 11580 | 8534 (73.70%) | 207 (1.79%) | 2839 (24.52%) |  |  |
| button (the button seat's position, counted above) | 360 | 238 (66.11%) | 0 (0.00%) | 122 (33.89%) |  |  |

Complete game states (every field correct): 153/390 (39.23%)
