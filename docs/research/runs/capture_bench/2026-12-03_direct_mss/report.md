# Capture diagnostics

- platform: Linux-6.18.44-fc-v1157-x86_64-with-glibc2.39, Python 3.13.18
- text reader: rapidocr
- layouts: wireframe, green, compact, ninemax, tags, wide, avatars, stock, portrait, levels, eight, lvtext
- hands per layout: 6
- seed: 1
- players: 6
- hero: plays the true table's instruction (same pictures on every channel)

## Channel: direct

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5040 | 5039 (99.98%) | 0 (0.00%) | 1 (0.02%) | - | - |
| stack | 5040 | 5039 (99.98%) | 0 (0.00%) | 1 (0.02%) | 0.92 | - |
| bet | 4608 | 4602 (99.87%) | 2 (0.04%) | 4 (0.09%) | 0.81 | 0.85 |
| in hand | 3840 | 3839 (99.97%) | 0 (0.00%) | 1 (0.03%) | 0.78 | - |
| position | 4608 | 4602 (99.87%) | 0 (0.00%) | 6 (0.13%) | 0.83 | - |
| hero rank | 504 | 429 (85.12%) | 0 (0.00%) | 75 (14.88%) | 1.00 | - |
| hero suit | 504 | 429 (85.12%) | 0 (0.00%) | 75 (14.88%) | 1.00 | - |
| board count | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 252 | 248 (98.41%) | 0 (0.00%) | 4 (1.59%) | 0.86 | - |
| acting seat | 672 | 662 (98.51%) | 0 (0.00%) | 10 (1.49%) | - | - |
| to call | 72 | 72 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 25644 | 25465 (99.30%) | 2 (0.01%) | 177 (0.69%) |  |  |

Complete game states (every field correct): 778/840 (92.62%)

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| in hand | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| position | 0 | 1 | 0 | 0 | 0 | 0 | 5 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 75 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 75 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| **all** | 0 | 4 | 0 | 0 | 0 | 150 | 25 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| reader: cards | 14.9 / 46.9 / 72.2 | 840 |
| reader: layout | 170.1 / 315.6 / 344.2 | 840 |
| reader: ocr | 616.4 / 859.6 / 1720.6 | 840 |
| read (whole, confirmations included) | 821.3 / 1150.2 / 2087.9 | 840 |
| end to end (acquire + read) | 821.3 / 1150.2 / 2087.9 | 840 |

CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 2810.3 / 3932.8 / 5076.6.
Whole run (both reads of every picture, stability reads): CPU 2448.3 s (2915 ms per picture), wall 735.0 s, peak memory of the process so far 582 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/direct/acting_seat_reader_0.png: read None, true 1
- acting seat | reader (not isolated): examples/direct/acting_seat_reader_1.png: read None, true 3
- acting seat | reader (not isolated): examples/direct/acting_seat_reader_2.png: read None, true 2
- bet | reader (not isolated): examples/direct/bet_reader_0.png: read 1.0, true 0.0
- bet | reader (not isolated): examples/direct/bet_reader_1.png: read 1.0, true 0.0
- bet | reader (not isolated): examples/direct/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/direct/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/direct/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/direct/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/direct/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/direct/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/direct/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | layout: examples/direct/in_hand_layout_0.png: read None, true False
- position | layout: examples/direct/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/direct/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/direct/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/direct/position_reader_2.png: read None, true 'CO'
- pot | reader (not isolated): examples/direct/pot_reader_0.png: read None, true 10.0
- pot | reader (not isolated): examples/direct/pot_reader_1.png: read None, true 10.0
- pot | reader (not isolated): examples/direct/pot_reader_2.png: read None, true 10.0
- seat | layout: examples/direct/seat_layout_0.png: read None, true 'Jasper'
- stack | layout: examples/direct/stack_layout_0.png: read None, true 234.0

## Channel: screen (mss, device pixel ratio 1)

| Field (through the channel) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5040 | 5039 (99.98%) | 0 (0.00%) | 1 (0.02%) | - | - |
| stack | 5040 | 5039 (99.98%) | 0 (0.00%) | 1 (0.02%) | 0.92 | - |
| bet | 4608 | 4602 (99.87%) | 2 (0.04%) | 4 (0.09%) | 0.81 | 0.85 |
| in hand | 3840 | 3839 (99.97%) | 0 (0.00%) | 1 (0.03%) | 0.78 | - |
| position | 4608 | 4602 (99.87%) | 0 (0.00%) | 6 (0.13%) | 0.83 | - |
| hero rank | 504 | 429 (85.12%) | 0 (0.00%) | 75 (14.88%) | 1.00 | - |
| hero suit | 504 | 429 (85.12%) | 0 (0.00%) | 75 (14.88%) | 1.00 | - |
| board count | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 252 | 248 (98.41%) | 0 (0.00%) | 4 (1.59%) | 0.86 | - |
| acting seat | 672 | 662 (98.51%) | 0 (0.00%) | 10 (1.49%) | - | - |
| to call | 72 | 72 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 25644 | 25465 (99.30%) | 2 (0.01%) | 177 (0.69%) |  |  |

