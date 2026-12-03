# Audit: training-configuration conclusions (case B) against fixed-file conclusions (case A)

Read-only audit of `/home/user/pokerscribe`, 3 Dec 2026. Nothing edited, run or committed.

Abbreviations: **E** = `docs/research/experiments.md`; **R** = `docs/research/ROADMAP.md`;
paths under `runs/` are relative to `docs/research/`. "E:1986" is a line number. Figures are
quoted as the repository writes them.

## The facts every verdict below rests on

- **Every blueprint in the repository was trained once per arm, on training seed 1, on several
  threads.** Phase 5 (`runs/phase5_gate/README.md:43`, "Threads: 4. Training seed 1"), the Phase
  5 check (`runs/phase5_100bb/README.md:22`, `plan.json` "seed": 1, "threads": 4), Phase 6
  (E:2434 to 2436, seed 1, 64 threads), Phase 7's 20bb blueprints (E:3196 to 3198), the S1a lab
  runs (`free_check/declared.md:3`, "4 threads, seed 1"). The roadmap keeps it: "Training seed
  1, as before" (R:245; `seeds.json` "about").
- **Multi-thread runs are not repeatable**, and the repository says so: lock-free updates can
  lose one (`engine/crates/cfr/README.md:158 to 167`, "Tests that need a repeatable run use one
  thread"); "training on 4 lock-free threads does not repeat exactly"
  (`runs/phase5_gate/after/README.md:26`, `runs/phase5_100bb/README.md:253`); "With 4 threads a
  run is not repeatable to the bit" (`runs/phase8b/s1a/full_average/RESULT.md:21`,
  `declared.md:20`). So each arm is one uncontrolled draw of training noise.
- **"Fresh seeds" in the repository almost always means fresh evaluation seeds** (deals,
  simulator decks, LBR or arena seeds). Training was replicated only in: the S1a control run A
  (a second index run of the same spec), the dense run D (a third), the cfr pruning study (200
  Leduc seeds per arm), and by accident the Phase 7 20bb search check (two trainings of one
  spec). Phase 8 G3's "training seed 1 and 2" is the BR6 exploiter's training, not the
  blueprint's (E:3946 to 3949).
- **Training-noise yardsticks** (from the brief): LBR6-wide-T about 13 bb/100 a run at k10 64M
  (I, A, D; very uncertain); BR6 under about 1 to 2 (I and A 1.6 apart, `declared.md`: "I minus
  A -1.61 ± 1.68"); LBR6 fcpa6 one pair, +0.57 ± 1.74 (a point estimate near 0, but one pair
  gives no useful upper bound); arena among blueprints one pair, A among five I -0.50 ± 0.40;
  heads-up metrics unknown.
- **My own rough inference for heads-up 20bb LBR `b56_14`** (not a measurement): Phase 5's
  sizes effect was read on three independent pairs of runs (k10, k50, k200), pooled -14.3 ±
  1.1, -14.6 ± 1.1, -17.6 ± 1.1 (E:2014 to 2016). Their spread (sd about 1.8) is only a little
  above the deal noise (1.1), which points to a training sd near 1 bb/100 a run, but with three
  points the 95% upper bound is about 5 to 6, and part of the spread may be a real menu-by-bucket
  interaction. Treated below as a hint, never as a bound.

## Table 1: case B, training configurations and training-time choices

