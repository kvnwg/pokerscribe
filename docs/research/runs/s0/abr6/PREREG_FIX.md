# ABR6's fix: pre-registration

Written 19 Dec 2026 by the fix's worker session. It comes after the screen of section 3, which
used development seeds only, and before any counted run (sections 5 to 7). The original
pre-registration, `PREREG.md`, is unchanged. Cost: $0, this 4-core container only. Nothing here
runs LBR6-wide-H's grid, trains or certifies an agent, or changes B0, a gate, a rule or the
budget. The held-out tables are not used.

## 1. What this decides

- **The decision this follows.** The manager decided that the original Leduc reading (README,
  "Verdicts") is the S0.2 gate's. ABR6 failed it on 2 strategies of 5 (always-call 0.750,
  ES-MCCFR 10^4 0.516). So ABR6 does not join the exploiter condition at S1b's gate until a
  registered fix passes the same check.
- **What is registered.** One fix: the learner L3 on Leduc and its table twin T3 (section 2).
- **The Leduc check, unchanged.** It is PREREG section 5, rule for rule:
  - the same five strategies, regenerated from the same seeds and bit for bit the same
    (section 4);
  - three fresh training seeds;
  - for each strategy, the median over its 3 seeds of the final ratio must be at least 0.80,
    and the check passes only if all five do;
  - the sampled policy decides, not the greedy one, an earlier checkpoint or the reported
    strategy.
- **The lab ranking rerun.** If the Leduc check passes, the lab ranking check is rerun with the
  fixed learner (section 7), under PREREG section 6's rule: ABR6-wide-T ranks the 1M and 16M
  lab files as BR6 does, at 2.5 SE or more.
- **The fix passes** if both checks pass. If the Leduc check fails, the lab rerun is not run;
  what was tried is written up and the work stops.
