# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wide, levels, green
- hands per layout: 1
- seed: 1308118
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308118; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 123 (85.42%) | 5 (3.47%) | 16 (11.11%) | 0.77 | 0.75 |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 41 (85.42%) | 0 (0.00%) | 7 (14.58%) | 1.00 | - |
| hero suit | 48 | 41 (85.42%) | 0 (0.00%) | 7 (14.58%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 11 (45.83%) | 1 (4.17%) | 12 (50.00%) | 0.88 | 0.85 |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 858 (93.16%) | 6 (0.65%) | 57 (6.19%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 13/27 (48.15%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 39 worse, 0 better, 882 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 31 | 0 | 0 | 0 | 0 | 14 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 586.1 / 1425.0 / 1854.0 | 27 |
| reader: cards | 79.3 / 151.1 / 162.0 | 27 |
| reader: layout | 441.7 / 969.3 / 1150.7 | 27 |
| reader: ocr | 1893.9 / 4302.2 / 4669.4 | 27 |
| read (whole, confirmations included) | 2542.3 / 5078.8 / 5217.8 | 27 |
| end to end (acquire + read) | 3130.2 / 5633.7 / 6097.6 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4625.6 / 6942.8 / 7459.0.
Whole run (both reads of every picture, stability reads): CPU 261.5 s (9684 ms per picture), wall 181.2 s, peak memory of the process so far 685 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_raw/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_raw/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308118; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 144 | 115 (79.86%) | 6 (4.17%) | 23 (15.97%) | 0.77 | 0.75 |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 8 (33.33%) | 0 (0.00%) | 16 (66.67%) | 0.86 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 849 (92.18%) | 6 (0.65%) | 66 (7.17%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 9/27 (33.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.200 / 1.324 / 1.333 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.154 / 0.160 / 0.163 |
| residual | 0.056 / 0.059 / 0.059 |
| sharpness | 219.512 / 270.600 / 273.914 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 48 worse, 0 better, 873 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 13 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 42 | 0 | 0 | 0 | 0 | 12 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 910.6 / 1927.6 / 2007.5 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 89.4 / 207.5 / 262.8 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 5.8 / 17.7 / 25.9 | 27 |
| reader: cards | 77.4 / 143.3 / 155.2 | 27 |
| reader: layout | 500.6 / 918.4 / 981.5 | 27 |
| reader: ocr | 2280.0 / 3082.4 / 3288.9 | 27 |
| read (whole, confirmations included) | 2889.6 / 3872.6 / 4163.5 | 27 |
| end to end (acquire + read) | 4101.5 / 5113.8 / 5297.9 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4857.0 / 6442.4 / 6714.1.
Whole run (both reads of every picture, stability reads): CPU 141.2 s (5229 ms per picture), wall 107.0 s, peak memory of the process so far 730 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_geom/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_geom/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308118; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 132 (91.67%) | 4 (2.78%) | 8 (5.56%) | 0.76 | 0.78 |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 44 (91.67%) | 0 (0.00%) | 4 (8.33%) | 1.00 | - |
| hero suit | 48 | 44 (91.67%) | 0 (0.00%) | 4 (8.33%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 15 (62.50%) | 1 (4.17%) | 8 (33.33%) | 0.86 | 0.85 |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 877 (95.22%) | 5 (0.54%) | 39 (4.23%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 16/27 (59.26%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.225 / 1.326 / 1.376 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.154 / 0.160 / 0.163 |
| residual | 0.056 / 0.059 / 0.059 |
| sharpness | 306.561 / 356.504 / 377.038 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 20 worse, 0 better, 901 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 18 | 0 | 0 | 0 | 0 | 8 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 798.1 / 1760.4 / 2814.9 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 84.1 / 201.2 / 239.0 | 27 |
| camera path: tone | 8.0 / 17.3 / 19.6 | 27 |
| camera path: warp | 5.0 / 17.5 / 20.3 | 27 |
| reader: cards | 76.0 / 139.9 / 142.9 | 27 |
| reader: layout | 773.6 / 1278.0 / 1514.7 | 27 |
| reader: ocr | 2113.6 / 3434.1 / 3823.0 | 27 |
| read (whole, confirmations included) | 3099.6 / 4810.8 / 5237.1 | 27 |
| end to end (acquire + read) | 4103.9 / 5426.8 / 5959.9 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4973.0 / 6511.9 / 7265.6.
Whole run (both reads of every picture, stability reads): CPU 142.8 s (5287 ms per picture), wall 113.3 s, peak memory of the process so far 731 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal_tone/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal_tone/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308118; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 132 (91.67%) | 4 (2.78%) | 8 (5.56%) | 0.76 | 0.78 |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 44 (91.67%) | 0 (0.00%) | 4 (8.33%) | 1.00 | - |
| hero suit | 48 | 44 (91.67%) | 0 (0.00%) | 4 (8.33%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 15 (62.50%) | 1 (4.17%) | 8 (33.33%) | 0.86 | 0.85 |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 877 (95.22%) | 5 (0.54%) | 39 (4.23%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 16/27 (59.26%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.225 / 1.326 / 1.376 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.154 / 0.160 / 0.163 |
| residual | 0.056 / 0.059 / 0.059 |
| sharpness | 306.561 / 356.504 / 377.038 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 20 worse, 0 better, 901 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 0 | 0 | 0 | 0 | 0 | 0 | 15 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 4 | 0 |
| pot | 6 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 18 | 0 | 0 | 0 | 0 | 8 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1055.0 / 1778.5 / 2185.2 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 80.8 / 255.1 / 291.9 | 27 |
| camera path: tone | 10.0 / 24.1 / 24.6 | 27 |
| camera path: warp | 6.8 / 15.5 / 25.6 | 27 |
| reader: cards | 93.8 / 162.6 / 239.7 | 27 |
| reader: layout | 719.7 / 1235.2 / 1317.5 | 27 |
| reader: ocr | 1915.8 / 3459.8 / 3578.3 | 27 |
| read (whole, confirmations included) | 2740.2 / 4588.8 / 4711.9 | 27 |
| end to end (acquire + read) | 4313.6 / 5691.1 / 5938.8 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5152.1 / 6587.8 / 6966.7.
Whole run (both reads of every picture, stability reads): CPU 142.4 s (5276 ms per picture), wall 117.9 s, peak memory of the process so far 732 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-nominal/in_hand_reader_2.png: read None, true False
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 10.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-nominal/pot_reader_2.png: read None, true 0.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308118; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 143 (88.27%) | 0 (0.00%) | 19 (11.73%) | - | - |
| stack | 162 | 120 (74.07%) | 3 (1.85%) | 39 (24.07%) | 0.91 | 0.91 |
| bet | 144 | 110 (76.39%) | 0 (0.00%) | 34 (23.61%) | 0.83 | - |
| in hand | 120 | 75 (62.50%) | 15 (12.50%) | 30 (25.00%) | 0.77 | 0.75 |
| position | 144 | 77 (53.47%) | 3 (2.08%) | 64 (44.44%) | 0.82 | 0.83 |
| hero rank | 48 | 41 (85.42%) | 2 (4.17%) | 5 (10.42%) | 1.00 | 1.00 |
| hero suit | 48 | 43 (89.58%) | 0 (0.00%) | 5 (10.42%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 7 (29.17%) | 0 (0.00%) | 17 (70.83%) | 0.90 | - |
| acting seat | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 682 (74.05%) | 23 (2.50%) | 216 (23.45%) |  |  |
| button (the button seat's position, counted above) | 24 | 14 (58.33%) | 0 (0.00%) | 10 (41.67%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 215 worse, 0 better, 706 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 30 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 211 | 0 | 0 | 0 | 0 | 10 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 973.0 / 1541.5 / 2035.2 | 27 |
| reader: cards | 118.3 / 519.6 / 685.6 | 27 |
| reader: layout | 484.8 / 665.8 / 729.4 | 27 |
| reader: ocr | 2639.9 / 4453.5 / 4544.3 | 27 |
| read (whole, confirmations included) | 3257.0 / 5246.4 / 5341.6 | 27 |
| end to end (acquire + read) | 4358.4 / 6029.3 / 6675.2 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5785.6 / 8490.3 / 9044.9.
Whole run (both reads of every picture, stability reads): CPU 166.2 s (6154 ms per picture), wall 121.6 s, peak memory of the process so far 755 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 2
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read '9', true 'J'
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_1.png: read 'J', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_raw/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_raw/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308118; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 163 | 154 (94.48%) | 1 (0.61%) | 8 (4.91%) | - | - |
| stack | 162 | 138 (85.19%) | 2 (1.23%) | 22 (13.58%) | 0.91 | 0.89 |
| bet | 144 | 111 (77.08%) | 10 (6.94%) | 23 (15.97%) | 0.78 | 0.75 |
| in hand | 120 | 86 (71.67%) | 11 (9.17%) | 23 (19.17%) | 0.78 | 0.75 |
| position | 144 | 72 (50.00%) | 0 (0.00%) | 72 (50.00%) | 0.80 | - |
| hero rank | 48 | 44 (91.67%) | 0 (0.00%) | 4 (8.33%) | 1.00 | - |
| hero suit | 48 | 44 (91.67%) | 0 (0.00%) | 4 (8.33%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 7 (29.17%) | 0 (0.00%) | 17 (70.83%) | 0.89 | - |
| acting seat | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 922 | 723 (78.42%) | 24 (2.60%) | 175 (18.98%) |  |  |
| button (the button seat's position, counted above) | 24 | 12 (50.00%) | 0 (0.00%) | 12 (50.00%) |  |  |

Complete game states (every field correct): 4/27 (14.81%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.812 / 2.086 / 2.216 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.149 / 0.158 / 0.160 |
| residual | 0.169 / 0.169 / 0.169 |
| sharpness | 90.759 / 101.504 / 103.705 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 177 worse, 0 better, 744 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 8 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 19 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 72 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 3 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 3 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 172 | 1 | 0 | 0 | 2 | 6 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 876.3 / 2156.6 / 2384.6 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 84.6 / 277.2 / 344.7 | 27 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 27 |
| camera path: warp | 5.9 / 14.2 / 15.2 | 27 |
| reader: cards | 70.1 / 135.6 / 147.6 | 27 |
| reader: layout | 487.9 / 902.2 / 936.3 | 27 |
| reader: ocr | 2338.9 / 4614.3 / 5565.2 | 27 |
| read (whole, confirmations included) | 3034.8 / 5200.8 / 6015.7 | 27 |
| end to end (acquire + read) | 4289.0 / 5872.4 / 6770.6 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6492.5 / 9544.3 / 10415.3.
Whole run (both reads of every picture, stability reads): CPU 182.0 s (6739 ms per picture), wall 121.6 s, peak memory of the process so far 797 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 2
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 2.0
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 9', true 'J'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_geom/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_geom/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Quinn'
- seat | layout: examples/camera_phone-hard_geom/seat_layout_0.png: read '357.618.001-1og', true None
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308118; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 43 (26.54%) | 0 (0.00%) | 119 (73.46%) | - | - |
| stack | 162 | 33 (20.37%) | 2 (1.23%) | 127 (78.40%) | 0.91 | 0.92 |
| bet | 144 | 99 (68.75%) | 2 (1.39%) | 43 (29.86%) | 0.80 | 0.73 |
| in hand | 120 | 7 (5.83%) | 3 (2.50%) | 110 (91.67%) | 0.80 | 0.75 |
| position | 144 | 1 (0.69%) | 2 (1.39%) | 141 (97.92%) | 0.83 | 0.83 |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 0.99 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 0.99 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 7 (29.17%) | 0 (0.00%) | 17 (70.83%) | 0.88 | - |
| acting seat | 21 | 3 (14.29%) | 0 (0.00%) | 18 (85.71%) | - | - |
| to call | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.93 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 921 | 329 (35.72%) | 9 (0.98%) | 583 (63.30%) |  |  |
| button (the button seat's position, counted above) | 24 | 1 (4.17%) | 0 (0.00%) | 23 (95.83%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.868 / 2.207 / 2.318 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.149 / 0.158 / 0.160 |
| residual | 0.169 / 0.169 / 0.169 |
| sharpness | 476.820 / 516.733 / 523.951 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 568 worse, 0 better, 353 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 119 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 129 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 98 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 143 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 568 | 0 | 0 | 0 | 0 | 6 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1395.4 / 2070.1 / 2090.6 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 131.2 / 289.1 / 392.4 | 27 |
| camera path: tone | 8.3 / 24.1 / 25.2 | 27 |
| camera path: warp | 6.5 / 13.2 / 15.2 | 27 |
| reader: cards | 91.2 / 157.9 / 180.4 | 27 |
| reader: layout | 13077.4 / 23532.0 / 24602.8 | 27 |
| reader: ocr | 2787.4 / 4300.3 / 5126.8 | 27 |
| read (whole, confirmations included) | 14913.3 / 26854.3 / 29543.4 | 27 |
| end to end (acquire + read) | 15770.5 / 28139.8 / 31458.7 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 22766.2 / 40417.2 / 43680.2.
Whole run (both reads of every picture, stability reads): CPU 668.5 s (24760 ms per picture), wall 480.1 s, peak memory of the process so far 806 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 2', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 5.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308118; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 43 (26.54%) | 0 (0.00%) | 119 (73.46%) | - | - |
| stack | 162 | 33 (20.37%) | 2 (1.23%) | 127 (78.40%) | 0.91 | 0.92 |
| bet | 144 | 99 (68.75%) | 2 (1.39%) | 43 (29.86%) | 0.80 | 0.73 |
| in hand | 120 | 7 (5.83%) | 3 (2.50%) | 110 (91.67%) | 0.80 | 0.75 |
| position | 144 | 1 (0.69%) | 2 (1.39%) | 141 (97.92%) | 0.83 | 0.83 |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 0.99 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 0.99 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 7 (29.17%) | 0 (0.00%) | 17 (70.83%) | 0.88 | - |
| acting seat | 21 | 3 (14.29%) | 0 (0.00%) | 18 (85.71%) | - | - |
| to call | 3 | 1 (33.33%) | 0 (0.00%) | 2 (66.67%) | 0.93 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| **all fields** | 921 | 329 (35.72%) | 9 (0.98%) | 583 (63.30%) |  |  |
| button (the button seat's position, counted above) | 24 | 1 (4.17%) | 0 (0.00%) | 23 (95.83%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.868 / 2.207 / 2.318 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.149 / 0.158 / 0.160 |
| residual | 0.169 / 0.169 / 0.169 |
| sharpness | 476.820 / 516.733 / 523.951 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 568 worse, 0 better, 353 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 119 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 129 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 98 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 143 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 3 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 568 | 0 | 0 | 0 | 0 | 6 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 862.0 / 2042.3 / 2514.9 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 104.1 / 189.7 / 299.9 | 27 |
| camera path: tone | 7.9 / 11.8 / 21.7 | 27 |
| camera path: warp | 5.5 / 14.5 / 19.5 | 27 |
| reader: cards | 78.2 / 129.7 / 139.0 | 27 |
| reader: layout | 13045.8 / 23025.4 / 25137.1 | 27 |
| reader: ocr | 2537.8 / 3856.2 / 4071.8 | 27 |
| read (whole, confirmations included) | 14937.8 / 25633.2 / 27535.9 | 27 |
| end to end (acquire + read) | 16278.0 / 26969.1 / 28505.7 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 23497.3 / 39700.6 / 43287.7.
Whole run (both reads of every picture, stability reads): CPU 673.7 s (24950 ms per picture), wall 459.0 s, peak memory of the process so far 857 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 5
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess J', true 'J'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 2', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess 9', true '9'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 's'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_phone-hard/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_phone-hard/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 5.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308118; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 41 (25.31%) | 0 (0.00%) | 121 (74.69%) | - | - |
| stack | 162 | 17 (10.49%) | 1 (0.62%) | 144 (88.89%) | 0.91 | 0.92 |
| bet | 144 | 93 (64.58%) | 0 (0.00%) | 51 (35.42%) | - | - |
| in hand | 120 | 1 (0.83%) | 1 (0.83%) | 118 (98.33%) | 0.80 | 0.75 |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 48 | 6 (12.50%) | 0 (0.00%) | 42 (87.50%) | 1.00 | - |
| hero suit | 48 | 6 (12.50%) | 0 (0.00%) | 42 (87.50%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | - | - |
| **all fields** | 921 | 206 (22.37%) | 2 (0.22%) | 713 (77.42%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.675 / 7.236 / 7.287 |
| glare | 0.000 / 0.829 / 0.836 |
| exposure | 0.171 / 0.804 / 0.813 |
| residual | 0.061 / 0.077 / 0.077 |
| sharpness | 97.789 / 140.556 / 147.401 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 691 worse, 0 better, 230 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 121 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 145 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 104 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 37 | 0 | 0 | 0 | 3 | 2 | 0 |
| hero suit | 37 | 0 | 0 | 0 | 3 | 2 | 0 |
| pot | 21 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 687 | 0 | 0 | 0 | 6 | 4 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 832.2 / 1806.4 / 1938.7 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 86.5 / 280.4 / 286.4 | 27 |
| camera path: tone | 8.7 / 22.7 / 24.6 | 27 |
| camera path: warp | 5.8 / 14.1 / 14.7 | 27 |
| reader: cards | 26.5 / 121.7 / 151.0 | 27 |
| reader: layout | 718.4 / 1507.5 / 1743.8 | 27 |
| reader: ocr | 1489.8 / 2683.7 / 3394.6 | 27 |
| read (whole, confirmations included) | 2181.3 / 4372.7 / 6095.8 | 27 |
| end to end (acquire + read) | 3142.2 / 5983.4 / 7343.4 | 27 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3932.5 / 5820.7 / 8606.3.
Whole run (both reads of every picture, stability reads): CPU 118.3 s (4382 ms per picture), wall 100.0 s, peak memory of the process so far 857 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'J'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'J'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'J'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '9'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 2', true 'J'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_1.png: read 'guess J', true 'J'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 's'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 's'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess s', true 's'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_1.png: read 'guess s', true 's'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_0.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_1.png: read None, true False
- in hand | reader (not isolated): examples/camera_bad_tone/in_hand_reader_2.png: read None, true False
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'HJ'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_0.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_1.png: read None, true 0.0
- pot | reader (not isolated): examples/camera_bad_tone/pot_reader_2.png: read None, true 0.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 5.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308118; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 2 (1.23%) | 0 (0.00%) | 160 (98.77%) | - | - |
| stack | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| bet | 144 | 93 (64.58%) | 0 (0.00%) | 51 (35.42%) | - | - |
| in hand | 120 | 0 (0.00%) | 0 (0.00%) | 120 (100.00%) | - | - |
| position | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| hero rank | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) | - | - |
| hero suit | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) | - | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| acting seat | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 21 | 18 (85.71%) | 0 (0.00%) | 3 (14.29%) | - | - |
| **all fields** | 921 | 137 (14.88%) | 0 (0.00%) | 784 (85.12%) |  |  |
| button (the button seat's position, counted above) | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) |  |  |

Complete game states (every field correct): 0/27 (0.00%)

Pictures refused by the channel: 25/27 (blurred 18, glare 7). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 2 accepted pictures alone: 8.33% correct, 0 incorrect, 22 missing; complete game states 0/2.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.675 / 7.236 / 7.287 |
| glare | 0.000 / 0.829 / 0.836 |
| exposure | 0.171 / 0.804 / 0.813 |
| residual | 0.061 / 0.077 / 0.077 |
| sharpness | 97.789 / 140.556 / 147.401 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.77 | - |
| in hand | 120 | 105 (87.50%) | 0 (0.00%) | 15 (12.50%) | 0.78 | - |
| position | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| hero suit | 48 | 45 (93.75%) | 0 (0.00%) | 3 (6.25%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.87 | - |
| acting seat | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 921 | 897 (97.39%) | 0 (0.00%) | 24 (2.61%) |  |  |
| button (the button seat's position, counted above) | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 22/27 (81.48%)

Paired, field by field against the read as drawn: 760 worse, 0 better, 161 the same.
Reads as drawn shared with an earlier channel: 27; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 160 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 51 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 15 |
| position | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 45 | 0 | 0 | 0 | 3 | 0 | 0 |
| hero suit | 45 | 0 | 0 | 0 | 3 | 0 | 0 |
| pot | 21 | 0 | 0 | 0 | 0 | 0 | 3 |
| acting seat | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 760 | 0 | 0 | 0 | 6 | 0 | 18 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 949.7 / 1861.6 / 2759.6 | 27 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 27 |
| camera path: quality | 80.4 / 243.6 / 260.5 | 27 |
| camera path: tone | 7.4 / 23.4 / 38.5 | 27 |
| camera path: warp | 5.8 / 14.2 / 16.4 | 27 |
| reader: cards | 71.3 / 130.6 / 135.9 | 2 |
| reader: layout | 969.7 / 1433.9 / 1475.2 | 2 |
| reader: ocr | 723.0 / 950.4 / 970.6 | 2 |
| read (whole, confirmations included) | 1764.2 / 2515.1 / 2581.9 | 2 |
| end to end (acquire + read) | 3633.4 / 5430.8 / 5590.6 | 2 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 689.0 / 2198.7 / 4734.7.
Whole run (both reads of every picture, stability reads): CPU 27.3 s (1013 ms per picture), wall 35.6 s, peak memory of the process so far 857 MB.

Examples (pictures as the channel delivered them):

- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1621 | 1074 (66.26%) | 1 (0.06%) | 546 (33.68%) | - | - |
| stack | 1620 | 989 (61.05%) | 10 (0.62%) | 621 (38.33%) | 0.91 | 0.91 |
| bet | 1440 | 1107 (76.88%) | 33 (2.29%) | 300 (20.83%) | 0.77 | 0.75 |
| in hand | 1200 | 596 (49.67%) | 33 (2.75%) | 571 (47.58%) | 0.78 | 0.75 |
| position | 1440 | 727 (50.49%) | 7 (0.49%) | 706 (49.03%) | 0.83 | 0.83 |
| hero rank | 480 | 352 (73.33%) | 2 (0.42%) | 126 (26.25%) | 1.00 | 1.00 |
| hero suit | 480 | 354 (73.75%) | 0 (0.00%) | 126 (26.25%) | 1.00 | - |
| board count | 240 | 240 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 240 | 77 (32.08%) | 3 (1.25%) | 160 (66.67%) | 0.87 | 0.85 |
| acting seat | 210 | 127 (60.48%) | 0 (0.00%) | 83 (39.52%) | - | - |
| to call | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 0.89 | - |
| hero to act | 210 | 204 (97.14%) | 0 (0.00%) | 6 (2.86%) | 0.93 | - |
| **all fields** | 9211 | 5867 (63.70%) | 89 (0.97%) | 3255 (35.34%) |  |  |
| button (the button seat's position, counted above) | 240 | 124 (51.67%) | 0 (0.00%) | 116 (48.33%) |  |  |

Complete game states (every field correct): 58/270 (21.48%)
