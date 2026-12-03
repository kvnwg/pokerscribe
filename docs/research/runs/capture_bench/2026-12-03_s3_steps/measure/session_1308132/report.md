# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: stock, lvtext, ninemax
- hands per layout: 1
- seed: 1308132
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308132; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 251 (99.60%) | 0 (0.00%) | 1 (0.40%) | - | - |
| stack | 252 | 250 (99.21%) | 1 (0.40%) | 1 (0.40%) | 0.92 | 0.92 |
| bet | 234 | 230 (98.29%) | 1 (0.43%) | 3 (1.28%) | 0.81 | 0.85 |
| in hand | 195 | 192 (98.46%) | 2 (1.03%) | 1 (0.51%) | 0.78 | 0.75 |
| position | 234 | 230 (98.29%) | 3 (1.28%) | 1 (0.43%) | 0.83 | 0.83 |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 14 (93.33%) | 0 (0.00%) | 1 (6.67%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1285 (98.02%) | 7 (0.53%) | 19 (1.45%) |  |  |
| button (the button seat's position, counted above) | 39 | 38 (97.44%) | 0 (0.00%) | 1 (2.56%) |  |  |

Complete game states (every field correct): 35/42 (83.33%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 15 worse, 0 better, 1296 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 5 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 15 | 0 | 0 | 0 | 0 | 10 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 830.3 / 1763.6 / 2030.0 | 42 |
| reader: cards | 118.9 / 376.9 / 391.5 | 42 |
| reader: layout | 721.3 / 1612.4 / 1718.4 | 42 |
| reader: ocr | 2157.3 / 4297.4 / 5037.6 | 42 |
| read (whole, confirmations included) | 3589.3 / 5212.0 / 6105.1 | 42 |
| end to end (acquire + read) | 4239.2 / 6136.4 / 7707.8 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5911.7 / 7784.7 / 8637.8.
Whole run (both reads of every picture, stability reads): CPU 463.4 s (11034 ms per picture), wall 321.9 s, peak memory of the process so far 689 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read 6.0, true 1.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_1.png: read None, true 6.0
- bet | capture: examples/camera_phone-nominal_raw/bet_capture_2.png: read None, true 1.0
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read 'BTN', true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read 194.0, true 199.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 194.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308132; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 251 (99.60%) | 0 (0.00%) | 1 (0.40%) | 0.92 | - |
| bet | 234 | 227 (97.01%) | 6 (2.56%) | 1 (0.43%) | 0.81 | 0.78 |
| in hand | 195 | 194 (99.49%) | 1 (0.51%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | 1.00 | - |
| hero suit | 30 | 19 (63.33%) | 0 (0.00%) | 11 (36.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 4 (26.67%) | 1 (6.67%) | 0.85 | 0.85 |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1274 (97.18%) | 11 (0.84%) | 26 (1.98%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 27/42 (64.29%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.182 / 1.298 / 1.308 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.161 / 0.220 / 0.221 |
| residual | 0.059 / 0.059 / 0.059 |
| sharpness | 254.251 / 410.814 / 451.409 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 26 worse, 0 better, 1285 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 11 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 14 | 0 | 0 | 0 | 0 | 22 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1196.8 / 1896.5 / 2164.1 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 93.9 / 208.1 / 285.8 | 42 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 42 |
| camera path: warp | 6.3 / 13.8 / 20.3 | 42 |
| reader: cards | 133.6 / 632.4 / 724.9 | 42 |
| reader: layout | 559.7 / 1139.2 / 1347.5 | 42 |
| reader: ocr | 2375.5 / 4402.2 / 5444.3 | 42 |
| read (whole, confirmations included) | 3265.0 / 5995.1 / 6345.3 | 42 |
| end to end (acquire + read) | 4416.7 / 7129.1 / 7742.5 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5659.5 / 9471.1 / 10587.6.
Whole run (both reads of every picture, stability reads): CPU 266.2 s (6338 ms per picture), wall 193.8 s, peak memory of the process so far 725 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read 5.0, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_2.png: read None, true 3.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308132; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 236 (93.65%) | 0 (0.00%) | 16 (6.35%) | - | - |
| stack | 252 | 231 (91.67%) | 0 (0.00%) | 21 (8.33%) | 0.92 | - |
| bet | 234 | 225 (96.15%) | 5 (2.14%) | 4 (1.71%) | 0.81 | 0.74 |
| in hand | 195 | 174 (89.23%) | 1 (0.51%) | 20 (10.26%) | 0.78 | 0.75 |
| position | 234 | 184 (78.63%) | 28 (11.97%) | 22 (9.40%) | 0.82 | 0.82 |
| hero rank | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| hero suit | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 3 (20.00%) | 2 (13.33%) | 0.85 | 0.85 |
| acting seat | 37 | 26 (70.27%) | 1 (2.70%) | 10 (27.03%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1312 | 1155 (88.03%) | 38 (2.90%) | 119 (9.07%) |  |  |
| button (the button seat's position, counted above) | 39 | 35 (89.74%) | 0 (0.00%) | 4 (10.26%) |  |  |

Complete game states (every field correct): 15/42 (35.71%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.206 / 1.313 / 1.323 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.161 / 0.220 / 0.221 |
| residual | 0.059 / 0.059 / 0.059 |
| sharpness | 424.153 / 489.705 / 532.927 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 145 worse, 0 better, 1166 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 131 | 0 | 0 | 0 | 0 | 24 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 898.1 / 1887.2 / 2001.7 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 62.4 / 226.3 / 242.9 | 42 |
| camera path: tone | 6.6 / 23.1 / 27.7 | 42 |
| camera path: warp | 5.4 / 14.3 / 28.0 | 42 |
| reader: cards | 123.1 / 524.0 / 714.2 | 42 |
| reader: layout | 801.0 / 1376.2 / 1465.4 | 42 |
| reader: ocr | 2158.1 / 4644.9 / 4959.5 | 42 |
| read (whole, confirmations included) | 3140.1 / 6091.1 / 7282.3 | 42 |
| end to end (acquire + read) | 4303.0 / 7159.2 / 7907.2 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5355.5 / 9111.8 / 10789.3.
Whole run (both reads of every picture, stability reads): CPU 258.1 s (6145 ms per picture), wall 198.7 s, peak memory of the process so far 739 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read 2.0, true 0.0
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'BTN', true 'SB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 15.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 194.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 194.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308132; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 236 (93.65%) | 0 (0.00%) | 16 (6.35%) | - | - |
| stack | 252 | 231 (91.67%) | 0 (0.00%) | 21 (8.33%) | 0.92 | - |
| bet | 234 | 225 (96.15%) | 5 (2.14%) | 4 (1.71%) | 0.81 | 0.74 |
| in hand | 195 | 174 (89.23%) | 1 (0.51%) | 20 (10.26%) | 0.78 | 0.75 |
| position | 234 | 184 (78.63%) | 28 (11.97%) | 22 (9.40%) | 0.82 | 0.82 |
| hero rank | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| hero suit | 30 | 18 (60.00%) | 0 (0.00%) | 12 (40.00%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 10 (66.67%) | 3 (20.00%) | 2 (13.33%) | 0.85 | 0.85 |
| acting seat | 37 | 26 (70.27%) | 1 (2.70%) | 10 (27.03%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1312 | 1155 (88.03%) | 38 (2.90%) | 119 (9.07%) |  |  |
| button (the button seat's position, counted above) | 39 | 35 (89.74%) | 0 (0.00%) | 4 (10.26%) |  |  |

Complete game states (every field correct): 15/42 (35.71%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.206 / 1.313 / 1.323 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.161 / 0.220 / 0.221 |
| residual | 0.059 / 0.059 / 0.059 |
| sharpness | 424.153 / 489.705 / 532.927 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 145 worse, 0 better, 1166 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 16 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 21 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 50 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 12 | 0 |
| pot | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 9 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 131 | 0 | 0 | 0 | 0 | 24 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 881.1 / 1421.6 / 2190.2 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 71.6 / 170.4 / 246.4 | 42 |
| camera path: tone | 7.2 / 23.7 / 24.9 | 42 |
| camera path: warp | 5.6 / 13.6 / 18.8 | 42 |
| reader: cards | 129.2 / 347.8 / 498.6 | 42 |
| reader: layout | 790.0 / 1262.9 / 1538.0 | 42 |
| reader: ocr | 2211.7 / 4334.6 / 5547.3 | 42 |
| read (whole, confirmations included) | 3098.5 / 6103.5 / 6800.3 | 42 |
| end to end (acquire + read) | 4281.6 / 7164.5 / 7682.5 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5523.3 / 9154.8 / 10879.4.
Whole run (both reads of every picture, stability reads): CPU 260.9 s (6212 ms per picture), wall 188.1 s, peak memory of the process so far 740 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read 2.0, true 0.0
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 7', true '7'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess A', true 'A'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess h', true 'h'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'BTN', true 'SB'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read 1.0, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 15.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 194.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 198.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 194.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308132; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 207 (82.14%) | 0 (0.00%) | 45 (17.86%) | - | - |
| stack | 252 | 168 (66.67%) | 4 (1.59%) | 80 (31.75%) | 0.92 | 0.89 |
| bet | 234 | 191 (81.62%) | 23 (9.83%) | 20 (8.55%) | 0.81 | 0.78 |
| in hand | 195 | 133 (68.21%) | 12 (6.15%) | 50 (25.64%) | 0.77 | 0.75 |
| position | 234 | 143 (61.11%) | 28 (11.97%) | 63 (26.92%) | 0.77 | 0.83 |
| hero rank | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| hero suit | 30 | 22 (73.33%) | 0 (0.00%) | 8 (26.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 5 (33.33%) | 1 (6.67%) | 9 (60.00%) | 0.85 | 0.85 |
| acting seat | 37 | 28 (75.68%) | 4 (10.81%) | 5 (13.51%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1312 | 952 (72.56%) | 72 (5.49%) | 288 (21.95%) |  |  |
| button (the button seat's position, counted above) | 39 | 26 (66.67%) | 0 (0.00%) | 13 (33.33%) |  |  |

Complete game states (every field correct): 10/42 (23.81%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 348 worse, 0 better, 963 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 45 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 84 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 43 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 62 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 91 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 0 | 7 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 10 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 344 | 0 | 0 | 0 | 0 | 14 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 945.7 / 2180.7 / 3084.2 | 42 |
| reader: cards | 175.3 / 605.8 / 663.6 | 42 |
| reader: layout | 530.8 / 1208.0 / 1265.3 | 42 |
| reader: ocr | 2444.9 / 6102.7 / 8155.3 | 42 |
| read (whole, confirmations included) | 3055.1 / 7333.1 / 9472.1 | 42 |
| end to end (acquire + read) | 4206.4 / 8393.9 / 10533.4 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5732.6 / 10153.2 / 13494.9.
Whole run (both reads of every picture, stability reads): CPU 275.7 s (6565 ms per picture), wall 208.9 s, peak memory of the process so far 740 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read 0, true 1
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 1.0
- hero rank | capture: examples/camera_phone-hard_raw/hero_rank_capture_0.png: read None, true '7'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | capture: examples/camera_phone-hard_raw/hero_suit_capture_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read 5200.0, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308132; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 217 (86.11%) | 0 (0.00%) | 35 (13.89%) | - | - |
| stack | 252 | 174 (69.05%) | 4 (1.59%) | 74 (29.37%) | 0.92 | 0.85 |
| bet | 234 | 204 (87.18%) | 16 (6.84%) | 14 (5.98%) | 0.81 | 0.78 |
| in hand | 195 | 136 (69.74%) | 21 (10.77%) | 38 (19.49%) | 0.77 | 0.76 |
| position | 234 | 144 (61.54%) | 17 (7.26%) | 73 (31.20%) | 0.81 | 0.83 |
| hero rank | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| hero suit | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 6 (40.00%) | 1 (6.67%) | 8 (53.33%) | 0.85 | 0.85 |
| acting seat | 36 | 29 (80.56%) | 1 (2.78%) | 6 (16.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1311 | 983 (74.98%) | 60 (4.58%) | 268 (20.44%) |  |  |
| button (the button seat's position, counted above) | 39 | 26 (66.67%) | 0 (0.00%) | 13 (33.33%) |  |  |

Complete game states (every field correct): 10/42 (23.81%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.726 / 1.867 / 2.022 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.200 / 0.259 / 0.261 |
| residual | 0.187 / 0.187 / 0.187 |
| sharpness | 117.784 / 204.365 / 215.217 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 317 worse, 0 better, 994 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 78 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 30 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 59 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 90 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 309 | 0 | 0 | 0 | 0 | 18 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 982.5 / 2012.4 / 2432.2 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 84.1 / 169.1 / 224.1 | 42 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 42 |
| camera path: warp | 4.8 / 12.7 / 15.4 | 42 |
| reader: cards | 118.7 / 402.8 / 903.0 | 42 |
| reader: layout | 661.9 / 1345.6 / 1633.2 | 42 |
| reader: ocr | 2212.3 / 4013.8 / 4389.5 | 42 |
| read (whole, confirmations included) | 3135.3 / 5638.3 / 6706.4 | 42 |
| end to end (acquire + read) | 4313.3 / 6953.5 / 7957.8 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5611.8 / 9214.6 / 10960.5.
Whole run (both reads of every picture, stability reads): CPU 260.3 s (6198 ms per picture), wall 191.7 s, peak memory of the process so far 791 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 2
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read 0.0, true 1.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '7'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess 7', true '7'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'CO'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read 5200.0, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308132; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 159 (63.10%) | 0 (0.00%) | 93 (36.90%) | - | - |
| stack | 252 | 106 (42.06%) | 2 (0.79%) | 144 (57.14%) | 0.92 | 0.87 |
| bet | 234 | 196 (83.76%) | 12 (5.13%) | 26 (11.11%) | 0.80 | 0.75 |
| in hand | 195 | 87 (44.62%) | 14 (7.18%) | 94 (48.21%) | 0.78 | 0.75 |
| position | 234 | 59 (25.21%) | 17 (7.26%) | 158 (67.52%) | 0.83 | 0.82 |
| hero rank | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| hero suit | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 1 (6.67%) | 3 (20.00%) | 11 (73.33%) | 0.85 | 0.87 |
| acting seat | 37 | 21 (56.76%) | 2 (5.41%) | 14 (37.84%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1312 | 702 (53.51%) | 50 (3.81%) | 560 (42.68%) |  |  |
| button (the button seat's position, counted above) | 39 | 13 (33.33%) | 2 (5.13%) | 24 (61.54%) |  |  |

Complete game states (every field correct): 2/42 (4.76%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.833 / 1.987 / 2.178 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.200 / 0.259 / 0.261 |
| residual | 0.187 / 0.187 / 0.187 |
| sharpness | 268.737 / 377.245 / 386.163 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 598 worse, 0 better, 713 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 93 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 146 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 175 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 590 | 0 | 0 | 0 | 0 | 18 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 971.0 / 2023.9 / 2343.9 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 86.7 / 217.0 / 294.9 | 42 |
| camera path: tone | 6.4 / 17.7 / 19.4 | 42 |
| camera path: warp | 5.6 / 14.0 / 18.8 | 42 |
| reader: cards | 116.8 / 584.4 / 677.0 | 42 |
| reader: layout | 1460.6 / 9535.4 / 9976.8 | 42 |
| reader: ocr | 2423.6 / 3993.3 / 5265.6 | 42 |
| read (whole, confirmations included) | 4748.0 / 11759.9 / 12172.5 | 42 |
| end to end (acquire + read) | 6075.6 / 12774.2 / 13157.5 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 7803.4 / 18626.4 / 20519.5.
Whole run (both reads of every picture, stability reads): CPU 414.5 s (9870 ms per picture), wall 294.9 s, peak memory of the process so far 791 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read 0, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read 0.1, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true '7'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess J', true '7'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308132; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 159 (63.10%) | 0 (0.00%) | 93 (36.90%) | - | - |
| stack | 252 | 106 (42.06%) | 2 (0.79%) | 144 (57.14%) | 0.92 | 0.87 |
| bet | 234 | 196 (83.76%) | 12 (5.13%) | 26 (11.11%) | 0.80 | 0.75 |
| in hand | 195 | 87 (44.62%) | 14 (7.18%) | 94 (48.21%) | 0.78 | 0.75 |
| position | 234 | 59 (25.21%) | 17 (7.26%) | 158 (67.52%) | 0.83 | 0.82 |
| hero rank | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| hero suit | 30 | 20 (66.67%) | 0 (0.00%) | 10 (33.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 1 (6.67%) | 3 (20.00%) | 11 (73.33%) | 0.85 | 0.87 |
| acting seat | 37 | 21 (56.76%) | 2 (5.41%) | 14 (37.84%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 1312 | 702 (53.51%) | 50 (3.81%) | 560 (42.68%) |  |  |
| button (the button seat's position, counted above) | 39 | 13 (33.33%) | 2 (5.13%) | 24 (61.54%) |  |  |

Complete game states (every field correct): 2/42 (4.76%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.833 / 1.987 / 2.178 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.200 / 0.259 / 0.261 |
| residual | 0.187 / 0.187 / 0.187 |
| sharpness | 268.737 / 377.245 / 386.163 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 598 worse, 0 better, 713 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 93 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 146 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 108 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 175 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 1 | 0 | 0 | 0 | 0 | 9 | 0 |
| hero suit | 1 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 14 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 590 | 0 | 0 | 0 | 0 | 18 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1249.2 / 1808.6 / 2711.9 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 99.5 / 242.3 / 289.2 | 42 |
| camera path: tone | 8.2 / 18.4 / 21.7 | 42 |
| camera path: warp | 6.4 / 12.9 / 18.0 | 42 |
| reader: cards | 111.6 / 456.4 / 1126.0 | 42 |
| reader: layout | 1480.8 / 9084.2 / 10252.5 | 42 |
| reader: ocr | 2476.9 / 3779.0 / 4677.0 | 42 |
| read (whole, confirmations included) | 4800.0 / 11991.9 / 13108.8 | 42 |
| end to end (acquire + read) | 6181.2 / 12968.4 / 14095.1 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8127.3 / 19420.9 / 21524.5.
Whole run (both reads of every picture, stability reads): CPU 423.8 s (10091 ms per picture), wall 305.9 s, peak memory of the process so far 802 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 4
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read 0, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read 0.1, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true '7'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess A', true 'A'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess J', true '7'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess h', true 'h'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308132; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 104 (41.27%) | 0 (0.00%) | 148 (58.73%) | - | - |
| stack | 252 | 73 (28.97%) | 0 (0.00%) | 179 (71.03%) | 0.92 | - |
| bet | 234 | 185 (79.06%) | 5 (2.14%) | 44 (18.80%) | 0.79 | 0.75 |
| in hand | 195 | 31 (15.90%) | 4 (2.05%) | 160 (82.05%) | 0.78 | 0.75 |
| position | 234 | 0 (0.00%) | 0 (0.00%) | 234 (100.00%) | - | - |
| hero rank | 30 | 2 (6.67%) | 0 (0.00%) | 28 (93.33%) | 1.00 | - |
| hero suit | 30 | 2 (6.67%) | 0 (0.00%) | 28 (93.33%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 1 (6.67%) | 0 (0.00%) | 14 (93.33%) | 0.85 | - |
| acting seat | 36 | 8 (22.22%) | 0 (0.00%) | 28 (77.78%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 1311 | 433 (33.03%) | 9 (0.69%) | 869 (66.29%) |  |  |
| button (the button seat's position, counted above) | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.095 / 6.611 / 6.898 |
| glare | 0.446 / 0.709 / 0.718 |
| exposure | 0.558 / 0.728 / 0.738 |
| residual | 0.061 / 0.062 / 0.062 |
| sharpness | 78.269 / 190.463 / 226.354 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 867 worse, 0 better, 444 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 148 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 179 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 164 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 22 | 0 | 0 | 0 | 5 | 1 | 0 |
| hero suit | 22 | 0 | 0 | 0 | 5 | 1 | 0 |
| pot | 14 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 27 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 865 | 0 | 0 | 0 | 10 | 2 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1267.6 / 1937.3 / 2194.6 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 85.2 / 206.5 / 222.0 | 42 |
| camera path: tone | 8.3 / 19.4 / 28.4 | 42 |
| camera path: warp | 5.5 / 13.5 / 14.1 | 42 |
| reader: cards | 63.8 / 217.6 / 597.0 | 42 |
| reader: layout | 405.2 / 1165.2 / 1465.8 | 42 |
| reader: ocr | 1610.2 / 3383.9 / 3847.6 | 42 |
| read (whole, confirmations included) | 2518.5 / 4188.1 / 5000.2 | 42 |
| end to end (acquire + read) | 3775.9 / 4994.7 / 6265.3 | 42 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4175.6 / 7945.2 / 8599.2.
Whole run (both reads of every picture, stability reads): CPU 200.1 s (4765 ms per picture), wall 163.2 s, peak memory of the process so far 802 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 3
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '7'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '7'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true 'A'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true '7'
- hero rank | not learned yet: examples/camera_bad_tone/hero_rank_not_0.png: read 'guess 9', true 'A'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'h'
- hero suit | not learned yet: examples/camera_bad_tone/hero_suit_not_0.png: read 'guess h', true 'c'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_bad_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Toby'
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 5.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 5.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308132; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| stack | 252 | 0 (0.00%) | 0 (0.00%) | 252 (100.00%) | - | - |
| bet | 234 | 180 (76.92%) | 0 (0.00%) | 54 (23.08%) | - | - |
| in hand | 195 | 0 (0.00%) | 0 (0.00%) | 195 (100.00%) | - | - |
| position | 234 | 0 (0.00%) | 0 (0.00%) | 234 (100.00%) | - | - |
| hero rank | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| hero suit | 30 | 0 (0.00%) | 0 (0.00%) | 30 (100.00%) | - | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 0 (0.00%) | 0 (0.00%) | 15 (100.00%) | - | - |
| acting seat | 36 | 0 (0.00%) | 0 (0.00%) | 36 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 15 | 12 (80.00%) | 0 (0.00%) | 3 (20.00%) | - | - |
| **all fields** | 1311 | 207 (15.79%) | 0 (0.00%) | 1104 (84.21%) |  |  |
| button (the button seat's position, counted above) | 39 | 0 (0.00%) | 0 (0.00%) | 39 (100.00%) |  |  |

Complete game states (every field correct): 0/42 (0.00%)

Pictures refused by the channel: 42/42 (glare 24, blurred 18). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.095 / 6.611 / 6.898 |
| glare | 0.446 / 0.709 / 0.718 |
| exposure | 0.558 / 0.728 / 0.738 |
| residual | 0.061 / 0.062 / 0.062 |
| sharpness | 78.269 / 190.463 / 226.354 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 195 | 195 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 234 | 234 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| hero suit | 30 | 25 (83.33%) | 0 (0.00%) | 5 (16.67%) | 1.00 | - |
| board count | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 36 | 35 (97.22%) | 0 (0.00%) | 1 (2.78%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 15 | 15 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1311 | 1300 (99.16%) | 0 (0.00%) | 11 (0.84%) |  |  |
| button (the button seat's position, counted above) | 39 | 39 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 38/42 (90.48%)

Paired, field by field against the read as drawn: 1093 worse, 0 better, 218 the same.
Reads as drawn shared with an earlier channel: 42; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 252 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 54 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 195 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 234 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 25 | 0 | 0 | 0 | 5 | 0 | 0 |
| hero suit | 25 | 0 | 0 | 0 | 5 | 0 | 0 |
| pot | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 35 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 1093 | 0 | 0 | 0 | 10 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 781.5 / 1590.6 / 1970.7 | 42 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 42 |
| camera path: quality | 75.3 / 205.7 / 223.1 | 42 |
| camera path: tone | 8.0 / 20.1 / 29.2 | 42 |
| camera path: warp | 5.3 / 14.7 / 22.7 | 42 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 691.5 / 1231.4 / 1394.4.
Whole run (both reads of every picture, stability reads): CPU 32.0 s (762 ms per picture), wall 41.4 s, peak memory of the process so far 802 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 2520 | 1821 (72.26%) | 0 (0.00%) | 699 (27.74%) | - | - |
| stack | 2520 | 1590 (63.10%) | 13 (0.52%) | 917 (36.39%) | 0.92 | 0.87 |
| bet | 2340 | 2059 (87.99%) | 85 (3.63%) | 196 (8.38%) | 0.81 | 0.76 |
| in hand | 1950 | 1208 (61.95%) | 70 (3.59%) | 672 (34.46%) | 0.78 | 0.76 |
| position | 2340 | 1237 (52.86%) | 138 (5.90%) | 965 (41.24%) | 0.82 | 0.82 |
| hero rank | 300 | 164 (54.67%) | 0 (0.00%) | 136 (45.33%) | 1.00 | - |
| hero suit | 300 | 164 (54.67%) | 0 (0.00%) | 136 (45.33%) | 1.00 | - |
| board count | 150 | 150 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 150 | 58 (38.67%) | 18 (12.00%) | 74 (49.33%) | 0.85 | 0.86 |
| acting seat | 365 | 229 (62.74%) | 11 (3.01%) | 125 (34.25%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.88 | - |
| hero to act | 150 | 144 (96.00%) | 0 (0.00%) | 6 (4.00%) | 0.93 | - |
| **all fields** | 13115 | 8848 (67.46%) | 335 (2.55%) | 3932 (29.98%) |  |  |
| button (the button seat's position, counted above) | 390 | 225 (57.69%) | 4 (1.03%) | 161 (41.28%) |  |  |

Complete game states (every field correct): 116/420 (27.62%)
