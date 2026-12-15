# The crossover ladder: results

The question (Manager Fred, for the S1b blueprint 2 plan): richer six-max games lose to `six-lean`
at matched lab training. Do they overtake it with more training, and where? Pre-registered in
`PREREG.md` before any reading, run by `RUNNER.md` on nine containers, read once per rung by
`analyze.py` as fixed. $0. A measurement for the plan, not a gate.

- **Arms** (S1b lab spec: k10, 100bb, dense, full average, no pruning, linear weighting, 4 threads),
  three trainings each on fresh seeds (`s1b-blueprint2-crossover` in `docs/research/seeds.json`,
  1,302,881 to 1,302,900; narrowed from 1,302,920 on 15 Dec, PREREG.md):
  - C: `six-lean`, the control (75.5M information sets);
  - Vre: `six-lean-reraises`, the plan's Q_re (243.3M);
  - Vlm: `six-lean` with `limp: merged` (213.1M).
- **Readings** at 64M, 256M, 512M and 1,024M (the top), with 2,048M as an extension:
  - the seven training tables, 60,000 hands each, against one reference R (the control on one
    thread to 64M; bit-for-bit the same in all nine containers);
  - LBR6-wide-T at 6,000 deals.

  No held-out table is in any reading.
- **Files**:
  - `results/reading.txt` and `results/reading.json`: `analyze.py`'s output at the 1,024M top.
  - `results/reading-2048.txt` and `results/reading-2048.json`: the same with the 2,048M
    extension.
  - `results/RUN/`: each part's readings, steps, training log and memory.
  - `results/size_k10.jsonl`, `results/size_k200.jsonl`: `blueprint size` for each game.
  - No strategy file is kept in the repository.

## The top reading (1,024M, read 12 Dec 2026 at 04:00 UTC)

The figures are bb/100 against R, variant minus control at matched iterations (the primary
match), as mean ± SE. There are three runs an arm, so every SE includes training noise.

| Rung | Vre minus C | equal seconds | Vlm minus C | equal seconds | Control against R |
| --- | --- | ---: | --- | ---: | --- |
| 64M | -7.53 ± 0.28, behind | -9.36 | +0.28 ± 0.63, no clear difference | -2.00 | +0.83 ± 0.23 |
| 256M | -3.87 ± 0.73, behind | -4.76 | +2.08 ± 0.36, ahead | +0.97 | +6.37 ± 0.35 |
| 512M | -2.17 ± 0.43, behind | -2.58 | +2.29 ± 0.48, ahead | +1.77 | +7.72 ± 0.31 |
| 1,024M | **-1.31 ± 0.40, behind** (95% -2.43 to -0.20) | -1.73 | **+2.76 ± 0.46, ahead** (95% +1.49 to +4.03) | +2.24 | +8.35 ± 0.38 |

### The crossover verdicts, as pre-registered

- **Vre: behind and closing.**
  - Change from 256M to 1,024M: +2.56 ± 0.62 (95% +0.53 to +4.58), closing.
  - Slope: +1.28 ± 0.31 a doubling.
  - One-rung steps a doubling: +1.83 (64M to 256M), +1.71, +0.85.
  - Projected crossing (an extrapolation, never a measurement):
    N* = 1,024M × 2^(1.31 / 1.28) = **2,088M lab iterations**. The range from the slope ± 1 SE
    is 1,817M to 2,620M.
- **Vlm: crosses within the ladder.**
  - It is ahead from 256M on.
  - Change from 256M to 1,024M: +0.68 ± 0.32 (95% -0.21 to +1.57), no clear change.
  - Slope: +0.34 ± 0.16 a doubling.

### Per table (gap ± SE, at 64M / 256M / 512M / 1,024M)

