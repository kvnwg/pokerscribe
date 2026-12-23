# Limped pots: training length (item 1 of the limp review)

Status, 23 Dec 2026, 23:40 UTC: running, $0. All four seeds are read to 256M (seeds 3 and 4 in the
helpers' containers, #300 and #298, copied here from be4b327 and 8af614f). Seed 1 is training to 512M;
the helpers' 512M readings are in or nearly in and have not been analysed. **The figures below are
preliminary**: the reading that `../PREREG_LENGTH.md` section 9 fixes is made once, at 512M. Draft PR #297.

## Preliminary: 64M to 256M, four seeds

`results/prelim-256M.txt` (`analyze.py`, unchanged since its registration). No rule stops or changes
the study on it. bb/100, mean ± SE with training noise. The version with seeds 1, 3 and 4 only is in
3351b67; what seed 2 changed is said below.

**Strength against the fixed reference R**, pooled with the crossover's runs (check 7.3 passed; 7 runs
of M, 7 of S, 4 of L2):

| Gap | 64M | 256M | Change |
|---|---|---|---|
| M less S | +0.47 ± 0.36 | +2.03 ± 0.25, ahead | +1.56 ± 0.28, grows |
| L2 less S | +1.25 ± 0.43, ahead | +1.05 ± 0.34, ahead | -0.20 ± 0.53, no clear change |
| L2 less M | +0.78 ± 0.45 | -0.98 ± 0.21, behind | -1.76 ± 0.55, shrinks |

- M's growth is replicated: +1.38 ± 0.28 on this study's four seeds alone, +1.80 ± 0.54 on the
  crossover's.
- L2 is ahead of S at both lengths by about the same amount. Up to 256M its lead does not grow as M's
  does: with seed 2 in, the interval on L2 less M's change is -3.26 to -0.26 (it included 0 before).
- The registered SE is over new trainings on the same decks. With the noise of the shared decks put
  back (`r_deck_se.py`, after the fact, not a rule) the SEs at 256M are 0.42 for M less S, 0.34 for L2
  less S and 0.39 for L2 less M, and 0.58 for L2 less M's change. L2 being behind M at 256M is then
  about 2.5 SE, and the two changes hardly move.

**Strength against S at the seven tables** (Tab):

| Arm | 64M | 256M | Change |
|---|---|---|---|
| M | -0.37 ± 0.77 | +2.14 ± 1.19 | +2.51 ± 1.47, no clear change |
| L2 | +1.69 ± 0.64 | +1.42 ± 0.31 | -0.27 ± 0.91, no clear change |

`analyze.py` prints "ahead" for L2 at 256M. **It should not be leaned on**: the four seeds happen to lie
closer together (SE 0.31) than the noise of the hands they were read on allows (0.74), and against 0.74
the lead is 1.9 SE. The changes point the same way as on R.

**The exploiter's excess over S in flops of three or more players** (LBR6-fcpa6):

| Arm | 64M | 128M | 256M | 64M to 256M | Evaluation-only SE of the change |
|---|---|---|---|---|---|
| M | +7.59 | +6.73 | +6.42 | -1.17 ± 0.32, falls | 0.49 |
| L2 | +3.28 | +1.94 | +2.01 | -1.26 ± 0.27, falls | 0.47 |
| L2 less M | -4.32 | -4.79 | -4.41 | -0.09 ± 0.29, no clear change | 0.53 |

- L2 gives the exploiter about 0.3 of M's excess at 128M and 256M (0.43 at 64M), and training neither
  closes nor widens the distance in bb/100.
- Both arms' excess falls with training, most of it before 128M. More than half of that is S's own loss
  in these flops rising (+0.69 ± 0.24, no clear change); M's and L2's own losses fall by only about 0.5
  and 0.6. Against the larger, evaluation-only SE the falls are 2.4 (M) and 2.7 (L2) SE.

**A correction to the first version of this section.** It said the Tab and exploiter SEs were too small
because the correction for shared decks was missing until seed 2 was read. Seed 2 is in, and that
correlation is small (-0.02 to 0.14 on Tab, -0.01 to 0.26 on the exploiter's figures). The SEs were
small mostly because the seeds agree more closely than their evaluation noise, and many still do (38 of
the 49 figures). The evaluation SE itself is right (`se_check.py`, `results/se_check.txt`: block means
over 2 to 1,000 deals give the same SE), so that agreement is luck. The final report will show the
evaluation-only SE beside each of these figures, as section 8.1 asks; no rule changes.

**Multiway flops in self-play** (share of hands, 64M to 256M): S 3.9% to 3.7%, M 15.7% to 16.9%, L2
9.5% to 8.9%.

**At 64M against the remedy study** (rule 7): M's Tab and both arms' exploiter excess repeat. L2's Tab is
+1.69 ± 0.64 here and -1.30 ± 1.21 there, on other training seeds, about 2 SE apart, and seed 2 (+0.47)
did not settle it.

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

From 64M to 256M this has eighteen runs: this study's four seeds of S, M and L2 and the
crossover's three each of S's and M's specs. After 256M it has only the crossover's six (S and M,
no L2) until the 512M readings are in. Changes, mean of the runs ± SE with training noise (* = 95% t
interval excludes 0, one table at a time, no correction for seven tables):

| Table | 64M to 256M (18 runs) | 256M to 512M (6) | 512M to 2,048M (6) | 64M to 2,048M (6) |
|---|---|---|---|---|
| stations | +18.38 ± 1.46* | +3.79 ± 1.51 | +8.66 ± 1.80* | +31.44 ± 3.63* |
| maniacs | +6.36 ± 0.87* | +1.30 ± 0.52 | -2.26 ± 0.98 | +5.50 ± 1.49* |
| fish247 | +7.46 ± 0.62* | +2.13 ± 0.27* | +3.67 ± 0.58* | +13.37 ± 1.32* |
| lags | +4.76 ± 0.55* | +1.38 ± 0.60 | +0.44 ± 0.68 | +5.97 ± 1.29* |
| mixed | +3.86 ± 0.68* | +0.10 ± 0.50 | -0.41 ± 0.75 | +4.53 ± 1.02* |
| tags | +2.43 ± 0.37* | +0.58 ± 0.33 | +0.36 ± 0.26 | +3.14 ± 0.63* |
| nits | +1.53 ± 0.28* | +0.92 ± 0.20* | +0.61 ± 0.35 | +2.41 ± 0.53* |

By arm, 64M to 256M: stations S +17.13 ± 1.53, M +21.57 ± 1.82, L2 +14.97 ± 2.09; maniacs S +5.68 ±
0.94, M +7.55 ± 1.26, L2 +5.48 ± 1.08.

- **The same shape shows at lab scale, but only late.** From 512M to 2,048M the gain is at stations and
  fish247 and nowhere else clearly, and maniacs falls in five of the six runs (-4.5 to -0.1; the
  sixth +0.3). The fall's interval still includes 0 (-4.8 to +0.3).
- **Not at the matching length.** By information sets, 1,024M to 4,096M at 200 buckets is about 56M to
  223M here, and from 64M to 256M all eighteen runs gained at maniacs (+2.8 to +11.5), L2's four
  included. So the lab does not reproduce the full-scale loss at maniacs at the length the size ratio
  points to.
- Over the whole range maniacs is still a net gain; what is lost after 512M is part of an earlier gain.

Every table by arm, and each run apart: `results/by_table-prelim-256M.txt`; the crossover's runs alone:
`results/by_table-crossover.txt`.
