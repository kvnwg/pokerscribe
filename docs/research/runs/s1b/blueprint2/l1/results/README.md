# L1, the lab check: results (16 Dec 2026)

Part 10c of design B (`../../INTERFACES.md`, sections 3 and 8). The check pre-registered in
`../PREREG.md` (4932f25; Amendment 1, 154b040, before any reading) ran in full at $0 in this
session's container (4 cores, 15 GB):

- training from 01:17 UTC on 15 Dec, stopped at 03:35 for Amendment 1 before any reading
  completed (`superseded/README.md`), E2 and S trained again to 64M by 05:04;
- the 64M readings 05:04 to 13:53;
- the three arms to 256M by 20:27;
- the 256M readings 20:27 UTC on 15 Dec to 03:13 UTC on 16 Dec.

A container restart at about 00:27 UTC on 16 Dec interrupted one step, the 256M table of S
against E2 at maniacs on the fresh decks. Its output was empty and never read. `run.sh` was
started again at 00:28: it skipped every finished step (logging a second `64M/done` as it
passed the finished 64M readings) and ran that table again from its start on its own seed,
1,308,015. `steps.jsonl` lists the step twice. No held seed was used.

`summarize.py` (frozen with the pre-registration) read the results once, at 03:20 UTC on 16
Dec, and wrote `summary.txt` and `summary.json` here. This file restates them and adds the
notes below.

## The verdict

**L1 passes**: all 12 judged readings pass (T, F and W, main and fresh deals, at 64M and
256M), and the BR6 flag is raised at neither read. One of section 6's systematic signs is
seen and goes to Kevin with the verdict: BR6 wins more against S than against both exact
runs at both reads, by less than the flag's bar (note 1). A second, the decisions the engine
couldn't replay, is the harness's known mismatch, in all three files (note 2).

## Files

| File | Iterations | sha256 | Size | Information sets |
| --- | ---: | --- | ---: | ---: |
| E1, exact, seed 1 | 64M | `de543273af3fc562a3c57ca0f61cd311f5aa39cebc35375ad6a63ade8b7a79ca` | 320.8 MB | 75,470,624 |
| E2, exact, seed 1,308,001 | 64M | `fd4847433787ddc9192f0331ed5505a1cb2b982a719cc793558c83d7f15c01a1` | 320.8 MB | 75,470,624 |
| S, `spr13`, seed 1,308,002 | 64M | `914592321c9ffa386e0663c39caff58a36b398b51257f793c5add13828429c87` | 133.1 MB | 30,753,544 |
| E1 | 256M | `f7475377a29c3a30d84559b88f57dc2ee5b6de2f7d3952c033d158b4b9c789f3` | 320.8 MB | 75,470,624 |
| E2 | 256M | `5d3677c31ced32ee543e937cf9089ffd105d6b534949102f1fd0473696c56739` | 320.8 MB | 75,470,624 |
| S | 256M | `bd57d73a2cb11aa3ac229fc9b84fb2832dc1b9b02fb0bc45cc7ba8f743c6ffe5` | 133.1 MB | 30,753,544 |

S stores 2,457,862 groups. Binaries: `binaries_sha256.txt` (built at 3f1da82); the specs are
`E1.json`, `E2.json` and `S.json`, written by `../specs.py` from `p_lab/spec.json`.

## The judged readings

