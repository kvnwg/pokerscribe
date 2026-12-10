# S_pf's trade-offs p1, p3 and p5, measured on lab_t: the judged runs, read once (9 Dec 2026)

For Manager Fred, as `../PREREG.md` fixed it with Amendments 1 to 3. $0: four cloud containers
(this one and three runners), nothing paid, nothing rented. Every shard was checked and joined
by `../join_tr.py` (`join.json`: 384 E shards and 980 T shards, every file's sha256 against its
`.done.json`, every command the expected one) and read once by `../read_tr.py` on 9 Dec 2026 at
03:14 UTC (`reading.log`, `reading.json`). bb/100 throughout, ± one standard error.

**What was measured.** The proxy, not S_pf: the preflop search `pfsearch:lab_t.bps` (S_pf's
preflop solves exactly, the blueprint after the flop), on **lab_t**, a sibling training of
lab_n's spec (Amendment 1). Each arm changes one setting of the preflop search; c is **the
current setting's cost**: positive means the alternative does better. At the tables c = x(X) −
x(C) (compare.py, "replayed 6 times", 120,000 hands a table); against LBR6-wide-T c_E = (its
win against C) − (its win against X), paired over 48,000 deals. "Costs" if c − 2.5 SE > 0,
"current better" if c + 2.5 SE < 0, otherwise no difference seen, with the bound c + 2.5 SE.

## In short

**Kevin's decision (9 Dec 2026, on the manager's recommendation): S_pf is adopted with p1, p3
and p5 at their current settings; P1l is not adopted**, since its table gain (+0.76 ± 0.14)
comes with more loss to LBR6-wide-T, and resistance to exploitation ranks above it.

| | Trade-off | Under the line at the tables (every bound ≤ 2) | Measured cost | Against LBR6-wide-T |
| --- | --- | --- | --- | --- |
| **p1** | The preflop search's heads-up settings | **no**: P1l's bound +2.58 at lags and mixed | **yes, one setting**: both players picking the flop continuations (P1l) does better at the tables, **pooled +0.76 ± 0.14**, mixed +1.54 ± 0.42, lags +1.36 ± 0.49, tags +1.00 ± 0.39 | P1l does worse: LBR wins 25.85 ± 2.64 more against it, about 21 of it the leaf tables' draw (below), **+4.96 ± 2.24 beside the draw** |
| **p3** | Leaf tables from 20,000 flop deals | **no**, by resolution only: P3's bound +2.08 at maniacs | **none**: 80,000 deals, pooled +0.12 ± 0.14 | the draw dominates: P3 against P3r +2.10 ± 2.48 |
| **p5** | The opponent's range never widened | **yes**: worst bound +0.99 (maniacs) | one flag: a 2% floor does better at maniacs, **+0.52 ± 0.19** (bound +0.99) | the current setting is better: LBR wins **2.77 ± 0.89** more against the floor |

In plain words:
- **p1.** Three of the four heads-up settings cost nothing measurable, and two of them are
  better than their alternative at the tables: the 1 big blind trigger beats 0.25 (pooled
  −0.53 ± 0.09) and today's precision beats four times the precision (pooled −0.26 ± 0.07).
  Playing the final iteration instead of the average changes nothing at the tables (pooled
  −0.19 ± 0.08) and LBR wins 3.33 ± 1.31 more against it. The one cost is **who picks the flop's
  continuation strategies**: letting both players pick (with 16-lane leaf tables) wins 0.76 ± 0.14
  more pooled at the tables, up to 1.54 ± 0.42 at mixed, but LBR6-wide-T wins more against it
  (4.96 ± 2.24 more than against another draw of today's tables, z 2.2, under the 2.5 bar). It
  is a candidate for its own test, not adopted (`../PREREG.md`, "Why").
- **p3.** Four times the deals doesn't change the tables (pooled +0.12 ± 0.14; every table inside
  ±2.5 SE). It misses "under the line" only because 120,000 hands a table bound maniacs at +2.08;
  a plain redraw of today's 20,000 deals (P3r) reaches +2.11 at lags the same way.