| # | Item (where) | Case | Metric | Figures (as written) | Independent training runs per arm | Repeats on | Verdict |
| --- | --- | --- | --- | --- | --- | --- | --- |
| B1 | Phase 5 gate, more bet sizes (E:1982 to 1997, 2008 to 2029) | B | Heads-up 20bb LBR M (`b56_14`), paired by deal | Standard minus small: -15.3 ± 1.6 (-9.5 SE), -13.6 ± 1.6 (-8.5), -16.6 ± 1.6 (-10.5); seed 779 -13.3, -15.6, -18.6 (± 1.6); both -14.3 ± 1.1, -14.6 ± 1.1, -17.6 ± 1.1 | 1 (4 threads, seed 1); three independent pairs (k10, k50, k200) | Fresh deals only (seed 779) | **Robust**: three independent pairs agree; faking it would need a training sd near 10 a run, which would also scatter the three pairs far more than seen |
| B2 | Phase 5 gate, more buckets (E:1991 to 1994, 2017 to 2020, 2062 to 2072; CLAUDE.md status "more buckets don't show in LBR") | B | Same | k50 - k10: small +4.9 ± 1.5 (+3.2), standard +6.6 ± 1.4 (+4.6); k200 - k50: small +3.6 ± 1.4 (+2.5), standard +0.6 ± 1.4 (+0.4); pooled +4.9 ± 1.1, +4.6 ± 1.0, +2.3 ± 1.0, -0.6 ± 1.0 | 1 (4 threads, seed 1) | Fresh deals only | **Can't tell**: the 10-to-50 rise (two independent pairs agree) is real only if training sd is under about 3 a run; the 50-to-200 "flat" is inside any training noise. The decision that followed (keep 200 buckets) did not rest on it |
| B3 | Phase 5, LBR rises as training converges (E:1922 to 1925, 1947 to 1948, 2340 to 2343; README.md:61) | B (training length), within-run trends | `b56_14` by stage | e.g. small-k200 "from 119.8 bb/100 at 4M iterations to 131.6 at 64M" (E:2341); SE 2.5 to 2.7 | 8 configurations + 2 pilot runs, 1 each | Same deals by design | **Robust** as a pattern (all 10 runs); it changed Phase 6's gate |
| B4 | Phase 5, longer training (E:2038 to 2049) | A within each run; B for the gap | `b56_14`, `fcpa34` | small-k10 8M to 64M +4.6 ± 1.3; small-k200 64M to 256M +2.5 ± 1.0; gap "+6.4 ± 1.4 ... against +8.5 ± 1.6 at their stops" | The same two runs continued, not new runs | Final deals | Within-run rises: robust as file facts. Gap: same exposure as B2, **can't tell** |
| B5 | Phase 5, OCHS against equity on the river (E:2091 to 2110) | B | `b56_14` M and others | small +2.6 ± 1.5, -2.2 ± 1.5, both +0.2 ± 1.1; standard -4.4 ± 1.5, -5.9 ± 1.5, both -5.2 ± 1.0 (5.0 SE); `fc34` +3.5 ± 1.9 and +6.8 ± 1.8 | 1 | Fresh deals only | **Can't tell** (single pairs, heads-up sd unknown). The decision (keep OCHS) was the pre-registered default needing a win on both menus, so it is not exposed |
| B6 | Phase 5 pilot 2, linear against plain weighting (E:1906 to 1931; `runs/phase5_gate/README.md:30 to 32`) | B | `b56_14`, `fcpa34` by stage | e.g. 16M: linear 131.6, plain 128.6 (`b56_14`, SE 2.6 to 2.7); "Linear weighting gets there sooner" | 1 (small-k50, 4 threads) | None | **Can't tell** (one pair, differences of a few SE in a trajectory shape). Adopted anyway as Pluribus's setting |
| B7 | Phase 5 check, buckets at 100bb (E:2362 to 2397) | B | Heads-up 100bb LBR M (`b56_14`) and near-menu settings | M 592.6 ± 7.9, 575.6 ± 7.7, 592.9 ± 7.7; 10 to 50 -16.9 ± 7.8 (2.2 SE), 50 to 200 +17.3 ± 7.0 (2.5 SE); seed 779 -24.0 ± 7.7, +7.0 ± 7.0; pooled -20.5 ± 5.5 (3.7 SE), +12.2 ± 5.0 (2.5 SE), 10 to 200 -8.3 ± 5.4; 10 to 200 `fcpa14` +36.5 (4.9 SE), `fcpa34` +42.8 (6.6 SE), `b56_34` +42.3 (6.1 SE), `fc34` +13.5 (3.6 SE) | 1 (4 threads, seed 1; `plan.json`) | Second deal set only | M differences: **plausibly training noise**, above all 50 to 200 (+12.2, z 2.5, one pair); `b56` is an off-menu exploiter like LBR6-wide-T, which moved 28 between two runs at a level near 312, and M here is near 590. Near-menu +36 to +43: **can't tell** (robust only if fcpa-type training sd is small, as six-max fcpa6's one pair suggests) |
| B8 | Phase 5 check, head to head (E:2399 to 2422; `runs/phase5_100bb_h2h/extra.md:18 to 37`) | B | Heads-up arena, duplicate, all-in equity | k200 vs k50 +3.74 ± 0.48 (7.7 SE), +3.74 ± 0.49; "Pooled over 12 seeds: +3.57 ± 0.14 bb/100" (25.5 SE); k50 vs k10 +13.28 ± 0.52 (25.7 SE); k200 vs k10 +15.03 ± 0.52 | 1 per bucket count. **The 12 seeds are arena deal seeds 9201 to 9212 on the same two files, not training seeds** | Fresh deals only | k50 over k10: **robust**. k200 over k50: **can't tell**; robust if heads-up arena training sd is near the one six-max pair (-0.50 ± 0.40), not if it is a few bb/100. The 25.5 SE counts deals only |
| B9 | Phase 6 small-scale pruning check (E:2529 to 2560; `runs/phase6/README.md:336 to 370`) | B | Heads-up 200bb LBR, head to head | LBR pruning minus none -25.9 ± 33.7 (z -0.77), -22.9 ± 32.0 (z -0.71); head to head +2.1 ± 10.9; "Pruning trains" | 1 (4 threads, seed 1, 8M) | None | **Can't tell** (no power; training noise only widens it). It rules out a large break, nothing more |
| B10 | Training length and stop rule along one run (Phase 6 E:2699 to 2739; Phase 8 G2 E:4067 to 4069) | A per file; B when used as a budget curve | Arena between consecutive checkpoints | Phase 6: +6.9 ± 2.3 (256M vs 128M), +3.4 ± 2.2 (512M vs 256M, z +1.5), +2.3 ± 2.1 (1,024M vs 512M, z +1.1). Phase 8: 1,024M among five 256M +3.45 ± 0.99 (z +3.49), +3.02 ± 0.96 (z +3.14) | 1 run (checkpoints) | Fresh deals (Phase 8) | File comparisons: **robust** (no between-run noise). Extrapolated to other runs (CHECKS.md:129 to 131, "about +1.4 bb/100 for 4,096M"; LIMPS.md:76, "-0.3 to -0.7 bb/100") they are one run's curve: **can't tell** |
| B11 | Phase 8, `six-lean` first (E:3924; `runs/phase8/README.md:97 to 101`) | B by citation | None measured | "Bigger menus come only if measured to help: Phase 5 found that more sizes, not more buckets, lowered LBR" | 0 (no comparison) | n/a | **No comparison to judge**; chosen for memory, citing B1 |
| B12 | S1a, the snapshot mean against the full average (`runs/phase8b/s1a/NO_WORSE.md:11 to 19, 90 to 127`; E:5827 to 5876; `full_average/RESULT.md:55 to 61`) | B (averaging, training-time) | BR6 (deciding); LBR6 fcpa6, LBR6-wide-T, arena, tables | BR6: I +3.89 ± 1.19, A +5.51 ± 1.19, C +43.27 ± 1.98, 16 from 4M +38.48 ± 1.87, zeros as uniform +37.20 ± 1.88, all 32 +18.91 ± 1.55, current alone +494.17 ± 2.86 | Snapshot arm 1 dense run (every schedule read from it); full-average arm 2 index runs (I, A), later D; all 4 threads, seed 1 | BR6 not repeated; I and A bound its training spread | **Robust, large enough to stand regardless**: 13 to 40 bb/100 above two reference runs that read 1.6 apart |
| B12a | Same, LBR6 fcpa6 "systematic" (NO_WORSE.md:95; E:5843 to 5845) | B | LBR6 fcpa6, A6, paired | C minus I +3.99 ± 2.53, +6.03 ± 2.57, pooled +5.01 ± 1.80 (z +2.78); control A minus I +0.57 ± 1.74 | as B12 | Fresh LBR deals | **Can't tell**: one control pair cannot bound fcpa6's training sd. It stopped the first plan; BR6 later confirmed the direction, so the decision stands |
| B12b | Same, LBR6-wide-T (NO_WORSE.md:98; RESULT.md:39 to 46) | B | LBR6-wide-T, A6, paired, 3,000 deals | C minus I +25.3 ± 9.9 (z +2.56); 16 from 4M +22.9 ± 10.0 (z +2.30); A minus I +28.4 ± 10.8 (z +2.62); C minus A -3.1 ± 11.1 | as B12 | None | **Plausibly training noise**; the repository already corrected this ("is not evidence", RESULT.md:57 to 60) |
| B13 | S1a snapshot schedules, `var-*` (NO_WORSE.md:103 to 127; `free_check/declared2.md:8 to 30`) | B (averaging schedule) | LBR6 fcpa6 within one run, and against I and A | 18M every 2M minus C -0.06 ± 1.24; 2M every 2M minus 18M every 2M -4.23 ± 1.39 (z -3.04); 16 from 4M minus C -2.89 ± 1.45, fresh -3.75 ± 1.36; 16 from 4M against A +0.61 ± 2.53; 8 from 8M +3.66 ± 2.55 | 1 (all schedules from the one dense run) | Fresh LBR deals | Within-run differences carry no between-run noise, but "starting early mattered" is one run: **can't tell** whether it repeats. The selection against A depended on A's draw. Moot: BR6 rejected every schedule |
| B14 | S1a, dense layout with the full average, D (`full_average/RESULT.md:8 to 13, 25 to 51`; E:6071 to 6112) | B (layout), settled by proof | Bit-for-bit equivalence; BR6; LBR6-wide-T | Equivalence exact on one thread; BR6 D +4.54 ± 1.20, D minus I +0.64, D minus A -0.97 (bar ±4.23, ±4.22); wide-T D minus I +22.8 ± 9.9 (z +2.30), D minus A -5.6 ± 11.1 | D 1; references I and A (4 threads, seed 1) | None | **Robust by proof** (the same algorithm bit for bit). The lab readings are training noise by design; the wide-T bar would fail an identical algorithm about as often as not (RESULT.md:62 to 66) |
| B15 | Dense layout speed (E:5729 to 5731; RESULT.md:101 to 102; E:6147 to 6165) | B (speed, not play) | Iterations a second | +46% to +50% (lab 16M); 1.56 and 1.61 times (64M); 1.92 times at k200 (481,000 against 249,900) | 1 each | None | **Robust** as speed: well above the run-to-run speed noise seen elsewhere (E:2777 to 2779, "the container's runs vary by about 14%"; `runs/phase8b/s1a/NO_WORSE.md:81`, I 16,200 against A 18,287 then 15,706) |
| B16 | Limps in the tree (`runs/phase8b/s1a/LIMPS.md:71 to 78, 83 to 90`; E:5877 to 5906; R:1735 to 1742) | B | None run | Estimates only: "0 to about +12 bb/100 at a table of limpers" (from the 6M file), "about -0.3 to -0.7 bb/100 at equal core-hours" (from one run's doubling curve) | 0 (no comparison run) | n/a | **No comparison yet**; the estimates **can't tell**. Kevin's decision (limps off for now) waits for a study |
| B17 | cfr pruning, frozen regrets and importance weighting, #148 (E:6167 to 6226; `runs/phase8b/cfr_pruning/RESULT.md`) | B, done with replication | Leduc exploitability | None 1.073e-2 (sd 0.81e-3); plain 1.454e-2 (sd 3.91e-3); importance-weighted 1.113e-2 (sd 1.10e-3); plain minus IW +3.41e-3 ± 0.28e-3; IW minus none +0.40e-3 ± 0.10e-3 | **200 seeds per arm, 1 thread, deterministic**, paired by seed; plus 200 four-thread runs with IW | Seeds 1 to 200 | **Robust** (replicated training). Transfer to the six-max trainer is a projection (RESULT.md:155 to 170); not decided |
| B18 | Phase 9 Stage 1, network size and data (E:5815 to 5820) | A as used (selects the artifact); B as a claim about sizes | Validation loss | T: S 0.0364525, M 0.0350108, L 0.0334578 (kept L); F: S 0.000554595, M 0.000363711 (kept M); "18.2% lower validation loss" with all rows | 1 per size | None | Selection: fine as case A. As size or data claims: **can't tell** (no SE, one run each) |
| B19 | S0.2, lab files at 1M and 16M (E:5560 to 5571, 5684 to 5699; `runs/s0/lbr6.md:176 to 177, 345 to 346`) | B (training length), used to check the metrics | BR6, LBR6 fcpa6, LBR6-wide-T | BR6 1M **262.0 ± 4.6**, 16M **59.2 ± 2.4**; fcpa6 +47.2 ± 3.0 and +58.5 ± 2.0 ("the other way round"); wide-T 353.5 ± 32.3 and 339.7 ± 25.9 | 1 each (1M from one run, 16M from another; 3 threads, seed 1) | fcpa6 on seeds 2 to 4 (evaluation) | BR6 gap **robust**. fcpa6 reversal (11.3) **can't tell** strictly, likely real. wide-T "the same" is consistent with noise either way |
| B20 | Phase 7 at 20bb, search against its blueprint on two trainings of one spec (E:3045 to 3052, 3266 to 3274) | An accidental replication of a case-A comparison | Arena, main and AIVAT | Groundwork: -2.51 ± 4.56 (3,000 deals); second training: +30.79 ± 11.13 main, +19.18 ± 6.79 AIVAT (500 deals) | 2 trainings (4 threads, seed 1), each with its own leaf tables | n/a | The two disagree by +33.3 ± 12.0 on the main figure (z about 2.8, my arithmetic). **Can't tell** how much is the blueprint's training, the leaf tables or chance; the repository flagged it, "not a finding" |
| B21 | S0.3, menu error on a lab stand-in (E:5926 to 5954) | B-adjacent (value of extra sizes) | EV loss by reference solves | Turns and rivers "about 0.04 bb/100"; LBR6-wide-T +305.5 ± 20.1 against the 16M file | 1 stand-in file; solves deterministic | n/a | Not exposed to training noise in the usual sense, but measured on one lab run; transfer to Mark 3 pending |

## Table 2: case A, the main fixed-file promotions and play-time settings

| # | Item (where) | Metric | Figures (as written) | Files | Repeats on | Verdict |
| --- | --- | --- | --- | --- | --- | --- |
| A1 | Phase 6 gate (E:2728 to 2739; CLAUDE.md status) | Heads-up arena; B0 heads-up | 512M against 1M +147.68 ± 3.89 (z +37.99); B0 +16.3 ± 4.1 (z +4.00) | Checkpoints of one run (it512M, 64 threads, seed 1) | B0 sized from a separate match | **Robust**. 512M vs 1M is within one run, so no between-run noise; it is also so large it would stand for any run. As a budget question it is answered only for this run (B10) |
| A2 | Phase 7 gate, search on it512M (E:3320 to 3337) | Heads-up arena, AIVAT deciding | +20.88 ± 3.94 (z +5.30), plain +19.71 ± 5.72; repeat +21.02 ± 4.14 (z +5.07); LBR `fcpa14` -182.9 ± 33.7 (z -5.42), `b56_14` -187.0 ± 33.9 (z -5.51) | One blueprint, one leaf build (16M deals, seed 7) | Fresh deals | **Robust** as a fixed-agent claim. Whether search gains as much on another training of the spec is open (B20) |
| A3 | Phase 7 variants (E:3324 to 3325, 3336 to 3337) | Arena | `modicum` -11.63 ± 8.87, `final` -6.37 ± 8.66 against the gate agent, unpaired | As A2 | None | Case A, low power; nothing adopted |
| A4 | Phase 7 preflop search (E:3872) | LBR `b56_14`, paired | -60.8 +/- 39.9 (z -1.52), stays off | As A2 | n/a | Case A; inconclusive by its own rule |
| A5 | Phase 7 layout and f16 (E:3871, 3873, 3878 to 3881) | Same play; arena | Layout the same play; f16 unfinished, H +1.15 +/- 1.44 | As A2 | n/a | Layout robust (same play); f16 not judged |
| A6 | Slumbot (E:5783 to 5806) | Equity-adjusted bb/100 | +12.51 ± 8.39 (z +1.49), passes "not behind" | Gate agent | n/a | Case A; stands |
| A7 | Phase 7 groundwork (E:2810 to 2819, 2867 to 2874) | Arena; LBR | -2.51 ± 4.56; LBR `b56_14` -35.8 ± 5.7 (z -6.3), `fcpa14` -10.7 ± 5.3 | One 20bb blueprint | Fresh LBR seeds | Case A on that file; see B20 |
| A8 | AIVAT checks 2a, 2b (E:3249 to 3250) | AIVAT vs main | 64M vs 16M +2.14 ± 0.16; 64M vs 4M +6.69 ± 0.17 | Checkpoints of one 20bb run | n/a | Estimator validation; training noise irrelevant |
| A9 | Phase 8 gate part 1 (E:4060 to 4074) | Six-max arena; BR6 | G1 +21.90 ± 1.16 (z +18.88), repeat +17.98 ± 1.15 (z +15.61); G2 1,024M +3.45 ± 0.99 (z +3.49), +3.02 ± 0.96 (z +3.14); G3 first minus last +109.65 ± 1.08 (z +101.8), +110.13 ± 1.08 (z +102.4) | Checkpoints of one run (`six-lean-1`) | Fresh deals; BR6 on a second exploiter-training seed (1,024M: 6.09 ± 0.49 and 5.56 ± 0.49) | **Robust** (within-run) |
| A10 | Phase 8 G4 (E:4147 to 4172; CLAUDE.md "G4 failed") | Six-max arena with B0; held-out tables | Arena +2.54 ± 3.20 (z +0.79), repeat +8.40 ± 3.15 (z +2.67); tables pooled -37.91 ± 2.35 (z -16.15), -40.40 ± 2.32 (z -17.44) | 1,024M file | Fresh seeds | **Robust**. Large enough to stand as a claim about the recipe too. (R:186 to 189: the pooled SE was about 31% too small from shared decks; verdict stands) |
| A11 | G4 diagnosis (E:4208 to 4223, 4289 to 4308) | Held-out and tuning tables, paired | 6M file pooled held-out -75.4; no all-in reads +19.0 ± 4.3 (z +4.40), `stations` -11.8 ± 5.4 (z -2.19); "Training halves the gap" | A 6M stand-in from another run | n/a | Case A on the stand-in. Its "quarter of the loss" share and the halving compare different runs: **can't tell** for Mark 3 (the repository says so; S0-min item 7 measures it on Mark 3) |
| A12 | Phase 8 checks, free version (E:4388 to 4397; `runs/phase8/CHECKS.md:257 to 324`) | Tuning tables | 8M vs 2M +40.17 ± 5.17 (z +7.77); 2M purified vs 2M +27.58 ± 5.01 (z +5.51) | 10-bucket lab files | n/a | Case A on stand-ins; claims only that the comparison works. The paid Checks 1 and 2 were held (R:1498 to 1499) |
| A13 | Phase 9 Stage 1, O1 (E:5821 to 5822) | Error against exact solves, 1,000 states | F minus lane 0 -0.00638271 +/- 0.0013, z -4.81 (best lane 0.105386 below F's 0.112489) | One network, one leaf build | n/a | **Robust** as an artifact claim |
| A14 | Phase 5, small bets read as smallest size (E:2112 to 2130) | LBR, paired | Check-or-call minus default `b56_34` +14.2 ± 0.8 to +32.3 ± 1.0 on every file | 8 files | n/a | **Robust** (play-time, every file) |
| A15 | Phase 2, `river_solver` against B0 (E:802 to 848; CLAUDE.md "didn't repeat on fresh seeds") | Simulator, "replayed 6 times" | Stage 1 +5.8 ± 2.0 (2.94 SE); stage 3 +2.0 ± 2.2 (0.88 SE) | No training: a play-time solver | Fresh simulator seeds | Training noise does not apply; the "fresh seeds" were evaluation seeds |
| A16 | S1a read rules `never_all_in`, `last_node`; table preflop search; range floors (E:5972 to 6040, 6114 to 6145) | n/a | Nothing judged; evidence cited is A11 | n/a | n/a | Play-time settings; no conclusion yet |

## Table 3: sections with no training-randomness question

Rule-engine TUNING results and Decisions (E:45 to 121; no training, deterministic B0); Phase 1
variance work (E:148 to 542, 1214, 1428); Phase 2 solver sections (E:543 to 1190) and the Rust
link (E:1312); B0 fixes (E:1578); Phase 6 groundwork (E:1658); Phase 5 speed, memory, pruning
bench and projection (E:2132 to 2305; speed and cost, the stop-stage fit superseded by Phase 6's
measured stop); huge pages (E:2772 to 2782, 3964; speed); A1 (E:4740 to 4885; bit for bit on one
thread); A3 (E:4886 to 5146; deterministic solver settings, cloud check not run); A4 (E:5277;
bit for bit); Variance and AIVAT approval (E:5147 to 5229, 5908 to 5924; estimators); Phase 10
F0 and F2 (E:4649 to 4739; rake equivalence, opponent model on stand-in bots); S0-min 1, 2, 2b, 6
and the spot bank (E:5471 to 5532, 5593 to 5683, 5748 to 5782); Phase 8b plan (E:5325 to 5430;
solver convergence, "a second seed the same" is a solver seed); Mac brief (E:6042).

## Notes per item

**B1, Phase 5 sizes.** One run per configuration, 4 threads, seed 1, so each of the three
"sizes help" comparisons is one pair of training draws. Robust because the three pairs are
independent and agree within about 4 bb/100 on effects of 14 to 18. R:904 and R:965 call it
"established, at 20bb"; that holds.

**B2, Phase 5 buckets.** The repository's own anomaly fits a file-specific effect: standard-k10
read 105.1 on seed 778, 116.0 ± 2.6 on seed 777 and 112.9 ± 1.8 on seed 779, "the luck of
those deals for that strategy, about 3 SE" (E:2030 to 2034). The bucket half's "rises then
flat" pattern is a few bb/100 on single pairs. R:832 calls "more buckets didn't show in LBR
heads-up at 20bb" "established" and uses it to lower candidate (d)'s prior; with one run per
arm that label overstates it. The decision of the time (keep 200 buckets, E:2335) did not
depend on it.

**B3.** LBR rising while training converges was seen in all eight gate runs and both pilot runs;
Phase 6's gate change (E:2336 to 2343) rests on that pattern, which is robust.

**B5, B6.** Both are single pairs. Neither changed anything: OCHS was the default and needed a
two-menu win; linear weighting is Pluribus's.

**B7, the 100bb check.** "12 seeds" belongs to B8, not here: B7 used two deal sets (778 and 779)
on one training run per bucket count. The M differences sit at 2.2 to 3.7 deal-only SE on single
pairs of a metric dominated by off-menu bets; by analogy with LBR6-wide-T (A minus I +28.4 at a
level near 312) a training sd of tens of bb/100 at M near 590 is plausible. The near-menu
rises of 36 to 43 are bigger, but no heads-up near-menu training sd was ever measured. The
direction of 10 to 50 is supported by the arena in B8 (same runs).

**B8, the head to head.** Confirmed in `runs/phase5_100bb/plan.json` (training "seed": 1,
"threads": 4 for all three runs) and `runs/phase5_100bb_h2h/extra.md:18 to 37` (seeds 9201 to
9212 are arena seeds; extra.md:5 "The arena deals deal d from mix(seed, d) alone"). The 12
seeds replicate the deals, not the training: +3.57 ± 0.14 is a precise statement about these
two files. Whether 200 buckets beat 50 as a configuration needs heads-up arena training noise
under about 1 bb/100 a run; the only measured blueprint pair (six-max lab, -0.50 ± 0.40) is
consistent with that, so it leans robust, but can't tell.

**B9, Phase 6 pruning.** "Pruning trains" was a non-inferiority read at LBR SEs near 33 bb/100
on one 8M run per arm. Nothing about training noise changes that it only rules out a large
break. Phase 6's blueprint used plain pruning; #148 does not re-judge it (cfr_pruning
RESULT.md:172 to 173).

**B10.** Within-run checkpoint comparisons are case A and need no training replication. The
projections built on one run's late increments (CHECKS.md:129 to 131; LIMPS.md:76) are case B
with one run.

**B12 to B14, S1a.** The snapshot mean's rejection rests on BR6 and is robust: the gap to the
full average (I, A, later D at +4.54) is 13 to 40 bb/100 for every schedule, against BR6
readings of two same-spec runs 1.6 apart and BR6's own exploiter-training spread of about 0.5
(A9). The fcpa6 "systematic" reading (B12a) leaned on one control pair; it stopped the first
plan before BR6 was read, and BR6 later went the same way, so the decision stands even if that
reading alone was within training noise. The wide-T readings are within the A minus I spread,
which the repository already says (RESULT.md:48 to 61; NO_WORSE.md:28 to 30, 60 to 63; E:5856
to 5858, 6092 to 6098). D's acceptance rests on the bit-for-bit proof (condition (a)); its lab
readings are, by the repository's own words, "D differs from I as A does" (RESULT.md:21).

**B16, limps.** No strategy comparison was run (LIMPS.md:4 to 7, 83 to 90). The two numbers in
its trade-off table come from a stand-in file and one run's curve.

**B17, pruning (#148).** The one fully replicated case-B result: 200 training seeds per arm,
one thread, deterministic. Robust. Note from `runs/s0/evaluation/declared.md:12 to 16` (commit
11949b3): pairing by seed bought nothing here (exploitability correlation across seeds between
arms -0.018, -0.017, +0.124), so the quoted paired SEs are effectively unpaired; the result is
robust anyway at n = 200.

**B19.** The 1M and 16M lab files come from separate runs (`runs/s0/lbr6.md:345 to 346`). BR6's
gap (about 200 bb/100) stands regardless.

**B20.** The only past case where a play-time effect was read on two trainings of one
blueprint spec. The two readings disagree at about 2.8 SE on the main figure, which is what the
new concern predicts for a single-blueprint result. The 200bb Phase 7 gate (A2) is still valid
as case A.

**A1 to A13.** All promotions and failures in CLAUDE.md's status list are fixed-file
comparisons or within-run checkpoint comparisons, judged on evaluation noise with repeats on
fresh evaluation seeds. Training noise does not enter them as case A. Two are stated in the
repository partly as recipe facts and still hold at their size: Phase 6's 512M vs 1M, and G4's
-38 to -40 at the tables.

## Where the repository already discusses training-seed variance or replication

- `engine/crates/cfr/README.md:158 to 167`: lost updates on threads; "Tests that need a
  repeatable run use one thread".
- `runs/phase5_gate/after/README.md:26`, `runs/phase5_100bb/README.md:253`: 4-thread training
  "does not repeat exactly" (so per-deal results were kept). Treated as reproducibility, not as
  variance between configurations.
- E:3045 to 3052 and E:3266 to 3274: Phase 7's 20bb search result on "separate trainings of the
  same spec", "a flag for Phase 7, not a finding".
- E:3511 to 3513: leaf tables "on another seed" differ by a mean of 0.12 (max 6.2), "about
  1,000 times f16's error" (build randomness of the search agent's tables).
- E:3946 to 3949, E:4071 to 4073, `runs/phase8/CHECKS.md:139 to 140`: BR6 on two exploiter
  training seeds, "the SE of a difference is about 0.7".
- `runs/phase8b/s1a/NO_WORSE.md:21 to 22` ("the response's own training adds noise, which the
  control bounds: I and A, trained apart, read 1.6 apart"), 72 to 73 (A "the control for the
  run-to-run difference"), 175 to 177 ("on 64 threads two runs differ as any two index runs do
  ... the arena -0.50 ± 0.40, LBR6 +0.6 ± 1.7, BR6 +1.6").
- `runs/phase8b/s1a/full_average/declared.md:16 to 22, 34 to 35` ("I minus A -1.61 ± 1.68");
  `RESULT.md:21, 34 to 67` (the A control, "the paired SE counts only the deals, not the
  training", and the proposal to read LBR6-wide-T against two reference runs); `BENCH.md:60`.
- E:6092 to 6098: "LBR6-wide-T moves between two training runs about as much as with the deals,
  so a single reference run makes a tight bar"; E:5874 to 5876 ("read against two reference
  runs").
- `runs/phase8b/cfr_pruning/RESULT.md:155 to 170`: run-to-run regret noise |R_I - R_A| / sqrt 2;
  E:6189 to 6206: 200 seeds per arm.
- `runs/s0/evaluation/declared.md` (commit 11949b3, 3 Dec, results not in yet;
  `crn_leduc.log` untracked): D1 tests whether same-seed runs stay paired when the algorithm
  changes; D2 estimates sd_T from I, A and D by a random-effects model.
- R:245 and `seeds.json`: "Training seed 1, as before" (the registry covers evaluation seeds
  only).
- R:1139, 1164, 1188 to 1190, 1255 to 1256: the neural ladder alone requires 3 training seeds
  and one independent replication. Nothing similar is required for blueprint configurations.
- Evaluation-side determinism, for contrast: E:77 to 79 (`ev_sizing`'s time limit made a run
  unrepeatable), E:759 to 775 (the river solver's budget), E:2035 to 2037 (an LBR measurement
  "depends only on the strategy file, the setting and the seed"), E:5368, 5382 (multiway solver
  "a second seed the same").

## Forward-looking: plans that inherit the issue (not past decisions)

- R:819 to 878, S1b.0: candidates (a) limps, (c) sizes and (d) buckets are to be ranked by "a
  lab-scale paired match of the candidate against a lab R0 at matched core-hours", one-sided p,
  Benjamini-Hochberg. No replication of the training runs is stated, so each arm would be one
  draw, the situation of B2, B5 and B7.
- R:357 to 360 (2.9): training-time components "left out at lab scale" by training another
  blueprint, one each.
- R:377 to 385 (2.10): the scaling curve is one run's doublings (fine for that run's files, B10).
- R:1742 to 1746 (Kevin's new rule for storage and averaging changes): tolerances for BR6 and
  LBR6-wide-T written down before they run. RESULT.md:62 to 67 proposes two reference runs;
  section 13 does not yet say how many reference runs a tolerance is read against.
- R:832, 904, 965 label Phase 5's results "established"; true for sizes (B1), overstated for
  buckets (B2).

## Bottom line

- **Robust case-B conclusions**: more bet sizes lower LBR at 20bb (B1); LBR rises as training
  converges (B3); the snapshot mean is far more exploitable than the full average (B12, BR6
  +43.27 against +3.89 and +5.51); the dense full-average layout plays as the index (B14, by
  proof); plain pruning's freeze in Leduc (B17, 200 seeds); BR6 ranks the 16M lab file well below
  the 1M one (B19); 50 buckets beat 10 at 100bb in play (B8, +13.28 ± 0.52); dense training speed
  (B15).
- **Can't tell**: Phase 5's bucket half (B2, B4 gap), OCHS against equity (B5), linear against
  plain weighting (B6), the 100bb near-menu rises (B7), 200 against 50 buckets in play (B8, leans
  robust), Phase 6's pruning check (B9), extrapolated doubling curves (B10), the free check's
  fcpa6 reading and schedule ranking (B12a, B13), network sizes (B18), limps estimates (B16), and
  whether Phase 7's search gain carries to another training (B20).
- **Plausibly training noise**: every LBR6-wide-T difference of the S1a lab runs (B12b, B14's
  +22.8; the repository already says so), and the 100bb LBR M differences, above all 50 to 200
  buckets at +12.2 ± 5.0 (B7).
- **Case A promotions and failures all stand**: Phase 6's gate, Phase 7's gate and repeat, the
  Slumbot match, Phase 8 part 1, G4's failure, Phase 9's O1, and every play-time setting read on
  fixed files. None of the adopted decisions found here rests only on a case-B reading that
  could be training noise: where such readings existed, the decision either kept a default (B2,
  B5, B6, B9) or was carried by a larger metric (B12 by BR6).
