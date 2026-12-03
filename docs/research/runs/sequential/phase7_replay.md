# Phase 7's gate run, read look by look (illustration)

Written by `phase7_replay.py`. Phase 7 was a fixed-N gate and its result stands; this
only shows what the proposed rule would have done with the same chunks. Measure: AIVAT,
as the gate read it. Largest N 32,000 deals (16 chunks of 2,000); looks after chunks 4, 8, 12, 16; bars 5.35, 3.70, 2.96, 2.53.

## match (15 chunks played)

| Look | After chunk | Deals | bb/100 | SE | z | Bar | Decision |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 4 | 8,000 | +16.1 | 7.6 | +2.12 | 5.35 | go on |
| 2 | 8 | 16,000 | +17.6 | 5.4 | +3.25 | 3.70 | go on |
| 3 | 12 | 24,000 | +16.5 | 4.3 | +3.79 | 2.96 | passes; stop |
| 4 | 16 | 32,000 | | | | 2.53 | not played |

As played (fixed N, 30,000 deals): +20.9 ± 3.9, z +5.30.
The proposed rule would have stopped after 24,000 deals, 80% of the deals played, and reported +16.5 bb/100 (bias-adjusted, median-unbiased: +16.3).

## repeat (15 chunks played)

| Look | After chunk | Deals | bb/100 | SE | z | Bar | Decision |
| ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| 1 | 4 | 8,000 | +36.3 | 8.2 | +4.44 | 5.35 | go on |
| 2 | 8 | 16,000 | +28.7 | 5.7 | +5.05 | 3.70 | passes; stop |
| 3 | 12 | 24,000 | +21.5 | 4.6 | +4.70 | 2.96 | (after the stop) |
| 4 | 16 | 32,000 | | | | 2.53 | not played |

As played (fixed N, 30,000 deals): +21.0 ± 4.1, z +5.07.
The proposed rule would have stopped after 16,000 deals, 53% of the deals played, and reported +28.7 bb/100 (bias-adjusted, median-unbiased: +28.7).

