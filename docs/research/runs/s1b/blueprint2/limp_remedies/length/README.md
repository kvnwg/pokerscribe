# Limped pots: training length (item 1 of the limp review)

Status, 23 Dec 2026, 05:10 UTC: running, $0. Seeds 1, 3 and 4 are read to 256M (seeds 3 and 4 in the
helpers' containers, #300 and #298, copied here from be4b327 and 8af614f); seed 2 is training. **The
figures below are preliminary**: the reading that `../PREREG_LENGTH.md` section 9 fixes is made once,
at 512M. Draft PR #297.

## Preliminary: 64M to 256M, seeds 1, 3 and 4

`results/prelim-256M.txt` (`analyze.py`, unchanged since its registration). No rule stops or changes
the study on it. bb/100, mean ± SE with training noise.

**Strength against the fixed reference R**, pooled with the crossover's runs (check 7.3 passed; 6 runs
of M, 6 of S, 3 of L2):

| Gap | 64M | 256M | Change |
|---|---|---|---|
| M less S | +0.44 ± 0.40 | +2.18 ± 0.27, ahead | +1.73 ± 0.28, grows |
| L2 less S | +1.12 ± 0.53 | +1.29 ± 0.39, ahead | +0.17 ± 0.64, no clear change |
| L2 less M | +0.68 ± 0.57 | -0.88 ± 0.10, behind | -1.57 ± 0.69, no clear change |

- M's growth is replicated on this study's three seeds alone: +1.66 ± 0.24, against the crossover's
  +1.80 ± 0.54.
- L2's lead over S at 256M is about what it was at 64M. The point estimates have M passing L2
  between the two lengths, but the interval on that change is -3.90 to +0.77.
- The registered SE is over new trainings on the same decks. With the noise of the shared decks put
  back (`r_deck_se.py`, after the fact, not a rule) the SEs at 256M are 0.43 for M less S, 0.32 for L2
  less S and 0.33, not 0.10, for L2 less M. So L2 being behind M is much less certain than its row
  looks; M and L2 being ahead of S holds up.

**Strength against S at the seven tables** (Tab): M -0.37 ± 0.80 at 64M and +1.99 ± 1.45 at 256M; L2
+2.10 ± 0.56 and +1.16 ± 0.25. **These SEs are too small and the "ahead" that `analyze.py` prints
for L2 should not be used yet**: the three seeds meet the same decks, and the correction for that is
measured from seeds 1 and 2, so it is 0 until seed 2 is read. The evaluation noise alone is about
0.9 to 1.0. The changes point the same way as on R (M up, L2 not) and none is clear.

**The exploiter's excess over S in flops of three or more players** (LBR6-fcpa6; the same missing
correction applies, evaluation SE 0.4 to 0.6):

| Arm | 64M | 128M | 256M | 64M to 256M |
|---|---|---|---|---|
| M | +7.54 | +6.76 | +6.32 | -1.22 ± 0.43, no clear change |
| L2 | +3.42 | +2.07 | +1.96 | -1.46 ± 0.18, falls |
| L2 less M | -4.12 | -4.69 | -4.36 | -0.24 ± 0.25, no clear change |

L2 gives the exploiter about a third of M's excess at 256M, and training does not close the distance.
S's own loss in these flops moves by +0.60 ± 0.29 (no clear change).

**Multiway flops in self-play** (share of hands, 64M to 256M): S 3.9% to 3.7%, M 15.6% to 16.8%, L2
9.5% to 8.9%.

**At 64M against the remedy study** (rule 7): M's Tab and both arms' exploiter excess repeat; L2's Tab
is +2.10 here and -1.30 ± 1.21 there, on other training seeds, about 2 SE apart.
An unexplained difference of that size is a reason to wait for seed 2 before trusting either.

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

From 64M to 256M this has fifteen runs: this study's seeds 1, 3 and 4 of S, M and L2 and the
crossover's three each of S's and M's specs. After 256M it has only the crossover's six (S and M,
no L2) until the 512M readings are in. Changes, mean of the runs ± SE with training noise (* = 95% t
interval excludes 0, one table at a time, no correction for seven tables):

| Table | 64M to 256M (15 runs) | 256M to 512M (6) | 512M to 2,048M (6) | 64M to 2,048M (6) |
|---|---|---|---|---|
| stations | +18.88 ± 1.51* | +3.79 ± 1.51 | +8.66 ± 1.80* | +31.44 ± 3.63* |
| maniacs | +6.57 ± 0.92* | +1.30 ± 0.52 | -2.26 ± 0.98 | +5.50 ± 1.49* |
| fish247 | +7.19 ± 0.59* | +2.13 ± 0.27* | +3.67 ± 0.58* | +13.37 ± 1.32* |
| lags | +4.59 ± 0.55* | +1.38 ± 0.60 | +0.44 ± 0.68 | +5.97 ± 1.29* |
| mixed | +4.04 ± 0.69* | +0.10 ± 0.50 | -0.41 ± 0.75 | +4.53 ± 1.02* |
| tags | +2.24 ± 0.36* | +0.58 ± 0.33 | +0.36 ± 0.26 | +3.14 ± 0.63* |
| nits | +1.44 ± 0.29* | +0.92 ± 0.20* | +0.61 ± 0.35 | +2.41 ± 0.53* |

By arm, 64M to 256M: stations S +16.64 ± 1.56, M +22.49 ± 1.70, L2 +16.15 ± 2.11; maniacs S +5.62 ±
1.00, M +7.77 ± 1.37, L2 +6.05 ± 1.06.

- **The same shape shows at lab scale, but only late.** From 512M to 2,048M the gain is at stations and
  fish247 and nowhere else clearly, and maniacs falls in five of the six runs (-4.5 to -0.1; the
  sixth +0.3). The fall's interval still includes 0 (-4.8 to +0.3).
- **Not at the matching length.** By information sets, 1,024M to 4,096M at 200 buckets is about 56M to
  223M here, and from 64M to 256M all fifteen runs gained at maniacs (+2.8 to +11.5), L2's three
  included. So the lab does not reproduce the full-scale loss at maniacs at the length the size ratio
  points to.
- Over the whole range maniacs is still a net gain; what is lost after 512M is part of an earlier gain.

Every table by arm, and each run apart: `results/by_table-prelim-256M.txt`; the crossover's runs alone:
`results/by_table-crossover.txt`.
