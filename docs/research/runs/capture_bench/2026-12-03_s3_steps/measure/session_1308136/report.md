# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: lvtext, ninemax, stock
- hands per layout: 1
- seed: 1308136
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308136; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 68 (94.44%) | 0 (0.00%) | 4 (5.56%) | 1.00 | - |
| hero suit | 72 | 68 (94.44%) | 0 (0.00%) | 4 (5.56%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 38 | 32 (84.21%) | 2 (5.26%) | 4 (10.53%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1613 | 1575 (97.64%) | 2 (0.12%) | 36 (2.23%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 25/42 (59.52%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 6 worse, 10 better, 1595 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| **all** | 0 | 0 | 0 | 0 | 0 | 32 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 626.3 / 1799.5 / 2350.2 | 42 |
| reader: cards | 113.9 / 678.3 / 688.2 | 42 |
| reader: layout | 557.0 / 1134.4 / 1233.4 | 42 |
| reader: ocr | 1910.2 / 3187.4 / 3327.2 | 42 |
| read (whole, confirmations included) | 2985.4 / 4013.4 / 4089.3 | 42 |
| end to end (acquire + read) | 3783.4 / 5320.2 / 6209.0 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5635.0 / 6832.2 / 7230.3.
Whole run (both reads of every picture, stability reads): CPU 445.5 s (10606 ms per picture), wall 278.4 s, peak memory of the process so far 757 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_2.png: read None, true 0
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_0.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_1.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_2.png: read 'guess K', true 'K'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess Q', true 'Q'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess s', true 's'

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308136; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 233 (99.57%) | 1 (0.43%) | 0 (0.00%) | 0.81 | 0.75 |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 35 (97.22%) | 1 (2.78%) | 0 (0.00%) | 0.86 | 0.85 |
| acting seat | 38 | 32 (84.21%) | 2 (5.26%) | 4 (10.53%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1613 | 1569 (97.27%) | 4 (0.25%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 26/42 (61.90%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.076 / 1.116 / 1.119 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.198 / 0.259 / 0.262 |
| residual | 0.071 / 0.076 / 0.076 |
| sharpness | 381.823 / 594.739 / 686.190 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 2 worse, 0 better, 1609 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| **all** | 2 | 0 | 0 | 0 | 0 | 36 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 598.0 / 1277.0 / 1729.1 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 60.3 / 144.6 / 151.5 | 42 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 42 |
| camera path: warp | 3.2 / 10.8 / 12.2 | 42 |
| reader: cards | 85.2 / 350.3 / 610.4 | 42 |
| reader: layout | 455.0 / 949.3 / 965.5 | 42 |
| reader: ocr | 1610.0 / 2124.9 / 2475.9 | 42 |
| read (whole, confirmations included) | 2168.5 / 3125.5 / 3374.7 | 42 |
| end to end (acquire + read) | 3009.3 / 4169.0 / 4290.8 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5113.0 / 6531.6 / 7903.3.
Whole run (both reads of every picture, stability reads): CPU 222.6 s (5301 ms per picture), wall 130.0 s, peak memory of the process so far 757 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_2.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_0.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_1.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_2.png: read 'guess K', true 'K'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read 8.0, true 10.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308136; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 249 (98.81%) | 0 (0.00%) | 3 (1.19%) | - | - |
| stack | 252 | 249 (98.81%) | 0 (0.00%) | 3 (1.19%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 188 (96.41%) | 0 (0.00%) | 7 (3.59%) | 0.77 | - |
| position | 234 | 224 (95.73%) | 2 (0.85%) | 8 (3.42%) | 0.83 | 0.83 |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 59 (81.94%) | 0 (0.00%) | 13 (18.06%) | 1.00 | - |
| board suit | 72 | 59 (81.94%) | 0 (0.00%) | 13 (18.06%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 38 | 32 (84.21%) | 2 (5.26%) | 4 (10.53%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1613 | 1546 (95.85%) | 4 (0.25%) | 63 (3.91%) |  |  |
| button (the button seat's position, counted above) | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) |  |  |

Complete game states (every field correct): 23/42 (54.76%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.134 / 1.190 / 1.197 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.198 / 0.259 / 0.262 |
| residual | 0.071 / 0.076 / 0.076 |
| sharpness | 478.649 / 609.285 / 684.214 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 25 worse, 0 better, 1586 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| **all** | 23 | 0 | 0 | 0 | 0 | 38 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 565.2 / 1189.5 / 1271.3 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 58.3 / 125.4 / 149.4 | 42 |
| camera path: tone | 6.0 / 14.6 / 16.3 | 42 |
| camera path: warp | 3.0 / 7.7 / 10.9 | 42 |
| reader: cards | 96.9 / 310.8 / 509.7 | 42 |
| reader: layout | 534.0 / 1124.8 / 1171.5 | 42 |
| reader: ocr | 1590.1 / 2401.3 / 2685.6 | 42 |
| read (whole, confirmations included) | 2449.5 / 3092.7 / 3566.5 | 42 |
| end to end (acquire + read) | 3041.4 / 3900.1 / 4156.4 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5208.1 / 6410.9 / 7434.1.
Whole run (both reads of every picture, stability reads): CPU 225.9 s (5378 ms per picture), wall 131.7 s, peak memory of the process so far 757 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_2.png: read None, true 0
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_0.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_1.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_2.png: read 'guess K', true 'K'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'UTG'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 208.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308136; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 249 (98.81%) | 0 (0.00%) | 3 (1.19%) | - | - |
| stack | 252 | 249 (98.81%) | 0 (0.00%) | 3 (1.19%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 188 (96.41%) | 0 (0.00%) | 7 (3.59%) | 0.77 | - |
| position | 234 | 224 (95.73%) | 2 (0.85%) | 8 (3.42%) | 0.83 | 0.83 |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 59 (81.94%) | 0 (0.00%) | 13 (18.06%) | 1.00 | - |
| board suit | 72 | 59 (81.94%) | 0 (0.00%) | 13 (18.06%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 38 | 32 (84.21%) | 2 (5.26%) | 4 (10.53%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1613 | 1546 (95.85%) | 4 (0.25%) | 63 (3.91%) |  |  |
| button (the button seat's position, counted above) | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) |  |  |

Complete game states (every field correct): 23/42 (54.76%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.134 / 1.190 / 1.197 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.198 / 0.259 / 0.262 |
| residual | 0.071 / 0.076 / 0.076 |
| sharpness | 478.649 / 609.285 / 684.214 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 25 worse, 0 better, 1586 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| **all** | 23 | 0 | 0 | 0 | 0 | 38 | 6 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 560.8 / 1501.3 / 1925.2 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 61.1 / 128.0 / 131.4 | 42 |
| camera path: tone | 5.8 / 12.1 / 19.5 | 42 |
| camera path: warp | 3.1 / 8.2 / 10.6 | 42 |
| reader: cards | 93.5 / 418.2 / 697.1 | 42 |
| reader: layout | 518.3 / 903.6 / 1096.0 | 42 |
| reader: ocr | 1280.6 / 2162.6 / 2583.1 | 42 |
| read (whole, confirmations included) | 2042.4 / 2996.1 / 3454.9 | 42 |
| end to end (acquire + read) | 2804.0 / 3962.1 / 4027.5 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4921.3 / 6369.0 / 7270.8.
Whole run (both reads of every picture, stability reads): CPU 221.5 s (5273 ms per picture), wall 123.8 s, peak memory of the process so far 773 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_2.png: read None, true 0
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_0.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_1.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_2.png: read 'guess K', true 'K'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'UTG'
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 208.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308136; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 221 (87.70%) | 0 (0.00%) | 31 (12.30%) | - | - |
| stack | 252 | 189 (75.00%) | 3 (1.19%) | 60 (23.81%) | 0.92 | 0.90 |
| bet | 234 | 211 (90.17%) | 7 (2.99%) | 16 (6.84%) | 0.80 | 0.75 |
| in hand | 195 | 48 (24.62%) | 14 (7.18%) | 133 (68.21%) | 0.76 | 0.75 |
| position | 234 | 167 (71.37%) | 34 (14.53%) | 33 (14.10%) | 0.83 | 0.83 |
| hero rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| hero suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board rank | 72 | 59 (81.94%) | 0 (0.00%) | 13 (18.06%) | 1.00 | - |
| board suit | 72 | 59 (81.94%) | 0 (0.00%) | 13 (18.06%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 14 (38.89%) | 3 (8.33%) | 19 (52.78%) | 0.87 | 0.85 |
| acting seat | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 1611 | 1199 (74.43%) | 61 (3.79%) | 351 (21.79%) |  |  |
| button (the button seat's position, counted above) | 39 | 37 (94.87%) | 2 (5.13%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 5/42 (11.90%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 372 worse, 0 better, 1239 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 63 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 147 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 13 | 0 |
| pot | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 358 | 0 | 0 | 0 | 0 | 50 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 564.5 / 1347.5 / 1510.9 | 42 |
| reader: cards | 84.8 / 179.9 / 332.5 | 42 |
| reader: layout | 259.2 / 435.5 / 455.9 | 42 |
| reader: ocr | 962.9 / 1865.6 / 2480.3 | 42 |
| read (whole, confirmations included) | 1457.2 / 2227.4 / 2873.9 | 42 |
| end to end (acquire + read) | 2036.6 / 3013.3 / 3992.4 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4856.9 / 7768.3 / 8682.4.
Whole run (both reads of every picture, stability reads): CPU 218.5 s (5203 ms per picture), wall 91.1 s, peak memory of the process so far 773 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 2.0
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess K', true 'K'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read 'SB', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read 'BB', true 'HJ'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read 1.0, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308136; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 227 (90.08%) | 0 (0.00%) | 25 (9.92%) | - | - |
| stack | 252 | 195 (77.38%) | 4 (1.59%) | 53 (21.03%) | 0.92 | 0.91 |
| bet | 234 | 222 (94.87%) | 4 (1.71%) | 8 (3.42%) | 0.80 | 0.74 |
| in hand | 195 | 52 (26.67%) | 14 (7.18%) | 129 (66.15%) | 0.76 | 0.75 |
| position | 234 | 165 (70.51%) | 26 (11.11%) | 43 (18.38%) | 0.83 | 0.83 |
| hero rank | 72 | 61 (84.72%) | 0 (0.00%) | 11 (15.28%) | 1.00 | - |
| hero suit | 72 | 61 (84.72%) | 0 (0.00%) | 11 (15.28%) | 1.00 | - |
| board rank | 72 | 58 (80.56%) | 0 (0.00%) | 14 (19.44%) | 1.00 | - |
| board suit | 72 | 58 (80.56%) | 0 (0.00%) | 14 (19.44%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 21 (58.33%) | 2 (5.56%) | 13 (36.11%) | 0.87 | 0.85 |
| acting seat | 36 | 27 (75.00%) | 2 (5.56%) | 7 (19.44%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1611 | 1231 (76.41%) | 52 (3.23%) | 328 (20.36%) |  |  |
| button (the button seat's position, counted above) | 39 | 35 (89.74%) | 0 (0.00%) | 4 (10.26%) |  |  |

Complete game states (every field correct): 4/42 (9.52%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.495 / 1.761 / 1.770 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.233 / 0.290 / 0.297 |
| residual | 0.177 / 0.180 / 0.180 |
| sharpness | 148.914 / 283.454 / 326.982 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 341 worse, 0 better, 1270 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 57 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 143 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 69 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 4 |
| **all** | 326 | 0 | 0 | 0 | 0 | 50 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 619.4 / 1205.8 / 1422.2 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 73.1 / 94.9 / 100.9 | 42 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 42 |
| camera path: warp | 3.4 / 5.7 / 9.9 | 42 |
| reader: cards | 37.4 / 132.8 / 172.8 | 42 |
| reader: layout | 334.7 / 513.0 / 519.3 | 42 |
| reader: ocr | 744.7 / 1379.7 / 1510.0 | 42 |
| read (whole, confirmations included) | 1095.1 / 2009.4 / 2069.3 | 42 |
| end to end (acquire + read) | 1817.0 / 2562.5 / 2675.9 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4520.2 / 7337.8 / 7616.5.
Whole run (both reads of every picture, stability reads): CPU 207.8 s (4947 ms per picture), wall 84.3 s, peak memory of the process so far 860 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_2.png: read 4, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 2.0
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess K', true 'K'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 8', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read 8.0, true 10.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308136; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 253 | 121 (47.83%) | 1 (0.40%) | 131 (51.78%) | - | - |
| stack | 252 | 83 (32.94%) | 1 (0.40%) | 168 (66.67%) | 0.92 | 0.92 |
| bet | 234 | 209 (89.32%) | 3 (1.28%) | 22 (9.40%) | 0.78 | 0.75 |
| in hand | 195 | 30 (15.38%) | 6 (3.08%) | 159 (81.54%) | 0.78 | 0.75 |
| position | 234 | 30 (12.82%) | 16 (6.84%) | 188 (80.34%) | 0.83 | 0.83 |
| hero rank | 72 | 64 (88.89%) | 0 (0.00%) | 8 (11.11%) | 1.00 | - |
| hero suit | 72 | 64 (88.89%) | 0 (0.00%) | 8 (11.11%) | 1.00 | - |
| board rank | 72 | 58 (80.56%) | 0 (0.00%) | 14 (19.44%) | 1.00 | - |
| board suit | 72 | 58 (80.56%) | 0 (0.00%) | 14 (19.44%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 1 (2.78%) | 7 (19.44%) | 28 (77.78%) | 0.90 | 0.85 |
| acting seat | 36 | 19 (52.78%) | 0 (0.00%) | 17 (47.22%) | - | - |
| to call | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 0.86 | - |
| hero to act | 36 | 34 (94.44%) | 0 (0.00%) | 2 (5.56%) | 0.92 | - |
| **all fields** | 1612 | 815 (50.56%) | 34 (2.11%) | 763 (47.33%) |  |  |
| button (the button seat's position, counted above) | 39 | 8 (20.51%) | 2 (5.13%) | 29 (74.36%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.563 / 1.823 / 1.915 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.233 / 0.290 / 0.297 |
| residual | 0.177 / 0.180 / 0.180 |
| sharpness | 396.674 / 452.059 / 504.509 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 758 worse, 2 better, 851 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 131 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 169 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 165 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 204 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| pot | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 13 | 0 | 0 | 0 | 0 | 0 | 4 |
| to call | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 748 | 1 | 0 | 0 | 0 | 44 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 630.3 / 1193.7 / 1437.9 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 81.2 / 96.0 / 104.1 | 42 |
| camera path: tone | 5.8 / 6.7 / 7.1 | 42 |
| camera path: warp | 3.4 / 6.4 / 12.3 | 42 |
| reader: cards | 31.3 / 109.7 / 121.5 | 42 |
| reader: layout | 897.0 / 4915.1 / 5509.0 | 42 |
| reader: ocr | 705.0 / 1215.6 / 1593.2 | 42 |
| read (whole, confirmations included) | 1918.7 / 5711.6 / 6210.1 | 42 |
| end to end (acquire + read) | 2705.4 / 6350.8 / 6859.0 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6524.6 / 19548.7 / 21428.3.
Whole run (both reads of every picture, stability reads): CPU 415.3 s (9889 ms per picture), wall 154.1 s, peak memory of the process so far 908 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess K', true 'K'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true '8'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard_tone/hero_to_act_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read 'Rhea', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 0.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_2.png: read None, true 14.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308136; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 253 | 121 (47.83%) | 1 (0.40%) | 131 (51.78%) | - | - |
| stack | 252 | 83 (32.94%) | 1 (0.40%) | 168 (66.67%) | 0.92 | 0.92 |
| bet | 234 | 209 (89.32%) | 3 (1.28%) | 22 (9.40%) | 0.78 | 0.75 |
| in hand | 195 | 30 (15.38%) | 6 (3.08%) | 159 (81.54%) | 0.78 | 0.75 |
| position | 234 | 30 (12.82%) | 16 (6.84%) | 188 (80.34%) | 0.83 | 0.83 |
| hero rank | 72 | 64 (88.89%) | 0 (0.00%) | 8 (11.11%) | 1.00 | - |
| hero suit | 72 | 64 (88.89%) | 0 (0.00%) | 8 (11.11%) | 1.00 | - |
| board rank | 72 | 58 (80.56%) | 0 (0.00%) | 14 (19.44%) | 1.00 | - |
| board suit | 72 | 58 (80.56%) | 0 (0.00%) | 14 (19.44%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 1 (2.78%) | 7 (19.44%) | 28 (77.78%) | 0.90 | 0.85 |
| acting seat | 36 | 19 (52.78%) | 0 (0.00%) | 17 (47.22%) | - | - |
| to call | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 0.86 | - |
| hero to act | 36 | 34 (94.44%) | 0 (0.00%) | 2 (5.56%) | 0.92 | - |
| **all fields** | 1612 | 815 (50.56%) | 34 (2.11%) | 763 (47.33%) |  |  |
| button (the button seat's position, counted above) | 39 | 8 (20.51%) | 2 (5.13%) | 29 (74.36%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.563 / 1.823 / 1.915 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.233 / 0.290 / 0.297 |
| residual | 0.177 / 0.180 / 0.180 |
| sharpness | 396.674 / 452.059 / 504.509 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 758 worse, 2 better, 851 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 131 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 169 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 25 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 165 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 204 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| pot | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 13 | 0 | 0 | 0 | 0 | 0 | 4 |
| to call | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 748 | 1 | 0 | 0 | 0 | 44 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 609.0 / 1215.1 / 1291.4 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 79.1 / 95.7 / 100.9 | 42 |
| camera path: tone | 5.5 / 6.4 / 8.3 | 42 |
| camera path: warp | 3.0 / 6.4 / 11.3 | 42 |
| reader: cards | 33.6 / 100.6 / 130.9 | 42 |
| reader: layout | 815.9 / 4877.3 / 5511.3 | 42 |
| reader: ocr | 669.1 / 1035.8 / 1316.1 | 42 |
| read (whole, confirmations included) | 1788.0 / 5596.9 / 6157.0 | 42 |
| end to end (acquire + read) | 2511.4 / 6198.4 / 6753.3 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6122.2 / 19051.3 / 21032.8.
Whole run (both reads of every picture, stability reads): CPU 398.2 s (9480 ms per picture), wall 148.0 s, peak memory of the process so far 1089 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 3
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_2.png: read None, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess 4', true '4'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess K', true 'K'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true '8'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess Q', true 'Q'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 8', true '8'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_phone-hard/hero_to_act_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read 'Rhea', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 0.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_phone-hard/to_call_capture_2.png: read None, true 14.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308136; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 53 (21.03%) | 0 (0.00%) | 199 (78.97%) | - | - |
| stack | 252 | 12 (4.76%) | 2 (0.79%) | 238 (94.44%) | 0.92 | 0.92 |
| bet | 234 | 194 (82.91%) | 1 (0.43%) | 39 (16.67%) | 0.75 | 0.85 |
| in hand | 195 | 4 (2.05%) | 0 (0.00%) | 191 (97.95%) | 0.78 | - |
| position | 234 | 7 (2.99%) | 2 (0.85%) | 225 (96.15%) | 0.83 | 0.83 |
| hero rank | 72 | 14 (19.44%) | 0 (0.00%) | 58 (80.56%) | 1.00 | - |
| hero suit | 72 | 14 (19.44%) | 0 (0.00%) | 58 (80.56%) | 1.00 | - |
| board rank | 72 | 18 (25.00%) | 0 (0.00%) | 54 (75.00%) | 1.00 | - |
| board suit | 72 | 18 (25.00%) | 0 (0.00%) | 54 (75.00%) | 1.00 | - |
| board count | 36 | 18 (50.00%) | 18 (50.00%) | 0 (0.00%) | - | - |
| pot | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 12 | 3 (25.00%) | 0 (0.00%) | 9 (75.00%) | 0.81 | - |
| hero to act | 36 | 27 (75.00%) | 0 (0.00%) | 9 (25.00%) | 0.81 | - |
| **all fields** | 1611 | 382 (23.71%) | 23 (1.43%) | 1206 (74.86%) |  |  |
| button (the button seat's position, counted above) | 39 | 3 (7.69%) | 0 (0.00%) | 36 (92.31%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.410 / 7.619 / 7.882 |
| glare | 0.000 / 0.859 / 0.879 |
| exposure | 0.205 / 0.851 / 0.865 |
| residual | 0.068 / 0.072 / 0.072 |
| sharpness | 134.394 / 258.694 / 292.505 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 1189 worse, 0 better, 422 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 199 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 240 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 40 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 191 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 227 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 48 | 0 | 0 | 0 | 4 | 6 | 0 |
| hero suit | 48 | 0 | 0 | 0 | 4 | 6 | 0 |
| board rank | 33 | 0 | 0 | 0 | 12 | 9 | 0 |
| board suit | 33 | 0 | 0 | 0 | 12 | 9 | 0 |
| board count | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 32 | 0 | 0 | 0 | 0 | 0 | 4 |
| to call | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1163 | 0 | 0 | 0 | 32 | 30 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 540.3 / 1039.1 / 1186.0 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 54.9 / 78.3 / 83.9 | 42 |
| camera path: tone | 5.5 / 7.1 / 7.4 | 42 |
| camera path: warp | 2.5 / 5.7 / 6.9 | 42 |
| reader: cards | 8.7 / 58.8 / 108.7 | 42 |
| reader: layout | 365.5 / 514.3 / 521.5 | 42 |
| reader: ocr | 418.9 / 871.6 / 1567.7 | 42 |
| read (whole, confirmations included) | 813.1 / 1754.4 / 2041.7 | 42 |
| end to end (acquire + read) | 1376.1 / 2316.0 / 2601.0 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3084.9 / 5804.0 / 7589.6.
Whole run (both reads of every picture, stability reads): CPU 150.4 s (3581 ms per picture), wall 67.6 s, peak memory of the process so far 1089 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_2.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- board count | capture: examples/camera_bad_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_2.png: read 3, true 4
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true '4'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true '4'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true 'K'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_0.png: read None, true '4'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_1.png: read None, true '4'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_2.png: read None, true 'K'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_0.png: read 'guess T', true '4'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_1.png: read 'guess J', true '4'
- board rank | not learned yet: examples/camera_bad_tone/board_rank_not_2.png: read 'guess T', true 'K'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 'c'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 'd'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 'h'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_0.png: read None, true 'c'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_1.png: read None, true 'd'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_2.png: read None, true 'h'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_0.png: read 'guess s', true 'c'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_1.png: read 'guess d', true 'd'
- board suit | not learned yet: examples/camera_bad_tone/board_suit_not_2.png: read 'guess s', true 'h'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '8'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'Q'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '8'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'Q'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'Q'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '8'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true '8'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true '8'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess J', true '8'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess d', true 'd'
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
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 6.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 0.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 14.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308136; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| stack | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| bet | 234 | 195 (83.33%) | 0 (0.00%) | 39 (16.67%) | - | - |
| in hand | 195 | 0 (0.00%) | 0 (0.00%) | 195 (100.00%) | - | - |
| position | 234 | 0 (0.00%) | 0 (0.00%) | 234 (100.00%) | - | - |
| hero rank | 72 | 0 (0.00%) | 0 (0.00%) | 72 (100.00%) | - | - |
| hero suit | 72 | 0 (0.00%) | 0 (0.00%) | 72 (100.00%) | - | - |
| board rank | 72 | 0 (0.00%) | 0 (0.00%) | 72 (100.00%) | - | - |
| board suit | 72 | 0 (0.00%) | 0 (0.00%) | 72 (100.00%) | - | - |
| board count | 36 | 18 (50.00%) | 0 (0.00%) | 18 (50.00%) | - | - |
| pot | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| hero to act | 36 | 24 (66.67%) | 0 (0.00%) | 12 (33.33%) | - | - |
| **all fields** | 1611 | 237 (14.71%) | 0 (0.00%) | 1374 (85.29%) |  |  |
| button (the button seat's position, counted above) | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Pictures refused by the channel: 42/42 (blurred 36, glare 6, too bright 3). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 5.410 / 7.619 / 7.882 |
| glare | 0.000 / 0.859 / 0.879 |
| exposure | 0.205 / 0.851 / 0.865 |
| residual | 0.068 / 0.072 / 0.072 |
| sharpness | 134.394 / 258.694 / 292.505 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.81 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| hero suit | 72 | 66 (91.67%) | 0 (0.00%) | 6 (8.33%) | 1.00 | - |
| board rank | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board suit | 72 | 60 (83.33%) | 0 (0.00%) | 12 (16.67%) | 1.00 | - |
| board count | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| acting seat | 36 | 32 (88.89%) | 0 (0.00%) | 4 (11.11%) | - | - |
| to call | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 36 | 36 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1611 | 1571 (97.52%) | 0 (0.00%) | 40 (2.48%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 29/42 (69.05%)

Paired, field by field against the read as drawn: 1334 worse, 0 better, 277 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 195 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 66 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 66 | 0 | 0 | 0 | 6 | 0 | 0 |
| board rank | 60 | 0 | 0 | 0 | 12 | 0 | 0 |
| board suit | 60 | 0 | 0 | 0 | 12 | 0 | 0 |
| board count | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 32 | 0 | 0 | 0 | 0 | 0 | 4 |
| to call | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1334 | 0 | 0 | 0 | 36 | 0 | 4 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 535.2 / 1050.1 / 1147.1 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 55.9 / 82.1 / 83.9 | 42 |
| camera path: tone | 5.6 / 6.7 / 6.8 | 42 |
| camera path: warp | 2.5 / 3.5 / 14.2 | 42 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 657.7 / 1262.5 / 1347.5.
Whole run (both reads of every picture, stability reads): CPU 30.8 s (733 ms per picture), wall 25.7 s, peak memory of the process so far 1089 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2522 | 1745 (69.19%) | 2 (0.08%) | 775 (30.73%) | - | - |
| stack | 2520 | 1564 (62.06%) | 11 (0.44%) | 945 (37.50%) | 0.92 | 0.91 |
| bet | 2340 | 2175 (92.95%) | 19 (0.81%) | 146 (6.24%) | 0.80 | 0.75 |
| in hand | 1950 | 930 (47.69%) | 40 (2.05%) | 980 (50.26%) | 0.77 | 0.75 |
| position | 2340 | 1315 (56.20%) | 98 (4.19%) | 927 (39.62%) | 0.83 | 0.83 |
| hero rank | 720 | 529 (73.47%) | 0 (0.00%) | 191 (26.53%) | 1.00 | - |
| hero suit | 720 | 529 (73.47%) | 0 (0.00%) | 191 (26.53%) | 1.00 | - |
| board rank | 720 | 489 (67.92%) | 0 (0.00%) | 231 (32.08%) | 1.00 | - |
| board suit | 720 | 489 (67.92%) | 0 (0.00%) | 231 (32.08%) | 1.00 | - |
| board count | 360 | 324 (90.00%) | 18 (5.00%) | 18 (5.00%) | - | - |
| pot | 360 | 180 (50.00%) | 20 (5.56%) | 160 (44.44%) | 0.86 | 0.85 |
| acting seat | 368 | 220 (59.78%) | 10 (2.72%) | 138 (37.50%) | - | - |
| to call | 120 | 91 (75.83%) | 0 (0.00%) | 29 (24.17%) | 0.85 | - |
| hero to act | 360 | 335 (93.06%) | 0 (0.00%) | 25 (6.94%) | 0.91 | - |
| **all fields** | 16120 | 10915 (67.71%) | 218 (1.35%) | 4987 (30.94%) |  |  |
| button (the button seat's position, counted above) | 390 | 245 (62.82%) | 6 (1.54%) | 139 (35.64%) |  |  |

Complete game states (every field correct): 106/420 (25.24%)