| Table | Vre minus C | Vlm minus C |
| --- | --- | --- |
| mixed | -5.5 ± 0.6 / -2.7 ± 0.8 / -1.6 ± 1.0 / -0.6 ± 0.8 | +2.9 ± 0.6 / +3.6 ± 0.9 / +4.6 ± 1.3 / +4.7 ± 0.8 |
| stations | -22.2 ± 1.6 / -12.0 ± 2.8 / -6.0 ± 1.6 / -3.4 ± 1.6 | -5.6 ± 3.2 / +1.3 ± 1.5 / +0.5 ± 2.8 / +1.2 ± 2.5 |
| nits | -4.4 ± 0.8 / -2.2 ± 0.4 / -2.4 ± 0.3 / -2.4 ± 0.2 | +4.6 ± 0.6 / +4.6 ± 0.6 / +4.2 ± 0.4 / +4.4 ± 0.4 |
| tags | -5.4 ± 0.9 / -3.0 ± 0.5 / -2.8 ± 0.7 / -2.5 ± 0.5 | +3.6 ± 0.7 / +3.8 ± 0.6 / +3.8 ± 0.6 / +3.9 ± 0.5 |
| lags | -5.0 ± 0.9 / -2.2 ± 1.3 / -1.6 ± 1.2 / -2.2 ± 1.0 | -0.4 ± 0.9 / +1.3 ± 0.9 / +2.1 ± 1.1 / +1.9 ± 1.2 |
| maniacs | -8.3 ± 1.4 / -3.2 ± 0.5 / -0.9 ± 0.8 / +1.3 ± 1.9 | -1.8 ± 1.9 / -1.3 ± 0.7 / -0.4 ± 1.2 / +0.5 ± 1.7 |
| fish247 | -2.0 ± 1.5 / -1.8 ± 0.6 / +0.1 ± 0.8 / +0.5 ± 0.7 | -1.4 ± 0.4 / +1.2 ± 0.6 / +1.1 ± 0.7 / +2.7 ± 1.0 |

### Robustness, LBR6-wide-T (A6, bb/100; lower is less exploitable)

| Rung | C | Vre | Vlm | Vre minus C | Vlm minus C |
| --- | ---: | ---: | ---: | --- | --- |
| 64M | 307 ± 3 | 223 ± 6 | 281 ± 1 | -83.9 ± 6.7 | -25.7 ± 3.6 |
| 256M | 323 ± 2 | 238 ± 2 | 301 ± 3 | -85.0 ± 2.5 | -22.2 ± 3.5 |
| 512M | 327 ± 2 | 244 ± 3 | 311 ± 4 | -83.3 ± 3.9 | -15.7 ± 4.6 |
| 1,024M | 333 ± 2 | 251 ± 1 | 320 ± 5 | -82.5 ± 2.3 | -13.0 ± 5.4 (95% -30.8 to +4.9) |

- Vre is less exploitable than C by more than the margin of 20 at every rung (the note in
  PREREG).
- Vlm's advantage shrinks with training: 26, 22, 16, then 13 with an interval that reaches 0.
- Beside: every arm's LBR6 figure rises with training (C from 307 to 333). The abstract-game
  strategy sharpens, and the sizes off its menu find more.
- What the wide-T sizes win over fcpa at 1,024M, arm means, bb/100:

  | Arm | preflop | flop | turn | river |
  | --- | ---: | ---: | ---: | ---: |
  | C | 98.6 | 37.2 | 44.5 | 21.8 |
  | Vre | 83.3 | 35.4 | 39.9 | 18.7 |
  | Vlm | 75.9 | 41.8 | 44.9 | 23.1 |

### The control's own curve (for the plan's Route 1 ratio)

| Span | Gain a doubling (runs) | Ratio to the span before |
| --- | --- | --- |
| 64M to 256M | 2.77 ± 0.06 (2.79, 2.86, 2.66) | |
| 256M to 512M | 1.35 ± 0.12 (1.13, 1.39, 1.53) | 0.49 ± 0.05 |
| 512M to 1,024M | 0.63 ± 0.15 (0.33, 0.78, 0.78) | 0.47 (ratio of means; runs 0.30, 0.56, 0.51, mean 0.46 ± 0.08) |

The plan's 0.53 a doubling is a little above both lab ratios.

### Cost per arm (lab, stages with nothing else running, all time logged)

| Arm | Iterations a second (4 threads) | ρ (seconds an iteration over C) | Peak memory | Strategy file | k200 information sets | k200 dense arrays | k200 strategy file |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| C | 25,681 | 1 | 3.53 GB | 0.32 GB | 1.38 billion | 35.5 GB | 5.9 GB |
| Vre | 16,256 | 1.58 | 10.91 GB | 1.04 GB | 4.37 billion | 113.2 GB | 18.8 GB |
| Vlm | 14,521 | 1.77 | 9.81 GB | 0.93 GB | 3.33 billion | 88.4 GB | 14.7 GB |

- Scale: k200 information sets over k10 are 18.3 for C, 18.0 for Vre and 15.6 for Vlm.
- PREREG maps the lab's N to the full k200 tree at about 18.4 N, by iterations per information
  set. That mapping is an assumption (t1 in PREREG).
