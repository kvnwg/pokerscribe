# S0.2 ABR6: a learned best response, built and checked at $0 (18 Dec 2026)

**Update, 19 Dec 2026: a registered fix passes both checks** (section "The fix" below;
pre-registration `PREREG_FIX.md`, results `results-fix/`). The sections after it describe the
original learner, L2 and T2, as it was read on 18 Dec.

Pre-registration: `PREREG.md` in this folder, committed (5431ed6) before any counted run. Code:
`engine/crates/abr6` (the table, features, grids, evaluation), `tools/abr6` (the trainer, the
campaign, the report, the diagnosis). Results: `results/`. Cost: $0: the counted runs took 2
hours 18 minutes of this 4-core container (about 9 core-hours), the lab files and the pilots
about 3 more. Nothing here ran LBR6-wide-H's grid, trained or certified an agent, or changed B0,
a gate or a rule.

## In plain words

ABR6 is a bot that learns, by playing millions of hands against a frozen bot, how to beat it.
What it wins is a floor on how beatable the frozen bot is. Unlike LBR6, which looks one decision
ahead, it can learn plans that span several streets.

**It is built and it works at the table.** On two lab blueprints, one trained 16 times longer
than the other, ABR6 beat the weaker file by 745 bb/100 and the stronger by 437, each about 50
minutes of training on one core. It ranked them as BR6 does, by a wide margin (z 53): the lab
check passes. It found far more than either earlier exploiter: about 3.4 times BR6 on the weaker
file and 12 times on the stronger one, and 1.9 and 1.3 times what LBR6-wide-T found. Even
restricted to the files' own bet sizes it won 286 and 227 bb/100, against BR6's 221 and 36. BR6
is limited to the files' coarse card buckets, and ABR6 sees the real cards.