bb/100. T is pooled over the seven tuning tables at 150,000 hands a table ("replayed 6
times"). F and W are paired by deal on all-in equity. H is the exact run LBR6 wins more
against. A reading fails only at T's max(x - 2.5 SE) of -2.0 or below, or at S - H of
+2.5 SE or above.

| Read | Deals | T: S - E1 | T: S - E2 | max(x - 2.5 SE) | F: S - H (z) | W: S - H (z) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| 64M | main | -0.35 ± 0.48 | +0.06 ± 0.48 | -1.14 | -0.56 ± 1.40 (-0.40, H E2) | -15.92 ± 8.89 (-1.79, H E1) |
| 64M | fresh | -1.30 ± 0.48 | -0.02 ± 0.47 | -1.20 | -1.30 ± 1.39 (-0.94, H E1) | -18.45 ± 9.27 (-1.99, H E1) |
| 256M | main | -0.42 ± 0.41 | +0.39 ± 0.42 | -0.65 | -1.35 ± 1.28 (-1.06, H E1) | -12.90 ± 8.62 (-1.50, H E1) |
| 256M | fresh | +0.03 ± 0.41 | +0.05 ± 0.42 | -1.00 | +1.62 ± 1.29 (+1.25, H E1) | -15.90 ± 8.70 (-1.83, H E1) |

Every reading passes. The A6 figures beside F and W (`summary.txt`) agree in direction:
S - H on A6 runs from -1.68 to +0.50 for F and from -12.70 to -4.26 for W.

## Reported, deciding nothing

| Reading | 64M | 256M |
| --- | --- | --- |
| BR6 against E1, E2, S (1,000,000 hands) | +3.42 ± 1.20, +3.84 ± 1.19, +5.02 ± 1.25 | +0.77 ± 1.10, +4.83 ± 1.10, +5.18 ± 1.18 |
| BR6, S minus the higher exact run (flag bar) | +1.18 ± 1.72 (4.31): not raised | +0.35 ± 1.61 (4.03): not raised |
| T-plan, S - E1 on the first 60,000 hands a table, main | -0.76 ± 0.76, x - 2.5 SE -2.65: fails | +0.09 ± 0.65, -1.53: passes |
| T-plan, fresh | -1.40 ± 0.76, -3.31: fails | +0.10 ± 0.65, -1.52: passes |
| Arena, S at one seat among five E1 (400,000 deals) | +1.18 ± 0.49 (AIVAT +0.92 ± 0.33) | +0.70 ± 0.46 (AIVAT +0.51 ± 0.31) |
| Arena, E2 among five E1 (the control) | -0.01 ± 0.49 (AIVAT +0.02 ± 0.33) | +0.26 ± 0.46 (AIVAT +0.12 ± 0.31) |
| Off-tree share, E1: all, preflop, flop, turn, river | 5.90%, 1.95%, 10.36%, 10.94%, 12.55% | 5.81%, 1.76%, 10.68%, 11.86%, 13.60% |
| Off-tree share, S | 7.04%, 2.01%, 12.42%, 13.27%, 15.37% | 6.88%, 1.80%, 12.88%, 14.15%, 15.39% |

Training (`summary.txt` has every stage):

- **Iterations a second** were about the same in the three arms: S 22,167 to 27,923, E1
  23,811 to 26,601, E2 22,984 to 28,797 across the six stages. At this scale on 4 threads,
  sharing saves memory, not time an iteration.
- **Memory**: S's file is 41.5% of an exact file's size and its information sets 40.7% of the
  count. Its trainer's peak resident memory, by the trainer's own figure, is 1.78 GB against
  3.46 GB, 51%. The 30-second samples in `mem.jsonl` give lower peaks (E1 2.50 GiB, S 1.27
  GiB); the trainer's figure is the one quoted.
- **Information sets visited** at 256M: S 9,792,135 of 30.75M; E1 14,320,512 and E2
  14,330,707 of 75.47M.

## Notes

1. **Section 6's systematic signs, applied by hand.** `summary.txt` ends with "Systematic
   signs: none flagged", but `summarize.py` implements only the first of section 6's three
   signs. That is a defect in the frozen script. It stays unedited, since it was frozen
   before the reading, and the three signs are applied here from its figures:
   - *A table where S loses to both exact runs below z -2.5 at either read*: none. The
     lowest are 64M maniacs main (S - E1 -3.29 ± 1.68, S - E2 -3.43 ± 1.66, z about -2.0)
     and 256M mixed main (-2.03 ± 0.98 and -1.56 ± 1.00).
   - *Any illegal action or unreplayed decision*: **seen**, unreplayed decisions (note 2).
     There was no illegal action in any LBR6 run or arena. The arenas' AIVAT had no
     unexplained decision.
   - *LBR6 or BR6 winning more against S than against both exact runs at both reads, even
     under the bar*: **seen for BR6**. At 64M, BR6 wins +5.02 against S, +3.42 against E1 and
     +3.84 against E2. At 256M it wins +5.18, +0.77 and +4.83. Over the higher exact run that
     is +1.18 ± 1.72 and +0.35 ± 1.61, about a quarter and a tenth of the flag's bar, and over
     the two exact runs' mean +1.39 and +2.38.
     - For scale, the two exact runs themselves differ by 4.06 ± 1.56 at 256M (z 2.6), so
       BR6 at this scale moves with the training seed by about as much as S's distance from E1
       (+4.41).
     - The three responses share their valuation hands but are separate trainings, so the
       figures are not paired.
     - Not seen for LBR6. fcpa6 wins more against S than against both exact runs on the
       fresh deals at 256M only (S - E1 +1.62 ± 1.29, S - E2 +2.71 ± 1.29), not at 64M.
       Wide-T wins less against S than against both exact runs in all four readings.

     This sign goes to Kevin with the verdict. The judged BR6 check of the storage rule is
     part 10b's. On three other trainings of the same configuration at 64M (seeds 1,308,031
     to 1,308,033), it found S between its two exact runs: X1 +5.54 ± 1.18, X2 +4.31 ± 1.19,
     S +5.37 ± 1.25 (`../../p10b/RESULT.md`, C3). Across the two checks, then, S is above both
     exact runs in two of three readings, by at most +1.2 over the higher one.
