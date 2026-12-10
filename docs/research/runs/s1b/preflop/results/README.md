# S1b step 3(b): the training files

Recorded on 4 Dec 2026 at 16:20 UTC, when both trainings ended and before any reading
(`../PREREG.md`, "Files"). `train.sh` ran from 13:49 to 16:15 UTC in this container (4 cores,
15 GB), with no stop or restart. The binary: `binaries_sha256.txt`.

| | Q_re, `six-lean-reraises` | Q_op, `six-lean-opens` | B, `six-lean` (`../../p_lab/`) |
| --- | --- | --- | --- |
| Information sets at k10 | 243,325,620 | 196,561,260 | 75,470,624 |
| 64M file, sha256 | `c5f92c576aacecebc8b699d045ceeff1b98075d72cb47ff38d58ba2203b5ae19` | `41689ec697981ebec95d7d6a414fd6c6bf5e0e1015a4ef8fcba63d1a9784f3a0` | `0eb60d91109910686077af9f04a46960add4e2c775818d59bf78597f562f63d8` |
| 64M file, bytes | 1,044,120,626 | 839,148,513 | |
| 32M file, sha256 | `71b9e46e3450285611cdd7004362d502f7389f5aa5c4f08c6d86f12c66701c72` | `cd0871a04ada63797dd27c2956f2c1fdda7bc9dfdaa28f7a7c9dd65db34a8d18` | |
| 16M file, sha256 | `c9a2e551f1fe9e055b9bfea27d5ad4657bb39d5c39efbd805b691803cfe762c7` | `7d90d0db7af2e6e060941c451eb5483d4f46171420a801017481cad4267bce3b` | |
| Training time to 16M, 32M, 64M (s) | 1,007, 2,065, 4,197 | 1,026, 2,133, 4,259 | 694, 1,425, 2,920 |
| Peak resident (the binary's own figure) | 10.53 GB | 8.67 GB | 3.43 GB |
| Strategy change, 16M to 32M and 32M to 64M | 0.0899, 0.0673 | 0.0895, 0.0656 | |

The 64M files are at `$S/runs/pre-reraises/` and `$S/runs/pre-opens/` (`train.sh`'s `$S`), with
their checkpoints. `train.jsonl` holds each stage's report from `blueprint train`, and `mem.jsonl`
the resident memory every 30 s (its largest samples, 9.52 and 7.10 GiB, are under the binary's
own peaks because they are sampled).

Each took 1.44 to 1.46 times B's time for the same 64M iterations, on trees 3.2 and 2.6 times
B's (trade-off t1).

## 3(b), read once (`../read_b.py`, `reading_b.json`)

`run_b.sh` from 16:22 to 20:19 UTC (4 Dec): E against R, Q_re and Q_op in 39, 32 and 34
minutes; the fourteen table runs in 2 h 12 min. LBR6-wide-T, 12,000 deals on seed 1,302,801,
all-in equity; De = (against X) - (against R), paired by deal. The tables: X against R, 60,000
hands at each of the seven training tables, "replayed 6 times", pooled with each deck one unit.

| | R (B) | Q_re (`six-lean-reraises`) | Q_op (`six-lean-opens`) |
| --- | --- | --- | --- |
| LBR6-wide-T against it | +302.4 ± 6.8 | +206.7 ± 7.2 | +233.1 ± 6.3 |
| De, all-in equity | | **-95.8 ± 7.2** (z -13.37) | **-69.3 ± 6.8** (z -10.21) |
| De, actual and A6 (beside) | | -101.4 ± 8.5, -90.4 ± 5.8 | -65.4 ± 8.4, -59.4 ± 5.6 |
| Over fcpa: preflop, flop, turn, river | 85.0, 36.0, 39.4, 20.7 | 62.2, 34.2, 33.4, 17.1 | 76.4, 28.3, 25.3, 16.0 |
| Tables, pooled (420,000 hands) | | **-6.8 ± 0.9** | **-7.3 ± 0.8** |
| mixed, stations, nits | | -5.2 ± 1.9, -23.3 ± 3.9, -6.7 ± 1.0 | -10.1 ± 2.0, -9.9 ± 3.6, -3.0 ± 0.8 |
| tags, lags, maniacs, fish247 | | -4.3 ± 1.2, -2.8 ± 1.8, -2.5 ± 2.8, -2.8 ± 1.9 | -6.8 ± 1.2, -3.9 ± 1.8, -14.5 ± 2.8, -2.8 ± 1.7 |
| 1. The preflop leak falls | | yes | yes |
| 2. The tables don't lose (x + 1.96 SE ≥ 0) | | **no** (-5.1) | **no** (-5.7) |
| 3. Worth (c)'s budget | | no | no |

All figures in bb/100. Neither menu passes, so no paid plan follows, and the joint menu does not
come back (it was to come back only if a half passed).

Beside, never judged:
- No illegal action in E (LBR6's or the arms'). At the tables, the engine could not replay 1 to
  9 of about 160,000 decisions at lags, maniacs and tags (the simulator reopens the betting after
  an all-in for less than a full raise), as in earlier runs; none elsewhere. compare.py's
  flags, the same in both menus' runs for R (it plays the same deals): R folded the best
  possible hand 3 times and AA before the flop 7 times in its 420,000 hands; Q_re folded AA 3
  times and Q_op 6. The all-ins 100 big blinds deep before the flop (about 2,600 for R, 2,600
  for Q_re, 3,100 for Q_op) are strategy flags; all are in the `.out` files.
- Over fcpa falls on every street, not only before the flop.
- Trade-off t1 (equal iterations on trees 3.2 and 2.6 times B's) is not tested here: the
  pre-registration reads only a fail of 1 as possibly t1. Whether the tables' loss shrinks with
  more training could be read at $0 by playing the 32M files at the tables beside the 64M ones;
  that is a suggestion, not part of this reading.

## 3(a), read once (`../read_a.py`, `a/reading_a.json`)

A is B with the preflop search of pots of two on (`pfsearch:`, `TablePreflopSettings::default()`).
The pilot (`pilot_a/`) did not stop and fixed N_E = 12,000 and N_T = 60,000. `run_a.sh` played
them from 20:22 to 21:18 UTC (4 Dec) in shards (`a/`): E in 1,975 s of shards (R's E: 2,350 s),
the tables in 1,357 s. The judged runs took under an hour against the pilot's projection of
about 10 h: the pilot's 120 hands a table were mostly start-up, and at the tables only the hands
where A and R part are replayed (about 90 in 6,000).

| A against R, bb/100 | |
| --- | --- |
| LBR6-wide-T against A (R: +302.4 ± 6.8) | +208.8 ± 6.6 |
| De, all-in equity | **-93.6 ± 6.1** (z -15.26) |
| De, actual and A6 (beside) | -94.3 ± 7.1, -95.9 ± 5.1 |
| Over fcpa: preflop, flop, turn, river (R) | 28.5 (85.0), 43.8 (36.0), 40.2 (39.4), 21.5 (20.7) |
| Tables, pooled (420,000 hands) | **+0.4 ± 0.3** |
| mixed, stations, nits | +1.1 ± 0.9, -0.4 ± 0.4, -2.3 ± 0.7 |
| tags, lags, maniacs, fish247 | -1.7 ± 0.8, +2.4 ± 0.9, +4.1 ± 1.2, -0.3 ± 0.3 |
| 1. The preflop leak falls | yes |
| 2. The tables don't lose (x + 1.96 SE ≥ 0) | yes |
| 4. (b) with preflop search on, a variant worth registering | yes |

Beside, never judged:
- A's counts over E's 12,000 deals: 401,335 preflop decisions, 79,152 after an off-menu action,
  32,404 of those in a pot of two, all searched (15,102 solves, no fallback). Trade-off t6: 59.1%
  of the off-menu preflop decisions (11.6% of all preflop decisions) are in pots of three or
  more and are played by the blueprint. The blueprint's off-tree share: 0.37%.
- Over fcpa falls by 56.5 before the flop and rises by 7.8 on the flop, 0.8 on the turn and 0.8
  on the river: LBR6 finds part of what it lost before the flop on the later streets.
- No illegal action in E. At the tables, the engine could not replay 2 decisions in 6 shards
  (12 in all); R folded the best possible hand 3 times, as in 3(b)'s runs (the same deals); the
  rest of compare.py's flags are strategy flags, in the `.out` files.
- Two tables lose by more than 2 SE (nits -2.3 ± 0.7, tags -1.7 ± 0.8) and two win (lags, maniacs);
  each table is beside, the pooled figure is the condition.

## t1, read once (`../read_t1.py`, `t1/reading_t1.json`)

`../T1.md`'s follow-up on trade-off t1: the menus' 32M files against R (B at 64M) at the seven
training tables, 60,000 hands a table on 3(b)'s T seeds, so that each deck pairs with the 64M
runs'; then B's own 16M and 32M files, the calibration. `run_t1.sh` played them from 21:18 UTC
(4 Dec) to 02:50 UTC (5 Dec), alone in the container.

**The container restarted** between 23:22 and 01:00 UTC, which stopped the run during
Q_op32's maniacs table. That table was played again from its first hand at 01:01, on the same
seed with the same command. The cut-off try's output was overwritten unread. Every other table
ran once (`t1/steps.jsonl` lists the maniacs step twice). The checkout had moved from 32a23ed6,
where t1 started, to 958a788 (3(a)'s reading committed on it). That commit changed only result
files and `experiments.md`; the restart checked that nothing else differed.

| bb/100 against R, "replayed 6 times", pooled over 420,000 hands | 32M | 64M | change, paired by deck |
| --- | ---: | ---: | ---: |
| Q_re | -13.0 ± 0.9 | -6.8 ± 0.9 | **+6.2 ± 0.7** (z +8.66) |
| Q_op | -14.0 ± 0.9 | -7.3 ± 0.8 | **+6.7 ± 0.7** (z +10.11) |

**Reading** (fixed in `../T1.md`): for both menus, the table loss shrinks with training. Every
table's change is positive (Q_re +2.1 to +19.0, Q_op +2.4 to +19.7; stations gains most). This
is consistent with t1 (undertraining on the bigger trees) without proving it.

**Beside, the calibration** (never read as a condition): B16 against R, -13.0 ± 0.8; B32
against R, -6.4 ± 0.6. Iterations per information set, from `../T1.md`, for each file:

| File | Iterations per information set | Against R |
| --- | ---: | ---: |
| B16 | 0.21 | -13.0 |
| Q_re at 32M, Q_op at 32M | 0.13, 0.16 | -13.0, -14.0 |
| Q_re at 64M, Q_op at 64M | 0.26, 0.33 | -6.8, -7.3 |
| B32 | 0.42 | -6.4 |
| R (B at 64M) | 0.85 | 0 |

Two plain readings of these figures (no SE across arms, and not part of the reading):
- **At equal iterations** the menus stay about as far behind B. B gains about as much from 32M
  to 64M (B32 loses 6.4 to B64) as the menus do (6.2 and 6.7).
- **At equal iterations per information set** the menus don't look behind B. At 0.13 to 0.16
  they lose about what B16 loses at 0.21. At 0.26 and 0.33 they lose about what B32 loses at
  0.42.

Whether the menus would match or beat B at the tables with B's training per information set
(0.85, about 207M iterations for Q_re and 167M for Q_op, against B's 64M) is open. A $0 or paid run
for it is a suggestion for the manager, not part of this reading.

## t128, read once (`../read_t128.py`, `t128/reading_t128.json`, 7 Dec 2026)

Option 2's free check, as `../T128.md` fixed it (Kevin's go, 7 Dec). Both trainings continued
from their 64M checkpoints to 128M in this container (4,384 s and 4,350 s; peaks 9.6 and 6.1
GiB sampled; sha256 `63fa8977...` and `3ec3fa16...`, `t128/files.json`, written at 08:32 UTC
before any table run), then played at the seven training tables against R, 60,000 hands a table
on t1's seeds, paired by deck with the 32M and 64M runs. Read once at 10:13 UTC (`t128/reading.log`).
bb/100.

| | 32M | 64M | 128M | d2 = x128 - x64 | Pace s = d2 - d1 | Projected crossing (d2 ± SE) | Least squares |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Q_re | -13.0 | -6.8 | **-1.7 ± 0.8** | **+5.1 ± 0.6** (z +8.01) | -1.1 ± 1.1 (z -1.00) | **160M** (156M to 165M) | +5.7 a doubling, 153M |
| Q_op | -14.0 | -7.3 | **-4.0 ± 0.8** | **+3.3 ± 0.6** (z +5.56) | **-3.3 ± 1.0** (z -3.40) | **294M** (259M to 353M) | +5.0 a doubling, 206M |

1. **Both losses keep shrinking** from 64M to 128M (d2 more than 2 SE above 0).
2. **The pace**: no clear change for Q_re; **Q_op's shrinking slows** (it gained 6.7 from 32M to
   64M, 3.3 from 64M to 128M).
3. **At 128M both still lose** (x128 + 2 SE: Q_re -0.1, Q_op -2.4). Q_re is close to R.
4. **The crossing**, projected, never measured: Q_re about 160M, before its information-set match
   (207M); Q_op about 294M, well past its match (167M). The 32M-to-64M pace alone had predicted
   about 137M and 136M (x128 about -0.6 for both): Q_re fell short of that by about 1 bb/100,
   Q_op by about 3.
5. **What it suggests** (not a test): for Q_re, undertraining explains nearly all of the table
   loss at these sizes. For Q_op, the loss shrinks more slowly than undertraining alone predicted,
   so something else may hold part of it (the opens menu itself, the abstraction, or R's tuning to
   these tables).

**By table**, 128M (d2): Q_re mixed -1.2 (+4.0), stations -8.0 (+15.3), nits -4.3 (+2.4), tags
-1.7 (+2.6), lags +0.1 (+2.9), maniacs +2.3 (+4.7), fish247 +1.3 (+4.1). Q_op mixed -9.0 (+1.1),
stations -3.6 (+6.4), nits -2.3 (+0.6), tags -4.7 (+2.1), lags -2.9 (+1.0), maniacs -6.7 (+7.8),
fish247 +1.3 (+4.1). Every table's change is positive for both; Q_op's mixed, nits and lags
barely move.

**The container restarted** at about 09:11 UTC during Q_re128's fish247 table; it was played
again from its first hand on the same seed, the cut-off try overwritten unread (`t128/steps.jsonl`).
The 128M files' sha256s were checked unchanged before the restart.

**Cost**: $0; 4 h 7 min (training 2 h 28 min, tables 1 h 39 min of play).

## t256, read once (`../read_t256.py`, `t256/reading_t256.json`, 7 Dec 2026)

The next free check, as `../T256.md` fixed it (the manager's go, 7 Dec, under Kevin's standing
go for $0 work; pre-registered in 8049c41 before any training past 128M). Q_re was continued
from 128M to 256M. R (B at 64M) was continued in a copy of its folder to 128M and 256M, with the
binary that trained it (`bin/blueprint` d4f951b7, `../../p_lab/spec.json`; the copied 64M
checkpoint's sha256 `16ac4b10...` matched the original). Each file played against R at the
seven training tables on t1's seeds, paired by deck. Figures are bb/100, "replayed 6 times".

| | 32M | 64M | 128M | 256M |
| --- | --- | --- | --- | --- |
| Q_re against R | -13.0 | -6.8 | -1.7 ± 0.8 | **+1.8 ± 0.8** |
| B (R's training) against R | -6.4 | 0 | +3.7 ± 0.6 | +5.5 ± 0.7 |
| Q_re against B at the same iterations (G) | -6.6 (t1) | -6.8 | -5.3 ± 0.9 | **-3.7 ± 0.8** |

1. **Q_re keeps improving** (d3 = q256 - q128 = +3.5 ± 0.6, z +5.86), and at 256M it **beats R**
   (+1.8 ± 0.8; q256 - 2 SE = +0.2, just above 0).
2. **R still gains with training**: +3.7 ± 0.6 at 128M, +5.5 ± 0.7 at 256M.
3. **The counted figure is a loss.** G256 = q256 - r256 = **-3.7 ± 0.8** (z -4.63). At the same
   iterations, Q_re's menu still trails R's.
4. **Contribution: none.** R0-P's projection stays **-9.8** at 0.5 (-1.7 at 1.0), against the
   +1.5 bar, and (c)'s row stays at +0.1. Beside it, not counted: q256 (against R at 64M, close
   to equal training per information set, 1.05 against 0.85) reads a gain. In place of +0.1 it
   would give 0.5 × 1.8 = +0.9, and the projection would be -9.0 at 0.5 (0.0 at 1.0).
5. **The matched gap closes**: from -5.3 ± 0.9 at 128M to -3.7 ± 0.8 at 256M, a change of +1.7 ±
   0.8 (z +2.14, just past the 2 SE line).
6. **Compute.** Q_re took 16,075 s of training to 256M (17,000 to 17,200 iterations a second in
   these stages); R took 10,559 s (24,200 to 26,000). An iteration of Q_re takes about 1.47 times
   as long, so at equal seconds Q_re256 would face R at about 390M. Peak resident memory: Q_re
   10.7 GB, R 3.5 GB (the trainers' own figures).

**Against the predictions written before the run.** q256 came in at +1.8, against +3.4 to +4.2
predicted: Q_re's gain a doubling fell from +6.2 and +5.1 to +3.5. R gained far less than t1's
pace implied (+5.5 at 256M, against about +12.8). G256 is therefore -3.7, not about -9.

**By table** (q256 | r256 | G256): mixed +0.3 | +4.5 | -4.2; stations +1.4 | +13.3 | -11.9; nits
-2.1 | +0.5 | -2.6; tags +0.9 | +3.3 | -2.3; lags +1.9 | +4.6 | -2.6; maniacs +7.5 | +8.0 | -0.5;
fish247 +2.8 | +4.5 | -1.7. G256 is negative at every table, and stations holds most of it. Nits
is the only table where Q_re still loses to R at 64M.

**What it suggests** (not a test):
- **The menu's value depends on how training is matched.** At equal training per information set
  Q_re's menu is ahead of R's (+1.8). At equal iterations, which is what the same budget buys, it
  is behind (-3.7).
- **The gap is closing.** R's own gain halves each doubling (+6.4, +3.7, +1.8), while Q_re's falls
  more slowly (+6.2, +5.1, +3.5).
- **A projection, never measured.** If both trends held, the matched gap would reach 0 around
  1,200M iterations (about 2.2 more doublings at +1.7 a doubling). This extrapolates from one
  change of z +2.1.
- **The bar.** For the decision note's bar the menu needs a positive gain at matched iterations,
  and no point so far shows one.

**The container stopped** at about 10:24 UTC while the session was idle, 4 minutes into Q_re's
first stage. No waiter kept the session active, unlike t128. The last memory sample was steady at
7.3 GB, as at 128M, so the trainer was not killed for memory. Q_re's training restarted at 13:01
from its unchanged 128M checkpoint, the one resume T256.md allows (`t256/steps.jsonl`). Nothing
else failed.

**Cost**: $0. From the restart, 5 h 30 min (13:01 to 18:31 UTC): training 4 h 12 min (Q_re 2 h
5 min, R 2 h 7 min) and tables 1 h 14 min. The stop cost a further 2 h 37 min of waiting.
