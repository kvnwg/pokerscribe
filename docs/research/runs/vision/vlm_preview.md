# Model reader preview, 29 Nov 2026 (not a benchmark)

Claude (Opus 5.5) in the working session read 20 synthetic pictures by eye and wrote its answer
for each before the truth was opened; the answers went through the `vlm` backend's mapping
(`to_detections`, via a stand-in client) and `score_frame`. 20 pictures drawn by
`vision/bench/corpus.py`, suites base and unseen, seed 11, 1 per layout, shuffled with seed 3.
Not an API run: no cost, no latency, and the reader knew how the demo tables are drawn.

| Reader | Values right | Wrong | Missed | False | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opus 5.5 by eye, as scored | 698 | 2 | 4 | 4 | 99.2% | 99.2% |
| Same, one picture's coordinates rescaled (see below) | all | 0 | 0 | 0 | 100% | 100% |
| Classic (current reader), same pictures | 702 | 3 | 14 | 0 | 99.6% | 97.6% |

All 10 model mistakes were on one picture (unseen `eight~u10`, 1768 px wide): seat positions
were given in the full picture's pixels, while the backend assumes the scaled 1568 px picture
the API is sent. Rescaled, that picture scores 40 of 40. A real API answer is in the sent
picture's pixels, so this was a harness slip, not a misread. Classic: 3 wrong names, 3 hero
cards and 2 board cards unknown, 4 seat states, 2 "your turn", 1 bet, 1 button, 1 acting seat
missed.

## Haiku 5.5 by eye, and a corrected Opus score (30 Nov 2026)

Haiku 5.5, in the same session, read the same 20 pictures without opening its earlier answers
(it had seen the pictures, so this is not blind). Both readings were scored with one scorer
that applies the backend's own picture scaling (pictures wider or taller than 1568 px are
scaled before the model sees them, as the API backend does).

| Reader | Right | Wrong | Missed | False | Precision | Recall |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Opus 5.5 by eye (corrected) | 719 | 0 | 0 | 0 | 100% | 100% |
| Haiku 5.5 by eye | 714 | 0 | 5 | 0 | 100% | 99.3% |

Corrections: the first Opus score (698 right, 2 wrong) came from coordinates that weren't scaled;
the 100% above is the same answers scored with the scaling the backend applies. Haiku's 5 misses
are bets it wasn't given in its own reading (two pictures, a $1 and $8 chip, a $100 and a $200
chip) and one raise button left out. Both readings are mine (the session model), so these
numbers say nothing about the API backend; the real comparison needs the API run.