- On that mapping, Vre's projected crossing (2,088M lab) is about 38 billion full-scale
  iterations (33 to 48 billion). Even the low end is above the plan's Route 1 at most
  (32,768M).
- Vlm crossed between 64M and 256M lab, about 1.2 to 4.7 billion full-scale.
- ρ is measured at k10; uniform tree walks give 1.23 (Vre) and 1.31 (Vlm), so most of the
  measured ρ is memory traffic, which is likely larger at k200, not smaller.

## Reading beside the verdicts (not pre-registered)

These are observations on the readings above. They change no verdict.

- **Vre's linear projection is likely optimistic.** The fixed rule extends the slope from 256M to
  1,024M (1.28 a doubling). But the last one-rung step (0.85 ± 0.27) is half the one before
  (1.71 ± 0.37), as the control's own gain halves (0.47).
  - If the closing keeps halving, the gap levels near -0.5 and Vre does not cross at matched
    iterations.
  - The per-table readings point the same way:
    - The closing since 256M is at stations (-12.0 to -3.4) and maniacs (-3.2 to +1.3).
    - Nits (-2.2, -2.4, -2.4), tags (-3.0, -2.8, -2.5) and lags (-2.2, -1.6, -2.2) have
      stopped closing.
    - If those three hold and stations closes fully, the pooled gap levels near -0.8.
  - At equal seconds Vre is further behind (-1.73 at 1,024M).
- **The 2,048M extension discriminates.**
  - The linear projection expects Vre's gap near 0.0 there.
  - Halving steps expect about -0.9.
  - The SE is about 0.4, so the two are about two SEs apart.
- **Vlm's lead is broad.**
  - At 1,024M, no table is behind.
  - It is ahead at mixed (+4.7 ± 0.8), nits (+4.4 ± 0.4), tags (+3.9 ± 0.5) and fish247
    (+2.7 ± 1.0).
  - Stations and maniacs are near 0.
  - It stays ahead at equal seconds (+2.24 at 1,024M).

## Stops and failures (PREREG counts each restart as a failure)

- **This container (C_a)**: restarted seven times.
  - 10 Dec about 12:00 (12 hours lost).
  - 11 Dec 04:19 (2 hours lost). This and the 10 Dec restart each came while a turn waited
    on an approval with no background task.
  - 11 Dec about 20:02 and 20:29, with the keepalive running (about 10 minutes each; resumed
    from checkpoints).
  - 12 Dec about 00:38, during C_a's 2,048M reading (the nits table restarted from its seed).
  - 12 Dec about 01:29, after C_a was done.
  - 13 Dec between about 20:14 and 20:57, with nothing running here but the keepalive.
- **Vlm_c**: its container restarted at about 00:24 on 12 Dec, during training.
- **Vlm_a**: its container restarted at about 01:54 on 12 Dec, during its 1,024M readings
  (stations restarted from its seed).
- **Five more training restarts, 12 Dec 01:53 to 02:09**: the 2,048M training step started
  again in Vlm_b (01:53, a minute after it began), Vre_a (01:58), C_c (01:58), Vre_b (01:58)
  and Vre_c (02:09), each resuming from its last checkpoint (`train.jsonl`, `steps.jsonl`).
  The branch records don't say whether each was a container restart or a re-run of
  `part.sh`; counted as restarts. C_c then finished training at 04:18, so little was lost.
- **Two re-runs at the first stage**: C_c (11 Dec 00:57 and 01:08) and Vlm_a (00:56 and
  00:59) started the 16M stage twice, minutes apart, before any checkpoint.
- **What survived**: every part resumed from its last checkpoint. `part.sh` checked each
  strategy file's sha256 against its training log before and after reading.
- **Integrity**: no STOP line, and no illegal action in any LBR6 reading.
- **R**: identical in all nine containers (checkpoints `caf7db7a`, `7b35d193`, `2a7dd438` at
  16M, 32M, 64M).

## The 2,048M extension (read 14 Dec 2026 at 16:53 UTC)

The manager decided before any 1,024M reading to run it. It was read under the same rules when
the last part had it (Vlm_c, 16:46 on 14 Dec), by `analyze.py --top 1024000000 2048000000` as
fixed. No figure from a part's 2,048M files was looked at before then.

- **Files**: `results/reading-2048.txt` and `results/reading-2048.json`. `results/reading.txt`
  and `results/reading.json` keep the 1,024M reading as written.
