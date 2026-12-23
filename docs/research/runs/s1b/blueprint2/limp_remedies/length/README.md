# Limped pots: training length (item 1 of the limp review)

Status, 23 Dec 2026: running, $0, no result yet. The question, readings and fixed reading rules are
in `../PREREG_LENGTH.md`; draft PR #297. This file gets the results when the readings are in.

## Gaps in the run (seed 1 and 2 container)

No reading was opened twice or chosen after the fact. Each restart continues from the last
checkpoint on disk, and a reading that was cut off is run again with the same registered seed.

| Gap (UTC) | Cause | Lost |
|---|---|---|
| 20 Dec 07:27 to 22 Dec 18:05 | The weekly Claude usage limit stopped every session, and the container went with it | L2_1's training after its 07:27:37 checkpoint (at most 15 minutes) |
| 22 Dec 18:05 to 23 Dec 00:01 | My mistake: the ladder was restarted, but the turn ended with only a scheduled wake and no open background wait, so the container was suspended within about 15 minutes | About 6 hours of wall time; one table of S_1 against R at 256M was started and cut off, unread |
| 23 Dec 01:19 to 01:21 | The wait ended early (the restarted ladder logs finished rungs as done again and the wait took that for the new rung), so the container was suspended | About 1 minute of L2_1's training |
| 23 Dec, about 02:06 to 02:16 | The container was restarted with both waits open; the cause is not known | About 10 minutes of L2_1's training |
| 23 Dec, about 03:17 to 03:29 | The same: a container restart with both waits open | About 12 minutes of L2_1's training |

From 23 Dec 01:21 two overlapping background waits stay open for as long as the ladder runs.

## A look after the fact: which tables does longer training gain at?

Asked for by the manager on 23 Dec 2026, after the full-scale 4,096M file's gain over the 1,024M file
proved to sit at the stations table with a loss at maniacs (PR #311). It is not in
`PREREG_LENGTH.md`, no rule reads it and it decides nothing. `by_table.py` takes each run's bb/100
against the fixed reference R at each table. Every run and length meets the same decks, so the change
between two lengths is what training did to that run.

So far only from the crossover's published runs (three of S's spec, three of M's), which go to 2,048M;
this study's seeds and L2 join when they are pooled. Changes, mean of the six runs ± SE with
training noise (* = 95% t interval excludes 0, one table at a time, no correction for seven tables):

| Table | 64M to 256M | 256M to 512M | 512M to 2,048M | 64M to 2,048M |
|---|---|---|---|---|
| stations | +18.98 ± 2.23* | +3.79 ± 1.51 | +8.66 ± 1.80* | +31.44 ± 3.63* |
| maniacs | +6.47 ± 0.94* | +1.30 ± 0.52 | -2.26 ± 0.98 | +5.50 ± 1.49* |
| fish247 | +7.58 ± 0.75* | +2.13 ± 0.27* | +3.67 ± 0.58* | +13.37 ± 1.32* |
| lags | +4.16 ± 0.65* | +1.38 ± 0.60 | +0.44 ± 0.68 | +5.97 ± 1.29* |
| mixed | +4.84 ± 0.67* | +0.10 ± 0.50 | -0.41 ± 0.75 | +4.53 ± 1.02* |
| tags | +2.20 ± 0.36* | +0.58 ± 0.33 | +0.36 ± 0.26 | +3.14 ± 0.63* |
| nits | +0.87 ± 0.31* | +0.92 ± 0.20* | +0.61 ± 0.35 | +2.41 ± 0.53* |

- **The same shape shows at lab scale, but only late.** From 512M to 2,048M the gain is at stations and
  fish247 and nowhere else clearly, and maniacs falls in five of the six runs (-4.5 to -0.1; the
  sixth +0.3). The fall's interval still includes 0 (-4.8 to +0.3).
- **Not at the matching length.** By information sets, 1,024M to 4,096M at 200 buckets is about 56M to
  223M here, and from 64M to 256M all six runs gained at maniacs (+4.7 to +8.8). So the lab does not
  reproduce the full-scale loss at maniacs at the length the size ratio points to.
- Over the whole range maniacs is still a net gain; what is lost after 512M is part of an earlier gain.

Every table by arm, and each run apart: `results/by_table-crossover.txt`.
