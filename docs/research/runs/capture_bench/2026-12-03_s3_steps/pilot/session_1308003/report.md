# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: compact, avatars, eight
- hands per layout: 1
- seed: 1308003
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308003; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 179 (99.44%) | 0 (0.00%) | 1 (0.56%) | - | - |
| stack | 180 | 178 (98.89%) | 0 (0.00%) | 2 (1.11%) | 0.92 | - |
| bet | 162 | 161 (99.38%) | 0 (0.00%) | 1 (0.62%) | 0.82 | - |
| in hand | 135 | 127 (94.07%) | 7 (5.19%) | 1 (0.74%) | 0.77 | 0.75 |
| position | 162 | 159 (98.15%) | 2 (1.23%) | 1 (0.62%) | 0.83 | 0.83 |
| hero rank | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| hero suit | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 23 (95.83%) | 1 (4.17%) | 0 (0.00%) | 0.86 | 0.90 |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1003 (95.25%) | 10 (0.95%) | 40 (3.80%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/30 (60.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 20 worse, 0 better, 1033 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 8 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 16 | 0 | 0 | 0 | 0 | 34 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 670.5 / 1303.7 / 2219.6 | 30 |
| reader: cards | 92.3 / 245.2 / 329.5 | 30 |
| reader: layout | 446.8 / 886.4 / 1246.8 | 30 |
| reader: ocr | 1933.3 / 3312.0 / 4130.2 | 30 |
| read (whole, confirmations included) | 2533.2 / 4273.9 / 4860.4 | 30 |
| end to end (acquire + read) | 3126.0 / 5476.2 / 5584.7 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4065.2 / 5562.1 / 6643.3.
Whole run (both reads of every picture, stability reads): CPU 245.7 s (8191 ms per picture), wall 183.5 s, peak memory of the process so far 735 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_raw/bet_capture_0.png: read None, true 1.0
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_0.png: read 'guess 8', true '8'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_1.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_raw/board_rank_not_2.png: read 'guess 3', true '3'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_raw/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_raw/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_raw/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_raw/position_capture_0.png: read None, true 'SB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_1.png: read 'SB', true 'BB'
- position | capture: examples/camera_phone-nominal_raw/position_capture_2.png: read 'BB', true 'UTG'
- pot | capture: examples/camera_phone-nominal_raw/pot_capture_0.png: read 206.0, true 8.0
- seat | capture: examples/camera_phone-nominal_raw/seat_capture_0.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_0.png: read None, true 195.0
- stack | capture: examples/camera_phone-nominal_raw/stack_capture_1.png: read None, true 199.0

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308003; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 179 (99.44%) | 0 (0.00%) | 1 (0.56%) | 0.92 | - |
| bet | 162 | 161 (99.38%) | 1 (0.62%) | 0 (0.00%) | 0.82 | 0.85 |
| in hand | 135 | 129 (95.56%) | 6 (4.44%) | 0 (0.00%) | 0.77 | 0.76 |
| position | 162 | 144 (88.89%) | 18 (11.11%) | 0 (0.00%) | 0.83 | 0.83 |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 22 (91.67%) | 1 (4.17%) | 1 (4.17%) | 0.85 | 0.87 |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 997 (94.68%) | 26 (2.47%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 24 (88.89%) | 3 (11.11%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 18/30 (60.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.029 / 1.156 / 1.171 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.156 / 0.224 / 0.225 |
| residual | 0.062 / 0.063 / 0.063 |
| sharpness | 324.771 / 600.622 / 646.570 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 28 worse, 2 better, 1023 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| stack | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| pot | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 28 | 0 | 0 | 0 | 0 | 28 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 879.5 / 1645.9 / 1907.4 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 67.8 / 158.1 / 201.6 | 30 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 30 |
| camera path: warp | 5.6 / 16.3 / 21.6 | 30 |
| reader: cards | 121.3 / 340.1 / 392.1 | 30 |
| reader: layout | 440.1 / 1053.5 / 1112.1 | 30 |
| reader: ocr | 1979.3 / 3752.6 / 4257.4 | 30 |
| read (whole, confirmations included) | 2638.8 / 4889.3 / 5465.5 | 30 |
| end to end (acquire + read) | 3602.5 / 5792.1 / 6431.5 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4336.3 / 6852.0 / 7409.7.
Whole run (both reads of every picture, stability reads): CPU 137.7 s (4591 ms per picture), wall 115.0 s, peak memory of the process so far 735 MB.

Examples (pictures as the channel delivered them):

- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 11.0, true 7.0
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_0.png: read 'guess 8', true '8'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_1.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_geom/board_rank_not_2.png: read 'guess 3', true '3'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_geom/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_geom/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_geom/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_geom/position_capture_0.png: read 'SB', true 'HJ'
- position | capture: examples/camera_phone-nominal_geom/position_capture_1.png: read 'BB', true 'CO'
- position | capture: examples/camera_phone-nominal_geom/position_capture_2.png: read 'UTG', true 'BTN'
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_geom/pot_capture_1.png: read 12.0, true 19.0
- stack | capture: examples/camera_phone-nominal_geom/stack_capture_0.png: read None, true 200.0

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308003; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 165 (91.67%) | 0 (0.00%) | 15 (8.33%) | - | - |
| stack | 180 | 162 (90.00%) | 0 (0.00%) | 18 (10.00%) | 0.92 | - |
| bet | 145 | 145 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 135 | 118 (87.41%) | 4 (2.96%) | 13 (9.63%) | 0.78 | 0.75 |
| position | 162 | 127 (78.40%) | 14 (8.64%) | 21 (12.96%) | 0.83 | 0.83 |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| board suit | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 15 (62.50%) | 0 (0.00%) | 9 (37.50%) | 0.85 | - |
| acting seat | 24 | 23 (95.83%) | 0 (0.00%) | 1 (4.17%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1036 | 915 (88.32%) | 18 (1.74%) | 103 (9.94%) |  |  |
| button (the button seat's position, counted above) | 27 | 24 (88.89%) | 1 (3.70%) | 2 (7.41%) |  |  |

Complete game states (every field correct): 9/30 (30.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.055 / 1.177 / 1.201 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.156 / 0.224 / 0.225 |
| residual | 0.062 / 0.063 / 0.063 |
| sharpness | 382.468 / 781.295 / 829.275 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 95 worse, 4 better, 937 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 95 | 0 | 0 | 0 | 0 | 26 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 688.6 / 1718.7 / 2140.3 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 65.6 / 154.8 / 206.9 | 30 |
| camera path: tone | 7.9 / 17.9 / 23.2 | 30 |
| camera path: warp | 6.0 / 17.8 / 21.0 | 30 |
| reader: cards | 110.2 / 216.1 / 346.7 | 30 |
| reader: layout | 520.6 / 732.0 / 881.9 | 30 |
| reader: ocr | 1939.4 / 3006.3 / 3275.8 | 30 |
| read (whole, confirmations included) | 2517.6 / 3849.3 / 4172.9 | 30 |
| end to end (acquire + read) | 3318.2 / 4997.3 / 5189.4 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4285.8 / 5386.2 / 5665.2.
Whole run (both reads of every picture, stability reads): CPU 132.7 s (4423 ms per picture), wall 104.6 s, peak memory of the process so far 735 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 4
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_0.png: read 'guess 8', true '8'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_1.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal_tone/board_rank_not_2.png: read 'guess 4', true '3'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal_tone/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal_tone/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal_tone/pot_capture_2.png: read None, true 8.0
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308003; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 165 (91.67%) | 0 (0.00%) | 15 (8.33%) | - | - |
| stack | 180 | 162 (90.00%) | 0 (0.00%) | 18 (10.00%) | 0.92 | - |
| bet | 145 | 145 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.80 | - |
| in hand | 135 | 118 (87.41%) | 4 (2.96%) | 13 (9.63%) | 0.78 | 0.75 |
| position | 162 | 127 (78.40%) | 14 (8.64%) | 21 (12.96%) | 0.83 | 0.83 |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| board suit | 18 | 11 (61.11%) | 0 (0.00%) | 7 (38.89%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 15 (62.50%) | 0 (0.00%) | 9 (37.50%) | 0.85 | - |
| acting seat | 24 | 23 (95.83%) | 0 (0.00%) | 1 (4.17%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1036 | 915 (88.32%) | 18 (1.74%) | 103 (9.94%) |  |  |
| button (the button seat's position, counted above) | 27 | 24 (88.89%) | 1 (3.70%) | 2 (7.41%) |  |  |

Complete game states (every field correct): 9/30 (30.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.055 / 1.177 / 1.201 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.156 / 0.224 / 0.225 |
| residual | 0.062 / 0.063 / 0.063 |
| sharpness | 382.468 / 781.295 / 829.275 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 95 worse, 4 better, 937 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 15 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 18 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 35 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 7 | 0 |
| pot | 9 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 95 | 0 | 0 | 0 | 0 | 26 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 787.0 / 1898.8 / 2279.1 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 74.9 / 168.7 / 204.7 | 30 |
| camera path: tone | 8.8 / 23.0 / 27.4 | 30 |
| camera path: warp | 7.0 / 11.6 / 17.7 | 30 |
| reader: cards | 98.3 / 239.2 / 326.7 | 30 |
| reader: layout | 461.2 / 932.0 / 1180.7 | 30 |
| reader: ocr | 1633.5 / 2466.7 / 2559.9 | 30 |
| read (whole, confirmations included) | 2452.3 / 3099.9 / 3167.6 | 30 |
| end to end (acquire + read) | 3347.3 / 4158.1 / 4948.6 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4184.5 / 5313.9 / 5381.2.
Whole run (both reads of every picture, stability reads): CPU 130.1 s (4336 ms per picture), wall 102.8 s, peak memory of the process so far 735 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 4
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_0.png: read 'guess 8', true '8'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_1.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-nominal/board_rank_not_2.png: read 'guess 4', true '3'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-nominal/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-nominal/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-nominal/hero_suit_not_2.png: read 'guess c', true 'c'
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-nominal/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-nominal/pot_capture_2.png: read None, true 8.0
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Marlow'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308003; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 144 (80.00%) | 0 (0.00%) | 36 (20.00%) | - | - |
| stack | 180 | 101 (56.11%) | 5 (2.78%) | 74 (41.11%) | 0.92 | 0.82 |
| bet | 154 | 121 (78.57%) | 6 (3.90%) | 27 (17.53%) | 0.81 | 0.75 |
| in hand | 135 | 86 (63.70%) | 8 (5.93%) | 41 (30.37%) | 0.77 | 0.75 |
| position | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| hero rank | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| hero suit | 48 | 40 (83.33%) | 0 (0.00%) | 8 (16.67%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 23 (95.83%) | 1 (4.17%) | 0 (0.00%) | - | - |
| pot | 24 | 5 (20.83%) | 2 (8.33%) | 17 (70.83%) | 0.87 | 0.87 |
| acting seat | 24 | 18 (75.00%) | 1 (4.17%) | 5 (20.83%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.93 | - |
| **all fields** | 1045 | 626 (59.90%) | 23 (2.20%) | 396 (37.89%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 389 worse, 0 better, 656 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 36 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 79 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 49 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 8 | 0 |
| board rank | 0 | 0 | 0 | 0 | 3 | 6 | 0 |
| board suit | 0 | 0 | 0 | 0 | 3 | 6 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 19 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 385 | 0 | 0 | 0 | 6 | 28 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 727.7 / 1980.4 / 2766.2 | 30 |
| reader: cards | 99.4 / 470.0 / 928.7 | 30 |
| reader: layout | 331.1 / 644.9 / 677.5 | 30 |
| reader: ocr | 2162.2 / 3754.6 / 3991.6 | 30 |
| read (whole, confirmations included) | 2737.6 / 4649.4 / 5239.4 | 30 |
| end to end (acquire + read) | 3734.4 / 5788.3 / 6597.8 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4986.9 / 7956.9 / 9658.5.
Whole run (both reads of every picture, stability reads): CPU 161.5 s (5382 ms per picture), wall 116.3 s, peak memory of the process so far 735 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_2.png: read 4, true 1
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 0.0, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 0.0, true 2.0
- board count | capture: examples/camera_phone-hard_raw/board_count_capture_0.png: read 0, true 3
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_0.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_1.png: read None, true '2'
- board rank | card recognition: examples/camera_phone-hard_raw/board_rank_card_2.png: read None, true '3'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_0.png: read 'guess 9', true '8'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_1.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-hard_raw/board_rank_not_2.png: read 'guess J', true '3'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_1.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_raw/board_suit_card_2.png: read None, true 'h'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_raw/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_raw/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_raw/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 12.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 12.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 19.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308003; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 158 (87.78%) | 0 (0.00%) | 22 (12.22%) | - | - |
| stack | 180 | 112 (62.22%) | 2 (1.11%) | 66 (36.67%) | 0.92 | 0.86 |
| bet | 161 | 138 (85.71%) | 6 (3.73%) | 17 (10.56%) | 0.81 | 0.77 |
| in hand | 135 | 103 (76.30%) | 10 (7.41%) | 22 (16.30%) | 0.77 | 0.76 |
| position | 162 | 6 (3.70%) | 0 (0.00%) | 156 (96.30%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 12 (50.00%) | 2 (8.33%) | 10 (41.67%) | 0.86 | 0.85 |
| acting seat | 24 | 20 (83.33%) | 3 (12.50%) | 1 (4.17%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 1052 | 705 (67.02%) | 23 (2.19%) | 324 (30.80%) |  |  |
| button (the button seat's position, counted above) | 27 | 1 (3.70%) | 0 (0.00%) | 26 (96.30%) |  |  |

Complete game states (every field correct): 1/30 (3.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.829 / 1.977 / 1.991 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.202 / 0.255 / 0.262 |
| residual | 0.166 / 0.188 / 0.188 |
| sharpness | 86.831 / 175.369 / 190.858 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 317 worse, 0 better, 735 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 68 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 156 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 1 | 5 | 0 |
| board rank | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| board suit | 0 | 0 | 0 | 0 | 0 | 9 | 0 |
| pot | 12 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 317 | 0 | 0 | 0 | 2 | 28 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 901.3 / 2151.0 / 2332.0 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 87.1 / 246.5 / 325.4 | 30 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 30 |
| camera path: warp | 6.4 / 16.9 / 17.7 | 30 |
| reader: cards | 104.8 / 276.6 / 311.9 | 30 |
| reader: layout | 337.2 / 931.8 / 1096.3 | 30 |
| reader: ocr | 2479.5 / 3918.6 / 4136.7 | 30 |
| read (whole, confirmations included) | 3035.5 / 4695.8 / 6277.5 | 30 |
| end to end (acquire + read) | 4122.1 / 6147.9 / 7195.5 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5244.7 / 7542.9 / 11740.8.
Whole run (both reads of every picture, stability reads): CPU 167.2 s (5575 ms per picture), wall 129.1 s, peak memory of the process so far 745 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read 4, true 5
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_2.png: read 4, true 1
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_0.png: read 'guess K', true '8'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_1.png: read 'guess 2', true '2'
- board rank | not learned yet: examples/camera_phone-hard_geom/board_rank_not_2.png: read 'guess 4', true '3'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_0.png: read 'guess c', true 's'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_geom/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | card recognition: examples/camera_phone-hard_geom/hero_rank_card_0.png: read None, true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_geom/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | card recognition: examples/camera_phone-hard_geom/hero_suit_card_0.png: read None, true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_0.png: read 'guess s', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_geom/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_geom/pot_capture_2.png: read None, true 8.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308003; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 182 | 66 (36.26%) | 2 (1.10%) | 114 (62.64%) | - | - |
| stack | 180 | 33 (18.33%) | 6 (3.33%) | 141 (78.33%) | 0.92 | 0.89 |
| bet | 145 | 116 (80.00%) | 4 (2.76%) | 25 (17.24%) | 0.77 | 0.75 |
| in hand | 135 | 26 (19.26%) | 4 (2.96%) | 105 (77.78%) | 0.78 | 0.75 |
| position | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 8 (44.44%) | 2 (11.11%) | 8 (44.44%) | 1.00 | 1.00 |
| board suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 24 | 23 (95.83%) | 1 (4.17%) | 0 (0.00%) | - | - |
| pot | 24 | 1 (4.17%) | 0 (0.00%) | 23 (95.83%) | 0.89 | - |
| acting seat | 25 | 11 (44.00%) | 1 (4.00%) | 13 (52.00%) | - | - |
| to call | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1039 | 406 (39.08%) | 20 (1.92%) | 613 (59.00%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.865 / 2.109 / 2.189 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.202 / 0.255 / 0.262 |
| residual | 0.166 / 0.188 / 0.188 |
| sharpness | 399.715 / 645.789 / 658.053 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 602 worse, 1 better, 433 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 114 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 147 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 109 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 1 | 0 | 0 | 0 | 4 | 5 | 0 |
| board suit | 0 | 0 | 0 | 0 | 3 | 5 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 13 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 601 | 2 | 0 | 0 | 7 | 22 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 809.6 / 1960.0 / 2128.2 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 75.3 / 276.2 / 316.1 | 30 |
| camera path: tone | 7.6 / 23.8 / 30.5 | 30 |
| camera path: warp | 5.7 / 13.9 / 15.8 | 30 |
| reader: cards | 105.3 / 355.7 / 443.8 | 30 |
| reader: layout | 2274.9 / 10429.7 / 13443.6 | 30 |
| reader: ocr | 2389.1 / 4302.1 / 4597.3 | 30 |
| read (whole, confirmations included) | 5556.6 / 15260.0 / 16814.3 | 30 |
| end to end (acquire + read) | 6667.5 / 16032.9 / 18225.3 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8636.0 / 20629.0 / 25287.8.
Whole run (both reads of every picture, stability reads): CPU 306.1 s (10204 ms per picture), wall 227.4 s, peak memory of the process so far 850 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 4, true None
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard_tone/board_count_capture_0.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard_tone/board_rank_capture_0.png: read '9', true '3'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_0.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_1.png: read None, true '2'
- board rank | card recognition: examples/camera_phone-hard_tone/board_rank_card_2.png: read None, true '3'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_0.png: read 'guess 9', true '8'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_1.png: read 'guess 9', true '2'
- board rank | not learned yet: examples/camera_phone-hard_tone/board_rank_not_2.png: read 'guess 9', true '3'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_1.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard_tone/board_suit_card_2.png: read None, true 'h'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard_tone/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard_tone/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard_tone/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 8.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard_tone/seat_layout_0.png: read '357,618.001log', true None
- seat | layout: examples/camera_phone-hard_tone/seat_layout_1.png: read '357.618.001-log', true None
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_phone-hard_tone/to_call_capture_1.png: read None, true 2.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308003; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 182 | 66 (36.26%) | 2 (1.10%) | 114 (62.64%) | - | - |
| stack | 180 | 33 (18.33%) | 6 (3.33%) | 141 (78.33%) | 0.92 | 0.89 |
| bet | 145 | 116 (80.00%) | 4 (2.76%) | 25 (17.24%) | 0.77 | 0.75 |
| in hand | 135 | 26 (19.26%) | 4 (2.96%) | 105 (77.78%) | 0.78 | 0.75 |
| position | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 8 (44.44%) | 2 (11.11%) | 8 (44.44%) | 1.00 | 1.00 |
| board suit | 18 | 10 (55.56%) | 0 (0.00%) | 8 (44.44%) | 1.00 | - |
| board count | 24 | 23 (95.83%) | 1 (4.17%) | 0 (0.00%) | - | - |
| pot | 24 | 1 (4.17%) | 0 (0.00%) | 23 (95.83%) | 0.89 | - |
| acting seat | 25 | 11 (44.00%) | 1 (4.00%) | 13 (52.00%) | - | - |
| to call | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 0.86 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1039 | 406 (39.08%) | 20 (1.92%) | 613 (59.00%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.865 / 2.109 / 2.189 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.202 / 0.255 / 0.262 |
| residual | 0.166 / 0.188 / 0.188 |
| sharpness | 399.715 / 645.789 / 658.053 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 602 worse, 1 better, 433 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 114 | 2 | 0 | 0 | 0 | 0 | 0 |
| stack | 147 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 109 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 6 | 0 |
| board rank | 1 | 0 | 0 | 0 | 4 | 5 | 0 |
| board suit | 0 | 0 | 0 | 0 | 3 | 5 | 0 |
| board count | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 13 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 601 | 2 | 0 | 0 | 7 | 22 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1195.7 / 2737.0 / 2959.4 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 119.6 / 292.8 / 325.7 | 30 |
| camera path: tone | 11.9 / 25.6 / 26.1 | 30 |
| camera path: warp | 7.8 / 17.5 / 32.9 | 30 |
| reader: cards | 124.8 / 269.9 / 295.4 | 30 |
| reader: layout | 2514.0 / 12029.1 / 14781.8 | 30 |
| reader: ocr | 2770.0 / 4868.1 / 6100.9 | 30 |
| read (whole, confirmations included) | 5433.0 / 14240.0 / 17497.7 | 30 |
| end to end (acquire + read) | 7484.1 / 15720.2 / 18808.2 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 8620.8 / 19565.0 / 24856.1.
Whole run (both reads of every picture, stability reads): CPU 312.3 s (10411 ms per picture), wall 258.9 s, peak memory of the process so far 935 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 2
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 4, true None
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 1.0
- board count | capture: examples/camera_phone-hard/board_count_capture_0.png: read 0, true 3
- board rank | capture: examples/camera_phone-hard/board_rank_capture_0.png: read '9', true '3'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_0.png: read None, true '8'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_1.png: read None, true '2'
- board rank | card recognition: examples/camera_phone-hard/board_rank_card_2.png: read None, true '3'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_0.png: read 'guess 9', true '8'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_1.png: read 'guess 9', true '2'
- board rank | not learned yet: examples/camera_phone-hard/board_rank_not_2.png: read 'guess 9', true '3'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_1.png: read None, true 'c'
- board suit | card recognition: examples/camera_phone-hard/board_suit_card_2.png: read None, true 'h'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_0.png: read 'guess s', true 's'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_1.png: read 'guess c', true 'c'
- board suit | not learned yet: examples/camera_phone-hard/board_suit_not_2.png: read 'guess h', true 'h'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_0.png: read 'guess T', true 'T'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_1.png: read 'guess 9', true '9'
- hero rank | not learned yet: examples/camera_phone-hard/hero_rank_not_2.png: read 'guess T', true 'T'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_0.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_1.png: read 'guess c', true 'c'
- hero suit | not learned yet: examples/camera_phone-hard/hero_suit_not_2.png: read 'guess s', true 'c'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read None, true 'HJ'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'CO'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read None, true 'BTN'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 8.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Jasper'
- seat | layout: examples/camera_phone-hard/seat_layout_0.png: read '357,618.001log', true None
- seat | layout: examples/camera_phone-hard/seat_layout_1.png: read '357.618.001-log', true None
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0
- to call | capture: examples/camera_phone-hard/to_call_capture_0.png: read None, true 2.0
- to call | capture: examples/camera_phone-hard/to_call_capture_1.png: read None, true 2.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308003; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 181 | 83 (45.86%) | 1 (0.55%) | 97 (53.59%) | - | - |
| stack | 180 | 57 (31.67%) | 4 (2.22%) | 119 (66.11%) | 0.92 | 0.91 |
| bet | 145 | 113 (77.93%) | 4 (2.76%) | 28 (19.31%) | 0.77 | 0.78 |
| in hand | 135 | 33 (24.44%) | 4 (2.96%) | 98 (72.59%) | 0.78 | 0.75 |
| position | 162 | 1 (0.62%) | 6 (3.70%) | 155 (95.68%) | 0.83 | 0.83 |
| hero rank | 48 | 6 (12.50%) | 0 (0.00%) | 42 (87.50%) | 1.00 | - |
| hero suit | 48 | 6 (12.50%) | 0 (0.00%) | 42 (87.50%) | 1.00 | - |
| board rank | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board suit | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board count | 24 | 18 (75.00%) | 6 (25.00%) | 0 (0.00%) | - | - |
| pot | 24 | 0 (0.00%) | 2 (8.33%) | 22 (91.67%) | - | 0.85 |
| acting seat | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| to call | 6 | 3 (50.00%) | 0 (0.00%) | 3 (50.00%) | 0.90 | - |
| hero to act | 24 | 21 (87.50%) | 0 (0.00%) | 3 (12.50%) | 0.90 | - |
| **all fields** | 1037 | 341 (32.88%) | 27 (2.60%) | 669 (64.51%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 1 (3.70%) | 26 (96.30%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 0.954 / 6.109 / 7.117 |
| glare | 0.448 / 0.681 / 0.691 |
| exposure | 0.552 / 0.718 / 0.733 |
| residual | 0.057 / 0.061 / 0.061 |
| sharpness | 85.229 / 210.045 / 282.221 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 665 worse, 0 better, 371 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 97 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 123 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 32 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 102 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 161 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 36 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 36 | 0 | 0 | 0 | 6 | 0 | 0 |
| board rank | 9 | 0 | 0 | 0 | 9 | 0 | 0 |
| board suit | 9 | 0 | 0 | 0 | 9 | 0 | 0 |
| board count | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 665 | 1 | 0 | 0 | 30 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 679.0 / 1648.7 / 2324.4 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 68.5 / 202.0 / 303.5 | 30 |
| camera path: tone | 7.5 / 22.3 / 27.6 | 30 |
| camera path: warp | 5.5 / 12.4 / 16.3 | 30 |
| reader: cards | 52.0 / 246.0 / 932.8 | 30 |
| reader: layout | 274.7 / 810.2 / 954.0 | 30 |
| reader: ocr | 1255.6 / 3212.0 / 3704.0 | 30 |
| read (whole, confirmations included) | 1744.4 / 4563.8 / 5405.7 | 30 |
| end to end (acquire + read) | 2505.3 / 6227.2 / 6428.3 | 30 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3446.6 / 7077.6 / 7862.1.
Whole run (both reads of every picture, stability reads): CPU 124.0 s (4133 ms per picture), wall 98.2 s, peak memory of the process so far 935 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 1
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read 2.0, true 0.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read 0.0, true 1.0
- board count | capture: examples/camera_bad_tone/board_count_capture_0.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_1.png: read 0, true 3
- board count | capture: examples/camera_bad_tone/board_count_capture_2.png: read 0, true 3
- board rank | capture: examples/camera_bad_tone/board_rank_capture_0.png: read None, true '8'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_1.png: read None, true '2'
- board rank | capture: examples/camera_bad_tone/board_rank_capture_2.png: read None, true '3'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_0.png: read None, true '8'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_1.png: read None, true '2'
- board rank | card recognition: examples/camera_bad_tone/board_rank_card_2.png: read None, true '3'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_0.png: read None, true 's'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_1.png: read None, true 'c'
- board suit | capture: examples/camera_bad_tone/board_suit_capture_2.png: read None, true 'h'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_0.png: read None, true 's'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_1.png: read None, true 'c'
- board suit | card recognition: examples/camera_bad_tone/board_suit_card_2.png: read None, true 'h'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true 'T'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_0.png: read None, true 'T'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_1.png: read None, true '9'
- hero rank | card recognition: examples/camera_bad_tone/hero_rank_card_2.png: read None, true 'T'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'c'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_0.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_1.png: read None, true 'c'
- hero suit | card recognition: examples/camera_bad_tone/hero_suit_card_2.png: read None, true 'c'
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
- pot | capture: examples/camera_bad_tone/pot_capture_2.png: read None, true 8.0
- seat | capture: examples/camera_bad_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_bad_tone/seat_capture_2.png: read None, true 'Rhea'
- seat | layout: examples/camera_bad_tone/seat_layout_0.png: read 'Emptys', true None
- stack | capture: examples/camera_bad_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad_tone/stack_capture_2.png: read 19.0, true 200.0
- to call | capture: examples/camera_bad_tone/to_call_capture_0.png: read None, true 7.0
- to call | capture: examples/camera_bad_tone/to_call_capture_1.png: read None, true 7.0
- to call | capture: examples/camera_bad_tone/to_call_capture_2.png: read None, true 7.0

## Channel: camera:bad (camera_sim profile bad, rig seed 1308003; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 0 (0.00%) | 0 (0.00%) | 180 (100.00%) | - | - |
| stack | 180 | 0 (0.00%) | 0 (0.00%) | 180 (100.00%) | - | - |
| bet | 145 | 111 (76.55%) | 0 (0.00%) | 34 (23.45%) | - | - |
| in hand | 135 | 0 (0.00%) | 0 (0.00%) | 135 (100.00%) | - | - |
| position | 162 | 0 (0.00%) | 0 (0.00%) | 162 (100.00%) | - | - |
| hero rank | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) | - | - |
| hero suit | 48 | 0 (0.00%) | 0 (0.00%) | 48 (100.00%) | - | - |
| board rank | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board suit | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| board count | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | - | - |
| pot | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| acting seat | 24 | 0 (0.00%) | 0 (0.00%) | 24 (100.00%) | - | - |
| to call | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero to act | 24 | 18 (75.00%) | 0 (0.00%) | 6 (25.00%) | - | - |
| **all fields** | 1036 | 147 (14.19%) | 0 (0.00%) | 889 (85.81%) |  |  |
| button (the button seat's position, counted above) | 27 | 0 (0.00%) | 0 (0.00%) | 27 (100.00%) |  |  |

Complete game states (every field correct): 0/30 (0.00%)

Pictures refused by the channel: 30/30 (glare 18, blurred 12). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 0 accepted pictures alone: 0.00% correct, 0 incorrect, 0 missing; complete game states 0/0.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 0.954 / 6.109 / 7.117 |
| glare | 0.448 / 0.681 / 0.691 |
| exposure | 0.552 / 0.718 / 0.733 |
| residual | 0.057 / 0.061 / 0.061 |
| sharpness | 85.229 / 210.045 / 282.221 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 180 | 180 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.82 | - |
| in hand | 135 | 135 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 162 | 162 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| hero suit | 48 | 42 (87.50%) | 0 (0.00%) | 6 (12.50%) | 1.00 | - |
| board rank | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board suit | 18 | 9 (50.00%) | 0 (0.00%) | 9 (50.00%) | 1.00 | - |
| board count | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| acting seat | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| to call | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.84 | - |
| hero to act | 24 | 24 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 1053 | 1023 (97.15%) | 0 (0.00%) | 30 (2.85%) |  |  |
| button (the button seat's position, counted above) | 27 | 27 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 24/30 (80.00%)

Paired, field by field against the read as drawn: 859 worse, 0 better, 177 the same.
Reads as drawn shared with an earlier channel: 30; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 180 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 180 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 34 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 135 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 162 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 42 | 0 | 0 | 0 | 6 | 0 | 0 |
| hero suit | 42 | 0 | 0 | 0 | 6 | 0 | 0 |
| board rank | 9 | 0 | 0 | 0 | 9 | 0 | 0 |
| board suit | 9 | 0 | 0 | 0 | 9 | 0 | 0 |
| board count | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 24 | 0 | 0 | 0 | 0 | 0 | 0 |
| to call | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 859 | 0 | 0 | 0 | 30 | 0 | 0 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1097.6 / 1987.1 / 2523.1 | 30 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 30 |
| camera path: quality | 93.2 / 236.5 / 322.7 | 30 |
| camera path: tone | 9.2 / 20.9 / 35.5 | 30 |
| camera path: warp | 7.3 / 17.0 / 18.0 | 30 |
| read (whole, confirmations included) | - / - / - | 0 |
| end to end (acquire + read) | - / - / - | 0 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 656.2 / 1235.7 / 1405.3.
Whole run (both reads of every picture, stability reads): CPU 22.6 s (753 ms per picture), wall 38.5 s, peak memory of the process so far 935 MB.

Examples (pictures as the channel delivered them):


## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1805 | 1206 (66.81%) | 5 (0.28%) | 594 (32.91%) | - | - |
| stack | 1800 | 1017 (56.50%) | 23 (1.28%) | 760 (42.22%) | 0.92 | 0.88 |
| bet | 1509 | 1327 (87.94%) | 25 (1.66%) | 157 (10.40%) | 0.81 | 0.76 |
| in hand | 1350 | 766 (56.74%) | 51 (3.78%) | 533 (39.48%) | 0.78 | 0.75 |
| position | 1620 | 564 (34.81%) | 54 (3.33%) | 1002 (61.85%) | 0.83 | 0.83 |
| hero rank | 480 | 338 (70.42%) | 0 (0.00%) | 142 (29.58%) | 1.00 | - |
| hero suit | 480 | 338 (70.42%) | 0 (0.00%) | 142 (29.58%) | 1.00 | - |
| board rank | 180 | 75 (41.67%) | 4 (2.22%) | 101 (56.11%) | 1.00 | 1.00 |
| board suit | 180 | 79 (43.89%) | 0 (0.00%) | 101 (56.11%) | 1.00 | - |
| board count | 240 | 225 (93.75%) | 9 (3.75%) | 6 (2.50%) | - | - |
| pot | 240 | 94 (39.17%) | 8 (3.33%) | 138 (57.50%) | 0.86 | 0.86 |
| acting seat | 242 | 154 (63.64%) | 6 (2.48%) | 82 (33.88%) | - | - |
| to call | 60 | 47 (78.33%) | 0 (0.00%) | 13 (21.67%) | 0.89 | - |
| hero to act | 240 | 231 (96.25%) | 0 (0.00%) | 9 (3.75%) | 0.94 | - |
| **all fields** | 10426 | 6461 (61.97%) | 185 (1.77%) | 3780 (36.26%) |  |  |
| button (the button seat's position, counted above) | 270 | 100 (37.04%) | 6 (2.22%) | 164 (60.74%) |  |  |

Complete game states (every field correct): 55/300 (18.33%)