- **What the new run changes below 2,048M**: nothing in the gaps, the E figures, the trends or
  the 1,024M crossover verdicts (checked line by line against `reading.txt`). The equal-seconds
  column and the cost move, by the fixed rule: ρ now takes in the 2,048M stages, and the
  control's curve past 1,024M is measured instead of extrapolated.

| Rung | Vre minus C | equal seconds | Vlm minus C | equal seconds | Control against R |
| --- | --- | ---: | --- | ---: | --- |
| 1,024M (as above) | -1.31 ± 0.40, behind | -1.56 | +2.76 ± 0.46, ahead | +2.49 | +8.35 ± 0.38 |
| 2,048M | **-1.01 ± 0.50, no clear difference** (95% -2.39 to +0.36) | -1.26 | **+3.48 ± 0.74, ahead** (95% +1.22 to +5.75) | +3.21 | +8.71 ± 0.37 |

Equal seconds in the new run at 64M, 256M, 512M, 1,024M: Vre -9.45, -4.81, -2.60, -1.56; Vlm
-1.84, +1.05, +1.81, +2.49.

### The crossover verdicts at 2,048M, as pre-registered

- **Vre: can't tell.**
  - The gap's interval (-2.39 to +0.36) contains 0, so no clear difference, and its lower end is
    below -2, so not within 2.
  - Change from 256M to 2,048M: +2.86 ± 0.42 (95% +1.10 to +4.62), closing.
  - Slope: +0.94 ± 0.15 a doubling.
  - One-rung steps a doubling: +1.83 (64M to 256M), +1.71, +0.85, then **+0.30 ± 0.30**
    (1,024M to 2,048M, no clear change).
  - `analyze.py` prints a projected crossing whenever the gap is negative and the slope
    positive: 2,048M × 2^(1.01 / 0.94) = **4,318M lab** (3,895M to 4,979M). PREREG attaches the
    projection to "behind and closing"; under "can't tell" it is reported beside only.
- **Vlm: crosses within the ladder.**
  - Ahead at 2,048M, as from 256M on.
  - Change from 256M to 2,048M: +1.40 ± 0.55 (95% -0.92 to +3.72), no clear change.
  - Slope: +0.47 ± 0.15 a doubling; step 1,024M to 2,048M +0.72 ± 0.53.

### Per table at 2,048M (gap ± SE; 1,024M in brackets)

| Table | Vre minus C | Vlm minus C |
| --- | --- | --- |
| mixed | -1.0 ± 0.9 (-0.6) | +4.5 ± 0.8 (+4.7) |
| stations | -1.4 ± 2.0 (-3.4) | +6.1 ± 3.3 (+1.2) |
| nits | -2.3 ± 0.4 (-2.4) | +4.5 ± 0.4 (+4.4) |
| tags | -1.8 ± 0.7 (-2.5) | +3.7 ± 0.7 (+3.9) |
| lags | -0.1 ± 0.6 (-2.2) | +3.7 ± 0.5 (+1.9) |
| maniacs | +0.2 ± 1.7 (+1.3) | -0.9 ± 1.3 (+0.5) |
| fish247 | -0.7 ± 0.8 (+0.5) | +2.9 ± 0.8 (+2.7) |

### Robustness at 2,048M, LBR6-wide-T (A6, bb/100; lower is less exploitable)

| Rung | C | Vre | Vlm | Vre minus C | Vlm minus C |
| --- | ---: | ---: | ---: | --- | --- |
| 1,024M | 333 ± 2 | 251 ± 1 | 320 ± 5 | -82.5 ± 2.3 | -13.0 ± 5.4 |
| 2,048M | 335 ± 3 | 261 ± 4 | 327 ± 2 | -73.9 ± 4.5 (95% -86.4 to -61.4) | -8.2 ± 3.6 (95% -18.2 to +1.9) |

- No flag. Vre is still less exploitable than C by more than 20 (the note).
- Vlm's advantage keeps shrinking (26, 22, 16, 13, 8); at 2,048M its interval contains 0.
- What the wide-T sizes win over fcpa at 2,048M, arm means, preflop / flop / turn / river: C
  99.8 / 36.7 / 45.6 / 21.9, Vre 85.4 / 34.3 / 40.1 / 19.1, Vlm 77.7 / 41.3 / 45.6 / 23.5.

### The control's own curve, extended