- **p5.** Under the line. The one flag (maniacs, z 2.76) is one of 56 readings at the tables, where
  about 0.7 flags are expected by chance; against the exploiter the floor is worse.
- **Beside, and the largest effect here: the leaf tables' draw.** C's tables (seed 1,301,595) and
  P3r's (seed 1,301,584) are the same build with another seed, and LBR6-wide-T wins **20.89 ±
  2.55** more against P3r. The three other tables (P3r, P3's 80,000 deals and P1l's 16 lanes)
  agree within about 5 of each other; C's is the outlier. At the tables the draw moves nothing
  measurable (P3r pooled +0.14 ± 0.15). So an LBR6-wide-T figure for the preflop search on one
  draw of its leaf tables carries a spread of the order of 20 bb/100 that its SE (about 3) does
  not show. The gap is after the flop: against C LBR gains 32.0 over fcpa before the flop and
  95 after it, against P3r 22.6 and 114 (below). This reinterprets nothing (option A's E
  difference, −85.13 ± 6.86, is four times this size, on lab_n's own tables); it is worth knowing
  before any E figure of a preflop-search agent is read to within 20.

## E: LBR6-wide-T, 48,000 deals a run (288,000 hands), seed 1,301,587

| Arm | Setting | LBR6 against the arm (all-in equity) | c_E | Bound | Reads |
| --- | --- | --- | --- | --- | --- |
| C | today's | +193.15 ± 3.13 | | | |
| P1t | trigger 0.25 big blinds | +192.99 ± 3.13 | +0.16 ± 1.24 | +3.26 | no difference seen |
| P1s | target 0.0025, 1,600 iterations | +191.47 ± 3.14 | +1.68 ± 1.17 | +4.61 | no difference seen |
| P1l | both pick, 16-lane tables | +219.00 ± 3.43 | −25.85 ± 2.64 | −19.24 | current better |
| P1p | the final iteration played | +196.48 ± 3.14 | −3.33 ± 1.31 | −0.05 | current better |
| P3 | 80,000 deals | +216.14 ± 3.47 | −22.99 ± 2.70 | −16.24 | current better |
| P5 | range floor 2% | +195.92 ± 3.13 | −2.77 ± 0.89 | −0.55 | current better |
| P3r, beside | another 20,000-deal draw | +214.04 ± 3.30 | −20.89 ± 2.55 | −14.52 | current better |

Actual chips and A6 beside (minus C, LBR's win against X minus against C): P1t −0.39 ± 1.42
and −0.16 ± 1.06; P1s −0.21 ± 1.46 and −1.26 ± 1.02; P1l +28.57 ± 3.08 and +24.37 ± 2.25;
P1p +4.68 ± 1.63 and +2.66 ± 1.14; P3 +25.71 ± 3.13 and +22.14 ± 2.30; P5 +3.33 ± 1.09 and
+2.70 ± 0.76; P3r +23.91 ± 2.95 and +20.12 ± 2.15. Every measure agrees in direction with the
all-in equity figure.

**Against P3r instead of C** (beside, not registered, written after the reading:
`../beside_p3r.py`, `beside_p3r.json`; LBR's win against X minus against P3r, paired by deal):
C −20.89 ± 2.55, P1l **+4.96 ± 2.24**, P3 **+2.10 ± 2.48**. Reading item 4: P3r moves E as much
as P3 and nearly as much as P1l, so most of their E figure is the tables' draw, not the setting.

The preflop search's counts in E (no fallback and no illegal action in any arm, LBR6's or the
arm's) and LBR's gain over fcpa by street:

| Arm | Preflop decisions | Off the menu | Pots of two searched | Solves | Over fcpa: preflop, flop, turn, river |
| --- | --- | --- | --- | --- | --- |
| C | 1,592,373 | 251,707 | 114,000 | 57,324 | 32.0, 40.1, 36.2, 18.6 |
| P1t | 1,588,833 | 270,994 | 121,518 | 62,468 | 15.2, 40.7, 35.8, 18.9 |
| P1s | 1,592,128 | 250,805 | 114,045 | 54,704 | 32.3, 39.9, 36.0, 18.7 |
| P1l | 1,587,095 | 189,307 | 62,693 | 56,303 | 20.5, 47.2, 47.0, 24.1 |
| P1p | 1,593,315 | 252,507 | 115,718 | 54,144 | 33.3, 39.1, 35.1, 18.5 |
| P3 | 1,602,546 | 277,177 | 112,753 | 59,423 | 24.4, 47.9, 45.7, 23.3 |
| P5 | 1,591,253 | 247,585 | 111,792 | 57,214 | 30.8, 40.6, 37.2, 18.8 |
| P3r | 1,589,034 | 218,072 | 86,157 | 56,369 | 22.6, 45.1, 45.6, 23.4 |

P1t's setting shows (more decisions off the menu and more pots of two searched than C, the
pilot's check); LBR's preflop gain over fcpa halves against it, and its total doesn't move.

## T: the seven training tables, 120,000 hands each (seeds 1,301,588 + the table's place)

c at each table (the current setting's cost; **bold** where it reads costs or current better):

| Arm | mixed | stations | nits | tags | lags | maniacs | fish247 | Pooled | Worst bound |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| P1t | −0.34 ± 0.28 | −0.17 ± 0.13 | **−0.80 ± 0.24** | −0.39 ± 0.24 | **−1.02 ± 0.29** | **−0.92 ± 0.30** | −0.06 ± 0.16 | **−0.53 ± 0.09** | +0.36 |
| P1s | −0.28 ± 0.20 | +0.10 ± 0.09 | −0.23 ± 0.16 | **−0.56 ± 0.18** | −0.56 ± 0.25 | −0.22 ± 0.31 | −0.09 ± 0.05 | **−0.26 ± 0.07** | +0.56 |
| P1l | **+1.54 ± 0.42** | −0.18 ± 0.22 | +0.67 ± 0.34 | **+1.00 ± 0.39** | **+1.36 ± 0.49** | +1.11 ± 0.50 | −0.14 ± 0.21 | **+0.76 ± 0.14** | +2.58 |
| P1p | −0.02 ± 0.21 | +0.18 ± 0.10 | −0.07 ± 0.19 | **−0.60 ± 0.19** | −0.34 ± 0.29 | −0.36 ± 0.32 | −0.09 ± 0.05 | −0.19 ± 0.08 | +0.50 |
| P3 | +0.19 ± 0.41 | −0.11 ± 0.23 | −0.17 ± 0.36 | −0.00 ± 0.40 | +0.52 ± 0.46 | +0.81 ± 0.51 | −0.41 ± 0.19 | +0.12 ± 0.14 | +2.08 |
| P5 | +0.02 ± 0.10 | +0.02 ± 0.08 | −0.18 ± 0.12 | +0.13 ± 0.11 | +0.16 ± 0.13 | **+0.52 ± 0.19** | −0.01 ± 0.02 | +0.09 ± 0.04 | +0.99 |
| P3r, beside | +0.41 ± 0.43 | −0.21 ± 0.24 | −0.29 ± 0.40 | +0.33 ± 0.39 | +0.89 ± 0.49 | +0.26 ± 0.52 | −0.39 ± 0.19 | +0.14 ± 0.15 | +2.11 |

Flags at the tables: 12 of 56 readings (P1t 4, P1l 4, P1s 2, P1p 1, P5 1), where about 0.7
are expected by chance; P1t's, P1s's and P1l's pooled figures are 3.6 to 5.8 SE from 0. P1l's
pooled cost (+0.76 ± 0.14) is not the draw: P3r's is +0.14 ± 0.15 (the two differ by about 3
SE even unpaired, which overstates the SE).

Beside, never judged: hands that differ from C's, of 840,000 an arm: P5 438, P1p 1,367, P1s
1,451, P3 7,505, P3r 7,546, P1t 7,837, P1l 8,001. The engine could not replay 16 of about
2.3 million decisions in every comparison (the simulator reopens the betting after an all-in
for less than a full raise, as in earlier runs). compare.py's flags for C, the same in every
comparison (C plays the same hands): 5,480 all-ins 100 big blinds deep before the flop, 10
folds of AA before the flop and 1 fold of the best possible hand in 840,000 hands, the lab
blueprint's known strategy flags (as 3(a)'s, `../../../../preflop/results/README.md`); the arms'
flags in the hands that differ are all-ins only (50 for P5 to 499 for P3r). All are in
`reading.json`.

## Compute

Judged runs: **61.4 core-hours** (E 48.9, T 12.5), against about 91 estimated from 3(a)'s rates
(E 70, T 21). A 6,000-hand T shard took about 46 core-seconds (about 12 s on 4 jobs). E CPU an
arm 5.6 to 7.5 core-hours, T 1.55 to 2.05; CPU a 1,000-deal E shard ranged 391 to 642 s
between the four containers (C's and P1p's shards fell on the slowest; clock only, never
judged). Before them: lab_t's training (2,501 s on 4 threads, peak 3.41 GB), the leaf tables, the
build check and the pilot, a few core-hours more (not totalled). Peak memory 1.24 GB (a T shard,
4 jobs; an E shard 0.91 GB). Judged shards ran from 20:00 UTC on 8 Dec to 03:13 UTC on 9 Dec. **$0.**

## Deviations from the registration

1. **lab_t instead of lab_n** (Amendment 1, before anything ran); every figure is lab_t's.
2. **The build check's clock fields** (Amendment 2, before the pilot): two clock fields missing
   from the registered list; the deal rows and every per-hand list were equal.
3. **Where the shards ran** (Amendment 3, during E, the manager's instruction): split over this
   container and three runners, the files carried encrypted on a temporary branch, the leaf
   tables rebuilt in each runner and checked on their content (a rebuild never matches the whole
   file, whose header keeps the build's wall time; the registered lab_n path would have stopped
   on every rebuild). Joined and checked by `../join_tr.py` before the reading.
4. **Two restarts of this container** (about 23:00 and 00:36 UTC): the shards running were
   killed and played again from their start; only whole shards are kept, as registered.
5. **Solve times not reported.** The registration lists the preflop search's solve times
   (p50, p95, p99, worst) beside. `search lbr6` records them only for `search6:` names, not
   `pfsearch:`, so the reports hold none; CPU by arm is given instead. Nothing judged reads them.
6. **`../beside_p3r.py`** was written after the reading; it describes, never decides.

## What this can't see

As registered (`../PREREG.md`, "What this can't see"): the transfer to S_pf, whose flop is
searched from the range the preflop solve reads (the direction of the difference is unknown);
one alternative a setting, so "no difference seen" bounds today's value against this one only;
the lab's scale (k10, 64M, six-lean); pots of three or more (p2) untouched.

## Files

- `reading.log`, `reading.json`: the reading, as printed and in full.
- `beside_p3r.json`: E against P3r (beside).
- `join.json`: the join's checks (each part's branch head, shard counts, no problems).
- `files.json`, `check.json`, `check_first.json`, `pilot.json`, `split_e.txt`: the files, the
  build check (as amended and as first read), the pilot and the 82 E shards done before the split.
- `shards.tar.xz` (9.5 MB): every result file of the judged runs, the build check and the pilot
  (6,148 files). To read again: unpack it into a folder OUT, then
  `POKERSCRIBE_ROOT=<checkout> PFT_FILE=lab_t.bps python ../read_tr.py OUT` and
  `../beside_p3r.py OUT`; done here on 9 Dec, both reproduce `reading.json` and
  `beside_p3r.json` byte for byte.
- The runners' branches (`claude/s1b-pf-tradeoffs-part1` to `part3`) and the files branch
  (`claude/s1b-pf-tradeoffs-files`) are temporary; everything needed is here.