- **Not decided here.** Mark 3's paid ranking check (the other half of the gate's ABR6
  condition), ROADMAP question 36 (ABR6's paid training before N3), and whether the Mark 3
  check uses LBR6-wide-H's sizes or wide-T's. All three wait until ABR6 passes and are then
  Kevin's and the manager's.

## 2. The fix: the learner L3 (Leduc) and T3 (the table)

L3 is L2 (PREREG section 2) with one change: **the exploring decision is learned from.**

**Exploring decisions** happen as in L2: at each learner decision, with chance 0.1 and at most
once a hand, the learner plays a uniformly random legal action a, so mu(a) = 1 / (legal
actions). The decisions before it stay out of the update, as in L2, and the hand's later
decisions are on-policy and kept.

**The exploring decision itself now enters the policy's clipped surrogate**, as PPO's ratio
pi_new(a) / pi_old(a) clipped at 1 ± 0.2, with its GAE advantage (gamma 1, lambda 0.9, over
the hand's later decisions). Its term is multiplied by a weight w, a constant in the step:

- w = clip(pi_old(a) / mu(a), f(t), 1) when its normalized advantage is above 0;
- w = min(pi_old(a) / mu(a), 1) otherwise;
- f(t) = 1 - t / L, the floor, falling from 1 at the start to 0 at the run's end. Here t is
  the learner decisions so far and L the run's length.

**The rest of the update** keeps L2's on-policy part exactly as it was:

- In each minibatch the advantages are normalized by the on-policy decisions' mean and SD.
- The surrogate terms' sum is divided by the on-policy decisions' count.
- The exploring decisions stay out of the value loss (their return is their action's, not the
  policy's), the entropy term and the normalization.

Everything else is L2's: N0's 2 x 256 tanh networks; Adam at 1e-3, falling linearly to a floor
of 1%; entropy 0.03, falling to 0; 4,096 hands an update; 4 epochs of 4 minibatches; clip 0.2;
value coefficient 0.5; gradient norm 0.5; GAE 0.9; exploring 0.1. Code: `spec.LEDUC_FIX`
(`Config` options `explore_learn`, `explore_floor` 1, `explore_floor_down` 0,
`explore_floor_end` 1), `train.fix_losses`. **T3** is the same at the table (`spec.TABLE_FIX`),
as T2 is L2. With the new options off, L2 and T2 run bit for bit as before: checked on a short
run, and a test checks that the fix's loss on on-policy decisions is N0's.

**Why each piece** (the screen, section 3):

- **Learning from the explored action.** The original fails on an action it abandoned early.
  On-policy samples almost never try that action again. The exact policy gradient on its logit
  is pi(a) (Q(a) - V), which vanishes as pi(a) goes to 0: the softmax policy gradient's known
  plateau (Mei et al., "On the global convergence rates of softmax policy gradient methods",
  ICML 2020). An unbiased importance weight, pi(a) / mu(a), vanishes with it. Arm `learn-is`
  (floor 0) left always-call at 0.750, exactly as L2. So the weight has a floor, and an
  abandoned action that did better is learned at full weight.
- **Only where it did better.** With the floor on both signs (arm `learn-w1`), every explored
  action that did worse pushed an abandoned action's logit down on every update, without end.
  Entropy collapsed, the policy's gradient norm reached 90 before clipping, and one run ended
  in NaN; against pilot ES-MCCFR the ratio was 0.31. Below 0 the weight is now the importance
  weight, which is small for an abandoned action, so on-policy sampling keeps that push in
  proportion as before.
- **Annealed.** A constant floor keeps pushing worse actions up on lucky samples, since one
  hand's advantage is noisy. The sampled policy then stays soft: arm `learn-up`, against pilot
  ES-MCCFR, sampled 0.58 against greedy 0.74. Letting the floor fall to 0 lets the policy
  sharpen by the end. At the end w is the truncated importance weight, which is unbiased while
  pi_old(a) <= mu(a).
- **The cost.** The floor is a deliberate bias toward explored actions that did better, and it
  goes away as the floor falls. Section 8 lists what it costs and where that shows.

## 3. The screen (development seeds, never counted)

The candidate arms, from the README's diagnosis:

- (1) learn from the exploring decision with a clipped importance weight;
- (2) an entropy floor;
- (3) longer runs.

`tools/abr6/fix.py screen`, every run L2 with one change, on the allocation's development
seeds. Stages 1 to 3 ran at 2^22 decisions, a quarter of the registered length, with seed
1,300,562. The final ratio (sampled; greedy in brackets where it differs by more than 0.01):

| Stage | Arm | call | pilot ES-MCCFR 10^4 | pilot Dirichlet |
| --- | --- | ---: | ---: | ---: |
| 1 | base (L2) | 0.775 | 0.482 | 0.902 |
| 1 | `learn-is`: explored learned, floor 0 (truncated importance weight) | 0.750 | 0.476 | 0.904 |
| 1 | `learn-w1`: explored learned, floor 1 on both signs | 0.909 (0.925) | 0.308 | NaN at 1.7M |
| 1 | entropy floor 0.01 (arm 2) | 0.775 | 0.484 | 0.906 |
| 1 | entropy floor 0.03 (arm 2) | 0.747 | 0.470 (0.489) | 0.905 (0.917) |
| 2 | `learn-up`: floor 1 above 0 only | 0.950 (1.000) | 0.582 (0.736) | 0.876 (0.922) |
| 2 | `learn-up-0.25`: floor 0.25 above 0 only | 0.988 (1.000) | 0.467 (0.498) | 0.901 (0.916) |
| 3 | `learn-up-anneal`: floor 1 falling to 0 at the end (**L3**) | 0.996 | 0.547 (0.583) | 0.903 (0.914) |
| 3 | `learn-up-anneal-half`: falling to 0 at the middle | 1.000 | 0.494 (0.504) | 0.911 |

**Stage 4 (arm 3, the length)**, at the registered 2^24 decisions against pilot ES-MCCFR 10^4,
seed 1,300,563:

- base 0.535 (greedy 0.540), still rising slowly;
- L3 0.883 (greedy 0.906).

At the registered length L3 is above the bar where L2 stalls. So no longer run is registered:
arm 3 is not needed, and the check keeps PREREG's length.

**Stages 5 and 6: L3 on the five counted strategies at 2^24** (development seeds 1,300,564 and
1,300,565):

| Strategy | seed 1,300,564 | seed 1,300,565 |
| --- | ---: | ---: |
| uniform | 0.993 | |
| call | 0.998 | |
| raise | 0.964 | |
| dirichlet | 0.976 | |
| es-mccfr | 0.884 (0.905) | 0.895 (0.921) |
| pilot Dirichlet | | 0.972 |

The original's runs on the same strategies, for comparison, were 0.984, 0.750, 0.889, 0.952 and
0.516 (medians). L3's CPU cost is L2's: 0.20 to 0.22 CPU hours a 2^24 run.

**Choice.** L3, arm (1) alone, in its asymmetric and annealed form. Arm (2) did nothing: at 2^22
the policy is already deterministic at the sets that matter while the bonus is still about
0.028, and the bonus's own gradient vanishes there too. Arm (3) is not needed at 2^24.

**What the screen saw** (stated so the counted check's meaning is clear):

- Stages 1 to 4 chose among arms on the pilot strategies of PREREG section 7 (pilot ES-MCCFR
  10^4, seed 1,300,586; pilot Dirichlet, seed 1,300,584) and on always-call. Always-call has no
  seed, so no pilot version of it exists.
- Stages 5 and 6 confirmed the chosen arm on the five counted strategies, on development seeds,
  before this document. No arm was changed after them.
- So the method was chosen knowing how it does on the counted strategies with other seeds. What
  the counted check adds is fresh training seeds: it tests that the result is not one seed's.

**A table pilot** (safeguard 2's kind of free check) ran on the pilot lab file (4M,
sha256 in section 7), with T2 and T3 at 2^22 decisions with `wide-t`, training seed 1,300,566,
evaluated on 20,000 deals with seed 1,300,567:

- T2 426.0 ± 9.0 bb/100 and T3 408.3 ± 9.3 (all-in equity); T3 - T2 = -17.7 ± 5.9, paired by
  deal (correlation 0.79, z -3.0).
- No NaN and no illegal action.
- At this length T3 finds about 4% less: its policy stays softer longer. Its rollout entropy at
  three quarters of the run was 0.77 against T2's 0.46.
- The lab rerun reports T2 beside T3 at the full 2^25 decisions (section 7); it is not a
  condition.

## 4. The five strategies, regenerated

`spec.LEDUC_STRATEGIES`, unchanged, built by `tools/abr6/leduc.py` from the same seeds. Each
table's exact reference (the values, the best response's values and gains, and the
exploitability) is **identical, bit for bit, to the original runs' manifests**
(`results/runs/leduc-<name>-1300551/manifest.json`). Each sha256 is over the table as
little-endian float64, information sets in `ToyGame.info_sets()` order, 3 columns:

| Strategy | Seed | Exploitability | Best response's gain (3 seats) | sha256 |
| --- | --- | ---: | ---: | --- |
| uniform | | 4.2037 | 12.611 | `c97b7d85292e6dbf24950deed3891b0c20f3d2a241235bb3dd4a110b5e0d9621` |
| call | | 2.2857 | 6.857 | `a30ccc2c5387c5356066f48c016d02bfd74ce66323e90ee0e27a759beb5c97b5` |
| raise | | 3.0857 | 9.257 | `da7e421edb73acbb43824bac09c7a835eb8ead20c139447d42089bccadb2bd66` |
| dirichlet | 1,300,554 | 4.4659 | 13.398 | `3b6c54c8a32c921904deb03a2b934befc79f81c4faeb227edd00c4fbdb795e40` |
| es-mccfr (10^4) | 1,300,555 | 0.9518 | 2.855 | `b7655bed7365e8b8d73e9d66129ae2445cfd27b441665979e9837894d78484af` |
| es-mccfr-1e6 (reported) | 1,300,556 | 0.0463 | 0.139 | `9e95dbbc37810619289cf46f826a246ff8edafb457032dcc420da0419d1a6eac` |

## 5. The Leduc check: runs and rule

- **Runs.** L3 against each of the five strategies with the training seeds 1,300,591,
  1,300,592 and 1,300,593 (15 runs), plus the reported es-mccfr-1e6 with 1,300,591: 16 runs.
  Each is 2^24 learner decisions with 16 checkpoints, scored exactly as PREREG section 3.
  Command: `python -m tools.abr6.fix leduc --root OUT --workers 4`.
- **Rule.** PREREG section 5, unchanged. For each of the five strategies, the median over its 3
  seeds of the ratio at the final checkpoint is at least 0.80. The check passes if all five do.
  No other reading changes the verdict: not the greedy ratio, an earlier checkpoint or the
  reported strategy.
- **Reported.** Every run's ratio at every checkpoint, the greedy ratio, the shortfall in
  chips, CPU hours, and the diagnosis (`tools/abr6/diagnose.py`) of every run's final policy.
- **No deliberate stop.** The original stopped and resumed one counted run. Resume is tested in
  CI, including a run with the fix's options, bit for bit.
- **What the screen predicts.** All five above 0.80. ES-MCCFR is the closest, at 0.884 and 0.895
  on development seeds.

## 6. Seeds

All from the allocation `s0-2-abr6-correctness` (1,300,551 to 1,300,600, `docs/research/seeds.json`),
whose use text lists them:

| Seeds | Use |
| --- | --- |
| 1,300,562 | the screen's stages 1 to 3 (training) |
| 1,300,563 | stage 4 (training) |
| 1,300,564, 1,300,565 | stages 5 and 6 (training) |
| 1,300,566, 1,300,567 | the table pilot's training and evaluation |
| 1,300,568 to 1,300,570, 1,300,575 to 1,300,580 | development, unused |
| **1,300,591 to 1,300,593** | **the Leduc check's training seeds** (the reported run uses the first) |
| 1,300,594 | the lab rerun's ABR6 training (every training run) |
| 1,300,595 | the lab rerun's ABR6 evaluation matches |
| 1,300,596 | the lab rerun's LBR6 fcpa6 and LBR6-wide-T |
| 1,300,597, 1,300,598 | the lab rerun's BR6 MCCFR and its valuation |
| 1,300,599, 1,300,600 | held |

The pilots' strategies keep their original seeds (1,300,584 and 1,300,586, PREREG section 8).

## 7. The lab ranking rerun (only if section 5 passes)

**The files.** The original lab files were not kept (292 MB each, not committed), and
multithreaded MCCFR can't regenerate them bit for bit. New files were trained in this container
before this document, by the same recipe and command: `six_max_lab train --out LAB --stages
1000000,4000000,16000000 --threads 3 --seed 1`, 11 minutes. They are not committed either:

| File | sha256 |
| --- | --- |
| 1M (`strategy-1000000.bps`), the less trained | `e271a2273b8af32dfeead80bddba5312751c255ca5f7fde33055a16053c99afb` |
| 16M (`strategy-16000000.bps`) | `c8ea0ccffeee180da48e2359a174389abc866765ac7620498e70dcd04f007423` |
| 4M (`strategy-4000000.bps`), the table pilot only | `0708b30ac18d6aede6b1741f0a2f577e8ae35b97b2c357747589950deba4a94e` |
| `lab.json` | `eb16b6dee258ab6892ddf26b27c678e9dfff5eee1f98c979e3a4600adf6b3e2c` (the original's) |

**The exploiters**, each against both files; seeds from section 6.

| Exploiter | Settings | Role |
| --- | --- | --- |
| ABR6-wide-T, T3 | grid `wide-t`, 2^25 decisions; evaluation 100,000 deals, sampled (greedy reported), A6 on, 4 threads | **decides** |
| ABR6-menu, T3 | grid `menu`, otherwise the same | reported |
| ABR6-wide-T, T2 | the original learner, otherwise the same, paired by deal with T3 | reported: what the fix changes at the table |
| LBR6 fcpa6 | 48,000 deals, A6 on | reported |
| LBR6-wide-T | 4,800 deals, A6 on | reported |
| BR6 | `six_max_lab respond`, 64M iterations, 4 threads, valued on 1M hands | the reference |

Command: `python -m tools.abr6.fix lab --root OUT --lab LAB --workers 4`, started only once the
Leduc check's report says pass.

**The rule.** PREREG section 6, unchanged:

- For each exploiter X, D_X = X(1M) - X(16M) in bb/100: all-in equity for ABR6 and LBR6
  (paired by deal), BR6's own value for BR6 (the two SEs combined in quadrature).
- **The lab check passes if ABR6-wide-T (T3) ranks the files as BR6 does**: D has BR6's sign
  and |D| >= 2.5 SE.
- If BR6 itself doesn't separate the files at 2.5 SE, the check has no reference and is
  reported as such.

**Reported beside.** T3 - T2 on each file, paired by deal; the greedy matches; A6; the learning
curves; LBR6's readings. The table pilot predicts T3 a little below T2 at the same length.

## 8. Trade-offs (safeguard 1) and coverage (safeguard 3)

ABR6 measures. Here it trains and certifies no agent and spends nothing. The fix's possible
costs to what ABR6 measures:

| Choice | Possible cost | How it shows |
| --- | --- | --- |
| The floor: explored actions that did better learned at full weight | the sampled policy softer than a best response until the floor falls | the greedy ratio beside the sampled; the rollout entropy in the window rows; the curves |
| Annealing over the whole run | at the table, slower sharpening, so a lower value at a given length (pilot: -17.7 ± 5.9 bb/100 at 2^22) | T2 beside T3 in the lab rerun |
| Choosing the arm on the pilot strategies and always-call, confirming on the counted ones (development seeds) | a method tuned toward these strategies | stated in section 3; the counted check's seeds are fresh; the lab rerun is a different game |
| The registered lengths kept (2^24 Leduc, 2^25 table) | values are floors that more training could raise | the curves |

Coverage is PREREG section 10's: fixed strategies on Leduc (no bet sizes), and at the table a
blueprint playing its own menu, ABR6-wide-T off it and ABR6-menu on it.

## 9. After the reading

- **Pass** (both checks): the README and `experiments.md` record that ABR6's Leduc condition is
  met with the fix, as the manager's decision requires. The fixed learner becomes ABR6's for
  later work. The decisions in section 1's last item are then open for Kevin and the manager.
- **Leduc fails:** the lab rerun is not run. The README records what was tried and why it fell
  short, and the work stops. Any further arm needs its own pre-registration.
- **Leduc passes, lab fails:** reported as is. The fix is not accepted; the manager decides
  what follows.
