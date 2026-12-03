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
| hero rank | 504 | 425 (84.33%) | 0 (0.00%) | 79 (15.67%) | 1.00 | - |
| hero suit | 504 | 425 (84.33%) | 0 (0.00%) | 79 (15.67%) | 1.00 | - |
| board count | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 252 | 247 (98.02%) | 0 (0.00%) | 5 (1.98%) | 0.86 | - |
| acting seat | 672 | 662 (98.51%) | 0 (0.00%) | 10 (1.49%) | - | - |
| to call | 72 | 72 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 25644 | 25456 (99.27%) | 2 (0.01%) | 186 (0.73%) |  |  |
| button (the button seat's position, counted above) | 768 | 767 (99.87%) | 0 (0.00%) | 1 (0.13%) |  |  |

Complete game states (every field correct): 776/840 (92.38%)

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| in hand | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| position | 0 | 1 | 0 | 0 | 0 | 0 | 5 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 79 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 79 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| **all** | 0 | 4 | 0 | 0 | 0 | 158 | 26 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| reader: cards | 58.5 / 299.9 / 504.6 | 840 |
| reader: layout | 252.8 / 842.3 / 1155.2 | 840 |
| reader: ocr | 1861.8 / 3810.6 / 4875.1 | 840 |
| read (whole, confirmations included) | 2217.4 / 4789.0 / 6008.8 | 840 |
| end to end (acquire + read) | 2217.4 / 4789.0 / 6008.8 | 840 |

CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 3777.4 / 5506.0 / 6461.8.
Whole run (both reads of every picture, stability reads): CPU 3300.1 s (3929 ms per picture), wall 2109.4 s, peak memory of the process so far 591 MB.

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
| hero rank | 504 | 425 (84.33%) | 0 (0.00%) | 79 (15.67%) | 1.00 | - |
| hero suit | 504 | 425 (84.33%) | 0 (0.00%) | 79 (15.67%) | 1.00 | - |
| board count | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 252 | 247 (98.02%) | 0 (0.00%) | 5 (1.98%) | 0.86 | - |
| acting seat | 672 | 662 (98.51%) | 0 (0.00%) | 10 (1.49%) | - | - |
| to call | 72 | 72 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 25644 | 25456 (99.27%) | 2 (0.01%) | 186 (0.73%) |  |  |
| button (the button seat's position, counted above) | 768 | 767 (99.87%) | 0 (0.00%) | 1 (0.13%) |  |  |

Complete game states (every field correct): 776/840 (92.38%)

Same pictures read as drawn (the reader's baseline):

| Field (as drawn) | checked | correct | incorrect | missing | conf. correct | conf. incorrect |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 5040 | 5039 (99.98%) | 0 (0.00%) | 1 (0.02%) | - | - |
| stack | 5040 | 5039 (99.98%) | 0 (0.00%) | 1 (0.02%) | 0.92 | - |
| bet | 4608 | 4602 (99.87%) | 2 (0.04%) | 4 (0.09%) | 0.81 | 0.85 |
| in hand | 3840 | 3839 (99.97%) | 0 (0.00%) | 1 (0.03%) | 0.78 | - |
| position | 4608 | 4602 (99.87%) | 0 (0.00%) | 6 (0.13%) | 0.83 | - |
| hero rank | 504 | 425 (84.33%) | 0 (0.00%) | 79 (15.67%) | 1.00 | - |
| hero suit | 504 | 425 (84.33%) | 0 (0.00%) | 79 (15.67%) | 1.00 | - |
| board count | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 252 | 247 (98.02%) | 0 (0.00%) | 5 (1.98%) | 0.86 | - |
| acting seat | 672 | 662 (98.51%) | 0 (0.00%) | 10 (1.49%) | - | - |
| to call | 72 | 72 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 252 | 252 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 25644 | 25456 (99.27%) | 2 (0.01%) | 186 (0.73%) |  |  |
| button (the button seat's position, counted above) | 768 | 767 (99.87%) | 0 (0.00%) | 1 (0.13%) |  |  |

Complete game states (every field correct): 776/840 (92.38%)

Paired, field by field against the read as drawn: 0 worse, 0 better, 25644 the same.

Where the wrong and missing fields start:

| Field | capture | layout | character recognition | parsing / assembly | card recognition | not learned yet | reader (not isolated) |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| seat | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| stack | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| bet | 0 | 0 | 0 | 0 | 0 | 0 | 6 |
| in hand | 0 | 1 | 0 | 0 | 0 | 0 | 0 |
| position | 0 | 1 | 0 | 0 | 0 | 0 | 5 |
| hero rank | 0 | 0 | 0 | 0 | 0 | 79 | 0 |
| hero suit | 0 | 0 | 0 | 0 | 0 | 79 | 0 |
| pot | 0 | 0 | 0 | 0 | 0 | 0 | 5 |
| acting seat | 0 | 0 | 0 | 0 | 0 | 0 | 10 |
| **all** | 0 | 4 | 0 | 0 | 0 | 158 | 26 |

Times in ms, median / p95 / p99:

| Step | median / p95 / p99 | n |
| --- | --- | ---: |
| acquire (show, grab until fresh) | 20.7 / 28.7 / 36.4 | 840 |
| shown to fresh grab | 20.7 / 28.7 / 36.4 | 840 |
| one grab call | 11.5 / 16.6 / 19.9 | 840 |
| reader: cards | 14.9 / 79.2 / 221.6 | 840 |
| reader: layout | 162.6 / 309.1 / 328.8 | 840 |
| reader: ocr | 659.8 / 1489.3 / 1790.9 | 840 |
| read (whole, confirmations included) | 903.8 / 1769.8 / 2196.3 | 840 |
| end to end (acquire + read) | 924.8 / 1792.0 / 2213.1 | 840 |

Freshness: 840 grabs, 0 stale grabs rejected, 0 pictures with no fresh grab in time. Pixel scale (captured per drawn): 1.000 x 1.000 (840).
Stability: 840 extra reads, 1417 of 25342 fields changed value against the first read (bet 1228, pot 189).

CPU time of the channel's own capture and read per picture, ms (median / p95 / p99, all threads): 2965.9 / 4008.5 / 5442.4.
Whole run (both reads of every picture, stability reads): CPU 7569.6 s (9011 ms per picture), wall 2544.0 s, peak memory of the process so far 662 MB.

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
| hero rank | 1008 | 850 (84.33%) | 0 (0.00%) | 158 (15.67%) | 1.00 | - |
| hero suit | 1008 | 850 (84.33%) | 0 (0.00%) | 158 (15.67%) | 1.00 | - |
| board count | 504 | 504 (100.00%) | 0 (0.00%) | 0 (0.00%) | - | - |
| pot | 504 | 494 (98.02%) | 0 (0.00%) | 10 (1.98%) | 0.86 | - |
| acting seat | 1344 | 1324 (98.51%) | 0 (0.00%) | 20 (1.49%) | - | - |
| to call | 144 | 144 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.87 | - |
| hero to act | 504 | 504 (100.00%) | 0 (0.00%) | 0 (0.00%) | 0.95 | - |
| **all fields** | 51288 | 50912 (99.27%) | 4 (0.01%) | 372 (0.73%) |  |  |
| button (the button seat's position, counted above) | 1536 | 1534 (99.87%) | 0 (0.00%) | 2 (0.13%) |  |  |

Complete game states (every field correct): 1552/1680 (92.38%)
