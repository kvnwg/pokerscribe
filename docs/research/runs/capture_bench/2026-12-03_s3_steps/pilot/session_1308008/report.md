# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: stock, lvtext, ninemax
- hands per layout: 1
- seed: 1308008
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: camera:phone-nominal:raw (camera_sim profile phone-nominal, rig seed 1308008; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 20 | 12 (60.00%) | 2 (10.00%) | 6 (30.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 689 | 681 (98.84%) | 2 (0.29%) | 6 (0.87%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 16/24 (66.67%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 5 worse, 0 better, 682 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 5 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 844.6 / 1966.4 / 2618.7 | 24 |
| reader: cards | 16.2 / 95.2 / 119.5 | 24 |
| reader: layout | 542.2 / 992.8 / 1258.1 | 24 |
| reader: ocr | 2278.0 / 4694.0 / 5648.3 | 24 |
| read (whole, confirmations included) | 2982.7 / 6784.3 / 7414.9 | 24 |
| end to end (acquire + read) | 4117.5 / 7878.6 / 8431.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4807.6 / 9269.6 / 9474.7.
Whole run (both reads of every picture, stability reads): CPU 241.8 s (10074 ms per picture), wall 181.5 s, peak memory of the process so far 727 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_raw/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_raw/acting_seat_reader_2.png: read 0, true None

## Channel: camera:phone-nominal:geom (camera_sim profile phone-nominal, rig seed 1308008; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 123 (97.62%) | 3 (2.38%) | 0 (0.00%) | 0.78 | 0.78 |
| in hand | 105 | 104 (99.05%) | 1 (0.95%) | 0 (0.00%) | 0.78 | 0.75 |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 20 | 12 (60.00%) | 2 (10.00%) | 6 (30.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 689 | 677 (98.26%) | 6 (0.87%) | 6 (0.87%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 14/24 (58.33%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.016 / 1.074 / 1.089 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.246 / 0.251 |
| residual | 0.066 / 0.067 / 0.067 |
| sharpness | 319.522 / 588.003 / 644.610 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 9 worse, 0 better, 678 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| bet | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 9 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1062.9 / 1974.6 / 2136.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 101.9 / 155.4 / 205.7 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 6.8 / 16.7 / 19.5 | 24 |
| reader: cards | 11.8 / 124.2 / 163.8 | 24 |
| reader: layout | 454.2 / 865.0 / 1040.2 | 24 |
| reader: ocr | 2188.0 / 3152.8 / 3391.0 | 24 |
| read (whole, confirmations included) | 2925.4 / 5946.7 / 6458.4 | 24 |
| end to end (acquire + read) | 4250.4 / 6773.0 / 7372.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4615.6 / 8903.6 / 11481.1.
Whole run (both reads of every picture, stability reads): CPU 127.3 s (5305 ms per picture), wall 103.2 s, peak memory of the process so far 729 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_geom/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_geom/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_0.png: read 92.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_1.png: read 0.0, true 2.0
- bet | capture: examples/camera_phone-nominal_geom/bet_capture_2.png: read 0.0, true 2.0
- in hand | capture: examples/camera_phone-nominal_geom/in_hand_capture_0.png: read False, true True

## Channel: camera:phone-nominal:tone (camera_sim profile phone-nominal, rig seed 1308008; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | - | - |
| stack | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.92 | - |
| bet | 126 | 122 (96.83%) | 1 (0.79%) | 3 (2.38%) | 0.78 | 0.85 |
| in hand | 105 | 98 (93.33%) | 2 (1.90%) | 5 (4.76%) | 0.78 | 0.75 |
| position | 126 | 109 (86.51%) | 7 (5.56%) | 10 (7.94%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 20 | 12 (60.00%) | 2 (10.00%) | 6 (30.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 689 | 643 (93.32%) | 12 (1.74%) | 34 (4.93%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.049 / 1.125 / 1.138 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.246 / 0.251 |
| residual | 0.066 / 0.067 / 0.067 |
| sharpness | 426.046 / 589.057 / 644.710 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 43 worse, 0 better, 644 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 43 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 926.8 / 1609.0 / 2234.9 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 61.5 / 206.8 / 227.2 | 24 |
| camera path: tone | 8.9 / 19.2 / 28.5 | 24 |
| camera path: warp | 7.7 / 16.1 / 22.6 | 24 |
| reader: cards | 11.8 / 114.4 / 170.2 | 24 |
| reader: layout | 754.6 / 1308.2 / 1446.4 | 24 |
| reader: ocr | 1935.1 / 2630.9 / 2855.3 | 24 |
| read (whole, confirmations included) | 2795.0 / 6189.9 / 8044.5 | 24 |
| end to end (acquire + read) | 3951.8 / 7311.7 / 9351.8 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4665.5 / 9262.1 / 11611.2.
Whole run (both reads of every picture, stability reads): CPU 129.1 s (5381 ms per picture), wall 104.7 s, peak memory of the process so far 729 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal_tone/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_0.png: read 92.0, true 2.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal_tone/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-nominal_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal_tone/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal_tone/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal_tone/position_capture_2.png: read None, true 'CO'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal_tone/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-nominal (camera_sim profile phone-nominal, rig seed 1308008; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | - | - |
| stack | 144 | 139 (96.53%) | 0 (0.00%) | 5 (3.47%) | 0.92 | - |
| bet | 126 | 122 (96.83%) | 1 (0.79%) | 3 (2.38%) | 0.78 | 0.85 |
| in hand | 105 | 98 (93.33%) | 2 (1.90%) | 5 (4.76%) | 0.78 | 0.75 |
| position | 126 | 109 (86.51%) | 7 (5.56%) | 10 (7.94%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 20 | 12 (60.00%) | 2 (10.00%) | 6 (30.00%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.89 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| **all fields** | 689 | 643 (93.32%) | 12 (1.74%) | 34 (4.93%) |  |  |
| button (the button seat's position, counted above) | 21 | 20 (95.24%) | 0 (0.00%) | 1 (4.76%) |  |  |

Complete game states (every field correct): 11/24 (45.83%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.049 / 1.125 / 1.138 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.182 / 0.246 / 0.251 |
| residual | 0.066 / 0.067 / 0.067 |
| sharpness | 426.046 / 589.057 / 644.710 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 43 worse, 0 better, 644 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 5 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 7 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 17 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 5 | 0 | 0 | 0 | 0 | 0 | 3 |
| **all** | 43 | 0 | 0 | 0 | 0 | 0 | 3 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 858.7 / 1383.6 / 1470.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 68.6 / 172.1 / 277.5 | 24 |
| camera path: tone | 6.9 / 17.7 / 27.1 | 24 |
| camera path: warp | 6.4 / 16.7 / 21.1 | 24 |
| reader: cards | 9.2 / 198.3 / 308.3 | 24 |
| reader: layout | 677.3 / 1016.0 / 1103.0 | 24 |
| reader: ocr | 1862.8 / 2903.7 / 3479.3 | 24 |
| read (whole, confirmations included) | 2521.0 / 6699.8 / 8329.7 | 24 |
| end to end (acquire + read) | 3716.4 / 7445.5 / 8945.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 4548.6 / 9498.6 / 11717.3.
Whole run (both reads of every picture, stability reads): CPU 124.4 s (5184 ms per picture), wall 99.9 s, peak memory of the process so far 729 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_phone-nominal/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_1.png: read None, true 0
- acting seat | reader (not isolated): examples/camera_phone-nominal/acting_seat_reader_2.png: read 0, true None
- bet | capture: examples/camera_phone-nominal/bet_capture_0.png: read 92.0, true 2.0
- bet | capture: examples/camera_phone-nominal/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_phone-nominal/bet_capture_2.png: read None, true 1.0
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_phone-nominal/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-nominal/position_capture_0.png: read 'HJ', true 'UTG'
- position | capture: examples/camera_phone-nominal/position_capture_1.png: read 'CO', true 'HJ'
- position | capture: examples/camera_phone-nominal/position_capture_2.png: read None, true 'CO'
- seat | capture: examples/camera_phone-nominal/seat_capture_0.png: read None, true 'Quinn'
- seat | capture: examples/camera_phone-nominal/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-nominal/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-nominal/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-nominal/stack_capture_1.png: read None, true 199.0
- stack | capture: examples/camera_phone-nominal/stack_capture_2.png: read None, true 199.0

## Channel: camera:phone-hard:raw (camera_sim profile phone-hard, rig seed 1308008; unmodified frame cut to the table (configuration A))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 131 (90.97%) | 0 (0.00%) | 13 (9.03%) | - | - |
| stack | 144 | 103 (71.53%) | 6 (4.17%) | 35 (24.31%) | 0.91 | 0.84 |
| bet | 126 | 88 (69.84%) | 15 (11.90%) | 23 (18.25%) | 0.77 | 0.76 |
| in hand | 105 | 83 (79.05%) | 9 (8.57%) | 13 (12.38%) | 0.77 | 0.76 |
| position | 126 | 93 (73.81%) | 4 (3.17%) | 29 (23.02%) | 0.83 | 0.83 |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 534 (77.73%) | 34 (4.95%) | 119 (17.32%) |  |  |
| button (the button seat's position, counted above) | 21 | 17 (80.95%) | 0 (0.00%) | 4 (19.05%) |  |  |

Complete game states (every field correct): 3/24 (12.50%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 152 worse, 0 better, 535 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 41 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 38 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 22 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 33 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 152 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 751.5 / 1720.0 / 2125.3 | 24 |
| reader: cards | 5.2 / 90.0 / 99.3 | 24 |
| reader: layout | 375.4 / 850.0 / 1027.9 | 24 |
| reader: ocr | 2458.5 / 5245.1 / 5415.0 | 24 |
| read (whole, confirmations included) | 3046.4 / 6675.3 / 10532.7 | 24 |
| end to end (acquire + read) | 4218.6 / 7182.3 / 11340.3 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5438.4 / 12330.7 / 17583.7.
Whole run (both reads of every picture, stability reads): CPU 166.3 s (6930 ms per picture), wall 115.3 s, peak memory of the process so far 729 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_0.png: read None, true 5
- acting seat | capture: examples/camera_phone-hard_raw/acting_seat_capture_1.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_raw/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_0.png: read 2.0, true 0.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_raw/bet_capture_2.png: read 2.0, true 0.0
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_raw/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_raw/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_raw/position_capture_1.png: read None, true 'BB'
- position | capture: examples/camera_phone-hard_raw/position_capture_2.png: read None, true 'UTG'
- pot | capture: examples/camera_phone-hard_raw/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_raw/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_raw/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_1.png: read None, true 'Toby'
- seat | capture: examples/camera_phone-hard_raw/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_phone-hard_raw/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_raw/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:geom (camera_sim profile phone-hard, rig seed 1308008; geometry only: chart corners and warp; no tone table, the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 131 (90.97%) | 0 (0.00%) | 13 (9.03%) | - | - |
| stack | 144 | 113 (78.47%) | 1 (0.69%) | 30 (20.83%) | 0.92 | 0.80 |
| bet | 126 | 106 (84.13%) | 5 (3.97%) | 15 (11.90%) | 0.78 | 0.73 |
| in hand | 105 | 77 (73.33%) | 17 (16.19%) | 11 (10.48%) | 0.78 | 0.75 |
| position | 126 | 103 (81.75%) | 7 (5.56%) | 16 (12.70%) | 0.83 | 0.83 |
| hero rank | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 1.00 | - |
| hero suit | 6 | 4 (66.67%) | 0 (0.00%) | 2 (33.33%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 2 (66.67%) | 0 (0.00%) | 1 (33.33%) | 0.85 | - |
| acting seat | 18 | 15 (83.33%) | 0 (0.00%) | 3 (16.67%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.90 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 564 (82.10%) | 30 (4.37%) | 93 (13.54%) |  |  |
| button (the button seat's position, counted above) | 21 | 19 (90.48%) | 0 (0.00%) | 2 (9.52%) |  |  |

Complete game states (every field correct): 10/24 (41.67%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.463 / 1.643 / 1.790 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.185 / 0.236 / 0.237 |
| residual | 0.161 / 0.162 / 0.162 |
| sharpness | 96.734 / 177.280 / 214.050 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 122 worse, 0 better, 565 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 13 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 31 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 20 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 28 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 23 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 2 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 1 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 2 | 0 | 0 | 0 | 0 | 0 | 1 |
| **all** | 122 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 659.2 / 2207.6 / 2459.1 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 90.3 / 186.7 / 266.2 | 24 |
| camera path: tone | 0.0 / 0.0 / 0.0 | 24 |
| camera path: warp | 5.7 / 17.5 / 20.2 | 24 |
| reader: cards | 8.1 / 43.9 / 124.0 | 24 |
| reader: layout | 485.7 / 883.4 / 946.4 | 24 |
| reader: ocr | 2564.2 / 5524.8 / 6630.3 | 24 |
| read (whole, confirmations included) | 3081.0 / 7959.9 / 9356.7 | 24 |
| end to end (acquire + read) | 3818.5 / 9082.0 / 10086.7 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 5356.6 / 12332.7 / 17290.2.
Whole run (both reads of every picture, stability reads): CPU 162.0 s (6750 ms per picture), wall 117.3 s, peak memory of the process so far 734 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_phone-hard_geom/acting_seat_capture_1.png: read None, true 5
- acting seat | reader (not isolated): examples/camera_phone-hard_geom/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_phone-hard_geom/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_phone-hard_geom/hero_rank_capture_1.png: read None, true '5'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_geom/hero_suit_capture_1.png: read None, true 'd'
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_phone-hard_geom/in_hand_capture_2.png: read False, true True
- position | capture: examples/camera_phone-hard_geom/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_geom/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_geom/position_capture_2.png: read 'SB', true 'BB'
- pot | capture: examples/camera_phone-hard_geom/pot_capture_0.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_geom/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_1.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_geom/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_geom/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_geom/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard:tone (camera_sim profile phone-hard, rig seed 1308008; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 79 (54.86%) | 0 (0.00%) | 65 (45.14%) | - | - |
| stack | 144 | 50 (34.72%) | 2 (1.39%) | 92 (63.89%) | 0.91 | 0.88 |
| bet | 126 | 97 (76.98%) | 7 (5.56%) | 22 (17.46%) | 0.78 | 0.77 |
| in hand | 105 | 29 (27.62%) | 13 (12.38%) | 63 (60.00%) | 0.79 | 0.75 |
| position | 126 | 26 (20.63%) | 11 (8.73%) | 89 (70.63%) | 0.83 | 0.83 |
| hero rank | 6 | 2 (33.33%) | 2 (33.33%) | 2 (33.33%) | 1.00 | 1.00 |
| hero suit | 6 | 2 (33.33%) | 2 (33.33%) | 2 (33.33%) | 1.00 | 1.00 |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 19 | 10 (52.63%) | 2 (10.53%) | 7 (36.84%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 688 | 304 (44.19%) | 39 (5.67%) | 345 (50.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 6 (28.57%) | 1 (4.76%) | 14 (66.67%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.582 / 1.764 / 1.925 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.185 / 0.236 / 0.237 |
| residual | 0.161 / 0.162 / 0.162 |
| sharpness | 384.891 / 489.469 / 504.795 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 382 worse, 0 better, 305 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 65 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 94 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 76 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 382 | 0 | 0 | 0 | 0 | 0 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 1121.7 / 1933.5 / 2223.4 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 106.2 / 168.4 / 179.3 | 24 |
| camera path: tone | 8.3 / 24.2 / 26.2 | 24 |
| camera path: warp | 6.3 / 16.4 / 16.9 | 24 |
| reader: cards | 7.8 / 75.5 / 85.1 | 24 |
| reader: layout | 2009.9 / 16269.8 / 17216.0 | 24 |
| reader: ocr | 2664.9 / 4364.6 / 5377.8 | 24 |
| read (whole, confirmations included) | 6628.6 / 18495.2 / 19067.2 | 24 |
| end to end (acquire + read) | 7967.3 / 20397.1 / 20677.5 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 9278.4 / 26717.0 / 27385.5.
Whole run (both reads of every picture, stability reads): CPU 349.6 s (14567 ms per picture), wall 249.8 s, peak memory of the process so far 734 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_0.png: read 0, true 4
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard_tone/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard_tone/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-hard_tone/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard_tone/hero_rank_capture_2.png: read '5', true '9'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard_tone/hero_suit_capture_2.png: read 'd', true 'h'
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard_tone/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard_tone/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard_tone/position_capture_2.png: read 'SB', true 'BB'
- pot | capture: examples/camera_phone-hard_tone/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard_tone/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard_tone/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard_tone/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard_tone/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard_tone/stack_capture_2.png: read None, true 200.0

## Channel: camera:phone-hard (camera_sim profile phone-hard, rig seed 1308008; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 79 (54.86%) | 0 (0.00%) | 65 (45.14%) | - | - |
| stack | 144 | 50 (34.72%) | 2 (1.39%) | 92 (63.89%) | 0.91 | 0.88 |
| bet | 126 | 97 (76.98%) | 7 (5.56%) | 22 (17.46%) | 0.78 | 0.77 |
| in hand | 105 | 29 (27.62%) | 13 (12.38%) | 63 (60.00%) | 0.79 | 0.75 |
| position | 126 | 26 (20.63%) | 11 (8.73%) | 89 (70.63%) | 0.83 | 0.83 |
| hero rank | 6 | 2 (33.33%) | 2 (33.33%) | 2 (33.33%) | 1.00 | 1.00 |
| hero suit | 6 | 2 (33.33%) | 2 (33.33%) | 2 (33.33%) | 1.00 | 1.00 |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 19 | 10 (52.63%) | 2 (10.53%) | 7 (36.84%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.91 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| **all fields** | 688 | 304 (44.19%) | 39 (5.67%) | 345 (50.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 6 (28.57%) | 1 (4.76%) | 14 (66.67%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 1.582 / 1.764 / 1.925 |
| glare | 0.000 / 0.000 / 0.000 |
| exposure | 0.185 / 0.236 / 0.237 |
| residual | 0.161 / 0.162 / 0.162 |
| sharpness | 384.891 / 489.469 / 504.795 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 382 worse, 0 better, 305 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 65 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 94 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 29 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 76 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 100 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 4 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 7 | 0 | 0 | 0 | 0 | 0 | 2 |
| **all** | 382 | 0 | 0 | 0 | 0 | 0 | 2 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 840.7 / 1641.2 / 2233.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 104.3 / 207.7 / 341.8 | 24 |
| camera path: tone | 10.5 / 17.7 / 29.5 | 24 |
| camera path: warp | 5.5 / 15.8 / 16.9 | 24 |
| reader: cards | 9.1 / 99.7 / 111.5 | 24 |
| reader: layout | 1397.3 / 15912.6 / 16579.6 | 24 |
| reader: ocr | 2666.4 / 3879.4 / 4282.0 | 24 |
| read (whole, confirmations included) | 5303.7 / 18408.0 / 18882.9 | 24 |
| end to end (acquire + read) | 6403.0 / 19535.9 / 19802.0 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 9243.2 / 26626.3 / 26869.4.
Whole run (both reads of every picture, stability reads): CPU 342.8 s (14282 ms per picture), wall 245.5 s, peak memory of the process so far 800 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_0.png: read 0, true 4
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_1.png: read None, true 0
- acting seat | capture: examples/camera_phone-hard/acting_seat_capture_2.png: read None, true 1
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_0.png: read 0, true None
- acting seat | reader (not isolated): examples/camera_phone-hard/acting_seat_reader_1.png: read None, true 0
- bet | capture: examples/camera_phone-hard/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_1.png: read 91.0, true 1.0
- bet | capture: examples/camera_phone-hard/bet_capture_2.png: read None, true 2.0
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_phone-hard/hero_rank_capture_2.png: read '5', true '9'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_phone-hard/hero_suit_capture_2.png: read 'd', true 'h'
- in hand | capture: examples/camera_phone-hard/in_hand_capture_0.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_1.png: read False, true True
- in hand | capture: examples/camera_phone-hard/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_phone-hard/position_capture_0.png: read 'BB', true 'UTG'
- position | capture: examples/camera_phone-hard/position_capture_1.png: read None, true 'SB'
- position | capture: examples/camera_phone-hard/position_capture_2.png: read 'SB', true 'BB'
- pot | capture: examples/camera_phone-hard/pot_capture_0.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_1.png: read None, true 3.0
- pot | capture: examples/camera_phone-hard/pot_capture_2.png: read None, true 3.0
- seat | capture: examples/camera_phone-hard/seat_capture_0.png: read None, true 'Jasper'
- seat | capture: examples/camera_phone-hard/seat_capture_1.png: read None, true 'Rhea'
- seat | capture: examples/camera_phone-hard/seat_capture_2.png: read None, true 'Rhea'
- stack | capture: examples/camera_phone-hard/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_phone-hard/stack_capture_2.png: read None, true 200.0

## Channel: camera:bad:tone (camera_sim profile bad, rig seed 1308008; geometry and the tone table; the gate open (S3))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 37 (25.69%) | 0 (0.00%) | 107 (74.31%) | - | - |
| stack | 144 | 17 (11.81%) | 0 (0.00%) | 127 (88.19%) | 0.91 | - |
| bet | 126 | 84 (66.67%) | 2 (1.59%) | 40 (31.75%) | 0.75 | 0.80 |
| in hand | 105 | 1 (0.95%) | 0 (0.00%) | 104 (99.05%) | 0.75 | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| **all fields** | 687 | 142 (20.67%) | 2 (0.29%) | 543 (79.04%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.985 / 7.171 / 7.380 |
| glare | 0.000 / 0.825 / 0.833 |
| exposure | 0.211 / 0.794 / 0.800 |
| residual | 0.061 / 0.062 / 0.062 |
| sharpness | 93.357 / 247.964 / 252.951 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 544 worse, 0 better, 143 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 107 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 127 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 104 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 544 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 876.2 / 2148.7 / 2198.8 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.4 | 24 |
| camera path: quality | 86.4 / 209.3 / 229.5 | 24 |
| camera path: tone | 8.6 / 29.8 / 31.4 | 24 |
| camera path: warp | 6.5 / 16.7 / 19.8 | 24 |
| reader: cards | 11.3 / 185.6 / 369.0 | 24 |
| reader: layout | 560.8 / 1315.0 / 1392.0 | 24 |
| reader: ocr | 1084.1 / 2038.2 / 2373.7 | 24 |
| read (whole, confirmations included) | 1744.9 / 2505.3 / 3599.4 | 24 |
| end to end (acquire + read) | 3051.1 / 4533.8 / 4765.4 | 24 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3424.8 / 4059.9 / 4251.2.
Whole run (both reads of every picture, stability reads): CPU 83.5 s (3480 ms per picture), wall 75.0 s, peak memory of the process so far 800 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_0.png: read None, true 1
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_1.png: read None, true 2
- acting seat | capture: examples/camera_bad_tone/acting_seat_capture_2.png: read None, true 3
- acting seat | reader (not isolated): examples/camera_bad_tone/acting_seat_reader_0.png: read None, true 0
- bet | capture: examples/camera_bad_tone/bet_capture_0.png: read None, true 1.0
- bet | capture: examples/camera_bad_tone/bet_capture_1.png: read None, true 2.0
- bet | capture: examples/camera_bad_tone/bet_capture_2.png: read None, true 1.0
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_0.png: read None, true '9'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_1.png: read None, true '5'
- hero rank | capture: examples/camera_bad_tone/hero_rank_capture_2.png: read None, true '9'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_0.png: read None, true 'h'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_1.png: read None, true 'd'
- hero suit | capture: examples/camera_bad_tone/hero_suit_capture_2.png: read None, true 'h'
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_0.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_1.png: read None, true True
- hero to act | capture: examples/camera_bad_tone/hero_to_act_capture_2.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_0.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_1.png: read None, true True
- in hand | capture: examples/camera_bad_tone/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad_tone/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_bad_tone/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_bad_tone/position_capture_2.png: read None, true 'CO'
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

## Channel: camera:bad (camera_sim profile bad, rig seed 1308008; normalized: chart corners, warp, tone table, quality gate (configuration B))

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 2 (1.39%) | 0 (0.00%) | 142 (98.61%) | - | - |
| stack | 144 | 0 (0.00%) | 0 (0.00%) | 144 (100.00%) | - | - |
| bet | 126 | 84 (66.67%) | 0 (0.00%) | 42 (33.33%) | - | - |
| in hand | 105 | 0 (0.00%) | 0 (0.00%) | 105 (100.00%) | - | - |
| position | 126 | 0 (0.00%) | 0 (0.00%) | 126 (100.00%) | - | - |
| hero rank | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| hero suit | 6 | 0 (0.00%) | 0 (0.00%) | 6 (100.00%) | - | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| acting seat | 18 | 0 (0.00%) | 0 (0.00%) | 18 (100.00%) | - | - |
| to call | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| hero to act | 3 | 0 (0.00%) | 0 (0.00%) | 3 (100.00%) | - | - |
| **all fields** | 687 | 89 (12.95%) | 0 (0.00%) | 598 (87.05%) |  |  |
| button (the button seat's position, counted above) | 21 | 0 (0.00%) | 0 (0.00%) | 21 (100.00%) |  |  |

Complete game states (every field correct): 0/24 (0.00%)

Pictures refused by the channel: 22/24 (blurred 16, glare 6). Above, each is an empty read (every field missing, except where the table shows nothing). Over the 2 accepted pictures alone: 18.64% correct, 0 incorrect, 48 missing; complete game states 0/2.

Camera frame quality (app/capture/normalize.py), median / p95 / max:

| Measure | median / p95 / max |
| --- | --- |
| blur | 4.985 / 7.171 / 7.380 |
| glare | 0.000 / 0.825 / 0.833 |
| exposure | 0.211 / 0.794 / 0.800 |
| residual | 0.061 / 0.062 / 0.062 |
| sharpness | 93.357 / 247.964 / 252.951 |

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| stack | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.92 | - |
| bet | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.79 | - |
| in hand | 105 | 105 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.78 | - |
| position | 126 | 126 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.83 | - |
| hero rank | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| hero suit | 6 | 6 (100.00%) | 0 (0.00%) | 0 (0.00%) | 1.00 | - |
| board count | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.85 | - |
| acting seat | 18 | 17 (94.44%) | 0 (0.00%) | 1 (5.56%) | - | - |
| to call | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.88 | - |
| hero to act | 3 | 3 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.94 | - |
| **all fields** | 687 | 686 (99.85%) | 0 (0.00%) | 1 (0.15%) |  |  |
| button (the button seat's position, counted above) | 21 | 21 (100.00%) | 0 (0.00%) | 0 (0.00%) |  |  |

Complete game states (every field correct): 23/24 (95.83%)

Paired, field by field against the read as drawn: 597 worse, 0 better, 90 the same.
Reads as drawn shared with an earlier channel: 24; pictures that differed from the one shared and were read again: 0.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 142 | 0 | 0 | 0 | 0 | 0 | 0 |
| stack | 144 | 0 | 0 | 0 | 0 | 0 | 0 |
| bet | 42 | 0 | 0 | 0 | 0 | 0 | 0 |
| in hand | 105 | 0 | 0 | 0 | 0 | 0 | 0 |
| position | 126 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero rank | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero suit | 6 | 0 | 0 | 0 | 0 | 0 | 0 |
| pot | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| acting seat | 17 | 0 | 0 | 0 | 0 | 0 | 1 |
| to call | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| hero to act | 3 | 0 | 0 | 0 | 0 | 0 | 0 |
| **all** | 597 | 0 | 0 | 0 | 0 | 0 | 1 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (simulated camera, then the camera path) | 733.7 / 1528.0 / 1806.2 | 24 |
| camera path: capture | 0.0 / 0.0 / 0.0 | 24 |
| camera path: quality | 63.5 / 141.4 / 250.7 | 24 |
| camera path: tone | 7.5 / 15.6 / 28.2 | 24 |
| camera path: warp | 7.1 / 15.3 / 21.4 | 24 |
| reader: cards | 5.6 / 7.8 / 8.0 | 2 |
| reader: layout | 843.6 / 1089.7 / 1111.6 | 2 |
| reader: ocr | 811.0 / 997.9 / 1014.6 | 2 |
| read (whole, confirmations included) | 1660.3 / 2091.1 / 2129.4 | 2 |
| end to end (acquire + read) | 2637.9 / 3044.6 / 3080.7 | 2 |


CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 657.0 / 2469.6 / 3246.3.
Whole run (both reads of every picture, stability reads): CPU 23.6 s (985 ms per picture), wall 27.6 s, peak memory of the process so far 800 MB.

Examples (pictures as the channel delivered them):

- acting seat | capture: examples/camera_bad/acting_seat_capture_0.png: read None, true 5
- bet | capture: examples/camera_bad/bet_capture_0.png: read None, true 6.0
- bet | capture: examples/camera_bad/bet_capture_1.png: read None, true 1.0
- bet | capture: examples/camera_bad/bet_capture_2.png: read None, true 2.0
- in hand | capture: examples/camera_bad/in_hand_capture_0.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_1.png: read None, true False
- in hand | capture: examples/camera_bad/in_hand_capture_2.png: read None, true True
- position | capture: examples/camera_bad/position_capture_0.png: read None, true 'UTG'
- position | capture: examples/camera_bad/position_capture_1.png: read None, true 'HJ'
- position | capture: examples/camera_bad/position_capture_2.png: read None, true 'CO'
- seat | capture: examples/camera_bad/seat_capture_0.png: read None, true 'Marlow'
- seat | capture: examples/camera_bad/seat_capture_1.png: read None, true 'Quinn'
- seat | capture: examples/camera_bad/seat_capture_2.png: read None, true 'Jasper'
- stack | capture: examples/camera_bad/stack_capture_0.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_1.png: read None, true 200.0
- stack | capture: examples/camera_bad/stack_capture_2.png: read None, true 200.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 1440 | 1025 (71.18%) | 0 (0.00%) | 415 (28.82%) | - | - |
| stack | 1440 | 899 (62.43%) | 11 (0.76%) | 530 (36.81%) | 0.92 | 0.85 |
| bet | 1260 | 1049 (83.25%) | 41 (3.25%) | 170 (13.49%) | 0.78 | 0.77 |
| in hand | 1050 | 624 (59.43%) | 57 (5.43%) | 369 (35.14%) | 0.78 | 0.75 |
| position | 1260 | 718 (56.98%) | 47 (3.73%) | 495 (39.29%) | 0.83 | 0.83 |
| hero rank | 60 | 38 (63.33%) | 4 (6.67%) | 18 (30.00%) | 1.00 | 1.00 |
| hero suit | 60 | 38 (63.33%) | 4 (6.67%) | 18 (30.00%) | 1.00 | 1.00 |
| board count | 30 | 30 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 30 | 14 (46.67%) | 0 (0.00%) | 16 (53.33%) | 0.85 | - |
| acting seat | 190 | 98 (51.58%) | 12 (6.32%) | 80 (42.11%) | - | - |
| to call | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.90 | - |
| hero to act | 30 | 24 (80.00%) | 0 (0.00%) | 6 (20.00%) | 0.93 | - |
| **all fields** | 6880 | 4581 (66.58%) | 176 (2.56%) | 2123 (30.86%) |  |  |
| button (the button seat's position, counted above) | 210 | 130 (61.90%) | 2 (0.95%) | 78 (37.14%) |  |  |

Complete game states (every field correct): 65/240 (27.08%)