| Span | Gain a doubling (runs C_a, C_b, C_c) | Ratio to the span before |
| --- | --- | --- |
| 512M to 1,024M | 0.63 ± 0.15 (0.33, 0.78, 0.78) | 0.47 |
| 1,024M to 2,048M | 0.35 ± 0.22 (0.78, 0.26, 0.02) | 0.56 (ratio of means) |

The runs spread from 0.02 to 0.78, so the new ratio is loosely measured; it is near the plan's
0.53.

### Cost with the 2,048M stages

| Arm | Iterations a second (4 threads) | ρ | Peak memory | Strategy file | Hours, 1,024M to 2,048M (wall clock, restarts included) |
| --- | ---: | ---: | ---: | ---: | --- |
| C | 24,825 | 1 | 3.53 GB | 0.32 GB | 11.3, 12.5, 11.1 |
| Vre | 15,367 | 1.62 | 10.97 GB | 1.04 GB | 17.2, 21.3, 19.0 |
| Vlm | 14,621 | 1.70 | 9.86 GB | 0.93 GB | 19.7, 19.0, 19.4 |

On PREREG's mapping (about 18.4 N, assumption t1), 2,048M lab is about 38 billion full-scale
iterations, above Route 1 at most (32,768M), and the fixed rule's 4,318M for Vre is about 79
billion (72 to 92 billion).

### Reading beside the 2,048M verdicts (not pre-registered)

These change no verdict.

- **The extension discriminated as stated beforehand.** Written at the 1,024M reading (above,
  and in PR #240), before any 2,048M figure was looked at: the linear projection expected Vre's
  gap near 0.0 at 2,048M, halving steps about -0.9.
  - Measured: -1.01 ± 0.50. That is 0.2 SE from the halving figure and 2.0 SE from the linear
    one.
  - The last step (+0.30 ± 0.30) is about a third of the one before (+0.85 ± 0.27), so the
    closing slowed at least as fast as halving.
  - If it keeps halving, the remaining steps add about +0.3 in all and the gap levels near
    -0.7: Vre does not cross at matched iterations.
  - The fixed rule's 4,318M uses the log-linear slope from 256M (0.94), which averages in the
    early fast steps, so it is optimistic for the same reason the 2,088M was.
  - Per table, nits, the most precise (± 0.4), has held at -2.2 to -2.4 since 256M. Stations
    (-3.4 to -1.4), lags (-2.2 to -0.1) and tags (-2.5 to -1.8) closed further, while mixed,
    maniacs and fish247 moved back; most single-table moves are within their SEs.
  - At equal seconds Vre is further behind (-1.26).
- **Vre's robustness is the other side of it.** LBR6-wide-T wins 74 less against it than against
  C at 2,048M. The difference narrowed (82.5 to 73.9) as Vre's own figure rose more (251 to 261)
  than C's (333 to 335).
- **Vlm's lead grew.**
  - +2.76 to +3.48 (the step, +0.72 ± 0.53, is no clear change).
  - It is ahead on six of seven tables by point estimate; maniacs (-0.9 ± 1.3) is the
    exception. Stations moved from +1.2 to +6.1 but with an SE of 3.3.
  - At equal seconds +3.21.
  - On LBR6-wide-T it is no longer clearly less exploitable than C (95% -18.2 to +1.9), and not
    flagged.

### Stops and failures in the extension

- C_b and Vlm_c were started with top 1,024M and stopped there (C_b at 17:44 on 11 Dec, Vlm_c
  at 02:06 on 12 Dec). Both were relaunched with `part.sh RUN 2048000000` in their own
  containers on 13 Dec, Vlm_c at 19:54 and C_b at 19:55. `train.sh` went straight to the
  2,048M stage (it skips a stage whose strategy file exists), and each `train.jsonl` has one
  2,048M start line, so each trained on from its own 1,024M checkpoint without a restart. C_b
  finished training at 08:25 and read by 09:15 on 14 Dec; Vlm_c at 15:17 and 16:46.
- They couldn't have been rebuilt in another container. On 13 Dec at 00:10 this container
  trained C_b's spec (seed 1,302,882, four threads) to 16M: checkpoint sha256 `232a6ea1...`,
  against C_b's `18835907...`. Four-thread training is not bit for bit reproducible (the
  one-thread check in PREREG holds only for R), so a retrained C_b would be a different
  training from the one read at 64M to 1,024M. The scratch files were deleted.

The 1,024M reading above stands as written.