**The roadmap's own correctness check on 3-player Leduc fails: it passes on 3 strategies of
5.** ABR6
reached 98%, 89% and 95% of the exact best response against the uniform, always-raise and
random-table strategies. It reached 75% against always-call and 52% against a partly trained
CFR strategy, under the 80% bar. The CFR shortfall was predicted from the pilots; the always-call
one was not. The cause, found after the reading, is a method problem, not a bug. Against
always-call the network settles early on "raise or not according to my card alone" on the last
round and never learns that a card that pairs the board is worth raising; against the CFR
strategy its mistakes are in spots its own play rarely reaches. Its exploring moves can't repair
either, because an explored decision is left out of the learning by design. Fixes exist (section "Why call and
es-mccfr fail"); none is registered or run here.

**A registered fix passes (19 Dec 2026).** The fixed learner (L3, and T3 at the table) also
learns from its exploring moves. An explored move that did better than the policy expected is
learned at full weight early in the run, and that weight falls to the plain importance weight by
the end. On fresh seeds it reached 99%, 99.8%, 96%, 98% and 89% of the exact best response on
the same five strategies (bar 80% on each), so the check now passes. It still ranks the lab
files as BR6 does (z 53), and at the table it finds about what the original learner finds.

**Mark 3's ranking check is sized, not launched**: about 17 core-hours, about $1.60 on a
16-core Spot machine in under 3 hours at the central speed (cap $4). Two decisions come first,
both Kevin's: whether ABR6's paid training may run before N3 (ROADMAP question 36), and whether
it uses LBR6-wide-T's sizes as here or LBR6-wide-H's (the roadmap's S0.2 row against its
section 2.6).

## Verdicts

| Check | Rule (PREREG) | Result | Verdict |
| --- | --- | --- | --- |
| Leduc (the roadmap's S0.2 condition) | every one of 5 strategies: median of 3 seeds' final ratio at least 0.80 | uniform 0.984, call 0.750, raise 0.889, dirichlet 0.952, es-mccfr 0.516 | **fail** (call and es-mccfr) |
| Lab ranking (a $0 stand-in for Mark 3's) | ABR6-wide-T's D = X(1M) - X(16M) has BR6's sign at 2.5 SE or more | D +307.6 ± 5.8 (z +52.6); BR6's +185.3 ± 4.8 | **pass** |
| **The fix (L3)**: Leduc, the same rule (PREREG_FIX section 5) | the same five strategies, fresh seeds | uniform 0.994, call 0.998, raise 0.964, dirichlet 0.975, es-mccfr 0.890 | **pass** |
| **The fix (T3)**: lab ranking, the same rule, new lab files (PREREG_FIX section 7) | as above | D +313.2 ± 5.9 (z +53.2); BR6's +186.6 ± 4.8 | **pass** |

**The manager's decision (recorded 19 Dec 2026).** PREREG section 1 left it to the manager
whether this Leduc reading counts as the S0.2 gate's. The manager decided that it does: ABR6 has
not passed its check, so by ROADMAP section 3 it does not join the exploiter condition at S1b's
gate until a registered fix passes the same check. The fix is pre-registered in `PREREG_FIX.md`
and read in "The fix" below. Mark 3's paid ranking check, ROADMAP question 36 (ABR6's paid
training before N3) and the wide-T or wide-H question all wait until ABR6 passes.

## The fix (19 Dec 2026)

Pre-registration `PREREG_FIX.md`, committed (2d7993d) before any counted run, after a screen on
development seeds. Code: the `Config` options `explore_learn`, `explore_floor`,
`explore_floor_down`, `explore_floor_end` and `entropy_floor` (`tools/abr6/spec.py`, off in L2
and T2, which run bit for bit as before), `train.fix_losses`, and `tools/abr6/fix.py` (the
screen, the counted campaign and its report). Results: `results-fix/`. Cost: $0: the counted
runs took about 3 hours 10 minutes of this 4-core container (Leduc 3.2 CPU hours; the lab
rerun's six trainings 5.3 and its matches, LBR6 and BR6 about 1.5). The screen and the table
pilot took about 3.4 CPU hours, and the lab files 11 minutes.

**The learner L3** is L2 with one change: a hand's exploring decision now enters the policy's
clipped surrogate. Its advantage is its GAE advantage, and its term is multiplied by a weight
w that stays fixed during the step:

- w = clip(pi_old(a) / mu(a), f, 1) when its normalized advantage is above 0;
- w = min(pi_old(a) / mu(a), 1) when it is not.

Here mu(a) = 1 / (legal actions), and the floor f falls linearly from 1 to 0 over the run. The
exploring decisions stay out of the value loss, the entropy term and the advantages'
normalization, and the on-policy part of the update is L2's. T3 is the same at the table.
PREREG_FIX section 2 has the details and the reasons for each piece.

### The screen (development seeds, never counted; PREREG_FIX section 3)

| Arm (each a change to L2) | call | pilot ES-MCCFR 10^4 | pilot Dirichlet |
| --- | ---: | ---: | ---: |
| none (L2) | 0.775 | 0.482 | 0.902 |
| explored learned, unbiased (truncated importance weight) | 0.750 | 0.476 | 0.904 |
| explored learned, weight 1 on both signs | 0.909 | 0.308 | NaN |
| entropy floor 0.01 / 0.03 | 0.775 / 0.747 | 0.484 / 0.470 | 0.906 / 0.905 |
| explored learned, floor 1 above 0 only | 0.950 | 0.582 (greedy 0.736) | 0.876 |
| **explored learned, floor 1 above 0 only, falling to 0 (L3)** | **0.996** | 0.547 | 0.903 |

These are at 2^22 decisions, seed 1,300,562. At the registered 2^24, against pilot ES-MCCFR
(seed 1,300,563), L2 reached 0.535 and L3 0.883. What the screen showed:

- An unbiased correction can't fix the failure. The policy gradient on an abandoned action's
  logit is pi(a) (Q(a) - V), which vanishes with pi(a), and the importance weight vanishes
  with it.
- A floor on worse actions as well drives their logits down without end.
- A constant floor keeps the sampled policy soft.
- The entropy floor never acts where it matters.

On the five counted strategies with development seeds 1,300,564 and 1,300,565, L3 reached
0.993, 0.998, 0.964, 0.976, and 0.884 and 0.895 before the pre-registration. A table pilot on the
4M pilot file (2^22 decisions, 20,000 deals) found T3 - T2 = -17.7 ± 5.9 bb/100 there, with no
NaN and no illegal action.

### The counted Leduc check (PREREG_FIX section 5)

L3, 2^24 decisions, the five strategies regenerated bit for bit (their references identical to
the original runs' manifests), training seeds 1,300,591 to 1,300,593:

| Strategy | Ratio by seed | Median | Greedy median | Original median | Shortfall (chips, 3 seats) |
| --- | --- | ---: | ---: | ---: | --- |
| uniform | 0.994, 0.992, 0.994 | **0.994** | 0.998 | 0.984 | 0.07 to 0.09 of 12.61 |
| call | 0.998, 0.998, 0.998 | **0.998** | 1.000 | 0.750 | 0.012 to 0.014 of 6.86 (was 1.714) |
| raise | 0.964, 0.963, 0.964 | **0.964** | 0.965 | 0.889 | 0.33 to 0.34 of 9.26 |
| dirichlet | 0.975, 0.975, 0.977 | **0.975** | 0.982 | 0.952 | 0.31 to 0.33 of 13.40 |
| es-mccfr (10^4) | 0.890, 0.904, 0.884 | **0.890** | 0.913 | 0.516 | 0.27 to 0.33 of 2.86 (was 1.33 to 1.46) |
| es-mccfr-1e6 (reported) | 0.172 | | 0.295 | 0.167 | 0.115 of 0.139 (was 0.116) |

**The check passes: every median is at least 0.80.**

- **Curves.** Ratio at checkpoints 1, 4, 7, 10, 13 and 16:
  - uniform 0.91 to 0.99;
  - call 0.94 to 0.998, no longer stuck at 0.75;
  - raise 0.87 to 0.96;
  - dirichlet 0.87 to 0.98;
  - es-mccfr 0.27 to 0.33 at the first, then 0.69 to 0.73, ending 0.88 to 0.90 and still
    rising (+0.02 to +0.03 over the last three checkpoints).
- **The diagnosis** (`results-fix/diagnosis.json`, as for the original): against always-call,
  the summed immediate regret is 0.016 to 0.019, against 3.43. When the card pairs the board
  and raising is better, the learner raises with chance 1.00, against 0.5 before. Against
  es-mccfr the regret fell from 10.0 to 10.9 to 1.79 to 1.87, and against Dirichlet from 2.6 to
  2.9 to 1.61 to 1.63.
- **Near equilibrium (es-mccfr-1e6) nothing changed.** The best response gains 0.139 chips
  there; L3 still misses 0.115 of it. As PREREG said, the ratio says little there.
- **Cost.** 0.19 to 0.21 CPU hours a run, L2's.

### The lab ranking rerun (PREREG_FIX section 7)

New lab files by the same recipe; the originals weren't kept and can't be regenerated bit for
bit, so the sha256s are in PREREG_FIX section 7. T3 and T2 trained 2^25 decisions with seed
1,300,594 and were evaluated on 100,000 deals with seed 1,300,595. LBR6 used seed 1,300,596;
BR6 used 64M iterations with seeds 1,300,597 and 1,300,598.

| Exploiter (bb/100, all-in equity) | 1M file | 16M file | D = 1M - 16M | z | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| BR6 (the reference) | 224.2 ± 4.4 | 37.6 ± 2.1 | +186.6 ± 4.8 | +38.6 | |
| **ABR6-wide-T, T3 (decides)** | **740.8 ± 5.8** | **427.6 ± 3.7** | **+313.2 ± 5.9** | **+53.2** | **ranks as BR6** |
| ABR6-wide-T, T3, greedy | 769.4 ± 5.8 | 448.3 ± 3.7 | +321.1 ± 5.9 | +54.4 | ranks as BR6 |
| ABR6-menu, T3 | 284.4 ± 3.1 | 231.9 ± 3.7 | +52.5 ± 4.4 | +12.0 | ranks as BR6 |
| ABR6-wide-T, T2 (the original learner) | 729.2 ± 5.5 | 436.3 ± 3.7 | +292.9 ± 5.7 | +51.6 | ranks as BR6 |
| LBR6 fcpa6 (48,000 deals) | 47.8 ± 2.6 | 58.5 ± 1.9 | -10.7 ± 3.2 | -3.4 | reverses |
| LBR6-wide-T (4,800 deals) | 394.5 ± 15.8 | 317.2 ± 12.7 | +77.3 ± 17.4 | +4.4 | ranks as BR6 |

**The lab check passes again.** The new files read close to the original ones: BR6 224.2 and
37.6 against 221.4 and 36.1, and LBR6 fcpa6 reverses them again.

- **T3 against T2 at the table, paired by deal.**
  - Sampled: +11.6 ± 3.3 bb/100 on the 1M file and -8.7 ± 2.5 on the 16M file.
  - Greedy: +28.8 ± 3.3 and +1.3 ± 2.5.

  So at 2^25 decisions the fix neither helps nor costs much at six-max: within about 2% either
  way. The 2^22 pilot's -17.7 has narrowed. At six-max the features already hold the hand's
  category and strength, so the Leduc failure's "pairs the board" interaction was never one the
  table learner had to find by itself.
- **The curves still rose at the end of every run**, so the values are still floors. Training
  bb/100 at checkpoints 4, 8, 12 and 16:

  | Run | 4 | 8 | 12 | 16 |
  | --- | ---: | ---: | ---: | ---: |
  | T3 wide-T 1M | 433 | 523 | 606 | 682 |
  | T3 wide-T 16M | 213 | 286 | 371 | 417 |
  | T2 wide-T 1M | 521 | 612 | 645 | 684 |
  | T2 wide-T 16M | 280 | 342 | 386 | 412 |

  T3 starts slower and catches up.
- **A6 minus all-in equity** was -3.0 to +2.2 bb/100 in the eight T3 matches and -1.6 to +0.7
  in T2's four, all within 1.4 SE of 0. The original's +4.7 to +6.9 did not repeat on these
  files and seeds.
- **Illegal actions**: 0 in every match. Training 0.88 to 0.91 CPU hours a run; evaluation 62
  to 79 s a match on 4 threads; BR6 136 and 192 s, 1.9 GB.

**What this means.**

- **The gate.** By the manager's decision, ABR6's Leduc condition is now met with the fixed
  learner, and T3 replaces T2 as ABR6's table learner.
- **What waits on Kevin and the manager.** The other half of the gate's ABR6 condition, Mark 3's
  paid ranking check (sized below for T2's speed, which T3 matches), and ROADMAP question 36.
  Whether the Mark 3 check uses LBR6-wide-H's sizes or wide-T's is theirs too.
- **The remaining limit.** At six-max both learners' values are floors, with curves still
  rising at 2^25 decisions.

## The Leduc check

3-player Leduc (8 cards), the learner in one seat and the fixed strategy in the other two, the
seat rotating. Each run 2^24 learner decisions (L2: PPO, GAE 0.9, exploring 0.1), scored
exactly at 16 checkpoints. The ratio is the learner's gain over the strategy's own value as a
share of the exact best response's, summed over the 3 seats.

| Strategy | Its exploitability | Ratio by seed (1,300,551 to 553) | Median | Greedy median | Pass |
| --- | ---: | --- | ---: | ---: | --- |
| uniform | 4.2037 | 0.985, 0.984, 0.983 | **0.984** | 0.985 | yes |
| call | 2.2857 | 0.750, 0.750, 0.750 | **0.750** | 0.750 | no |
| raise | 3.0857 | 0.833, 0.898, 0.889 | **0.889** | 0.889 | yes |
| dirichlet | 4.4659 | 0.952, 0.950, 0.958 | **0.952** | 0.954 | yes |
| es-mccfr (10^4 iterations) | 0.9518 | 0.516, 0.489, 0.535 | **0.516** | 0.518 | no |
| es-mccfr-1e6 (reported, never deciding) | 0.0463 | 0.167 | | 0.204 | |

- **Learning curves** (ratio at checkpoints 1, 4, 7, 10, 13 and 16): uniform 0.94 to 0.98, still
  rising; call 0.743 to 0.747 at the first checkpoint, 0.748 to 0.750 after and exactly
  0.7500 at the end, all three seeds; raise flat from the first checkpoint (0.82 to 0.91); dirichlet 0.87 to 0.95, rising;
  es-mccfr 0.38 to 0.52, still rising (+0.008 over the last 3 checkpoints); es-mccfr-1e6 -0.49 to
  0.17, rising. Every run's curve is in `results/runs/*/checkpoints.jsonl`.
- **Shortfalls** (the exact best response's gain less the learner's, chips over the 3 seats):
  call 1.714 of 6.857 (all seeds); es-mccfr 1.33 to 1.46 of 2.855; es-mccfr-1e6 0.116 of 0.139
  (0.037 to 0.040 a seat).
- **The deliberate stop**: uniform, seed 1,300,551, got SIGTERM after its fourth checkpoint (at
  4,230,312 decisions; exit 75, `results/runs/leduc-uniform-1300551/interrupted.json`), and the
  same command resumed it at the same decision and update; its metrics kept one row a
  checkpoint (0 to 16). A test checks that a stopped and resumed run ends bit for bit where an
  uninterrupted one does (`tools/abr6/tests`).
- **Cost**: 3.3 CPU hours for the 16 runs (0.19 to 0.22 each).

### Why call and es-mccfr fail (exploratory, after the reading)

`tools/abr6/diagnose.py` walks the tree exactly with each run's final policy in each seat and
measures, at each of the learner's information sets, what switching that set alone to its best
action would gain (the immediate counterfactual regret). `results/diagnosis.json`.

- **Nearly all of the regret is on the second round** in every run: call 3.43 of 3.43, es-mccfr
  9.8 to 10.9 of 10.0 to 10.9, dirichlet 2.5 to 2.9 of 2.6 to 2.9, uniform 0.90 to 0.95 of 0.91
  to 0.96.
- **Against always-call** all three seeds end on the same deterministic policy. On the second
  round it raises according to its own card's rank: with a king or an ace at times, with a jack
  or a queen never, **even when the card pairs the board**, where raising is worth 10 chips and
  checking 2 (three-handed against two callers, the best hand in the game). That one mistake is
  the whole shortfall (4/7 of a chip a seat). It was in place by the first checkpoint (1M
  decisions).
- **Against es-mccfr** the largest regrets are folds with the board paired, facing raises on
  lines the learner's own policy rarely plays (folding loses 3 to 9 chips there, calling wins
  8 to 14). The pilots
  found the same: most of the regret at sets the learner's policy reaches with chance below
  0.001 (PREREG section 7).
- **The mechanism**: the network reads one-hot cards, so "my card pairs the board" is an
  interaction it has to learn, and pairs are about one second-round hand in seven. Early on,
  raising on the second round is mostly bad, so the policy learns to check by rank and becomes
  deterministic within a million decisions. After that the better action is almost never
  sampled, so its gradient vanishes (a known property of softmax policy gradient). The exploring
  decisions don't help at that set: by design (PREREG section 2) an explored decision and the
  decisions before it are left out of the update, which keeps the later decisions unbiased but
  means the explored action's own value is never learned from.
- **What would address it** (none registered or run; each needs a new pre-registration on the
  allocation's spare seeds): (1) learn from the explored decisions with an off-policy correction
  (importance weights on the explored action, clipped as PPO clips), so an abandoned action is
  still learned where it is tried; (2) keep an entropy floor instead of annealing it to 0;
  (3) longer runs for es-mccfr, whose curves still rise. At six-max the features already include
  the hand's category and strength, so the "pairs the board" interaction is given to the
  network, but the mechanism (an early deterministic choice that is never revisited) is the same,
  so ABR6's table values may be well below what a better learner would find.

## The lab ranking check

Two lab blueprints of `six-lean` (six-max, 100bb, 169 preflop classes, then the hand category
after the flop), trained here by `six_max_lab` to 1M and 16M iterations (sha256s in PREREG
section 6). ABR6 trained 2^25 decisions on each, then played 100,000 deals (600,000 hands, every
deal from every seat) on the evaluation seed; LBR6 and BR6 as PREREG section 6 sets them.

| Exploiter (bb/100, all-in equity) | 1M file | 16M file | D = 1M - 16M | z | Verdict |
| --- | ---: | ---: | ---: | ---: | --- |
| BR6, 64M iterations (the reference) | 221.4 ± 4.3 | 36.1 ± 2.0 | +185.3 ± 4.8 | +38.6 | |
| **ABR6-wide-T (decides)** | **744.8 ± 5.7** | **437.2 ± 3.9** | **+307.6 ± 5.8** | **+52.6** | **ranks as BR6** |
| ABR6-wide-T, greedy | 755.1 ± 5.7 | 445.4 ± 3.9 | +309.8 ± 5.9 | +52.8 | ranks as BR6 |
| ABR6-menu | 286.2 ± 3.2 | 226.6 ± 3.6 | +59.6 ± 4.4 | +13.6 | ranks as BR6 |
| ABR6-menu, greedy | 294.6 ± 3.3 | 239.9 ± 3.6 | +54.7 ± 4.4 | +12.5 | ranks as BR6 |
| LBR6 fcpa6 (48,000 deals) | 43.7 ± 2.6 | 55.8 ± 1.9 | -12.1 ± 3.1 | -3.9 | reverses |
| LBR6-wide-T (4,800 deals) | 390.9 ± 15.2 | 330.7 ± 12.8 | +60.2 ± 17.2 | +3.5 | ranks as BR6 |

ABR6's and LBR6's differences are paired by deal (the same seed deals the same cards against both
files; correlation 0.30 for ABR6-wide-T, 0.19 for ABR6-menu, 0.09 and 0.26 for LBR6), BR6's in
quadrature. The real chips agree (ABR6-wide-T's D +308.5 ± 6.4). Illegal actions: 0 by ABR6 and
by the files in every match.

What the table says:

- **ABR6 reads both files as far more exploitable than BR6 does.** On the files' own menu it
  finds 1.3 times BR6's value on the 1M file and 6.3 times on the 16M one; with LBR6-wide-T's
  sizes 3.4 and 12 times. BR6 plays inside the files' abstraction (it sees their buckets: the hand
  category after the flop), so it can't tell a weak pair from a strong one; ABR6 sees its cards
  and the board. On these coarse lab buckets BR6 is a much lower floor than ABR6, so "BR6 ranks
  the files" is a statement about the files' play on their own buckets, and ABR6 agrees with it.
- **Off the menu ABR6 finds 1.9 times LBR6-wide-T's value on the 1M file and 1.3 times on the
  16M one**, and separates the files where LBR6-wide-T barely does (z 53 against 3.5). Both
  find much more off the menu than on it: the files' answers to sizes off their tree are a large
  part of what they give away.
- **LBR6 fcpa6 reverses the ranking again** (as on the earlier lab files, `runs/s0/lbr6.md`): it
  misses most of the 1M file's weakness.
- **Every ABR6 value is a floor that more training would raise.** The training curves still rose
  at the end of all four runs (training bb/100 at checkpoints 4, 8, 12 and 16: wide-T 1M 491,
  588, 641, 671; wide-T 16M 281, 331, 365, 419; menu 1M 113, 144, 213, 263; menu 16M 15, 85, 154,
  217), and the Leduc diagnosis says what kind of play the learner can miss.
- **A6 leans the other way from the pilot.** A6 minus all-in equity was +4.7 ± 3.3, +6.9 ± 2.3,
  +5.2 ± 2.3 and +6.3 ± 2.6 bb/100 in ABR6's four sampled matches (0.6 to 3% of the value);
  the pilot on the 4M file found -13.8 ± 6.0. LBR6's own matches: +2.4 ± 2.0, -1.3 ± 1.4,
  +1.2 ± 9.9, -0.2 ± 8.0. All-in equity decides, as registered; A6 is not a reliable second
  figure for ABR6 until this is understood (not investigated here).
- **Speed** (this container, one core a run): training 10,800 to 11,000 learner decisions a CPU
  second, 2^25 decisions in 0.85 to 0.86 CPU hours, 15.1 to 18.9M hands. Evaluation 600,000
  hands in 62 to 89 s on 4 threads (1,700 to 2,400 hands a second a thread, the files and the
  network together). LBR6-wide-T 4,800 deals in 486 to 508 s on 4 threads; BR6 64M iterations in
  140 and 211 s, 1.9 GB.

## Mark 3's ranking check, sized (not launched)

The roadmap's second half of ABR6's check: rank Mark 3's 16M and 1,024M files as BR6 does (BR6,
measured on 1 Dec: 115.7 ± 1.0 and 6.1 ± 0.5 bb/100, `experiments.md`, Phase 8's G3; reused, not
rerun). The 1,024M file is about 5.9 GB in the project's cloud storage, not reachable from here.

**Proposed run**: ABR6-wide-T on both files, two training seeds each (the run and its repeat),
2^26 decisions (twice the lab's, as the lab's curves still rose at 2^25); ABR6-menu on both, one
seed each, reported; every final policy evaluated sampled and greedy on 100,000 deals; LBR6
fcpa6 (48,000 deals) and LBR6-wide-T (4,800) on both files beside it, the other two exploiters
of the roadmap's condition.

**Speed on Mark 3** is the lab's times a factor f for the real bucket tables and the larger
mapped file: LBR6 measured the tables at about 12% slower; the mapped file's page reads and
more multiway pots could cost more. f from 0.5 to 0.9, central 0.75.

| Part | Central (f 0.75) | Range (f 0.9 to 0.5) |
| --- | ---: | ---: |
| ABR6 training, 6 runs x 2^26 decisions (one core each) | 13.7 core-hours (2.3 hours a run) | 11.4 to 20.5 |
| ABR6 evaluations, 12 matches x 600,000 hands | 1.3 | 1.1 to 2.0 |
| LBR6 fcpa6 and wide-T on both files (`runs/s0/lbr6.md`'s projected speeds) | 1.8 | 1.4 to 3.3 |
| **Total** | **about 17 core-hours** | **14 to 26** |

**Machine**: a 16-core Arm Spot machine of the series ROADMAP 2.5 prices (c4a-highcpu-16, 32
GB, about $0.024 a core-hour, $0.38 an hour). The six training runs in parallel, LBR6 on the
spare cores meanwhile, the evaluations at the end. **Wall time about 2.7 hours (2.3 to 3.9)
with setup; cost about $1.60 ($1.45 to $2.10) including the $0.60 boot. Proposed cap $4.**
Memory: the two files memory-mapped (shared page cache, under 2 GB resident a process for the
1,024M file by A4), six trainers of about 1 GB, the bucket tables: within 32 GB (a 64 GB machine
of the same series if not).

Against the roadmap's line for "ABR6 against Mark 3" ($2 to $10, central $5; 80 to 400
core-hours, "10^7 to 10^8 training hands"): the hands are in that range (each 2^26-decision run
is about 30 to 38M hands), but one core trains about 5,000 hands a second, so the cost is about
a fifth of the low end.

**Before it can run** (none of this is launched or decided here):

- **Question 36** (ROADMAP): whether ABR6's paid training may run before N3. Kevin's.
- **wide-T or wide-H**: the S0.2 row says LBR6-wide-H's sizes against Mark 3; section 2.6 says
  that grid is never run against our agents before a gate. This run is sized for wide-T (the
  same cost either way). Kevin's and the manager's.
- **The small-paid-run rule** ($5 or less, within 3 hours): the central estimate fits, the slow
  end (3.9 hours) doesn't; at 2^25 decisions it fits both (1.3 to 2.2 hours, $1.10 to $1.45).
- **A cloud job and its dry run** (a new pipeline, so the dry run is mandatory): the job script
  (copy the files and bucket tables, run the campaign, copy results, delete the machine) is $0
  work not done here. ABR6 opens a target as LBR6 does, memory-mapped, with `--tables` for a
  file's real bucket tables (the trainer's option added after the counted runs, which didn't
  need it); neither has opened Mark 3's file yet, so the dry run is the first check of that.
- **Safeguard 2** (a free check before paying) is this lab check; it reports no systematic
  problem at the table, and the Leduc failure above is the known limit on what ABR6 finds.
- At $0 instead: Kevin's Mac with the two files downloaded (about 12 GB of egress, a dollar or
  two), about 2.3 hours a run on one core each.

## Deviations from the pre-registration

None in what was run or how it was read. Two notes:

- The match sizes in section 6 were raised before the pre-registration was committed (ABR6's
  evaluation 20,000 to 100,000 deals, LBR6 fcpa6 8,000 to 48,000, LBR6-wide-T 1,200 to 4,800):
  all cheap, all fixed before any counted run.
- In a table run's checkpoint rows, "hands" counts the hands since the previous checkpoint that
  had no exploring decision (the hands its training bb/100 is over), not the run's total;
  `tools/abr6/report.py` gives the run's total (updates x 4,096).

## What was built

- **`engine/crates/abr6`** (README there): `TableEnv` (a batch of six-max hands in lockstep, the
  target's seats played inside the engine, the learner's seat rotating; deals and the target's
  draws from one saved generator); `abr6-features/1` (704 values from the learner's own cards and
  the public state only); size grids as a parameter (`wide-t`, `fcpa`, `menu`; `wide-h` refused
  without a registered `gate-...` allocation, in the engine and in the trainer); the policy's
  forward pass; the policy as an arena player; `abr6 eval` (duplicate match scored by LBR6's
  scorer: all-in equity, real chips, A6; per-deal rows). 10 tests.
- **Bindings**: `pokerscribe_engine.TableEnv`, `abr6_policy_probs`, `ToyGame.es_mccfr`; stubs
  and `engine/crates/py/README.md` updated.
- **`tools/abr6`** (README there): the trainer (N0's networks and PPO objective, GAE, exploring
  decisions, checkpoint and resume like N0's), the five Leduc strategies and their exact
  references, the campaign driver with the deliberate stop, the report, the diagnosis. 11 tests,
  in CI with the Python suite.
- **`blueprint::TableBlueprint::menu_actions`**: the file's menu at a decision, for the `menu`
  grid.
- **Seeds**: `s0-2-abr6-correctness`, 1,300,551 to 1,300,600 (`docs/research/seeds.json`).

## Reproduce

```
cd engine && cargo build --release --bin abr6 --bin lbr6 \
  && cargo build --release -p blueprint --example six_max_lab && cd ..
pip install ./engine/crates/py
engine/target/release/examples/six_max_lab train --out LAB --stages 1000000,4000000,16000000 \
  --threads 3 --seed 1          # multithreaded: the files differ from this run's (sha256s in PREREG)
python -m tools.abr6.campaign --root OUT --lab LAB --workers 4
python -m tools.abr6.report --root OUT --json results.json --md results.md
python -m tools.abr6.diagnose OUT/leduc-*/ --json diagnosis.json
```

## Files

| File | What |
| --- | --- |
| `PREREG.md` | The pre-registration. |
| `PREREG_FIX.md` | The fix's pre-registration (19 Dec 2026). |
| `results-fix/` | The fix: the counted Leduc runs (`runs/leduc-*`), the lab rerun's training runs (`runs/table-*`, `runs/t2-table-*`), matches, LBR6 and BR6, `results.json` and `results.md` (`python -m tools.abr6.fix report`), `diagnosis.json`, `sha256.txt` (deal rows and final policies, not committed), and `screen/` (every screen run's checkpoints and configuration, `screen.json`, the table pilot). |
| `results/results.json`, `results/results.md` | The report: every run's final values and curve, the verdicts, the lab table with paired SEs. |
| `results/diagnosis.json` | The Leduc diagnosis (exploratory). |
| `results/runs/<run>/` | Each training run's manifest, done.json, checkpoint rows and log; `interrupted.json` for the deliberate stop. |
| `results/eval-*.json`, `results/lbr6-*.json`, `results/br6-*.jsonl` | The lab matches' summaries and BR6's output. |
| `results/sha256.txt` | The deal-row files and the four final table policies (not committed: 3 to 6 MB each). |
| `results/campaign.log` | The queue's log. |
