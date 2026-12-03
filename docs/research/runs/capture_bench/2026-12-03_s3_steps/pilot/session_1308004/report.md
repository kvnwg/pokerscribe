# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: ninemax, stock, lvtext
- hands per layout: 1
- seed: 1308004
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308004; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 249 (98.81%) | 3 (1.19%) | 0 (0.00%) | 0.82 | 0.79 |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 39 | 25 (64.10%) | 3 (7.69%) | 11 (28.21%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1338 | 1309 (97.83%) | 6 (0.45%) | 23 (1.72%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 27/45 (60.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 13 worse, 0 better, 1322 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| acting seat | 10 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 13 | 0 | 0 | 0 | 0 | 12 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 751.6 / 1612.9 / 2535.1 | 45 |
| reader: cards | 142.2 / 455.2 / 603.1 | 45 |
| reader: layout | 487.5 / 1076.3 / 1334.0 | 45 |
| reader: ocr | 2403.2 / 3773.2 / 4016.3 | 45 |
| read (whole, confirmations included) | 3143.4 / 4613.8 / 5315.6 | 45 |
| end to end (acquire + read) | 4202.5 / 5699.2 / 5842.6 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5062.1 / 6598.8 / 7624.2.
Whole run (both reads of every picture, stability reads): CPU 427.6 s (9503 ms per picture), wall 314.1 s, peak memory of the process so far 747 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess d', true 'd'

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308004; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 251 (99.60%) | 1 (0.40%) | 0 (0.00%) | 0.82 | 0.75 |
| in hand | 210 | 202 (96.19%) | 8 (3.81%) | 0 (0.00%) | 0.78 | 0.76 |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.85 | - |
| acting seat | 39 | 26 (66.67%) | 4 (10.26%) | 9 (23.08%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1338 | 1303 (97.38%) | 13 (0.97%) | 22 (1.64%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/45 (64.44%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.112 / 1.225 / 1.233 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.187 / 0.253 / 0.254 |
| residual | 0.070 / 0.073 / 0.073 |
| sharpness | 296.123 / 506.313 / 564.715 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 20 worse, 0 better, 1315 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 19 | 0 | 0 | 0 | 0 | 12 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 805.2 / 1404.5 / 2329.8 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 45 |
| camera path: quality | 67.4 / 187.0 / 204.4 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 6.0 / 15.8 / 21.8 | 45 |
| reader: cards | 138.9 / 414.8 / 503.0 | 45 |
| reader: layout | 585.6 / 1053.4 / 1142.8 | 45 |
| reader: ocr | 2110.1 / 3379.0 / 3762.1 | 45 |
| read (whole, confirmations included) | 2757.9 / 4878.8 / 5443.8 | 45 |
| end to end (acquire + read) | 3706.3 / 5809.9 / 6536.8 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5112.6 / 6920.1 / 8691.4.
Whole run (both reads of every picture, stability reads): CPU 237.4 s (5276 ms per picture), wall 174.5 s, peak memory of the process so far 774 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read 3, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308004; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 261 (96.67%) | 0 (0.00%) | 9 (3.33%) | - | - |
| stack | 270 | 261 (96.67%) | 0 (0.00%) | 9 (3.33%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 1 (0.40%) | 5 (1.98%) | 0.81 | 0.70 |
| in hand | 210 | 196 (93.33%) | 6 (2.86%) | 8 (3.81%) | 0.78 | 0.75 |
| position | 252 | 235 (93.25%) | 9 (3.57%) | 8 (3.17%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.85 | - |
| acting seat | 38 | 24 (63.16%) | 2 (5.26%) | 12 (31.58%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1337 | 1255 (93.87%) | 18 (1.35%) | 64 (4.79%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/45 (48.89%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.163 / 1.301 / 1.314 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.187 / 0.253 / 0.254 |
| residual | 0.070 / 0.073 / 0.073 |
| sharpness | 412.870 / 494.029 / 542.876 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 67 worse, 0 better, 1268 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 67 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 856.9 / 1601.0 / 2060.0 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 71.5 / 219.1 / 233.6 | 45 |
| camera path: tone | 7.6 / 22.2 / 30.3 | 45 |
| camera path: warp | 6.6 / 14.0 / 19.3 | 45 |
| reader: cards | 124.6 / 496.0 / 803.8 | 45 |
| reader: layout | 785.3 / 1274.3 / 1353.1 | 45 |
| reader: ocr | 2305.3 / 3646.5 / 4642.0 | 45 |
| read (whole, confirmations included) | 3193.3 / 4725.6 / 5842.5 | 45 |
| end to end (acquire + read) | 4069.4 / 6291.4 / 6497.1 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5325.4 / 7229.6 / 7717.0.
Whole run (both reads of every picture, stability reads): CPU 247.8 s (5506 ms per picture), wall 196.8 s, peak memory of the process so far 774 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'BB', true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308004; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 261 (96.67%) | 0 (0.00%) | 9 (3.33%) | - | - |
| stack | 270 | 261 (96.67%) | 0 (0.00%) | 9 (3.33%) | 0.92 | - |
| bet | 252 | 246 (97.62%) | 1 (0.40%) | 5 (1.98%) | 0.81 | 0.70 |
| in hand | 210 | 196 (93.33%) | 6 (2.86%) | 8 (3.81%) | 0.78 | 0.75 |
| position | 252 | 235 (93.25%) | 9 (3.57%) | 8 (3.17%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 5 (83.33%) | 0 (0.00%) | 1 (16.67%) | 0.85 | - |
| acting seat | 38 | 24 (63.16%) | 2 (5.26%) | 12 (31.58%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1337 | 1255 (93.87%) | 18 (1.35%) | 64 (4.79%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/45 (48.89%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.163 / 1.301 / 1.314 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.187 / 0.253 / 0.254 |
| residual | 0.070 / 0.073 / 0.073 |
| sharpness | 412.870 / 494.029 / 542.876 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 67 worse, 0 better, 1268 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 67 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 917.7 / 1624.0 / 2194.0 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 120.4 / 211.9 / 262.5 | 45 |
| camera path: tone | 10.3 / 27.7 / 29.0 | 45 |
| camera path: warp | 8.1 / 20.3 / 29.3 | 45 |
| reader: cards | 161.2 / 523.0 / 1057.9 | 45 |
| reader: layout | 618.2 / 1280.5 / 1457.8 | 45 |
| reader: ocr | 2225.5 / 3072.0 / 3410.8 | 45 |
| read (whole, confirmations included) | 3115.9 / 4332.9 / 4786.2 | 45 |
| end to end (acquire + read) | 3974.4 / 5264.6 / 6082.0 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5196.4 / 6888.1 / 7435.9.
Whole run (both reads of every picture, stability reads): CPU 239.5 s (5323 ms per picture), wall 187.6 s, peak memory of the process so far 781 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'BB', true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308004; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 239 (88.52%) | 0 (0.00%) | 31 (11.48%) | - | - |
| stack | 270 | 201 (74.44%) | 5 (1.85%) | 64 (23.70%) | 0.92 | 0.85 |
| bet | 252 | 218 (86.51%) | 10 (3.97%) | 24 (9.52%) | 0.82 | 0.78 |
| in hand | 210 | 169 (80.48%) | 7 (3.33%) | 34 (16.19%) | 0.78 | 0.75 |
| position | 252 | 184 (73.02%) | 17 (6.75%) | 51 (20.24%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 1 (16.67%) | 0 (0.00%) | 5 (83.33%) | 0.85 | - |
| acting seat | 36 | 31 (86.11%) | 0 (0.00%) | 5 (13.89%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1335 | 1070 (80.15%) | 39 (2.92%) | 226 (16.93%) |  |  |
| button (the button seat's position, counted above) | 42 | 36 (85.71%) | 0 (0.00%) | 6 (14.29%) |  |  |

Complete game states (every field correct): 18/45 (40.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 253 worse, 1 better, 1081 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 69 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 41 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 68 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 253 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 966.0 / 1805.7 / 2309.1 | 45 |
| reader: cards | 279.6 / 1177.6 / 1329.9 | 45 |
| reader: layout | 434.2 / 794.8 / 824.1 | 45 |
| reader: ocr | 2349.8 / 4676.6 / 5640.6 | 45 |
| read (whole, confirmations included) | 3255.2 / 5696.0 / 8409.6 | 45 |
| end to end (acquire + read) | 4289.5 / 6954.3 / 9024.6 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6354.7 / 10946.4 / 12220.7.
Whole run (both reads of every picture, stability reads): CPU 307.2 s (6827 ms per picture), wall 216.7 s, peak memory of the process so far 781 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308004; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 244 (90.37%) | 0 (0.00%) | 26 (9.63%) | - | - |
| stack | 270 | 201 (74.44%) | 3 (1.11%) | 66 (24.44%) | 0.92 | 0.85 |
| bet | 252 | 233 (92.46%) | 14 (5.56%) | 5 (1.98%) | 0.80 | 0.82 |
| in hand | 210 | 174 (82.86%) | 10 (4.76%) | 26 (12.38%) | 0.78 | 0.76 |
| position | 252 | 190 (75.40%) | 20 (7.94%) | 42 (16.67%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.85 | - |
| acting seat | 36 | 31 (86.11%) | 1 (2.78%) | 4 (11.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1335 | 1104 (82.70%) | 48 (3.60%) | 183 (13.71%) |  |  |
| button (the button seat's position, counted above) | 42 | 38 (90.48%) | 0 (0.00%) | 4 (9.52%) |  |  |

Complete game states (every field correct): 21/45 (46.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.609 / 1.905 / 1.933 |
| glare | 0.000 / 0.004 / 0.005 |
| exposure | 0.182 / 0.244 / 0.248 |
| residual | 0.169 / 0.176 / 0.176 |
| sharpness | 124.825 / 227.811 / 264.988 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 219 worse, 0 better, 1116 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 69 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 218 | 0 | 0 | 0 | 0 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1134.5 / 1669.3 / 2379.6 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 93.8 / 190.4 / 228.7 | 45 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 45 |
| camera path: warp | 7.1 / 15.9 / 19.7 | 45 |
| reader: cards | 110.1 / 490.8 / 792.7 | 45 |
| reader: layout | 571.7 / 1143.3 / 1396.7 | 45 |
| reader: ocr | 2387.5 / 4581.6 / 4998.6 | 45 |
| read (whole, confirmations included) | 3267.3 / 5244.0 / 6771.2 | 45 |
| end to end (acquire + read) | 4309.6 / 6629.2 / 7667.6 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5858.6 / 8512.0 / 10080.7.
Whole run (both reads of every picture, stability reads): CPU 273.6 s (6081 ms per picture), wall 209.4 s, peak memory of the process so far 799 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read 2, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 2.0, true 0.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308004; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 143 (52.96%) | 0 (0.00%) | 127 (47.04%) | - | - |
| stack | 270 | 84 (31.11%) | 1 (0.37%) | 185 (68.52%) | 0.91 | 0.82 |
| bet | 252 | 226 (89.68%) | 5 (1.98%) | 21 (8.33%) | 0.78 | 0.77 |
| in hand | 210 | 69 (32.86%) | 10 (4.76%) | 131 (62.38%) | 0.77 | 0.75 |
| position | 252 | 69 (27.38%) | 32 (12.70%) | 151 (59.92%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 1 (16.67%) | 5 (83.33%) | - | 0.85 |
| acting seat | 38 | 15 (39.47%) | 7 (18.42%) | 16 (42.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1337 | 633 (47.34%) | 56 (4.19%) | 648 (48.47%) |  |  |
| button (the button seat's position, counted above) | 42 | 22 (52.38%) | 1 (2.38%) | 19 (45.24%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.551 / 1.802 / 1.842 |
| glare | 0.000 / 0.006 / 0.007 |
| exposure | 0.182 / 0.244 / 0.248 |
| residual | 0.169 / 0.176 / 0.176 |
| sharpness | 348.393 / 441.770 / 461.337 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 690 worse, 0 better, 645 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 127 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 186 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 141 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 183 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 20 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 689 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1059.6 / 1802.2 / 2309.0 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 120.2 / 271.5 / 287.5 | 45 |
| camera path: tone | 10.3 / 23.8 / 24.2 | 45 |
| camera path: warp | 7.7 / 18.0 / 20.4 | 45 |
| reader: cards | 105.7 / 385.0 / 546.6 | 45 |
| reader: layout | 1549.7 / 15897.9 / 16587.8 | 45 |
| reader: ocr | 2672.0 / 4492.9 / 4781.5 | 45 |
| read (whole, confirmations included) | 4803.4 / 18644.2 / 19852.7 | 45 |
| end to end (acquire + read) | 5783.0 / 19855.2 / 20668.0 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8403.9 / 27458.6 / 28377.7.
Whole run (both reads of every picture, stability reads): CPU 576.9 s (12821 ms per picture), wall 412.5 s, peak memory of the process so far 816 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read 2, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308004; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 143 (52.96%) | 0 (0.00%) | 127 (47.04%) | - | - |
| stack | 270 | 84 (31.11%) | 1 (0.37%) | 185 (68.52%) | 0.91 | 0.82 |
| bet | 252 | 226 (89.68%) | 5 (1.98%) | 21 (8.33%) | 0.78 | 0.77 |
| in hand | 210 | 69 (32.86%) | 10 (4.76%) | 131 (62.38%) | 0.77 | 0.75 |
| position | 252 | 69 (27.38%) | 32 (12.70%) | 151 (59.92%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 1 (16.67%) | 5 (83.33%) | - | 0.85 |
| acting seat | 38 | 15 (39.47%) | 7 (18.42%) | 16 (42.11%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1337 | 633 (47.34%) | 56 (4.19%) | 648 (48.47%) |  |  |
| button (the button seat's position, counted above) | 42 | 22 (52.38%) | 1 (2.38%) | 19 (45.24%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.551 / 1.802 / 1.842 |
| glare | 0.000 / 0.006 / 0.007 |
| exposure | 0.182 / 0.244 / 0.248 |
| residual | 0.169 / 0.176 / 0.176 |
| sharpness | 348.393 / 441.770 / 461.337 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 690 worse, 0 better, 645 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 127 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 186 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 26 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 141 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 183 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 20 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 689 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1078.8 / 1942.1 / 2973.9 | 45 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 45 |
| camera path: quality | 92.8 / 309.2 / 365.2 | 45 |
| camera path: tone | 8.0 / 25.5 / 42.0 | 45 |
| camera path: warp | 6.4 / 17.8 / 18.6 | 45 |
| reader: cards | 112.5 / 452.4 / 503.9 | 45 |
| reader: layout | 1730.4 / 15374.0 / 17434.1 | 45 |
| reader: ocr | 2696.5 / 6292.6 / 7343.7 | 45 |
| read (whole, confirmations included) | 5550.7 / 17335.9 / 20961.6 | 45 |
| end to end (acquire + read) | 7250.1 / 18226.2 / 21768.1 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8872.3 / 27897.4 / 29852.6.
Whole run (both reads of every picture, stability reads): CPU 600.2 s (13338 ms per picture), wall 440.0 s, peak memory of the process so far 816 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read 2, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308004; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 100 (37.04%) | 0 (0.00%) | 170 (62.96%) | - | - |
| stack | 270 | 68 (25.19%) | 0 (0.00%) | 202 (74.81%) | 0.92 | - |
| bet | 252 | 210 (83.33%) | 7 (2.78%) | 35 (13.89%) | 0.77 | 0.81 |
| in hand | 210 | 38 (18.10%) | 5 (2.38%) | 167 (79.52%) | 0.78 | 0.75 |
| position | 252 | 13 (5.16%) | 1 (0.40%) | 238 (94.44%) | 0.83 | 0.83 |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 1 (16.67%) | 5 (83.33%) | - | 0.85 |
| acting seat | 36 | 3 (8.33%) | 1 (2.78%) | 32 (88.89%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1335 | 447 (33.48%) | 15 (1.12%) | 873 (65.39%) |  |  |
| button (the button seat's position, counted above) | 42 | 3 (7.14%) | 0 (0.00%) | 39 (92.86%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 3.926 / 6.491 / 7.120 |
| glare | 0.000 / 0.698 / 0.723 |
| exposure | 0.250 / 0.746 / 0.766 |
| residual | 0.066 / 0.069 / 0.069 |
| sharpness | 87.612 / 217.326 / 331.895 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 875 worse, 0 better, 460 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 170 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 202 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 172 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 239 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 32 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 875 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 905.7 / 2202.2 / 3037.7 | 45 |
| camera path: capture | 0.0 / 0.0 / 2.8 | 45 |
| camera path: quality | 71.9 / 192.4 / 231.0 | 45 |
| camera path: tone | 9.4 / 19.1 / 21.5 | 45 |
| camera path: warp | 6.3 / 13.3 / 17.7 | 45 |
| reader: cards | 54.6 / 280.3 / 437.2 | 45 |
| reader: layout | 471.8 / 1041.2 / 1413.1 | 45 |
| reader: ocr | 1593.1 / 3186.8 / 4374.8 | 45 |
| read (whole, confirmations included) | 2324.2 / 3826.1 / 5245.0 | 45 |
| end to end (acquire + read) | 3130.4 / 5277.4 / 6988.2 | 45 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4076.4 / 6505.0 / 10395.0.
Whole run (both reads of every picture, stability reads): CPU 201.0 s (4466 ms per picture), wall 154.3 s, peak memory of the process so far 816 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'T'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read 2.0, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308004; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| stack | 270 | 0 (0.00%) | 0 (0.00%) | 270 (100.00%) | - | - |
| bet | 252 | 207 (82.14%) | 0 (0.00%) | 45 (17.86%) | - | - |
| in hand | 210 | 0 (0.00%) | 0 (0.00%) | 210 (100.00%) | - | - |
| position | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | - | - |
| **all fields** | 1335 | 216 (16.18%) | 0 (0.00%) | 1119 (83.82%) |  |  |
| button (the button seat's position, counted above) | 42 | 0 (0.00%) | 0 (0.00%) | 42 (100.00%) |  |  |

Complete game states (every field correct): 0/45 (0.00%)

Pictures refused by the channel: 45/45 (blurred 24, glare 21). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 3.926 / 6.491 / 7.120 |
| glare | 0.000 / 0.698 / 0.723 |
| exposure | 0.250 / 0.746 / 0.766 |
| residual | 0.066 / 0.069 / 0.069 |
| sharpness | 87.612 / 217.326 / 331.895 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 270 | 270 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 210 | 210 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1335 | 1322 (99.03%) | 0 (0.00%) | 13 (0.97%) |  |  |
| button (the button seat's position, counted above) | 42 | 42 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 41/45 (91.11%)

Paired, field by field against the read as drawn: 1106 worse, 0 better, 229 the same.
Reads as drawn shared with an earlier channel: 45; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 270 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 210 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 35 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1106 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 957.1 / 2086.3 / 2437.1 | 45 |
| camera path: capture | 0.0 / 0.0 / 2.3 | 45 |
| camera path: quality | 106.0 / 183.4 / 214.5 | 45 |
| camera path: tone | 10.8 / 24.3 / 28.1 | 45 |
| camera path: warp | 8.2 / 20.7 / 29.2 | 45 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 562.2 / 1064.1 / 1314.9.
Whole run (both reads of every picture, stability reads): CPU 29.6 s (657 ms per picture), wall 50.7 s, peak memory of the process so far 816 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2700 | 1931 (71.52%) | 0 (0.00%) | 769 (28.48%) | - | - |
| stack | 2700 | 1700 (62.96%) | 10 (0.37%) | 990 (36.67%) | 0.92 | 0.84 |
| bet | 2520 | 2312 (91.75%) | 47 (1.87%) | 161 (6.39%) | 0.81 | 0.79 |
| in hand | 2100 | 1323 (63.00%) | 62 (2.95%) | 715 (34.05%) | 0.78 | 0.75 |
| position | 2520 | 1499 (59.48%) | 120 (4.76%) | 901 (35.75%) | 0.83 | 0.83 |
| hero rank | 120 | 48 (40.00%) | 0 (0.00%) | 72 (60.00%) | 1.00 | - |
| hero suit | 120 | 48 (40.00%) | 0 (0.00%) | 72 (60.00%) | 1.00 | - |
| board count | 60 | 60 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 60 | 26 (43.33%) | 3 (5.00%) | 31 (51.67%) | 0.85 | 0.85 |
| acting seat | 374 | 194 (51.87%) | 27 (7.22%) | 153 (40.91%) | - | - |
| to call | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.88 | - |
| hero to act | 60 | 57 (95.00%) | 0 (0.00%) | 3 (5.00%) | 0.92 | - |
| **all fields** | 13364 | 9225 (69.03%) | 269 (2.01%) | 3870 (28.96%) |  |  |
| button (the button seat's position, counted above) | 420 | 289 (68.81%) | 2 (0.48%) | 129 (30.71%) |  |  |

Complete game states (every field correct): 139/450 (30.89%)
