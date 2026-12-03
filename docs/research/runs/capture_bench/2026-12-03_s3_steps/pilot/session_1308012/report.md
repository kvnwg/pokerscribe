# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: lvtext, ninemax, stock
- hands per layout: 1
- seed: 1308012
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308012; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 90 | 89 (98.89%) | 1 (1.11%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 17 | 11 (64.71%) | 2 (11.76%) | 4 (23.53%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 620 | 601 (96.94%) | 3 (0.48%) | 16 (2.58%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 11/21 (52.38%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 4 worse, 0 better, 614 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 4 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 652.8 / 1288.0 / 1484.8 | 21 |
| reader: cards | 16.5 / 188.1 / 510.7 | 21 |
| reader: layout | 607.2 / 1047.7 / 1190.3 | 21 |
| reader: ocr | 2462.7 / 3491.3 / 3919.1 | 21 |
| read (whole, confirmations included) | 3081.5 / 4243.1 / 4827.3 | 21 |
| end to end (acquire + read) | 3690.3 / 4842.7 / 5320.3 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5215.4 / 6846.5 / 7470.3.
Whole run (both reads of every picture, stability reads): CPU 194.3 s (9255 ms per picture), wall 136.1 s, peak memory of the process so far 682 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_2.png: read 0, true None
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308012; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 106 (98.15%) | 2 (1.85%) | 0 (0.00%) | 0.77 | 0.79 |
| in hand | 90 | 88 (97.78%) | 2 (2.22%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 108 | 102 (94.44%) | 0 (0.00%) | 6 (5.56%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 17 | 11 (64.71%) | 2 (11.76%) | 4 (23.53%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 620 | 592 (95.48%) | 6 (0.97%) | 22 (3.55%) |  |  |
| button (the button seat's position, counted above) | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) |  |  |

Complete game states (every field correct): 12/21 (57.14%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.006 / 1.069 / 1.071 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.253 / 0.259 |
| residual | 0.068 / 0.073 / 0.073 |
| sharpness | 359.669 / 640.235 / 647.271 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 13 worse, 0 better, 605 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 13 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 728.7 / 2104.3 / 2378.9 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 71.9 / 192.7 / 193.8 | 21 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 21 |
| camera path: warp | 5.4 / 12.4 / 15.8 | 21 |
| reader: cards | 8.8 / 381.6 / 438.1 | 21 |
| reader: layout | 548.5 / 1036.3 / 1169.5 | 21 |
| reader: ocr | 2156.1 / 3581.0 / 3694.4 | 21 |
| read (whole, confirmations included) | 2974.4 / 4160.5 / 4841.2 | 21 |
| end to end (acquire + read) | 4108.3 / 5078.7 / 5607.9 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4876.4 / 5888.7 / 6550.7.
Whole run (both reads of every picture, stability reads): CPU 107.4 s (5113 ms per picture), wall 86.7 s, peak memory of the process so far 682 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 91.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read None, true 'BTN'

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308012; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 123 (97.62%) | 0 (0.00%) | 3 (2.38%) | - | - |
| stack | 126 | 123 (97.62%) | 0 (0.00%) | 3 (2.38%) | 0.92 | - |
| bet | 108 | 107 (99.07%) | 1 (0.93%) | 0 (0.00%) | 0.77 | 0.83 |
| in hand | 90 | 86 (95.56%) | 1 (1.11%) | 3 (3.33%) | 0.78 | 0.75 |
| position | 108 | 87 (80.56%) | 2 (1.85%) | 19 (17.59%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 17 | 11 (64.71%) | 2 (11.76%) | 4 (23.53%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 620 | 570 (91.94%) | 6 (0.97%) | 44 (7.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) |  |  |

Complete game states (every field correct): 9/21 (42.86%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.041 / 1.118 / 1.133 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.253 / 0.259 |
| residual | 0.068 / 0.073 / 0.073 |
| sharpness | 426.167 / 646.772 / 655.648 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 35 worse, 0 better, 583 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 35 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 816.8 / 1685.8 / 1834.7 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 71.3 / 230.4 / 280.0 | 21 |
| camera path: tone | 7.5 / 26.4 / 34.2 | 21 |
| camera path: warp | 6.1 / 14.4 / 17.7 | 21 |
| reader: cards | 13.5 / 170.4 / 209.8 | 21 |
| reader: layout | 696.9 / 1190.7 / 1293.1 | 21 |
| reader: ocr | 1789.7 / 3213.6 / 3354.8 | 21 |
| read (whole, confirmations included) | 2444.1 / 3921.3 / 4540.9 | 21 |
| end to end (acquire + read) | 3621.8 / 5138.5 / 5437.8 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4678.3 / 5770.3 / 6823.9.
Whole run (both reads of every picture, stability reads): CPU 101.8 s (4849 ms per picture), wall 79.4 s, peak memory of the process so far 688 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 91.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'BTN'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308012; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 123 (97.62%) | 0 (0.00%) | 3 (2.38%) | - | - |
| stack | 126 | 123 (97.62%) | 0 (0.00%) | 3 (2.38%) | 0.92 | - |
| bet | 108 | 107 (99.07%) | 1 (0.93%) | 0 (0.00%) | 0.77 | 0.83 |
| in hand | 90 | 86 (95.56%) | 1 (1.11%) | 3 (3.33%) | 0.78 | 0.75 |
| position | 108 | 87 (80.56%) | 2 (1.85%) | 19 (17.59%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 17 | 11 (64.71%) | 2 (11.76%) | 4 (23.53%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 620 | 570 (91.94%) | 6 (0.97%) | 44 (7.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) |  |  |

Complete game states (every field correct): 9/21 (42.86%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.041 / 1.118 / 1.133 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.188 / 0.253 / 0.259 |
| residual | 0.068 / 0.073 / 0.073 |
| sharpness | 426.167 / 646.772 / 655.648 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 35 worse, 0 better, 583 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 35 | 0 | 0 | 0 | 0 | 12 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 737.2 / 1874.0 / 2319.8 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 71.8 / 208.1 / 219.0 | 21 |
| camera path: tone | 9.4 / 24.0 / 30.9 | 21 |
| camera path: warp | 6.8 / 12.6 / 14.3 | 21 |
| reader: cards | 14.6 / 494.6 / 979.4 | 21 |
| reader: layout | 840.2 / 1252.8 / 1469.5 | 21 |
| reader: ocr | 2056.5 / 2982.2 / 3119.4 | 21 |
| read (whole, confirmations included) | 3065.2 / 4094.2 / 4191.8 | 21 |
| end to end (acquire + read) | 3688.8 / 5307.5 / 5458.6 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4637.6 / 6792.2 / 6909.0.
Whole run (both reads of every picture, stability reads): CPU 105.0 s (4999 ms per picture), wall 85.3 s, peak memory of the process so far 688 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 91.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'BTN'
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308012; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 119 (94.44%) | 0 (0.00%) | 7 (5.56%) | - | - |
| stack | 126 | 97 (76.98%) | 3 (2.38%) | 26 (20.63%) | 0.92 | 0.86 |
| bet | 108 | 89 (82.41%) | 12 (11.11%) | 7 (6.48%) | 0.77 | 0.76 |
| in hand | 90 | 74 (82.22%) | 11 (12.22%) | 5 (5.56%) | 0.78 | 0.75 |
| position | 108 | 99 (91.67%) | 4 (3.70%) | 5 (4.63%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 1 (16.67%) | 5 (83.33%) | - | 0.85 |
| acting seat | 16 | 12 (75.00%) | 1 (6.25%) | 3 (18.75%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 619 | 517 (83.52%) | 32 (5.17%) | 70 (11.31%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 3/21 (14.29%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 88 worse, 0 better, 530 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 88 | 0 | 0 | 0 | 0 | 12 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1038.6 / 1695.7 / 2247.0 | 21 |
| reader: cards | 8.5 / 483.3 / 585.4 | 21 |
| reader: layout | 511.7 / 784.4 / 888.2 | 21 |
| reader: ocr | 2646.1 / 6682.0 / 6860.5 | 21 |
| read (whole, confirmations included) | 3530.0 / 7274.6 / 7610.7 | 21 |
| end to end (acquire + read) | 4828.8 / 8160.1 / 8533.5 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5790.4 / 11573.8 / 11936.1.
Whole run (both reads of every picture, stability reads): CPU 150.2 s (7154 ms per picture), wall 105.8 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_1.png: read 0, true None
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 19.0, true 0.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read 'BB', true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read 5200.0, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308012; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 120 (95.24%) | 0 (0.00%) | 6 (4.76%) | - | - |
| stack | 126 | 105 (83.33%) | 1 (0.79%) | 20 (15.87%) | 0.92 | 0.85 |
| bet | 108 | 102 (94.44%) | 3 (2.78%) | 3 (2.78%) | 0.78 | 0.75 |
| in hand | 90 | 76 (84.44%) | 11 (12.22%) | 3 (3.33%) | 0.78 | 0.75 |
| position | 108 | 101 (93.52%) | 4 (3.70%) | 3 (2.78%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.85 | - |
| acting seat | 15 | 11 (73.33%) | 0 (0.00%) | 4 (26.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 546 (88.35%) | 19 (3.07%) | 53 (8.58%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 8/21 (38.10%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.395 / 1.605 / 1.740 |
| glare | 0.000 / 0.031 / 0.032 |
| exposure | 0.213 / 0.266 / 0.268 |
| residual | 0.166 / 0.170 / 0.170 |
| sharpness | 121.358 / 230.819 / 264.736 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 59 worse, 0 better, 559 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 59 | 0 | 0 | 0 | 0 | 12 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 982.3 / 1585.1 / 1859.1 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 89.6 / 260.3 / 292.1 | 21 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 21 |
| camera path: warp | 6.3 / 12.0 / 14.1 | 21 |
| reader: cards | 6.8 / 460.5 / 657.2 | 21 |
| reader: layout | 435.6 / 1036.2 / 1140.8 | 21 |
| reader: ocr | 2498.9 / 5709.6 / 6602.0 | 21 |
| read (whole, confirmations included) | 3005.2 / 7590.2 / 7767.2 | 21 |
| end to end (acquire + read) | 4344.4 / 8768.9 / 8906.4 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5757.4 / 12312.1 / 12636.5.
Whole run (both reads of every picture, stability reads): CPU 139.8 s (6657 ms per picture), wall 102.4 s, peak memory of the process so far 768 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 3', true '2'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308012; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 79 (62.70%) | 0 (0.00%) | 47 (37.30%) | - | - |
| stack | 126 | 59 (46.83%) | 1 (0.79%) | 66 (52.38%) | 0.92 | 0.84 |
| bet | 108 | 93 (86.11%) | 6 (5.56%) | 9 (8.33%) | 0.78 | 0.76 |
| in hand | 90 | 42 (46.67%) | 6 (6.67%) | 42 (46.67%) | 0.78 | 0.75 |
| position | 108 | 33 (30.56%) | 10 (9.26%) | 65 (60.19%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 2 (33.33%) | 4 (66.67%) | - | 0.85 |
| acting seat | 16 | 7 (43.75%) | 6 (37.50%) | 3 (18.75%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| hero to act | 6 | 5 (83.33%) | 1 (16.67%) | 0 (0.00%) | 0.87 | 0.74 |
| **all fields** | 619 | 339 (54.77%) | 32 (5.17%) | 248 (40.06%) |  |  |
| button (the button seat's position, counted above) | 18 | 8 (44.44%) | 0 (0.00%) | 10 (55.56%) |  |  |

Complete game states (every field correct): 1/21 (4.76%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.426 / 1.563 / 1.776 |
| glare | 0.000 / 0.014 / 0.016 |
| exposure | 0.213 / 0.266 / 0.268 |
| residual | 0.166 / 0.170 / 0.170 |
| sharpness | 351.289 / 444.948 / 494.493 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 267 worse, 0 better, 351 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 75 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 2 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 266 | 0 | 0 | 0 | 4 | 8 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1200.7 / 1591.7 / 2672.7 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 99.4 / 327.4 / 333.4 | 21 |
| camera path: tone | 9.0 / 22.0 / 24.3 | 21 |
| camera path: warp | 6.4 / 19.5 / 25.4 | 21 |
| reader: cards | 9.4 / 115.4 / 133.5 | 21 |
| reader: layout | 1103.6 / 7345.6 / 7349.1 | 21 |
| reader: ocr | 2719.6 / 3988.1 / 4242.6 | 21 |
| read (whole, confirmations included) | 4630.1 / 10078.0 / 11209.9 | 21 |
| end to end (acquire + read) | 6141.7 / 11188.7 / 12244.9 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8012.2 / 14928.0 / 15633.7.
Whole run (both reads of every picture, stability reads): CPU 189.0 s (9001 ms per picture), wall 143.4 s, peak memory of the process so far 786 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read 3, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read 3, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read 1, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read 0.0, true 1.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true '2'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_1.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read True, true False
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308012; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 79 (62.70%) | 0 (0.00%) | 47 (37.30%) | - | - |
| stack | 126 | 59 (46.83%) | 1 (0.79%) | 66 (52.38%) | 0.92 | 0.84 |
| bet | 108 | 93 (86.11%) | 6 (5.56%) | 9 (8.33%) | 0.78 | 0.76 |
| in hand | 90 | 42 (46.67%) | 6 (6.67%) | 42 (46.67%) | 0.78 | 0.75 |
| position | 108 | 33 (30.56%) | 10 (9.26%) | 65 (60.19%) | 0.83 | 0.83 |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 2 (33.33%) | 4 (66.67%) | - | 0.85 |
| acting seat | 16 | 7 (43.75%) | 6 (37.50%) | 3 (18.75%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| hero to act | 6 | 5 (83.33%) | 1 (16.67%) | 0 (0.00%) | 0.87 | 0.74 |
| **all fields** | 619 | 339 (54.77%) | 32 (5.17%) | 248 (40.06%) |  |  |
| button (the button seat's position, counted above) | 18 | 8 (44.44%) | 0 (0.00%) | 10 (55.56%) |  |  |

Complete game states (every field correct): 1/21 (4.76%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.426 / 1.563 / 1.776 |
| glare | 0.000 / 0.014 / 0.016 |
| exposure | 0.213 / 0.266 / 0.268 |
| residual | 0.166 / 0.170 / 0.170 |
| sharpness | 351.289 / 444.948 / 494.493 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 267 worse, 0 better, 351 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 48 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 75 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 2 | 4 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 2 |
| hero to act | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 266 | 0 | 0 | 0 | 4 | 8 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 840.0 / 1466.0 / 1841.3 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 82.2 / 181.1 / 195.7 | 21 |
| camera path: tone | 7.3 / 18.3 / 20.3 | 21 |
| camera path: warp | 4.6 / 9.7 / 9.8 | 21 |
| reader: cards | 8.4 / 122.7 / 134.7 | 21 |
| reader: layout | 717.7 / 5490.8 / 5711.2 | 21 |
| reader: ocr | 1787.8 / 3338.9 / 3939.5 | 21 |
| read (whole, confirmations included) | 3271.7 / 7667.4 / 8092.7 | 21 |
| end to end (acquire + read) | 4320.9 / 8497.3 / 8698.4 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7770.5 / 15106.0 / 15337.9.
Whole run (both reads of every picture, stability reads): CPU 184.5 s (8784 ms per picture), wall 105.1 s, peak memory of the process so far 786 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read 3, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read 3, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read 1, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read 0.0, true 1.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true '2'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_1.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 2', true '2'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_1.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read True, true False
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read 2.0, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308012; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 21 (16.67%) | 0 (0.00%) | 105 (83.33%) | - | - |
| stack | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| bet | 108 | 78 (72.22%) | 0 (0.00%) | 30 (27.78%) | - | - |
| in hand | 90 | 0 (0.00%) | 0 (0.00%) | 90 (100.00%) | - | - |
| position | 108 | 0 (0.00%) | 0 (0.00%) | 108 (100.00%) | - | - |
| hero rank | 12 | 2 (16.67%) | 0 (0.00%) | 10 (83.33%) | 1.00 | - |
| hero suit | 12 | 2 (16.67%) | 0 (0.00%) | 10 (83.33%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | - | - |
| **all fields** | 618 | 112 (18.12%) | 0 (0.00%) | 506 (81.88%) |  |  |
| button (the button seat's position, counted above) | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.354 / 6.889 / 6.946 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.170 / 0.244 / 0.244 |
| residual | 0.066 / 0.071 / 0.071 |
| sharpness | 72.858 / 180.422 / 224.218 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 493 worse, 0 better, 125 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 4 | 2 | 0 |
| hero suit | 4 | 0 | 0 | 0 | 4 | 2 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 493 | 0 | 0 | 0 | 8 | 4 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 515.0 / 1191.5 / 1258.6 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 50.1 / 111.3 / 113.9 | 21 |
| camera path: tone | 6.7 / 11.0 / 21.4 | 21 |
| camera path: warp | 3.3 / 11.4 / 12.2 | 21 |
| reader: cards | 4.8 / 27.2 / 134.2 | 21 |
| reader: layout | 379.6 / 780.4 / 948.5 | 21 |
| reader: ocr | 784.0 / 1318.3 / 2093.1 | 21 |
| read (whole, confirmations included) | 1168.5 / 1822.7 / 3004.5 | 21 |
| end to end (acquire + read) | 2003.8 / 2673.9 / 3595.0 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3125.8 / 4019.4 / 7480.2.
Whole run (both reads of every picture, stability reads): CPU 74.5 s (3547 ms per picture), wall 44.6 s, peak memory of the process so far 786 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '2'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '2'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true '2'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess T', true '6'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 2.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 2.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308012; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| stack | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| bet | 108 | 78 (72.22%) | 0 (0.00%) | 30 (27.78%) | - | - |
| in hand | 90 | 0 (0.00%) | 0 (0.00%) | 90 (100.00%) | - | - |
| position | 108 | 0 (0.00%) | 0 (0.00%) | 108 (100.00%) | - | - |
| hero rank | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero suit | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| acting seat | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | - | - |
| **all fields** | 618 | 87 (14.08%) | 0 (0.00%) | 531 (85.92%) |  |  |
| button (the button seat's position, counted above) | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Pictures refused by the channel: 21/21 (blurred 21). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.354 / 6.889 / 6.946 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.170 / 0.244 / 0.244 |
| residual | 0.066 / 0.071 / 0.071 |
| sharpness | 72.858 / 180.422 / 224.218 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| hero suit | 12 | 6 (50.00%) | 0 (0.00%) | 6 (50.00%) | 1.00 | - |
| board count | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 618 | 605 (97.90%) | 0 (0.00%) | 13 (2.10%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/21 (80.95%)

Paired, field by field against the read as drawn: 518 worse, 0 better, 100 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 518 | 0 | 0 | 0 | 12 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 520.5 / 1243.0 / 1572.8 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 54.6 / 108.8 / 124.9 | 21 |
| camera path: tone | 6.7 / 16.2 / 22.0 | 21 |
| camera path: warp | 3.2 / 11.1 / 11.3 | 21 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 605.1 / 1220.5 / 1221.5.
Whole run (both reads of every picture, stability reads): CPU 15.2 s (725 ms per picture), wall 15.5 s, peak memory of the process so far 786 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1260 | 916 (72.70%) | 0 (0.00%) | 344 (27.30%) | - | - |
| stack | 1260 | 818 (64.92%) | 6 (0.48%) | 436 (34.60%) | 0.92 | 0.85 |
| bet | 1080 | 961 (88.98%) | 31 (2.87%) | 88 (8.15%) | 0.78 | 0.77 |
| in hand | 900 | 583 (64.78%) | 39 (4.33%) | 278 (30.89%) | 0.78 | 0.75 |
| position | 1080 | 650 (60.19%) | 32 (2.96%) | 398 (36.85%) | 0.83 | 0.83 |
| hero rank | 120 | 50 (41.67%) | 0 (0.00%) | 70 (58.33%) | 1.00 | - |
| hero suit | 120 | 50 (41.67%) | 0 (0.00%) | 70 (58.33%) | 1.00 | - |
| board count | 60 | 60 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 60 | 28 (46.67%) | 5 (8.33%) | 27 (45.00%) | 0.85 | 0.85 |
| acting seat | 161 | 81 (50.31%) | 21 (13.04%) | 59 (36.65%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.88 | - |
| hero to act | 60 | 52 (86.67%) | 2 (3.33%) | 6 (10.00%) | 0.92 | 0.74 |
| **all fields** | 6191 | 4273 (69.02%) | 136 (2.20%) | 1782 (28.78%) |  |  |
| button (the button seat's position, counted above) | 180 | 117 (65.00%) | 0 (0.00%) | 63 (35.00%) |  |  |

Complete game states (every field correct): 54/210 (25.71%)
