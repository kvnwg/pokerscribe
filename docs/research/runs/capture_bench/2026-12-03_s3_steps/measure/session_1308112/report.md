# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: lvtext, ninemax, stock
- hands per layout: 1
- seed: 1308112
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308112; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| hero suit | 18 | 14 (77.78%) | 0 (0.00%) | 4 (22.22%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 48 | 33 (68.75%) | 3 (6.25%) | 12 (25.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1629 | 1606 (98.59%) | 3 (0.18%) | 20 (1.23%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 37/54 (68.52%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 11 worse, 4 better, 1611 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| acting seat | 11 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 11 | 0 | 0 | 0 | 0 | 8 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 939.9 / 1882.7 / 2039.5 | 54 |
| reader: cards | 146.9 / 538.0 / 913.8 | 54 |
| reader: layout | 650.3 / 1344.1 / 1642.1 | 54 |
| reader: ocr | 2375.8 / 3781.0 / 4510.6 | 54 |
| read (whole, confirmations included) | 3142.6 / 5257.2 / 5590.9 | 54 |
| end to end (acquire + read) | 4188.3 / 6421.9 / 7033.6 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5399.9 / 7220.8 / 7507.7.
Whole run (both reads of every picture, stability reads): CPU 568.5 s (10528 ms per picture), wall 419.2 s, peak memory of the process so far 727 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_2.png: read 0, true None
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308112; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 303 (99.02%) | 3 (0.98%) | 0 (0.00%) | 0.83 | 0.75 |
| in hand | 255 | 254 (99.61%) | 1 (0.39%) | 0 (0.00%) | 0.79 | 0.75 |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| hero suit | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 7 (77.78%) | 1 (11.11%) | 1 (11.11%) | 0.85 | 0.86 |
| acting seat | 48 | 32 (66.67%) | 3 (6.25%) | 13 (27.08%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1629 | 1593 (97.79%) | 8 (0.49%) | 28 (1.72%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 34/54 (62.96%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.053 / 1.122 / 1.134 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.252 / 0.259 |
| residual | 0.067 / 0.068 / 0.068 |
| sharpness | 390.056 / 688.460 / 710.339 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 20 worse, 0 better, 1606 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 18 | 0 | 0 | 0 | 0 | 14 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 917.9 / 1603.8 / 2720.4 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 68.9 / 194.3 / 235.6 | 54 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 54 |
| camera path: warp | 5.4 / 13.6 / 21.4 | 54 |
| reader: cards | 156.2 / 424.6 / 508.0 | 54 |
| reader: layout | 555.5 / 1205.6 / 1488.7 | 54 |
| reader: ocr | 1894.6 / 3366.8 / 3815.3 | 54 |
| read (whole, confirmations included) | 2699.6 / 4395.1 / 5176.0 | 54 |
| end to end (acquire + read) | 3836.0 / 5370.5 / 6696.2 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5148.4 / 6945.7 / 8522.2.
Whole run (both reads of every picture, stability reads): CPU 288.6 s (5344 ms per picture), wall 216.8 s, peak memory of the process so far 727 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read 3.0, true 5.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308112; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 320 (98.77%) | 0 (0.00%) | 4 (1.23%) | - | - |
| stack | 324 | 319 (98.46%) | 0 (0.00%) | 5 (1.54%) | 0.92 | - |
| bet | 306 | 303 (99.02%) | 1 (0.33%) | 2 (0.65%) | 0.83 | 0.75 |
| in hand | 255 | 250 (98.04%) | 1 (0.39%) | 4 (1.57%) | 0.79 | 0.75 |
| position | 306 | 294 (96.08%) | 4 (1.31%) | 8 (2.61%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 6 (66.67%) | 3 (33.33%) | 0 (0.00%) | 0.85 | 0.86 |
| acting seat | 48 | 32 (66.67%) | 3 (6.25%) | 13 (27.08%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1629 | 1569 (96.32%) | 12 (0.74%) | 48 (2.95%) |  |  |
| button (the button seat's position, counted above) | 51 | 50 (98.04%) | 0 (0.00%) | 1 (1.96%) |  |  |

Complete game states (every field correct): 33/54 (61.11%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.097 / 1.196 / 1.209 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.252 / 0.259 |
| residual | 0.067 / 0.068 / 0.068 |
| sharpness | 494.805 / 673.392 / 696.399 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 44 worse, 0 better, 1582 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 44 | 0 | 0 | 0 | 0 | 12 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1006.4 / 1693.9 / 2142.8 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 72.3 / 197.0 / 228.7 | 54 |
| camera path: tone | 8.3 / 20.2 / 25.5 | 54 |
| camera path: warp | 6.2 / 15.8 / 18.2 | 54 |
| reader: cards | 144.9 / 441.9 / 601.3 | 54 |
| reader: layout | 706.1 / 1719.7 / 1827.1 | 54 |
| reader: ocr | 2154.3 / 2992.3 / 3406.7 | 54 |
| read (whole, confirmations included) | 3299.4 / 4146.0 / 4741.1 | 54 |
| end to end (acquire + read) | 4354.0 / 5558.3 / 5831.7 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5366.2 / 6265.2 / 7253.8.
Whole run (both reads of every picture, stability reads): CPU 291.9 s (5406 ms per picture), wall 231.9 s, peak memory of the process so far 727 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read 6.0, true 5.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308112; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 320 (98.77%) | 0 (0.00%) | 4 (1.23%) | - | - |
| stack | 324 | 319 (98.46%) | 0 (0.00%) | 5 (1.54%) | 0.92 | - |
| bet | 306 | 303 (99.02%) | 1 (0.33%) | 2 (0.65%) | 0.83 | 0.75 |
| in hand | 255 | 250 (98.04%) | 1 (0.39%) | 4 (1.57%) | 0.79 | 0.75 |
| position | 306 | 294 (96.08%) | 4 (1.31%) | 8 (2.61%) | 0.83 | 0.83 |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 6 (66.67%) | 3 (33.33%) | 0 (0.00%) | 0.85 | 0.86 |
| acting seat | 48 | 32 (66.67%) | 3 (6.25%) | 13 (27.08%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| **all fields** | 1629 | 1569 (96.32%) | 12 (0.74%) | 48 (2.95%) |  |  |
| button (the button seat's position, counted above) | 51 | 50 (98.04%) | 0 (0.00%) | 1 (1.96%) |  |  |

Complete game states (every field correct): 33/54 (61.11%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.097 / 1.196 / 1.209 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.252 / 0.259 |
| residual | 0.067 / 0.068 / 0.068 |
| sharpness | 494.805 / 673.392 / 696.399 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 44 worse, 0 better, 1582 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 44 | 0 | 0 | 0 | 0 | 12 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 879.8 / 1761.1 / 2427.9 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 68.5 / 256.9 / 271.6 | 54 |
| camera path: tone | 8.4 / 25.4 / 32.1 | 54 |
| camera path: warp | 5.3 / 15.6 / 16.8 | 54 |
| reader: cards | 126.9 / 593.6 / 805.4 | 54 |
| reader: layout | 582.8 / 1379.5 / 1599.6 | 54 |
| reader: ocr | 2093.6 / 3307.3 / 4119.3 | 54 |
| read (whole, confirmations included) | 3137.7 / 4328.3 / 5030.0 | 54 |
| end to end (acquire + read) | 4056.6 / 5823.5 / 6002.5 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5118.9 / 6704.1 / 7099.5.
Whole run (both reads of every picture, stability reads): CPU 289.3 s (5358 ms per picture), wall 222.4 s, peak memory of the process so far 727 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read 6.0, true 5.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308112; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 289 (89.20%) | 0 (0.00%) | 35 (10.80%) | - | - |
| stack | 324 | 202 (62.35%) | 13 (4.01%) | 109 (33.64%) | 0.92 | 0.84 |
| bet | 306 | 278 (90.85%) | 17 (5.56%) | 11 (3.59%) | 0.78 | 0.76 |
| in hand | 255 | 185 (72.55%) | 22 (8.63%) | 48 (18.82%) | 0.78 | 0.75 |
| position | 306 | 0 (0.00%) | 0 (0.00%) | 306 (100.00%) | - | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 5 (55.56%) | 4 (44.44%) | - | 0.85 |
| acting seat | 46 | 37 (80.43%) | 3 (6.52%) | 6 (13.04%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1627 | 1036 (63.68%) | 60 (3.69%) | 531 (32.64%) |  |  |
| button (the button seat's position, counted above) | 51 | 0 (0.00%) | 0 (0.00%) | 51 (100.00%) |  |  |

Complete game states (every field correct): 0/54 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 577 worse, 0 better, 1049 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 122 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 70 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 306 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 577 | 0 | 0 | 0 | 0 | 12 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 919.7 / 2244.2 / 3065.8 | 54 |
| reader: cards | 381.4 / 1730.6 / 2558.4 | 54 |
| reader: layout | 451.2 / 1146.3 / 1485.9 | 54 |
| reader: ocr | 2848.5 / 5283.1 / 6411.0 | 54 |
| read (whole, confirmations included) | 3835.8 / 7818.1 / 8924.3 | 54 |
| end to end (acquire + read) | 5052.7 / 8988.1 / 9569.0 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7201.0 / 13475.7 / 13699.2.
Whole run (both reads of every picture, stability reads): CPU 417.7 s (7735 ms per picture), wall 296.0 s, peak memory of the process so far 727 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read 0, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read 2, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 2', true '2'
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
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read 2.0, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read 1.0, true 5.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308112; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 289 (89.20%) | 0 (0.00%) | 35 (10.80%) | - | - |
| stack | 324 | 224 (69.14%) | 4 (1.23%) | 96 (29.63%) | 0.92 | 0.88 |
| bet | 306 | 274 (89.54%) | 17 (5.56%) | 15 (4.90%) | 0.82 | 0.76 |
| in hand | 255 | 190 (74.51%) | 19 (7.45%) | 46 (18.04%) | 0.78 | 0.75 |
| position | 306 | 0 (0.00%) | 0 (0.00%) | 306 (100.00%) | - | - |
| hero rank | 18 | 13 (72.22%) | 0 (0.00%) | 5 (27.78%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 1 (5.56%) | 5 (27.78%) | 1.00 | 1.00 |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 1 (11.11%) | 5 (55.56%) | 0.85 | 0.85 |
| acting seat | 46 | 33 (71.74%) | 4 (8.70%) | 9 (19.57%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1627 | 1059 (65.09%) | 46 (2.83%) | 522 (32.08%) |  |  |
| button (the button seat's position, counted above) | 51 | 0 (0.00%) | 0 (0.00%) | 51 (100.00%) |  |  |

Complete game states (every field correct): 2/54 (3.70%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.742 / 2.031 / 2.086 |
| glare | 0.000 / 0.000 / 0.001 |
| exposure | 0.233 / 0.298 / 0.309 |
| residual | 0.186 / 0.186 / 0.186 |
| sharpness | 107.910 / 187.810 / 205.178 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 557 worse, 3 better, 1066 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 65 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 306 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 12 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 557 | 0 | 0 | 0 | 0 | 10 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1090.3 / 2435.3 / 3371.5 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 99.1 / 271.7 / 340.9 | 54 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 54 |
| camera path: warp | 5.8 / 15.7 / 18.6 | 54 |
| reader: cards | 152.3 / 1304.6 / 2309.1 | 54 |
| reader: layout | 653.4 / 1384.8 / 1567.1 | 54 |
| reader: ocr | 2969.4 / 5828.4 / 6834.7 | 54 |
| read (whole, confirmations included) | 3879.7 / 8550.6 / 9737.1 | 54 |
| end to end (acquire + read) | 5235.8 / 9662.4 / 10893.6 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6570.7 / 13455.0 / 14806.5.
Whole run (both reads of every picture, stability reads): CPU 412.1 s (7632 ms per picture), wall 309.0 s, peak memory of the process so far 776 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read 0, true None
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 4', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read 'd', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read 3.0, true 5.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 198.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308112; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 325 | 271 (83.38%) | 1 (0.31%) | 53 (16.31%) | - | - |
| stack | 324 | 203 (62.65%) | 5 (1.54%) | 116 (35.80%) | 0.92 | 0.82 |
| bet | 306 | 282 (92.16%) | 12 (3.92%) | 12 (3.92%) | 0.81 | 0.77 |
| in hand | 255 | 179 (70.20%) | 16 (6.27%) | 60 (23.53%) | 0.78 | 0.75 |
| position | 306 | 0 (0.00%) | 0 (0.00%) | 306 (100.00%) | - | - |
| hero rank | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| hero suit | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 2 (22.22%) | 4 (44.44%) | 0.85 | 0.85 |
| acting seat | 45 | 35 (77.78%) | 1 (2.22%) | 9 (20.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1627 | 1016 (62.45%) | 37 (2.27%) | 574 (35.28%) |  |  |
| button (the button seat's position, counted above) | 51 | 0 (0.00%) | 0 (0.00%) | 51 (100.00%) |  |  |

Complete game states (every field correct): 1/54 (1.85%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.825 / 2.229 / 2.306 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.233 / 0.298 / 0.309 |
| residual | 0.186 / 0.186 / 0.186 |
| sharpness | 159.712 / 253.135 / 269.472 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 599 worse, 2 better, 1025 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 53 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 121 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 76 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 306 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 595 | 1 | 0 | 0 | 0 | 14 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 976.3 / 2029.9 / 3019.7 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 90.2 / 249.2 / 314.7 | 54 |
| camera path: tone | 7.4 / 23.4 / 28.5 | 54 |
| camera path: warp | 6.4 / 14.9 / 21.2 | 54 |
| reader: cards | 120.4 / 685.4 / 1344.8 | 54 |
| reader: layout | 863.6 / 1602.0 / 1826.7 | 54 |
| reader: ocr | 2798.6 / 4480.3 / 6047.2 | 54 |
| read (whole, confirmations included) | 4153.4 / 5987.3 / 8984.3 | 54 |
| end to end (acquire + read) | 5237.6 / 7144.0 / 9832.8 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7215.6 / 10746.0 / 14798.5.
Whole run (both reads of every picture, stability reads): CPU 408.8 s (7570 ms per picture), wall 298.0 s, peak memory of the process so far 817 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read 4.0, true 5.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read 'Emoty coat', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308112; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 325 | 271 (83.38%) | 1 (0.31%) | 53 (16.31%) | - | - |
| stack | 324 | 203 (62.65%) | 5 (1.54%) | 116 (35.80%) | 0.92 | 0.82 |
| bet | 306 | 282 (92.16%) | 12 (3.92%) | 12 (3.92%) | 0.81 | 0.77 |
| in hand | 255 | 179 (70.20%) | 16 (6.27%) | 60 (23.53%) | 0.78 | 0.75 |
| position | 306 | 0 (0.00%) | 0 (0.00%) | 306 (100.00%) | - | - |
| hero rank | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| hero suit | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 3 (33.33%) | 2 (22.22%) | 4 (44.44%) | 0.85 | 0.85 |
| acting seat | 45 | 35 (77.78%) | 1 (2.22%) | 9 (20.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1627 | 1016 (62.45%) | 37 (2.27%) | 574 (35.28%) |  |  |
| button (the button seat's position, counted above) | 51 | 0 (0.00%) | 0 (0.00%) | 51 (100.00%) |  |  |

Complete game states (every field correct): 1/54 (1.85%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.825 / 2.229 / 2.306 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.233 / 0.298 / 0.309 |
| residual | 0.186 / 0.186 / 0.186 |
| sharpness | 159.712 / 253.135 / 269.472 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 599 worse, 2 better, 1025 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 53 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 121 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 76 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 306 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 595 | 1 | 0 | 0 | 0 | 14 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1032.9 / 1955.2 / 2577.2 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 119.9 / 224.9 / 339.4 | 54 |
| camera path: tone | 9.5 / 21.6 / 26.0 | 54 |
| camera path: warp | 7.1 / 19.0 / 23.4 | 54 |
| reader: cards | 135.2 / 649.6 / 1113.2 | 54 |
| reader: layout | 749.0 / 1899.7 / 2200.9 | 54 |
| reader: ocr | 2762.0 / 5767.2 / 8245.8 | 54 |
| read (whole, confirmations included) | 3883.1 / 7868.1 / 9399.9 | 54 |
| end to end (acquire + read) | 4830.6 / 9327.4 / 10724.8 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6914.9 / 11202.2 / 15796.6.
Whole run (both reads of every picture, stability reads): CPU 407.8 s (7552 ms per picture), wall 300.5 s, peak memory of the process so far 913 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 5.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read 4.0, true 5.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read 'Emoty coat', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 199.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308112; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 107 (33.02%) | 0 (0.00%) | 217 (66.98%) | - | - |
| stack | 324 | 64 (19.75%) | 3 (0.93%) | 257 (79.32%) | 0.92 | 0.85 |
| bet | 306 | 260 (84.97%) | 4 (1.31%) | 42 (13.73%) | 0.76 | 0.83 |
| in hand | 255 | 31 (12.16%) | 10 (3.92%) | 214 (83.92%) | 0.77 | 0.75 |
| position | 306 | 3 (0.98%) | 1 (0.33%) | 302 (98.69%) | 0.83 | 0.83 |
| hero rank | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 1.00 | - |
| hero suit | 18 | 6 (33.33%) | 0 (0.00%) | 12 (66.67%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 45 | 5 (11.11%) | 0 (0.00%) | 40 (88.89%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 1626 | 497 (30.57%) | 18 (1.11%) | 1111 (68.33%) |  |  |
| button (the button seat's position, counted above) | 51 | 1 (1.96%) | 0 (0.00%) | 50 (98.04%) |  |  |

Complete game states (every field correct): 0/54 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.785 / 7.490 / 7.536 |
| glare | 0.000 / 0.721 / 0.743 |
| exposure | 0.230 / 0.735 / 0.744 |
| residual | 0.064 / 0.064 / 0.064 |
| sharpness | 116.898 / 230.144 / 275.468 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 1116 worse, 0 better, 510 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 217 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 260 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 224 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 303 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 39 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1116 | 0 | 0 | 0 | 4 | 8 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1128.3 / 1883.6 / 2153.6 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 114.1 / 254.5 / 317.1 | 54 |
| camera path: tone | 10.4 / 28.4 / 33.7 | 54 |
| camera path: warp | 7.8 / 19.1 / 25.5 | 54 |
| reader: cards | 41.2 / 253.8 / 386.8 | 54 |
| reader: layout | 555.0 / 1401.8 / 1832.4 | 54 |
| reader: ocr | 1306.3 / 2710.2 / 3138.4 | 54 |
| read (whole, confirmations included) | 2047.7 / 3927.1 / 4909.6 | 54 |
| end to end (acquire + read) | 3225.7 / 4950.2 / 6177.2 | 54 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3708.6 / 5812.0 / 7977.4.
Whole run (both reads of every picture, stability reads): CPU 212.7 s (3939 ms per picture), wall 189.4 s, peak memory of the process so far 913 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '2'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 4', true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess 7', true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess 3', true '9'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess h', true 'c'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess c', true 'c'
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
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 5.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308112; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 0 (0.00%) | 0 (0.00%) | 324 (100.00%) | - | - |
| stack | 324 | 0 (0.00%) | 0 (0.00%) | 324 (100.00%) | - | - |
| bet | 306 | 258 (84.31%) | 0 (0.00%) | 48 (15.69%) | - | - |
| in hand | 255 | 0 (0.00%) | 0 (0.00%) | 255 (100.00%) | - | - |
| position | 306 | 0 (0.00%) | 0 (0.00%) | 306 (100.00%) | - | - |
| hero rank | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| hero suit | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 0 (0.00%) | 0 (0.00%) | 9 (100.00%) | - | - |
| acting seat | 45 | 0 (0.00%) | 0 (0.00%) | 45 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 9 | 6 (66.67%) | 0 (0.00%) | 3 (33.33%) | - | - |
| **all fields** | 1626 | 273 (16.79%) | 0 (0.00%) | 1353 (83.21%) |  |  |
| button (the button seat's position, counted above) | 51 | 0 (0.00%) | 0 (0.00%) | 51 (100.00%) |  |  |

Complete game states (every field correct): 0/54 (0.00%)

Pictures refused by the channel: 54/54 (blurred 36, glare 18). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.785 / 7.490 / 7.536 |
| glare | 0.000 / 0.721 / 0.743 |
| exposure | 0.230 / 0.735 / 0.744 |
| residual | 0.064 / 0.064 / 0.064 |
| sharpness | 116.898 / 230.144 / 275.468 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 324 | 324 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| in hand | 255 | 255 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| position | 306 | 306 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| hero suit | 18 | 12 (66.67%) | 0 (0.00%) | 6 (33.33%) | 1.00 | - |
| board count | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 45 | 44 (97.78%) | 0 (0.00%) | 1 (2.22%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 9 | 9 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1626 | 1613 (99.20%) | 0 (0.00%) | 13 (0.80%) |  |  |
| button (the button seat's position, counted above) | 51 | 51 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 50/54 (92.59%)

Paired, field by field against the read as drawn: 1340 worse, 0 better, 286 the same.
Reads as drawn shared with an earlier channel: 54; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 324 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 324 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 255 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 306 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 12 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 12 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 44 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1340 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1008.8 / 1651.5 / 1903.1 | 54 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 54 |
| camera path: quality | 100.2 / 199.5 / 215.8 | 54 |
| camera path: tone | 9.7 / 24.3 / 29.0 | 54 |
| camera path: warp | 7.1 / 15.2 / 20.8 | 54 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 684.9 / 1016.5 / 1343.1.
Whole run (both reads of every picture, stability reads): CPU 40.0 s (742 ms per picture), wall 61.1 s, peak memory of the process so far 913 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3242 | 2515 (77.58%) | 2 (0.06%) | 725 (22.36%) | - | - |
| stack | 3240 | 2182 (67.35%) | 30 (0.93%) | 1028 (31.73%) | 0.92 | 0.84 |
| bet | 3060 | 2849 (93.10%) | 67 (2.19%) | 144 (4.71%) | 0.82 | 0.76 |
| in hand | 2550 | 1773 (69.53%) | 86 (3.37%) | 691 (27.10%) | 0.78 | 0.75 |
| position | 3060 | 1203 (39.31%) | 9 (0.29%) | 1848 (60.39%) | 0.83 | 0.83 |
| hero rank | 180 | 102 (56.67%) | 0 (0.00%) | 78 (43.33%) | 1.00 | - |
| hero suit | 180 | 101 (56.11%) | 1 (0.56%) | 78 (43.33%) | 1.00 | 1.00 |
| board count | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 90 | 37 (41.11%) | 17 (18.89%) | 36 (40.00%) | 0.85 | 0.85 |
| acting seat | 464 | 274 (59.05%) | 21 (4.53%) | 169 (36.42%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.86 | - |
| hero to act | 90 | 84 (93.33%) | 0 (0.00%) | 6 (6.67%) | 0.92 | - |
| **all fields** | 16276 | 11234 (69.02%) | 233 (1.43%) | 4809 (29.55%) |  |  |
| button (the button seat's position, counted above) | 510 | 203 (39.80%) | 0 (0.00%) | 307 (60.20%) |  |  |

Complete game states (every field correct): 141/540 (26.11%)
