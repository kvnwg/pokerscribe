# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: ninemax, stock, lvtext
- hands per layout: 1
- seed: 1308128
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308128; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 142 (98.61%) | 2 (1.39%) | 0 (0.00%) | 0.80 | 0.79 |
| in hand | 120 | 104 (86.67%) | 1 (0.83%) | 15 (12.50%) | 0.78 | 0.75 |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 44 (91.67%) | 0 (0.00%) | 4 (8.33%) | 1.00 | - |
| hero suit | 48 | 44 (91.67%) | 0 (0.00%) | 4 (8.33%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 0.85 | - |
| acting seat | 22 | 20 (90.91%) | 1 (4.55%) | 1 (4.55%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 922 | 889 (96.42%) | 4 (0.43%) | 29 (3.15%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 17/27 (62.96%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 5 worse, 4 better, 912 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 5 | 0 | 0 | 0 | 0 | 8 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 820.5 / 1926.7 / 2263.5 | 27 |
| reader: cards | 108.3 / 751.0 / 919.6 | 27 |
| reader: layout | 705.4 / 1237.6 / 1434.0 | 27 |
| reader: ocr | 2190.6 / 3049.9 / 3812.6 | 27 |
| read (whole, confirmations included) | 3064.0 / 4894.8 / 5356.1 | 27 |
| end to end (acquire + read) | 4003.6 / 6322.5 / 6476.4 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5067.9 / 7008.7 / 7314.0.
Whole run (both reads of every picture, stability reads): CPU 259.2 s (9598 ms per picture), wall 183.9 s, peak memory of the process so far 728 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 92.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308128; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 140 (97.22%) | 4 (2.78%) | 0 (0.00%) | 0.80 | 0.77 |
| in hand | 120 | 104 (86.67%) | 1 (0.83%) | 15 (12.50%) | 0.78 | 0.75 |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| hero suit | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 17 (70.83%) | 1 (4.17%) | 6 (25.00%) | 0.85 | 0.85 |
| acting seat | 22 | 17 (77.27%) | 2 (9.09%) | 3 (13.64%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 922 | 874 (94.79%) | 8 (0.87%) | 40 (4.34%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 12/27 (44.44%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.127 / 1.259 / 1.291 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.189 / 0.254 / 0.254 |
| residual | 0.063 / 0.065 / 0.065 |
| sharpness | 298.490 / 511.438 / 529.078 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 17 worse, 0 better, 904 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 12 | 0 | 0 | 0 | 0 | 16 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 952.4 / 2291.7 / 3059.5 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.4 | 27 |
| camera path: quality | 75.8 / 192.0 / 226.0 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 7.8 / 17.1 / 17.6 | 27 |
| reader: cards | 83.3 / 145.9 / 616.6 | 27 |
| reader: layout | 674.3 / 1622.8 / 1980.5 | 27 |
| reader: ocr | 2225.7 / 4570.1 / 6384.1 | 27 |
| read (whole, confirmations included) | 3079.5 / 5985.1 / 7961.7 | 27 |
| end to end (acquire + read) | 4301.7 / 7644.8 / 9722.6 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5022.5 / 9014.1 / 12312.7.
Whole run (both reads of every picture, stability reads): CPU 158.9 s (5884 ms per picture), wall 130.1 s, peak memory of the process so far 761 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read 3, true 0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 92.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308128; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 161 (99.38%) | 0 (0.00%) | 1 (0.62%) | 0.92 | - |
| bet | 144 | 140 (97.22%) | 4 (2.78%) | 0 (0.00%) | 0.80 | 0.79 |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| hero suit | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 0.85 | - |
| acting seat | 22 | 17 (77.27%) | 2 (9.09%) | 3 (13.64%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 922 | 874 (94.79%) | 6 (0.65%) | 42 (4.56%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 14/27 (51.85%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.186 / 1.321 / 1.351 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.189 / 0.254 / 0.254 |
| residual | 0.063 / 0.065 / 0.065 |
| sharpness | 367.894 / 507.112 / 521.387 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 17 worse, 0 better, 904 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 12 | 0 | 0 | 0 | 0 | 16 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 943.9 / 2463.2 / 2739.0 | 27 |
| camera path: capture | 0.0 / 0.0 / 6.0 | 27 |
| camera path: quality | 78.9 / 209.3 / 256.3 | 27 |
| camera path: tone | 8.3 / 21.7 / 25.4 | 27 |
| camera path: warp | 6.2 / 16.8 / 20.3 | 27 |
| reader: cards | 70.9 / 174.7 / 663.8 | 27 |
| reader: layout | 948.3 / 1574.9 / 1698.6 | 27 |
| reader: ocr | 2698.2 / 4813.3 / 5105.2 | 27 |
| read (whole, confirmations included) | 3348.3 / 6199.6 / 6528.0 | 27 |
| end to end (acquire + read) | 4859.3 / 6957.1 / 7778.8 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5810.7 / 9673.4 / 10905.5.
Whole run (both reads of every picture, stability reads): CPU 171.8 s (6362 ms per picture), wall 139.6 s, peak memory of the process so far 761 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read 3, true 0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 92.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 198.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308128; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 161 (99.38%) | 0 (0.00%) | 1 (0.62%) | 0.92 | - |
| bet | 144 | 140 (97.22%) | 4 (2.78%) | 0 (0.00%) | 0.80 | 0.79 |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| hero suit | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 17 (70.83%) | 0 (0.00%) | 7 (29.17%) | 0.85 | - |
| acting seat | 22 | 17 (77.27%) | 2 (9.09%) | 3 (13.64%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 922 | 874 (94.79%) | 6 (0.65%) | 42 (4.56%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 14/27 (51.85%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.186 / 1.321 / 1.351 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.189 / 0.254 / 0.254 |
| residual | 0.063 / 0.065 / 0.065 |
| sharpness | 367.894 / 507.112 / 521.387 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 17 worse, 0 better, 904 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 12 | 0 | 0 | 0 | 0 | 16 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 733.6 / 3075.0 / 3123.9 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 78.0 / 248.3 / 283.3 | 27 |
| camera path: tone | 7.8 / 25.5 / 32.4 | 27 |
| camera path: warp | 6.3 / 16.2 / 20.1 | 27 |
| reader: cards | 86.5 / 148.0 / 373.9 | 27 |
| reader: layout | 679.9 / 1398.3 / 1564.2 | 27 |
| reader: ocr | 1926.7 / 4674.7 / 5620.6 | 27 |
| read (whole, confirmations included) | 3032.6 / 6315.8 / 6543.3 | 27 |
| end to end (acquire + read) | 3733.4 / 7348.4 / 7762.6 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5374.3 / 9474.4 / 10836.3.
Whole run (both reads of every picture, stability reads): CPU 160.9 s (5960 ms per picture), wall 123.0 s, peak memory of the process so far 793 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read 3, true 0
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 92.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 92.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 10.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 198.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308128; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 152 (93.83%) | 0 (0.00%) | 10 (6.17%) | - | - |
| stack | 162 | 118 (72.84%) | 6 (3.70%) | 38 (23.46%) | 0.92 | 0.85 |
| bet | 144 | 105 (72.92%) | 27 (18.75%) | 12 (8.33%) | 0.78 | 0.78 |
| in hand | 120 | 83 (69.17%) | 11 (9.17%) | 26 (21.67%) | 0.78 | 0.75 |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 48 | 34 (70.83%) | 0 (0.00%) | 14 (29.17%) | 1.00 | - |
| hero suit | 48 | 34 (70.83%) | 0 (0.00%) | 14 (29.17%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 5 (20.83%) | 7 (29.17%) | 12 (50.00%) | 0.85 | 0.85 |
| acting seat | 22 | 18 (81.82%) | 1 (4.55%) | 3 (13.64%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 922 | 597 (64.75%) | 52 (5.64%) | 273 (29.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 1/27 (3.70%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 293 worse, 0 better, 628 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 39 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 22 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 14 | 0 |
| pot | 16 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 277 | 0 | 0 | 0 | 0 | 28 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 809.4 / 1592.9 / 2126.0 | 27 |
| reader: cards | 374.7 / 594.6 / 750.1 | 27 |
| reader: layout | 445.0 / 882.4 / 958.6 | 27 |
| reader: ocr | 2563.8 / 5108.3 / 5336.2 | 27 |
| read (whole, confirmations included) | 3566.1 / 5964.7 / 6228.4 | 27 |
| end to end (acquire + read) | 4359.8 / 7092.9 / 7432.8 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5950.8 / 9553.3 / 11749.3.
Whole run (both reads of every picture, stability reads): CPU 183.9 s (6812 ms per picture), wall 131.1 s, peak memory of the process so far 793 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read 9.0, true 10.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read 5.0, true 10.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308128; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 163 | 153 (93.87%) | 1 (0.61%) | 9 (5.52%) | - | - |
| stack | 162 | 115 (70.99%) | 9 (5.56%) | 38 (23.46%) | 0.92 | 0.86 |
| bet | 144 | 120 (83.33%) | 16 (11.11%) | 8 (5.56%) | 0.79 | 0.78 |
| in hand | 120 | 95 (79.17%) | 5 (4.17%) | 20 (16.67%) | 0.78 | 0.75 |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 48 | 31 (64.58%) | 0 (0.00%) | 17 (35.42%) | 1.00 | - |
| hero suit | 48 | 31 (64.58%) | 0 (0.00%) | 17 (35.42%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 7 (29.17%) | 7 (29.17%) | 10 (41.67%) | 0.85 | 0.85 |
| acting seat | 22 | 19 (86.36%) | 1 (4.55%) | 2 (9.09%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 923 | 619 (67.06%) | 39 (4.23%) | 265 (28.71%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 2/27 (7.41%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.578 / 1.715 / 1.741 |
| glare | 0.000 / 0.106 / 0.118 |
| exposure | 0.257 / 0.324 / 0.330 |
| residual | 0.186 / 0.188 / 0.188 |
| sharpness | 126.515 / 253.990 / 258.807 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 271 worse, 0 better, 650 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 9 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 47 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 10 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 17 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 17 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 249 | 1 | 0 | 0 | 0 | 34 | 20 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1111.8 / 2059.3 / 2711.5 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 141.1 / 241.7 / 285.4 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 7.6 / 22.2 / 24.1 | 27 |
| reader: cards | 93.2 / 219.2 / 324.3 | 27 |
| reader: layout | 645.5 / 1362.7 / 1747.5 | 27 |
| reader: ocr | 2718.3 / 5283.8 / 5665.2 | 27 |
| read (whole, confirmations included) | 3638.7 / 6553.2 / 7121.4 | 27 |
| end to end (acquire + read) | 4744.2 / 7694.5 / 8243.3 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6068.9 / 10676.4 / 10932.5.
Whole run (both reads of every picture, stability reads): CPU 180.9 s (6698 ms per picture), wall 144.6 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 6', true '6'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read 3.0, true 5.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Quinn'
- seat | layout: examples/camera_phone-hard_geom/seat_layout_0.png: read 'Emptysaat', true None
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308128; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 124 (76.54%) | 0 (0.00%) | 38 (23.46%) | - | - |
| stack | 162 | 91 (56.17%) | 7 (4.32%) | 64 (39.51%) | 0.92 | 0.86 |
| bet | 144 | 100 (69.44%) | 21 (14.58%) | 23 (15.97%) | 0.78 | 0.77 |
| in hand | 120 | 66 (55.00%) | 5 (4.17%) | 49 (40.83%) | 0.78 | 0.75 |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 48 | 32 (66.67%) | 0 (0.00%) | 16 (33.33%) | 1.00 | - |
| hero suit | 48 | 32 (66.67%) | 0 (0.00%) | 16 (33.33%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 1 (4.17%) | 11 (45.83%) | 12 (50.00%) | 0.85 | 0.85 |
| acting seat | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 921 | 513 (55.70%) | 44 (4.78%) | 364 (39.52%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.785 / 1.968 / 1.994 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.257 / 0.324 / 0.330 |
| residual | 0.186 / 0.188 / 0.188 |
| sharpness | 263.557 / 316.433 / 321.313 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 377 worse, 0 better, 544 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 71 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 39 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 15 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 15 | 0 |
| pot | 20 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 357 | 0 | 0 | 0 | 2 | 30 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1002.7 / 1940.4 / 2333.1 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 112.7 / 253.4 / 296.9 | 27 |
| camera path: tone | 10.6 / 27.0 / 29.9 | 27 |
| camera path: warp | 7.6 / 11.4 / 12.4 | 27 |
| reader: cards | 91.5 / 715.5 / 792.8 | 27 |
| reader: layout | 1266.2 / 1923.7 / 2214.2 | 27 |
| reader: ocr | 2646.3 / 4463.2 / 4552.5 | 27 |
| read (whole, confirmations included) | 4267.3 / 5940.6 / 6280.5 | 27 |
| end to end (acquire + read) | 5341.0 / 7463.0 / 7764.7 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6343.5 / 9056.8 / 10492.1.
Whole run (both reads of every picture, stability reads): CPU 179.3 s (6642 ms per picture), wall 149.4 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read 0.0, true 2.0
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess A', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read 3.0, true 5.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308128; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 124 (76.54%) | 0 (0.00%) | 38 (23.46%) | - | - |
| stack | 162 | 91 (56.17%) | 7 (4.32%) | 64 (39.51%) | 0.92 | 0.86 |
| bet | 144 | 100 (69.44%) | 21 (14.58%) | 23 (15.97%) | 0.78 | 0.77 |
| in hand | 120 | 66 (55.00%) | 5 (4.17%) | 49 (40.83%) | 0.78 | 0.75 |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 48 | 32 (66.67%) | 0 (0.00%) | 16 (33.33%) | 1.00 | - |
| hero suit | 48 | 32 (66.67%) | 0 (0.00%) | 16 (33.33%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 1 (4.17%) | 11 (45.83%) | 12 (50.00%) | 0.85 | 0.85 |
| acting seat | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 921 | 513 (55.70%) | 44 (4.78%) | 364 (39.52%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.785 / 1.968 / 1.994 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.257 / 0.324 / 0.330 |
| residual | 0.186 / 0.188 / 0.188 |
| sharpness | 263.557 / 316.433 / 321.313 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 377 worse, 0 better, 544 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 71 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 44 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 39 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 15 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 15 | 0 |
| pot | 20 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 357 | 0 | 0 | 0 | 2 | 30 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 939.7 / 1970.8 / 2797.7 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 96.0 / 211.0 / 218.4 | 27 |
| camera path: tone | 8.3 / 18.4 / 21.8 | 27 |
| camera path: warp | 7.0 / 14.7 / 15.0 | 27 |
| reader: cards | 81.3 / 686.6 / 743.7 | 27 |
| reader: layout | 1155.1 / 2209.3 / 2265.2 | 27 |
| reader: ocr | 2670.7 / 4045.8 / 4483.1 | 27 |
| read (whole, confirmations included) | 4149.1 / 6293.5 / 6841.5 | 27 |
| end to end (acquire + read) | 5221.2 / 7370.7 / 7623.8 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6461.7 / 9942.4 / 10626.9.
Whole run (both reads of every picture, stability reads): CPU 185.0 s (6853 ms per picture), wall 146.3 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read 0.0, true 2.0
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess A', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read 3.0, true 5.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 199.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308128; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 56 (34.57%) | 0 (0.00%) | 106 (65.43%) | - | - |
| stack | 162 | 30 (18.52%) | 2 (1.23%) | 130 (80.25%) | 0.92 | 0.90 |
| bet | 144 | 77 (53.47%) | 0 (0.00%) | 67 (46.53%) | 0.77 | - |
| in hand | 120 | 5 (4.17%) | 3 (2.50%) | 112 (93.33%) | 0.78 | 0.75 |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 48 | 2 (4.17%) | 0 (0.00%) | 46 (95.83%) | 1.00 | - |
| hero suit | 48 | 2 (4.17%) | 0 (0.00%) | 46 (95.83%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 0 (0.00%) | 1 (4.17%) | 23 (95.83%) | - | 0.85 |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 921 | 220 (23.89%) | 6 (0.65%) | 695 (75.46%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.479 / 7.502 / 7.718 |
| glare | 0.000 / 0.811 / 0.818 |
| exposure | 0.236 / 0.781 / 0.791 |
| residual | 0.066 / 0.067 / 0.067 |
| sharpness | 101.459 / 255.632 / 265.486 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 670 worse, 0 better, 251 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 132 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 100 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 35 | 0 | 0 | 0 | 6 | 5 | 0 |
| hero suit | 35 | 0 | 0 | 0 | 6 | 5 | 0 |
| pot | 21 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 20 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 660 | 0 | 0 | 0 | 12 | 10 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1127.7 / 2002.0 / 2250.8 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 90.3 / 171.5 / 327.8 | 27 |
| camera path: tone | 7.7 / 19.5 / 28.6 | 27 |
| camera path: warp | 6.1 / 12.0 / 14.5 | 27 |
| reader: cards | 34.4 / 196.1 / 217.8 | 27 |
| reader: layout | 704.3 / 1259.9 / 1530.3 | 27 |
| reader: ocr | 1522.2 / 2564.8 / 3078.4 | 27 |
| read (whole, confirmations included) | 2378.6 / 3509.7 / 4169.7 | 27 |
| end to end (acquire + read) | 3506.6 / 4766.3 / 4979.4 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3886.8 / 5527.5 / 5681.0.
Whole run (both reads of every picture, stability reads): CPU 112.8 s (4179 ms per picture), wall 101.3 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true 'A'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess J', true '6'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess T', true 'A'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_2.png: read 'guess J', true '6'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'd'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_2.png: read 'guess s', true 'd'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'CO'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'SB'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read 2.0, true 5.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308128; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| stack | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| bet | 144 | 75 (52.08%) | 0 (0.00%) | 69 (47.92%) | - | - |
| in hand | 120 | 0 (0.00%) | 0 (0.00%) | 120 (100.00%) | - | - |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) | - | - |
| hero suit | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) | - | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | - | - |
| **all fields** | 921 | 117 (12.70%) | 0 (0.00%) | 804 (87.30%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Pictures refused by the channel: 27/27 (blurred 15, glare 12). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.479 / 7.502 / 7.718 |
| glare | 0.000 / 0.811 / 0.818 |
| exposure | 0.236 / 0.781 / 0.791 |
| residual | 0.066 / 0.067 / 0.067 |
| sharpness | 101.459 / 255.632 / 265.486 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.85 | - |
| acting seat | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 921 | 890 (96.63%) | 0 (0.00%) | 31 (3.37%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 20/27 (74.07%)

Paired, field by field against the read as drawn: 773 worse, 0 better, 148 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 69 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 42 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 42 | 0 | 0 | 0 | 6 | 0 | 0 |
| pot | 21 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 20 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 773 | 0 | 0 | 0 | 12 | 0 | 19 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1171.4 / 2246.5 / 2474.0 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 118.4 / 239.2 / 272.5 | 27 |
| camera path: tone | 10.8 / 24.0 / 25.2 | 27 |
| camera path: warp | 6.1 / 16.1 / 18.9 | 27 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 769.3 / 1442.0 / 1460.1.
Whole run (both reads of every picture, stability reads): CPU 23.4 s (866 ms per picture), wall 37.4 s, peak memory of the process so far 811 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1621 | 1257 (77.54%) | 1 (0.06%) | 363 (22.39%) | - | - |
| stack | 1620 | 1091 (67.35%) | 31 (1.91%) | 498 (30.74%) | 0.92 | 0.86 |
| bet | 1440 | 1139 (79.10%) | 99 (6.88%) | 202 (14.03%) | 0.79 | 0.77 |
| in hand | 1200 | 733 (61.08%) | 31 (2.58%) | 436 (36.33%) | 0.78 | 0.75 |
| position | 1440 | 576 (40.00%) | 0 (0.00%) | 864 (60.00%) | 0.83 | - |
| hero rank | 480 | 295 (61.46%) | 0 (0.00%) | 185 (38.54%) | 1.00 | - |
| hero suit | 480 | 295 (61.46%) | 0 (0.00%) | 185 (38.54%) | 1.00 | - |
| board count | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 240 | 84 (35.00%) | 38 (15.83%) | 118 (49.17%) | 0.85 | 0.85 |
| acting seat | 216 | 146 (67.59%) | 9 (4.17%) | 61 (28.24%) | - | - |
| to call | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.88 | - |
| hero to act | 210 | 207 (98.57%) | 0 (0.00%) | 3 (1.43%) | 0.92 | - |
| **all fields** | 9217 | 6090 (66.07%) | 209 (2.27%) | 2918 (31.66%) |  |  |
| button (the button seat's position, counted above) | 240 | 96 (40.00%) | 0 (0.00%) | 144 (60.00%) |  |  |

Complete game states (every field correct): 60/270 (22.22%)