2. **Decisions the engine couldn't replay**: 590 of the 14,453,395 decisions asked in the 56
   table runs (0.004%).
   - The most in one run was 50 of 428,826, at 64M, S against E2, maniacs main. Nits and
     fish247 had none; stations had them only at 64M main (2 and 1).
   - Every one has the cause `compare.py`'s docstring describes: after an all-in for less
     than a full raise the simulator reopens the betting, and the strategy then checks or
     folds.
   - `compare.py` adds both sides of a run. The examples it prints name E1 and E2 in most
     runs and S once, so exact and shared files alike meet it: a property of the harness,
     not of sharing. Earlier runs saw 6 of 613,434 and 16 of about 2.3M.
   - The off-tree audit's one error at each read is the same thing: one preflop decision of
     E1 at maniacs that `Strategy.reading` couldn't replay.
3. **The tables at 64M.** On the fresh decks S trailed E1 by 1.30 ± 0.48 (z -2.7) but not E2
   (-0.02 ± 0.47); on those decks E2 trailed E1 by about the same 1.3. The training seed moves
   the tables by about S's deficit, which is why the judged form reads S against both exact
   runs. Under the plan's form (T-plan, S against E1 alone on 60,000 hands a table), L1
   would fail at 64M on both deal sets and pass at 256M. `../PREREG.md`, section 8 point 2,
   gives the reasons it is not the judged form (an S as good as E1 fails a reading 36% of the
   time). At 256M, S is within 0.42 of both exact runs on both deal sets.
4. **LBR6-wide-T wins less against S at every reading**: S - H from -12.90 to -18.45 (z -1.5
   to -2.0), A6 -4.26 to -12.70. The main and fresh readings of one read share their files,
   so these are two independent pairs of readings, not four. No reading passes 2.5 SE, the
   check registers no claim in this direction, and none is made. The no-worse rule credits
   S with nothing for it.
5. **Off-tree shares** are higher for S after the flop (at 256M: flop 12.88% against 10.68%,
   turn 14.15% against 11.86%, river 15.39% against 13.60%) and equal before it (1.80%
   against 1.76%). S also makes more decisions at every street in the same hands (at 256M
   10,282 against 9,473 before the flop, 3,004 against 2,557 on the flop, 1,982 against
   1,721 on the river): it plays more hands on. Why its shares after the flop are higher is
   not investigated, as registered.

   Section 6 also asks for the shares table by table. `summarize.py` doesn't print them, but
   `offtree.json` holds them. All streets together:

   | Table | E1 64M | S 64M | E1 256M | S 256M |
   | --- | ---: | ---: | ---: | ---: |
   | mixed | 7.52% (188 of 2,500) | 9.48% (272 of 2,869) | 6.26% (145 of 2,316) | 9.56% (231 of 2,416) |
   | stations | 2.55% (85 of 3,328) | 1.56% (57 of 3,664) | 2.26% (69 of 3,053) | 1.41% (48 of 3,402) |
   | nits | 1.81% (35 of 1,930) | 3.13% (65 of 2,079) | 2.05% (35 of 1,708) | 2.65% (51 of 1,928) |
   | tags | 6.67% (151 of 2,265) | 5.76% (139 of 2,412) | 6.05% (118 of 1,950) | 5.84% (127 of 2,176) |
   | lags | 8.67% (196 of 2,261) | 11.62% (312 of 2,685) | 9.81% (200 of 2,038) | 11.10% (262 of 2,360) |
   | maniacs | 15.75% (365 of 2,318) | 19.01% (509 of 2,678) | 15.13% (328 of 2,168) | 18.94% (458 of 2,418) |
   | fish247 | 0.51% (15 of 2,935) | 1.02% (34 of 3,319) | 0.93% (24 of 2,583) | 1.22% (36 of 2,942) |

   S's share is higher at five tables and lower at stations and tags, at both reads.
6. **compare.py's `problems` labels** appear on both sides of every comparison, of the same
   kinds as in the P check: jams 100bb deep before the flop with weak hands, a few folds of
   AA before the flop, and a few folds of the best possible hand. They're a property of lab
   files at 64M and 256M, not a fault in the run.
7. **Cost and time**: $0. About 26 hours of wall time in this container, against the 35
   projected. The scratch directory keeps the strategy files, `compare.py`'s saves and the
   LBR6 deal rows uncompressed; the rows are here gzipped.
