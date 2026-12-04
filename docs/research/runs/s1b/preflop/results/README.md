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