Complete game states (every field correct): 778/840 (92.62%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5040 | 5039 (99.98%) | 0 (0.00%) | 1 (0.02%) | - | - |
| stack | 5040 | 5039 (99.98%) | 0 (0.00%) | 1 (0.02%) | 0.92 | - |
| bet | 4608 | 4602 (99.87%) | 2 (0.04%) | 4 (0.09%) | 0.81 | 0.85 |
| in hand | 3840 | 3839 (99.97%) | 0 (0.00%) | 1 (0.03%) | 0.78 | - |
| position | 4608 | 4602 (99.87%) | 0 (0.00%) | 6 (0.13%) | 0.83 | - |
| hero rank | 504 | 429 (85.12%) | 0 (0.00%) | 75 (14.88%) | 1.00 | - |
| hero suit | 504 | 429 (85.12%) | 0 (0.00%) | 75 (14.88%) | 1.00 | - |
| board count | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 252 | 248 (98.41%) | 0 (0.00%) | 4 (1.59%) | 0.86 | - |
| acting seat | 672 | 662 (98.51%) | 0 (0.00%) | 10 (1.49%) | - | - |
| to call | 72 | 72 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 25644 | 25465 (99.30%) | 2 (0.01%) | 177 (0.69%) |  |  |

Complete game states (every field correct): 778/840 (92.62%)

Paired, field by field against the read as drawn: 0 worse, 0 better, 25644 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| in hand | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| position | 0 | 1 | 0 | 0 | 0 | 0 | 5 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 75 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 75 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 4 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| **all** | 0 | 4 | 0 | 0 | 0 | 150 | 25 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (show, grab until fresh) | 22.4 / 30.5 / 35.6 | 840 |
| shown to fresh grab | 22.4 / 30.5 / 35.6 | 840 |
| one grab call | 12.4 / 17.5 / 21.5 | 840 |
| reader: cards | 16.2 / 47.1 / 64.9 | 840 |
| reader: layout | 174.0 / 337.3 / 378.2 | 840 |
| reader: ocr | 645.3 / 872.0 / 1044.4 | 840 |
| read (whole, confirmations included) | 850.4 / 1192.3 / 1596.8 | 840 |
| end to end (acquire + read) | 873.6 / 1216.8 / 1618.7 | 840 |

Freshness: 840 grabs, 0 stale grabs rejected, 0 pictures with no fresh grab in time. Pixel scale (captured per drawn): 1.000 x 1.000 (840).
Stability: 840 extra reads, 1417 of 25354 fields changed value against the first read (bet 1228, pot 189).

CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 2934.3 / 3971.4 / 5043.7.
Whole run (both reads of every picture, stability reads): CPU 7550.4 s (8989 ms per picture), wall 2269.6 s, peak memory of the process so far 668 MB.

Examples (pictures as the channel delivered them):

- acting seat | reader (not isolated): examples/screen_mss/acting_seat_reader_0.png: read None, true 1
- acting seat | reader (not isolated): examples/screen_mss/acting_seat_reader_1.png: read None, true 3
- acting seat | reader (not isolated): examples/screen_mss/acting_seat_reader_2.png: read None, true 2
- bet | reader (not isolated): examples/screen_mss/bet_reader_0.png: read 1.0, true 0.0
- bet | reader (not isolated): examples/screen_mss/bet_reader_1.png: read 1.0, true 0.0
- bet | reader (not isolated): examples/screen_mss/bet_reader_2.png: read None, true 8.0
- hero rank | not learned yet: examples/screen_mss/hero_rank_not_0.png: read 'guess 4', true '4'
- hero rank | not learned yet: examples/screen_mss/hero_rank_not_1.png: read 'guess 2', true '2'
- hero rank | not learned yet: examples/screen_mss/hero_rank_not_2.png: read 'guess 5', true '5'
- hero suit | not learned yet: examples/screen_mss/hero_suit_not_0.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/screen_mss/hero_suit_not_1.png: read 'guess d', true 'd'
- hero suit | not learned yet: examples/screen_mss/hero_suit_not_2.png: read 'guess d', true 'd'
- in hand | layout: examples/screen_mss/in_hand_layout_0.png: read None, true False
- position | layout: examples/screen_mss/position_layout_0.png: read None, true 'BTN'
- position | reader (not isolated): examples/screen_mss/position_reader_0.png: read None, true 'UTG'
- position | reader (not isolated): examples/screen_mss/position_reader_1.png: read None, true 'HJ'
- position | reader (not isolated): examples/screen_mss/position_reader_2.png: read None, true 'CO'
- pot | reader (not isolated): examples/screen_mss/pot_reader_0.png: read None, true 10.0
- pot | reader (not isolated): examples/screen_mss/pot_reader_1.png: read None, true 10.0
- pot | reader (not isolated): examples/screen_mss/pot_reader_2.png: read None, true 10.0
- seat | layout: examples/screen_mss/seat_layout_0.png: read None, true 'Jasper'
- stack | layout: examples/screen_mss/stack_layout_0.png: read None, true 234.0

## All channels, fields through the channel

| Field | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 10080 | 10078 (99.98%) | 0 (0.00%) | 2 (0.02%) | - | - |
| stack | 10080 | 10078 (99.98%) | 0 (0.00%) | 2 (0.02%) | 0.92 | - |
| bet | 9216 | 9204 (99.87%) | 4 (0.04%) | 8 (0.09%) | 0.81 | 0.85 |
| in hand | 7680 | 7678 (99.97%) | 0 (0.00%) | 2 (0.03%) | 0.78 | - |
| position | 9216 | 9204 (99.87%) | 0 (0.00%) | 12 (0.13%) | 0.83 | - |
| hero rank | 1008 | 858 (85.12%) | 0 (0.00%) | 150 (14.88%) | 1.00 | - |
| hero suit | 1008 | 858 (85.12%) | 0 (0.00%) | 150 (14.88%) | 1.00 | - |
| board count | 504 | 504 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 504 | 496 (98.41%) | 0 (0.00%) | 8 (1.59%) | 0.86 | - |
| acting seat | 1344 | 1324 (98.51%) | 0 (0.00%) | 20 (1.49%) | - | - |
| to call | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.86 | - |
| hero to act | 504 | 504 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 51288 | 50930 (99.30%) | 4 (0.01%) | 354 (0.69%) |  |  |

Complete game states (every field correct): 1556/1680 (92.62%)
