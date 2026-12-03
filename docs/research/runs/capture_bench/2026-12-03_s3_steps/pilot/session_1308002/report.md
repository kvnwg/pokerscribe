# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: green, wide, levels
- hands per layout: 1
- seed: 1308002
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308002; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 90 (83.33%) | 7 (6.48%) | 11 (10.19%) | 0.76 | 0.75 |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 4 (33.33%) | 0 (0.00%) | 8 (66.67%) | 0.87 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 622 (94.24%) | 7 (1.06%) | 31 (4.70%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 10/21 (47.62%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 28 worse, 0 better, 632 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 26 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1001.2 / 1817.8 / 2033.4 | 21 |
| reader: cards | 68.4 / 179.6 / 202.9 | 21 |
| reader: layout | 446.4 / 1004.8 / 1022.8 | 21 |
| reader: ocr | 2325.4 / 3034.7 / 3154.4 | 21 |
| read (whole, confirmations included) | 2842.4 / 3883.8 / 4191.5 | 21 |
| end to end (acquire + read) | 3833.4 / 4863.5 / 5083.4 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4522.1 / 5277.6 / 5415.6.
Whole run (both reads of every picture, stability reads): CPU 175.4 s (8350 ms per picture), wall 140.9 s, peak memory of the process so far 736 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_2.png: read None, true 3.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308002; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| bet | 108 | 99 (91.67%) | 2 (1.85%) | 7 (6.48%) | 0.77 | 0.75 |
| in hand | 90 | 89 (98.89%) | 1 (1.11%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 8 (66.67%) | 0 (0.00%) | 4 (33.33%) | 0.86 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 636 (96.36%) | 3 (0.45%) | 21 (3.18%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 13/21 (61.90%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.219 / 1.302 / 1.325 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.163 / 0.171 / 0.171 |
| residual | 0.066 / 0.071 / 0.071 |
| sharpness | 208.450 / 235.203 / 237.968 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 14 worse, 0 better, 646 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 14 | 0 | 0 | 0 | 0 | 10 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1056.2 / 1730.5 / 1903.5 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 71.7 / 181.3 / 215.0 | 21 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 21 |
| camera path: warp | 5.8 / 13.3 / 17.1 | 21 |
| reader: cards | 69.4 / 180.3 / 186.2 | 21 |
| reader: layout | 519.1 / 872.4 / 893.3 | 21 |
| reader: ocr | 1819.3 / 3278.7 / 4031.4 | 21 |
| read (whole, confirmations included) | 2475.7 / 4095.3 / 4971.4 | 21 |
| end to end (acquire + read) | 3626.2 / 5150.0 / 6095.0 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4336.0 / 5741.1 / 6429.7.
Whole run (both reads of every picture, stability reads): CPU 93.5 s (4450 ms per picture), wall 80.4 s, peak memory of the process so far 769 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 2', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308002; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 102 (94.44%) | 2 (1.85%) | 4 (3.70%) | 0.77 | 0.75 |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 10 (83.33%) | 0 (0.00%) | 2 (16.67%) | 0.86 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 636 (96.36%) | 2 (0.30%) | 22 (3.33%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.237 / 1.316 / 1.321 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.163 / 0.171 / 0.171 |
| residual | 0.066 / 0.071 / 0.071 |
| sharpness | 291.368 / 319.318 / 334.431 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 14 worse, 0 better, 646 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 8 | 0 | 0 | 0 | 0 | 16 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1023.9 / 2048.8 / 2431.2 | 21 |
| camera path: capture | 0.0 / 0.1 / 0.1 | 21 |
| camera path: quality | 103.6 / 205.4 / 220.5 | 21 |
| camera path: tone | 14.9 / 23.3 / 27.1 | 21 |
| camera path: warp | 5.9 / 16.0 / 16.3 | 21 |
| reader: cards | 50.3 / 156.8 / 167.7 | 21 |
| reader: layout | 573.2 / 1267.0 / 1319.2 | 21 |
| reader: ocr | 1843.1 / 3718.0 / 3783.0 | 21 |
| read (whole, confirmations included) | 2651.6 / 5007.5 / 5051.8 | 21 |
| end to end (acquire + read) | 3691.5 / 6077.6 / 6098.6 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4083.6 / 6223.7 / 6471.9.
Whole run (both reads of every picture, stability reads): CPU 96.1 s (4578 ms per picture), wall 86.5 s, peak memory of the process so far 780 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308002; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 102 (94.44%) | 2 (1.85%) | 4 (3.70%) | 0.77 | 0.75 |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 10 (83.33%) | 0 (0.00%) | 2 (16.67%) | 0.86 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 636 (96.36%) | 2 (0.30%) | 22 (3.33%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 15/21 (71.43%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.237 / 1.316 / 1.321 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.163 / 0.171 / 0.171 |
| residual | 0.066 / 0.071 / 0.071 |
| sharpness | 291.368 / 319.318 / 334.431 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 14 worse, 0 better, 646 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 8 | 0 | 0 | 0 | 0 | 16 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 727.8 / 1362.0 / 1807.5 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 21 |
| camera path: quality | 63.5 / 195.1 / 197.7 | 21 |
| camera path: tone | 7.5 / 20.1 / 25.7 | 21 |
| camera path: warp | 5.2 / 16.9 / 17.7 | 21 |
| reader: cards | 68.4 / 131.6 / 159.3 | 21 |
| reader: layout | 635.5 / 1284.9 / 1391.4 | 21 |
| reader: ocr | 1831.9 / 3716.7 / 3888.4 | 21 |
| read (whole, confirmations included) | 2597.4 / 4467.3 / 4561.0 | 21 |
| end to end (acquire + read) | 3385.0 / 5313.5 / 5448.2 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4250.6 / 5966.8 / 6366.2.
Whole run (both reads of every picture, stability reads): CPU 96.4 s (4590 ms per picture), wall 77.5 s, peak memory of the process so far 780 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 6', true '6'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308002; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 112 (88.89%) | 2 (1.59%) | 12 (9.52%) | 0.91 | 0.89 |
| bet | 108 | 90 (83.33%) | 3 (2.78%) | 15 (13.89%) | 0.77 | 0.75 |
| in hand | 90 | 76 (84.44%) | 5 (5.56%) | 9 (10.00%) | 0.78 | 0.75 |
| position | 108 | 12 (11.11%) | 0 (0.00%) | 96 (88.89%) | 0.83 | - |
| hero rank | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 5 (41.67%) | 0 (0.00%) | 7 (58.33%) | 0.88 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 660 | 494 (74.85%) | 10 (1.52%) | 156 (23.64%) |  |  |
| button (the button seat's position, counted above) | 18 | 2 (11.11%) | 0 (0.00%) | 16 (88.89%) |  |  |

Complete game states (every field correct): 2/21 (9.52%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 156 worse, 0 better, 504 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 96 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 1 | 6 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 152 | 0 | 0 | 0 | 2 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1068.1 / 1786.3 / 1870.6 | 21 |
| reader: cards | 322.3 / 971.0 / 985.4 | 21 |
| reader: layout | 346.4 / 688.0 / 824.1 | 21 |
| reader: ocr | 1851.4 / 3126.9 / 3381.6 | 21 |
| read (whole, confirmations included) | 2326.6 / 4415.4 / 4797.1 | 21 |
| end to end (acquire + read) | 3706.0 / 5117.7 / 5381.5 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4818.5 / 6619.3 / 7066.4.
Whole run (both reads of every picture, stability reads): CPU 105.2 s (5011 ms per picture), wall 81.6 s, peak memory of the process so far 780 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_raw/hero_rank_card_0.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess 4', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess J', true '6'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_raw/hero_suit_card_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess h', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308002; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 125 (99.21%) | 0 (0.00%) | 1 (0.79%) | - | - |
| stack | 126 | 116 (92.06%) | 0 (0.00%) | 10 (7.94%) | 0.91 | - |
| bet | 108 | 92 (85.19%) | 3 (2.78%) | 13 (12.04%) | 0.77 | 0.75 |
| in hand | 90 | 85 (94.44%) | 4 (4.44%) | 1 (1.11%) | 0.78 | 0.75 |
| position | 108 | 6 (5.56%) | 0 (0.00%) | 102 (94.44%) | 0.83 | - |
| hero rank | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| hero suit | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 5 (41.67%) | 0 (0.00%) | 7 (58.33%) | 0.90 | - |
| acting seat | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 660 | 506 (76.67%) | 7 (1.06%) | 147 (22.27%) |  |  |
| button (the button seat's position, counted above) | 18 | 1 (5.56%) | 0 (0.00%) | 17 (94.44%) |  |  |

Complete game states (every field correct): 3/21 (14.29%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.855 / 2.068 / 2.225 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.230 / 0.241 / 0.242 |
| residual | 0.181 / 0.181 / 0.181 |
| sharpness | 75.788 / 96.856 / 96.969 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 144 worse, 0 better, 516 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 102 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| pot | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 142 | 0 | 0 | 0 | 0 | 12 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1073.4 / 2523.1 / 2893.3 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 95.6 / 208.9 / 260.4 | 21 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 21 |
| camera path: warp | 7.3 / 13.9 / 16.5 | 21 |
| reader: cards | 58.7 / 166.2 / 175.4 | 21 |
| reader: layout | 510.6 / 683.5 / 770.1 | 21 |
| reader: ocr | 2473.6 / 4317.0 / 4647.5 | 21 |
| read (whole, confirmations included) | 3080.0 / 5203.1 / 5241.8 | 21 |
| end to end (acquire + read) | 4305.6 / 6082.7 / 6323.1 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5647.2 / 7948.2 / 8261.6.
Whole run (both reads of every picture, stability reads): CPU 117.8 s (5610 ms per picture), wall 92.6 s, peak memory of the process so far 797 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess J', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess J', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess d', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 199.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308002; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 127 | 77 (60.63%) | 1 (0.79%) | 49 (38.58%) | - | - |
| stack | 126 | 71 (56.35%) | 0 (0.00%) | 55 (43.65%) | 0.91 | - |
| bet | 108 | 84 (77.78%) | 4 (3.70%) | 20 (18.52%) | 0.77 | 0.75 |
| in hand | 90 | 44 (48.89%) | 7 (7.78%) | 39 (43.33%) | 0.79 | 0.76 |
| position | 108 | 10 (9.26%) | 5 (4.63%) | 93 (86.11%) | 0.83 | 0.83 |
| hero rank | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 4 (33.33%) | 0 (0.00%) | 8 (66.67%) | 0.88 | - |
| acting seat | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 661 | 359 (54.31%) | 17 (2.57%) | 285 (43.12%) |  |  |
| button (the button seat's position, counted above) | 18 | 4 (22.22%) | 0 (0.00%) | 14 (77.78%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.036 / 2.365 / 2.382 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.230 / 0.241 / 0.242 |
| residual | 0.181 / 0.181 / 0.181 |
| sharpness | 289.285 / 321.415 / 335.401 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 291 worse, 0 better, 369 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 49 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 98 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 287 | 1 | 0 | 0 | 6 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1312.9 / 1989.2 / 2072.2 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 21 |
| camera path: quality | 130.9 / 271.5 / 298.4 | 21 |
| camera path: tone | 10.8 / 25.8 / 30.9 | 21 |
| camera path: warp | 7.2 / 20.1 / 22.0 | 21 |
| reader: cards | 47.1 / 111.4 / 187.5 | 21 |
| reader: layout | 1466.2 / 6012.1 / 7505.3 | 21 |
| reader: ocr | 2355.3 / 3805.3 / 5024.6 | 21 |
| read (whole, confirmations included) | 4180.1 / 7809.7 / 9421.1 | 21 |
| end to end (acquire + read) | 5302.2 / 9507.6 / 10810.9 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6173.7 / 10487.7 / 15222.0.
Whole run (both reads of every picture, stability reads): CPU 152.8 s (7274 ms per picture), wall 130.5 s, peak memory of the process so far 813 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard_tone/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess 8', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard_tone/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read 'Quinn', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308002; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 127 | 77 (60.63%) | 1 (0.79%) | 49 (38.58%) | - | - |
| stack | 126 | 71 (56.35%) | 0 (0.00%) | 55 (43.65%) | 0.91 | - |
| bet | 108 | 84 (77.78%) | 4 (3.70%) | 20 (18.52%) | 0.77 | 0.75 |
| in hand | 90 | 44 (48.89%) | 7 (7.78%) | 39 (43.33%) | 0.79 | 0.76 |
| position | 108 | 10 (9.26%) | 5 (4.63%) | 93 (86.11%) | 0.83 | 0.83 |
| hero rank | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| hero suit | 24 | 16 (66.67%) | 0 (0.00%) | 8 (33.33%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 4 (33.33%) | 0 (0.00%) | 8 (66.67%) | 0.88 | - |
| acting seat | 15 | 10 (66.67%) | 0 (0.00%) | 5 (33.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 661 | 359 (54.31%) | 17 (2.57%) | 285 (43.12%) |  |  |
| button (the button seat's position, counted above) | 18 | 4 (22.22%) | 0 (0.00%) | 14 (77.78%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 2.036 / 2.365 / 2.382 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.230 / 0.241 / 0.242 |
| residual | 0.181 / 0.181 / 0.181 |
| sharpness | 289.285 / 321.415 / 335.401 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 291 worse, 0 better, 369 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 49 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 55 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 46 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 98 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 3 | 4 | 0 |
| pot | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 287 | 1 | 0 | 0 | 6 | 8 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1015.4 / 3064.0 / 3624.2 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.1 | 21 |
| camera path: quality | 106.6 / 299.3 / 359.5 | 21 |
| camera path: tone | 8.9 / 24.3 / 31.7 | 21 |
| camera path: warp | 6.4 / 17.4 / 17.6 | 21 |
| reader: cards | 31.7 / 97.3 / 123.0 | 21 |
| reader: layout | 1621.1 / 4446.8 / 6504.9 | 21 |
| reader: ocr | 2177.1 / 3588.2 / 4402.1 | 21 |
| read (whole, confirmations included) | 3900.7 / 7070.1 / 9408.9 | 21 |
| end to end (acquire + read) | 5164.1 / 10134.1 / 13033.1 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 6471.7 / 10580.0 / 16358.1.
Whole run (both reads of every picture, stability reads): CPU 147.8 s (7036 ms per picture), wall 123.6 s, peak memory of the process so far 813 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_phone-hard/hero_rank_card_2.png: read None, true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess 8', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 4', true '6'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_phone-hard/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read 'Quinn', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308002; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 65 (51.59%) | 0 (0.00%) | 61 (48.41%) | - | - |
| stack | 126 | 59 (46.83%) | 0 (0.00%) | 67 (53.17%) | 0.91 | - |
| bet | 108 | 77 (71.30%) | 1 (0.93%) | 30 (27.78%) | 0.75 | 0.84 |
| in hand | 90 | 23 (25.56%) | 0 (0.00%) | 67 (74.44%) | 0.78 | - |
| position | 108 | 2 (1.85%) | 2 (1.85%) | 104 (96.30%) | 0.83 | 0.83 |
| hero rank | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| hero suit | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 2 (16.67%) | 0 (0.00%) | 10 (83.33%) | 0.91 | - |
| acting seat | 15 | 7 (46.67%) | 0 (0.00%) | 8 (53.33%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 660 | 262 (39.70%) | 3 (0.45%) | 395 (59.85%) |  |  |
| button (the button seat's position, counted above) | 18 | 1 (5.56%) | 0 (0.00%) | 17 (94.44%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.037 / 5.096 / 6.924 |
| glare | 0.475 / 0.703 / 0.707 |
| exposure | 0.543 / 0.723 / 0.724 |
| residual | 0.064 / 0.064 / 0.064 |
| sharpness | 111.229 / 159.754 / 169.274 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 388 worse, 0 better, 272 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 61 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 67 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 106 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 19 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 19 | 0 | 0 | 0 | 5 | 0 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 388 | 0 | 0 | 0 | 10 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 899.5 / 2308.8 / 2496.5 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 100.8 / 227.5 / 243.2 | 21 |
| camera path: tone | 11.1 / 25.7 / 30.8 | 21 |
| camera path: warp | 5.9 / 13.4 / 16.6 | 21 |
| reader: cards | 92.5 / 505.8 / 509.9 | 21 |
| reader: layout | 330.7 / 730.7 / 854.7 | 21 |
| reader: ocr | 1603.6 / 2742.4 / 2752.3 | 21 |
| read (whole, confirmations included) | 1969.1 / 3211.4 / 3256.0 | 21 |
| end to end (acquire + read) | 3206.4 / 4482.5 / 5164.3 | 21 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3605.0 / 4905.7 / 5521.7.
Whole run (both reads of every picture, stability reads): CPU 80.1 s (3814 ms per picture), wall 69.9 s, peak memory of the process so far 814 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '6'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '6'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'T'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'h'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'BB'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Quinn'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308002; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 1 (0.79%) | 0 (0.00%) | 125 (99.21%) | - | - |
| stack | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| bet | 108 | 78 (72.22%) | 0 (0.00%) | 30 (27.78%) | - | - |
| in hand | 90 | 0 (0.00%) | 0 (0.00%) | 90 (100.00%) | - | - |
| position | 108 | 0 (0.00%) | 0 (0.00%) | 108 (100.00%) | - | - |
| hero rank | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| hero suit | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 0 (0.00%) | 0 (0.00%) | 12 (100.00%) | - | - |
| acting seat | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 12 | 9 (75.00%) | 0 (0.00%) | 3 (25.00%) | - | - |
| **all fields** | 660 | 100 (15.15%) | 0 (0.00%) | 560 (84.85%) |  |  |
| button (the button seat's position, counted above) | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) |  |  |

Complete game states (every field correct): 0/21 (0.00%)

Pictures refused by the channel: 20/21 (glare 15, blurred 5). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 1 accepted pictures alone: 16.67% correct, 0 incorrect, 25 missing; complete game states 0/1.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.037 / 5.096 / 6.924 |
| glare | 0.475 / 0.703 / 0.707 |
| exposure | 0.543 / 0.723 / 0.724 |
| residual | 0.064 / 0.064 / 0.064 |
| sharpness | 111.229 / 159.754 / 169.274 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.76 | - |
| in hand | 90 | 90 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 108 | 108 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| hero suit | 24 | 19 (79.17%) | 0 (0.00%) | 5 (20.83%) | 1.00 | - |
| board count | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| acting seat | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 12 | 12 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 660 | 650 (98.48%) | 0 (0.00%) | 10 (1.52%) |  |  |
| button (the button seat's position, counted above) | 18 | 18 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/21 (85.71%)

Paired, field by field against the read as drawn: 550 worse, 0 better, 110 the same.
Reads as drawn shared with an earlier channel: 21; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 125 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 19 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 19 | 0 | 0 | 0 | 5 | 0 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 550 | 0 | 0 | 0 | 10 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1097.0 / 1459.3 / 1465.4 | 21 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 21 |
| camera path: quality | 100.9 / 208.3 / 208.8 | 21 |
| camera path: tone | 15.0 / 24.1 / 24.9 | 21 |
| camera path: warp | 6.1 / 12.2 / 12.9 | 21 |
| reader: cards | 8.9 / 8.9 / 8.9 | 1 |
| reader: layout | 482.2 / 482.2 / 482.2 | 1 |
| reader: ocr | 1192.6 / 1192.6 / 1192.6 | 1 |
| read (whole, confirmations included) | 1683.8 / 1683.8 / 1683.8 | 1 |
| end to end (acquire + read) | 2808.7 / 2808.7 / 2808.7 | 1 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 539.0 / 1148.0 / 3196.0.
Whole run (both reads of every picture, stability reads): CPU 17.8 s (848 ms per picture), wall 25.2 s, peak memory of the process so far 814 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad/acting_seat_capture_0.png: read None, true 1
- bet | capture: examples/camera_bad/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad/bet_capture_1.png: read None, true 2.0
- in hand | capture: examples/camera_bad/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad/in_hand_capture_2.png: read None, true False
- position | capture: examples/camera_bad/position_capture_0.png: read None, true 'BTN'
- position | capture: examples/camera_bad/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_bad/position_capture_2.png: read None, true 'BB'
- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 198.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1262 | 975 (77.26%) | 2 (0.16%) | 285 (22.58%) | - | - |
| stack | 1260 | 933 (74.05%) | 2 (0.16%) | 325 (25.79%) | 0.92 | 0.89 |
| bet | 1080 | 898 (83.15%) | 28 (2.59%) | 154 (14.26%) | 0.77 | 0.75 |
| in hand | 900 | 631 (70.11%) | 24 (2.67%) | 245 (27.22%) | 0.78 | 0.75 |
| position | 1080 | 472 (43.70%) | 12 (1.11%) | 596 (55.19%) | 0.83 | 0.83 |
| hero rank | 240 | 135 (56.25%) | 0 (0.00%) | 105 (43.75%) | 1.00 | - |
| hero suit | 240 | 135 (56.25%) | 0 (0.00%) | 105 (43.75%) | 1.00 | - |
| board count | 120 | 120 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 120 | 52 (43.33%) | 0 (0.00%) | 68 (56.67%) | 0.87 | - |
| acting seat | 150 | 115 (76.67%) | 0 (0.00%) | 35 (23.33%) | - | - |
| to call | 30 | 27 (90.00%) | 0 (0.00%) | 3 (10.00%) | 0.88 | - |
| hero to act | 120 | 117 (97.50%) | 0 (0.00%) | 3 (2.50%) | 0.93 | - |
| **all fields** | 6602 | 4610 (69.83%) | 68 (1.03%) | 1924 (29.14%) |  |  |
| button (the button seat's position, counted above) | 180 | 84 (46.67%) | 0 (0.00%) | 96 (53.33%) |  |  |

Complete game states (every field correct): 58/210 (27.62%)
