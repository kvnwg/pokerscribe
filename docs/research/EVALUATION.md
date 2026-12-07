# How we judge changes: evaluation noise and training noise

Written 3 Dec 2026 for Manager Fred's task after Kevin's independent statistical review. $0:
every figure below comes from stored runs or runs on this container. Updated the same day with
the lab bank's results (E1, section 3.1; `experiments.md`, "S0: E1, the lab bank, results").
**Everything here is proposed for Kevin** (ROADMAP section 2.11 and section 3's notes point here); nothing changes a
gate, a rule or `CLAUDE.md` until he decides. Records: `runs/s0/evaluation/` (the declaration
written before the runs, the scripts, their outputs).

**Settled by the manager** (Manager decisions, 3 Dec 2026, under Kevin's guidance; Kevin can
overturn any of them; none loosens a rule). These are the three questions E1 left open:
- **LBR6-wide-T:** plans pre-registered from now on read it on 6,000 deals a run and keep the
  20 bb/100 margin (section 7.2). This is post hoc to E1, whose verdict stands as written.
- **The bank's strategy files:** not kept. The configuration can be retrained at $0 (section 8).
- **Pruning:** the no-pruning bank is built: E1b, `experiments.md`, "S0: E1b, the no-pruning
  lab bank, results (6 Dec 2026)". It serves comparisons without pruning, S1b.0's included. This
  bank serves comparisons that keep pruning (section 8).

LBR6-wide-T, LBR6 and BR6 are exploiters inside or near our abstractions. None of them is the
exact exploitability of the six-player game, and nothing here presents them as that.

## 0. Summary

1. **The review is right that our gates count only evaluation noise, and right that it matters
   for some decisions.** On LBR6-wide-T, the lab bank's nine trainings of one configuration
   spread by **7.0 bb/100 a run** (95% interval 0 to 18; I, A and D alone had suggested 13,
   2.5 to 94), against an evaluation error of 7.4 a run at 3,000 deals. Reading one candidate
   run against one reference run there, the rule "z ≥ 2.5" passes a configuration that is no
   better about **3.4%** of the time, not 0.62% (17% at the interval's upper end); at z ≥ 1.96
   it is 7.7%, not 2.5% (section 5.1).
2. **It is metric-specific.** On the bank (section 3.1), BR6's nine runs give a training sd of
   0 (0 to 1.65), LBR6 fcpa6's eight 1.0 (0 to 3.0), the arena's five contrasts 0 (0 to 0.69),
   and the mean of the seven training tables 0 (0 to 5.0; 0.76 with the tables' own
   covariance). Heads-up 20bb LBR (`b56_14`) points to a training sd near 1 (section 3). A
   blanket rule "replicate every training" would spend money where no noise has been seen.
3. **Two questions, two protocols** (section 2). (A) *Is this file better?* Our fixed-file
   gates answer it, and training noise doesn't enter: every past promotion and failure stands.
   (B) *Is this training configuration better?* That needs several trainings per arm. Past
   case-B readings rested on one training per arm almost everywhere. The audit (section 4)
   finds none that decided an adopted choice on its own reading. Several are "can't tell",
   and S1b.0's planned screens would repeat the problem.
4. **The method** (section 5): the score of a run is the configuration's mean plus a training
   effect plus evaluation error. Candidate runs are read against a **bank** of reference
   runs with a **pooled two-sample t on run scores** (all runs read on the same deals). The
   bank's runs give the degrees of freedom that two or three candidate runs can't. Calibrated
   by simulation on our measured variances, it holds its nominal error rate in every case
   tried. Paired seeds buy nothing. Leduc: correlation -0.02 over 200 seeds with today's
   streams, and streams keyed on the history don't restore it (+0.17 and -0.02 over 100 seeds;
   section 5.4), so matched seeds are dropped. A guard limits the damage when a candidate's
   runs are noisier than the bank's.
5. **Three outcomes** (section 6): PASS, FAIL or INCONCLUSIVE, with margins fixed before the
   data, non-inferiority for safety metrics, and pre-planned looks at 1, 3 and 5 candidate runs
   whose per-look level is calibrated (overall false PASS 2.5%).
6. **Tiers and counts per metric** (section 7, from the bank). The review's 1, then 3, then 5 runs
   fit BR6, LBR6 fcpa6 and the arena at their margins. For LBR6-wide-T at a 20 bb/100 margin, 80%
   power needs 6 runs an arm at the bank's point estimate (16 at its upper end), and the three looks
   PASS a true +20 64% of the time. By the rule fixed before the bank ran, LBR6-wide-T stays a
   safety metric at lab scale; read on 6,000 deals instead of 3,000, it would need 5 (section 7.1).
   Manager decision, 3 Dec 2026, under Kevin's guidance (Kevin can overturn it): plans
   pre-registered from now on read it on 6,000 deals at the 20 bb/100 margin (section 7.2).
7. **The bank** (section 8). At lab scale it is $0: about 1.5 container-hours a run. At S1b's
   scale it is about $56 a run for training alone, so five would cost about $300 central:
   beyond the $100. The lab bank is built (E1: six new runs, with I, A and D's stored
   readings, K = 9; $0). The $0 check against the budget (E2) is done too: on both LBR6 metrics
   the training sd reads 0 at 16M and 32M, so no budget law could be fitted, and LBR6-wide-T's
   level rises with training (+14.6 ± 4.9 bb/100 from 16M to 64M, post hoc; section 8). Next,
   only if Kevin wants a full-scale case-B reading: two replicate runs of Mark 3's spec (about
   $8 to $10 with their evaluation).
8. **Next experiments, by information per dollar** (section 11): the lab bank (E1, done), the
   budget check inside it (E2, done), the heads-up bucket re-check (E3), the full-scale
   transfer check (E4, paid, Kevin). Keyed random streams were a candidate and are dropped
   (section 5.4).

## 0.1 The review's deliverables (its item 12), where each is

| # | Deliverable | Where | In one line |
| --- | --- | --- | --- |
| 1 | The methodology audit | Sections 2 and 4; `runs/s0/evaluation/audit.md` | Every gate reads fixed files (case A); case B needs replication, and past case-B readings mostly had one training an arm |
| 2 | Analysis of the stored blueprints and results | Sections 1 and 3 | The error bars are paired evaluation SEs over the deals; A minus I and D minus I are training noise |
| 3 | Training variance from available evidence | Sections 3 and 3.1; `variance.py`, `bank/analyze.py` | The lab bank: LBR6-wide-T 7.0 bb/100 a run (0 to 18); BR6, LBR6 fcpa6, the arena and the tables near 0; heads-up 20bb about 1 |
| 4 | How many existing blueprints qualify as references | Below | Before E1, none (I, A and D as stored readings only); now the lab bank, R and B1 to B5 |
| 5 | Power and cost analysis | Section 7; `calibrate.py` | Counts per metric from the bank; wide-T at δ 20 needs 6 runs an arm at 3,000 deals, 5 at 6,000 |
| 6 | The cheapest defensible protocol | Sections 6, 7.2, 7.4 and 9 | Case A unchanged; case B in three looks (1, 3, 5 runs) against a lab bank, PASS, FAIL or INCONCLUSIVE |
| 7 | Past conclusions worth re-evaluating | Section 4; E3 in section 11 | Phase 5's bucket half and 200 over 50 buckets in play; nothing adopted rests on a case-B reading alone |
| 8 | Framework, records and roadmap updates, as proposals | Section 13; ROADMAP 2.11; `experiments.md` | All marked proposed for Kevin; no gate changes |
| 9 | Next experiments by information per dollar | Section 11 | E1 lab bank (done, $0), E2 budget (done, $0), E3 heads-up buckets ($0), E4 full-scale transfer (paid, Kevin's call) |

**Which stored blueprints qualify as references** (the review's item 3 list: distinct seed,
identical configuration, matched budget, commit and configuration recorded, compatible
abstraction and menu, reproducible evaluation, its own evaluation SE):

| Blueprints | Fails | Use |
| --- | --- | --- |
| I, A, D (lab k10, 64M) | Training seed 1 for all three (they differ by the four threads' scheduling, not by seed); their files were in a container that is gone, so they can't be read on new deals or metrics | Their stored readings (wide-T on 1,301,909, BR6, I and A's fcpa6) join the bank, after the pooling check of E1's amendment. E1 also shows whether scheduling alone spreads runs as much as distinct seeds do |
| C and the `var-*` files | Another algorithm (snapshot means) | None |
| Mark 3 (k200, 1,024M, Kevin's Mac) | One run of its spec | A single reference; E4 would add two |
| Phase 7's two 20bb trainings | Both training seed 1 (4 threads), each with its own leaf tables; two only | A heads-up pair, not a bank |
| Phase 5 and 6 heads-up runs | One training a configuration | None as a bank; Phase 5's three pairs give heads-up σ_T about 1 (section 3) |
| **R, B1 to B5** (E1: lab k10, 64M, training seeds 1,300,901 to 1,300,906) | Meets the list at lab scale. Their strategy files are not kept (manager decision, section 8); the specs retrain the configuration | The lab bank: every E1 reading kept with its per-deal rows |

So no stored set met the list, which is why E1 trained one.

## 1. The facts, checked

Fred's figures, from `runs/phase8b/s1a/full_average/RESULT.md`, checked against the per-deal
files (`results/lbr6-widet-{I,A,D}-1301909.csv`, one row a deal, six hands, values in hundredths
of a big blind):

- The ± is the standard error of the mean of the per-deal paired difference: sd over the 3,000
  deals divided by sqrt(3,000), each deal's value divided by its hands. Recomputed: A minus I
  **+28.37 ± 10.81** (z 2.62), D minus I **+22.75 ± 9.89** (z 2.30), D minus A **-5.61 ± 11.14**.
  It counts the deals only. LBR6-wide-T's own draws are part of each deal's value, so they are
  in it too.
- The per-deal correlation between two runs' A6 values is 0.54 to 0.61: pairing by deal halves
  the variance of a difference.
- On the plain figures the same differences are smaller in z: all-in equity A minus I +22.0 ±
  14.3, actual +13.5 ± 16.6. A6 (the lowest-variance figure) is the one that separates them.
- I and A are one spec on one seed. They differ only by the 4 threads' order. D is the dense
  layout, the index's algorithm bit for bit on one thread (`engine/crates/blueprint/tests/dense.rs`).
  So I, A and D are three trainings of **one algorithm**, and their differences are training
  noise by construction.
- "Different training seed" (the review) is therefore not exact, but it changes nothing. A
  4-thread run diverges from its twin at the first race. On one thread, a change of trajectory
  leaves no pairing between same-seed runs (section 5.4). Same seed on 4 threads behaves as
  independent seeds.

## 2. Two questions, and what each gate answers

| Question | What it is | Noise that counts | Protocol |
| --- | --- | --- | --- |
| **(A) Is this file better?** | Agent promotion: we deploy a file, not an algorithm | Evaluation only (deals, the exploiter's own draws, the tables' decks) | Today's fixed-file gates: paired duplicate, 2.5 SE, repeat on fresh evaluation seeds |
| **(B) Is this configuration better?** | What we pay for: an algorithm, abstraction, menu, averaging, budget, pruning, layout (unless proved identical) | Training and evaluation | Several trainings per arm against a bank (sections 5 to 7) |

Every gate in the repository measures fixed files, so each answers (A) for the files it reads,
and (B) only when its runs are replicated:

| Gate | Answers (A) | Answers (B) when | Training noise measured so far |
| --- | --- | --- | --- |
| Paired duplicate arena (blueprints) | yes | replicated runs | one pair, -0.50 ± 0.40 (plain), -0.22 ± 0.28 (AIVAT) |
| B0 arena, held-out and training tables (`compare.py`) | yes | replicated runs | none (no run of these on two trainings of one algorithm) |
| BR6 | yes (reported, never across menus) | replicated runs | three runs, sd 0 to 0.8 |
| LBR6 (fcpa6) | yes | replicated runs | one pair, +0.57 ± 1.74 |
| LBR6-wide, LBR6-wide-T (wide-H the same, never before a gate) | yes | replicated runs | three runs, sd about 13 |
| Spot bank (EV loss on fixed spots) | yes | replicated runs | none |
| No-worse bar (rule 1) | yes | replicated runs | as the arena |
| Leave-one-out (2.9) | play-time components: yes | training-time components | as the metrics it uses |

Where the roadmap asks (B) today:

- **S1b.0's selection** (ROADMAP 4.2): one lab run per candidate against one lab R0.
- **Leave-one-out of training-time components** at lab scale (2.9).
- **Scaling curves and the stop rule** (2.8, 2.10): within one run, consecutive checkpoints
  are files of one trajectory. Comparing them is (A) for those files, and is fine for "did more
  training help this run". Projecting the curve to another run is (B) with one run.
- **Kevin's storage rule** (section 13, item 3): BR6 and LBR6-wide-T tolerances "written down
  before they run". For a change that is not bit-identical, those tolerances are (B), and a
  single reference run is too tight a bar on LBR6-wide-T (D's +22.8 would fail an identical
  algorithm about as often as not).
- **Gain-per-dollar projections** (2.10): a lab gain times a transfer factor is (B).

## 3. Training noise measured now, from stored runs

Model, per metric: a run's score is m + T + E. T is the training effect, with sd σ_T,
independent between runs. E is the evaluation error: its covariance between runs comes from the
per-deal rows where they are kept, else from the reported SEs. With K runs, the spread of their
scores about their mean has expectation (K - 1) σ_T² plus the evaluation part. σ_T² is estimated
by the method of moments, truncated at 0, with a 95% interval from inverting the test of each σ_T
on a grid (`runs/s0/evaluation/variance.py`, method fixed in `declared.md`, D2, before it ran;
post hoc, since the runs had been read). Only runs of one algorithm enter. The snapshot means
(C, `var-*`) are another algorithm and are left out.

| Metric (lab: `six-lean`, k10, 64M, 4 threads) | Runs | Scores | σ_T (95%) | Evaluation sd a run | Share of a run's variance from training |
| --- | ---: | --- | --- | ---: | ---: |
| LBR6-wide-T, A6, 3,000 deals | 3 (I, A, D) | +312.1, +340.5, +334.8 | **13.0** (2.5 to 94) | 7.5 | 75% |
| LBR6-wide-T, all-in equity | 3 | +309.4, +331.4, +336.6 | 10.6 (0 to 93) | 9.8 | 54% |
| LBR6-wide-T, actual chips | 3 | +325.2, +338.7, +346.7 | 0 (0 to 68) | 11.5 | 0% |
| BR6 (256M iterations, 1M hands) | 3 | +3.89, +5.51, +4.54 | **0** (0 to 5.0) evaluation errors independent; 0.81 (0.45 to 5.0) evaluation counted as zero | 1.19 | 0 to 100% of a small total |
| LBR6 fcpa6, 2 x 20,000 deals | 2 (I, A) | difference +0.57 ± 1.74 | 0 (0 to 14) | 1.23 | |
| Arena, A at one seat among five I, 400,000 deals | 2 | -0.50 ± 0.40 (AIVAT -0.22 ± 0.28) | 0.21 (0 to 4.0); AIVAT 0 (0 to 4.0) | 0.29; AIVAT 0.20 | |
| Training tables (seven, `compare.py`) | 0 | not measured | | | |
| Heads-up 20bb LBR `b56_14` (Phase 5, three independent pairs of runs) | 6 runs | sizes effect -14.3, -14.6, -17.6 (each ± 1.1) | about 1.0 (0 to 5.7) | | |

Notes:

- **LBR6-wide-T is the one metric with visible training noise.** Its A6 figure gives an
  interval that excludes 0 (2.5 to 94), but with 2 degrees of freedom the width is a factor of
  40 in sd. The all-in-equity and actual-chips figures are noisier and include 0. Treat
  "about 13" as a working estimate whose order of magnitude is still open.
- **Where the noise sits** (descriptive): the hands that end before the flop give +194.7,
  +196.7 and +200.2 (SE 2.6) for I, A and D, which is no spread beyond the deals. The differences
  come from hands with a flop: heads-up flops alone +89.6, +86.4, +97.9 (SE about 12). This is
  consistent with a hypothesis: LBR6-wide-T's off-menu sizes land on rarely visited postflop
  nodes, where a 64M lab run has trained little and the strategy depends on the run's luck.
  BR6 and LBR6 fcpa6 act on the menu, where the runs agree. Not tested.
- **BR6's interval is an upper bound on training noise**: the best response's own training
  (256M iterations on 4 threads) is not in BR6's SE and lands in σ_T. Two exploiter-training
  seeds on Mark 3 read 6.09 ± 0.49 and 5.56 ± 0.49 (experiments.md, Phase 8 G3).
- **Heads-up 20bb**: Phase 5's sizes effect was read on three independent pairs of runs
  (10, 50 and 200 buckets). Each contrast is two runs, so its variance is 2σ_T² plus the deals'
  1.1². Their spread gives σ_T about 1.0, an upper estimate, since a real menu-by-bucket
  interaction would add to the spread. `b56_14` is an off-menu exploiter too, so the large
  six-max figure is not a property of off-menu exploiters as such.
- **Not yet measured at all** (before E1): the training and held-out tables, the B0 arena,
  the spot bank, any metric at full scale.

### 3.1 The lab bank (E1)

Six new trainings of D's spec (R and B1 to B5, training seeds 1,300,901 to 1,300,906), each read
on every metric on the free check's deals, with I, A and D's stored readings (`experiments.md`,
"S0: E1, the lab bank, results"; `runs/s0/evaluation/bank/`). Pre-registered analysis,
`bank/analysis.txt`:

| Metric (lab: `six-lean`, k10, 64M, 4 threads) | Runs | σ_T (95%) | Evaluation sd a run |
| --- | ---: | --- | ---: |
| LBR6-wide-T, A6, 3,000 deals (1,301,909) | 9 | **7.0** (0 to 18.0) | 7.42 |
| the same, the six new runs only | 6 | 4.4 (0 to 19.5) | 7.38 |
| LBR6-wide-T, A6, fresh deals (1,300,911) | 6 | 5.3 (0 to 20.5) | 6.95 |
| LBR6-wide-T, all-in equity (1,301,909) | 9 | 2.4 (0 to 16.5) | 9.66 |
| LBR6 fcpa6, A6, 40,000 deals | 8 | **1.0** (0 to 3.0) | 1.25 |
| BR6 (256M iterations, 1M hands) | 9 | **0** (0 to 1.65); 1.07 (0.75 to 2.0) with all of the spread counted as training | 1.19 |
| Arena, each B at one seat among five R, 400,000 deals | 5 contrasts | **0** (0 to 0.69); AIVAT 0.12 (0 to 0.81) | 0.41; AIVAT 0.28 |
| Training tables, mean of the seven (`compare.py` against R) | 5 contrasts | **0** (0 to 5.0) | 2.41 |

- The six new runs agree with I, A and D in mean (z -0.37 on wide-T, -0.35 on BR6), so they
  are pooled.
- **LBR6-wide-T's noise is smaller than I, A and D suggested** (7.0 against 13) and its
  interval now includes 0. Its two deal sets correlate -0.30 over the six new runs (about
  +0.47 expected at σ_T 7, about 0 with none; six runs can't tell). Post hoc, the mean of both
  deal sets (6,000 deals) gives 0.7 (0 to 11.5). The working value for planning is the
  pre-registered 7.0, with 18 as the stress case.
- **The tables** (post hoc, `bank/posthoc.txt`): read on the same hands, the five contrasts'
  errors correlate about +0.4, which the pre-registered analysis ignored. With that
  covariance, the mean of the seven tables gives 0.76 (0 to 5.25), evaluation sd 1.81 a run.
  R's own offset on fish247, the mean of the five contrasts, is +9.0 ± 3.6 (z 2.51): one of
  seven tables, under the multiplicity bar, but the size the review warned a single reference
  could be off by.

## 4. The audit: which past decisions were case B, on how many runs

Read-only audit of every entry of `experiments.md`, the roadmap and the run folders (a helper
session given the code and these yardsticks, checked here on the cited lines). Full table:
`runs/s0/evaluation/audit.md`.

**Facts.** Every blueprint in the repository was trained once per arm, on training seed 1, on
4 or more lock-free threads. "Fresh seeds" in the repository almost always means fresh
*evaluation* seeds. That includes the "12 seeds" behind Phase 5's 100bb head to head
(+3.57 ± 0.14): they are arena deal seeds 9201 to 9212, read on the same two files. Training was
replicated only in S1a (A, then D), the pruning study (#148: 200 Leduc seeds an arm), and by
accident in Phase 7's 20bb search check (two trainings of one spec, which disagreed by about
2.8 SE).

| Verdict | Case-B conclusions |
| --- | --- |
| **Robust** (the effect is many times any plausible training noise, or proved) | Phase 5: more bet sizes lower LBR at 20bb (three independent pairs agree, -14.3 to -17.6); LBR rises as training converges (all ten runs); the snapshot mean rejected on BR6 (+43.27 against +3.89 and +5.51, two references 1.6 apart); the dense layout (by proof); plain pruning's freeze (#148, 200 seeds); 50 over 10 buckets at 100bb in play (+13.28 ± 0.52); the dense layout's speed |
| **Can't tell** | Phase 5's bucket half (rises then flat: a few bb/100 on single pairs); OCHS against equity; linear against plain weighting; 200 over 50 buckets at 100bb in play (+3.74 ± 0.48 on one pair; leans robust if heads-up arena noise is near the six-max pair's); Phase 6's pruning check (no power anyway); projections from one run's doubling curve; the free check's LBR6 fcpa6 "systematic" reading and schedule ranking; Phase 9's network sizes; the limps estimates; whether Phase 7's search gain carries to another training |
| **Plausibly training noise** | Every LBR6-wide-T difference among the S1a lab runs (the repository already says so); the 100bb LBR M differences, above all 50 to 200 buckets (+12.2 ± 5.0) |

- **No adopted decision rests only on a case-B reading that could be training noise.** Where
  such readings existed, the decision kept a default (buckets, OCHS, linear weighting,
  pruning) or was carried by a larger metric (the snapshot mean by BR6).
- **Every case-A promotion and failure stands**: Phase 6's gate, Phase 7's gate and repeat,
  Slumbot, Phase 8 part 1, G4's failure, Phase 9's O1, every play-time setting read on fixed
  files. Training noise does not enter them.
- **One label to correct**: ROADMAP 4.2 (and two later lines) call Phase 5's "more buckets
  didn't show in LBR heads-up at 20bb" established and use it to lower candidate (d)'s prior.
  With one run per arm that is "can't tell". Section 13 of this file proposes the wording.
- **Forward-looking**: S1b.0's ranking (one lab run an arm), 2.9's training-time leave-one-out,
  and the storage rule's tolerances inherit the problem. Sections 6 and 7 give their protocol.

## 5. The statistics

### 5.1 What goes wrong today

Simulated with the measured variances (`calibrate.py`, table 1): one candidate run against one
reference run, read with the evaluation SE alone.

| Metric | σ_T used | False PASS at z ≥ 1.96 (nominal 2.5%) | at z ≥ 2.5 (nominal 0.62%) |
| --- | ---: | ---: | ---: |
| LBR6-wide-T, 3,000 deals | 13 (point) | 16.3% | 10.5% |
| LBR6-wide-T | 30 (high) | 31.7% | 27.2% |
| BR6 | 0.81 | 5.4% | 2.0% |
| BR6 | 2.5 (high) | 20.0% | 14.0% |
| LBR6 fcpa6 | 1 | 6.3% | 2.6% |
| Arena among five | 0.21 (point) | 5.6% | 2.1% |
| Arena among five | 1 (high) | 29.3% | 24.3% |

With the bank's values (E1; computed as the table's model does: normal scores, the naive SE
√2 times a run's evaluation sd):

| Metric | σ_T used | False PASS at z ≥ 1.96 | at z ≥ 2.5 |
| --- | ---: | ---: | ---: |
| LBR6-wide-T, 3,000 deals | 7.0 (point) | 7.7% | 3.4% |
| LBR6-wide-T | 18 (upper 95%) | 22.8% | 17.0% |
| BR6 | 0 (point) | 2.5% | 0.62% |
| BR6 | 1.65 (upper) | 12.6% | 7.2% |
| LBR6 fcpa6 | 1.0 (point) | 6.6% | 2.7% |
| LBR6 fcpa6 | 3.0 (upper) | 22.6% | 16.8% |
| Arena among five | 0 (point) | 2.5% | 0.62% |
| Arena among five | 0.69 (upper) | 15.8% | 10.1% |
| Tables, mean of seven (rows' covariance) | 0.76 (point) | 3.5% | 1.1% |
| Tables, mean of seven | 5.25 (upper) | 26.2% | 20.8% |

### 5.2 The model

score of run k of arm a = μ_a + T_ak + E_ak + D, where:

- **μ_a** is the configuration's mean.
- **T_ak** ~ (0, σ_T²) is the training effect.
- **E_ak** is the run's own evaluation error, with sd σ_E at the stated evaluation size.
- **D** is the part shared by every file read on the same deals. It cancels in every contrast,
  so all runs of a comparison are read on the same deals.

The review's four components, kept apart:

| Component | In the model | How it is estimated |
| --- | --- | --- |
| Within-run evaluation variance | Var(E_ak) | Per-deal rows (or the reported SE) of each run |
| Between-run training variance | σ_T² | The spread of run scores net of the evaluation part (method of moments, section 3; never counted twice) |
| Covariance from paired evaluation | D, and the covariance of E across runs on the same deals | Per-deal rows; it cancels in a contrast read on shared deals |
| Covariance from matched training seeds | Would be a correlation of T across arms | Measured on Leduc: none worth using (section 5.4), so it is taken as 0 |

With the same evaluation size for every run, the review's Var(arm mean) = σ_T²/n + Σ Var(E)/n²
is σ_T²/n + σ_E²/n, and the difference of arm means has variance (σ_T² + σ_E²)(1/m + 1/n) for m
candidate and n reference runs. More deals shrink σ_E but never σ_T. On LBR6-wide-T at 3,000 deals training is
three quarters of a run's variance, so the next unit of effort buys more as a run than as
deals (section 7.3).

### 5.3 Choosing the method

All candidates were simulated on our variances: equal arms, unequal variances, heavy tails.

| Method | Degrees of freedom | Verdict |
| --- | --- | --- |
| Single run each, evaluation SE (today) | n/a | Rejected: false PASS 10 to 30% where σ_T > σ_E (5.1) |
| Paired-seed differences, t on m - 1 df | 2 with 3 pairs | Rejected: today's streams give no pairing (Leduc -0.02; section 5.4), so it only loses df. Calibrated (2.5%) but the weakest |
| Welch t on run means | about 2 to 6 with 3 runs | Calibrated, slightly conservative (2.2 to 2.3%), low power. Kept as the guard (below) |
| t interval on the candidate's own spread | 1 or 2 | Useless, as Fred said: t(0.975, 2) = 4.30 |
| DerSimonian-Laird random effects, z interval | treated as infinite | Rejected: too narrow with few runs (literature, section 10). Not needed: with equal evaluation sizes the random-effects estimate is the pooled one |
| **Pooled two-sample t, candidate runs against the bank** | m + n - 2 | **Chosen.** One-way random-effects model with σ_T pooled over both arms and the evaluation error inside each run's score. Calibrated: 2.43 to 2.59% at nominal 2.5%, 0.59 to 0.67% at 0.62%, across every metric and σ_T tried. With m = 1 it is the prediction test "is this run outside the bank's spread?", with n - 1 df |

When evaluation sizes differ between runs, the same model is fitted with each run's own E
variance: the moment or REML estimate of σ_T and Satterthwaite degrees of freedom. With equal
sizes this reduces to the pooled t.

**Pooling across arms, and its guard** (`calibrate.py`, tables 5 and 6). Pooling assumes the
candidate configuration trains with about the bank's σ_T. A bigger tree trained less per
information set could be noisier.

| Case (3 candidate runs, bank of 5, nominal 2.5%) | Pooled t | Welch t |
| --- | ---: | ---: |
| Equal σ_T | 2.44% | 2.24% |
| Candidate σ_T twice the bank's | **4.70%** | 2.96% |
| Candidate σ_T half the bank's | 1.81% | 2.04% |
| Training effects heavy-tailed (t, 3 df), same sd | 2.27% | 1.99% |

**Proposed guard**:

- From the look with 3 candidate runs on, if the candidate runs' sd is over 1.5 times the
  bank's, Welch decides that look.
- At the look with one run, the candidate's variance is allowed up to 1.5² times the bank's.
- Through the whole three-look procedure, this cuts the false PASS for a doubled σ_T from 7.0%
  to 5.3%. With equal variances it costs nothing: PASS at the margin rises from 34.5% to
  39.0%, since look 1 rarely passes and its share of α goes to looks 3 and 5.
- The residual risk is reported with every case-B result: the candidate's run sd against the
  bank's.

### 5.4 Matched seeds

- **Today's streams decorrelate.** One thread is deterministic per seed. But the crate draws
  chance and the opponents' sampled actions from one stream in traversal order. A change that
  alters one sampled action changes how many numbers the rest of the run draws, and every later
  draw moves.
- **Measured on Leduc** (#148's log, 200 seeds, 4M iterations, one thread): the correlation of
  exploitability between same-seed runs is -0.018 (no pruning against importance-weighted),
  -0.017 (none against plain) and +0.124 (plain against importance-weighted). The paired SEs
  #148 quotes are in effect unpaired.
- **Keyed streams** (each draw a hash of seed, iteration, traverser and the history): the
  Leduc test of `declared.md` D1, `engine/crates/cfr/examples/crn.rs`, 100 seeds, 1M
  iterations (`runs/s0/evaluation/crn_leduc.log`, 1,000 runs):

  | Streams | Variant | Correlation with `base`, same seed (95%) |
  | --- | --- | --- |
  | Sequential | `rmplus` | +0.02 (-0.18 to 0.21) |
  | Sequential | `linear` | +0.04 (-0.15 to 0.24) |
  | Sequential | `linavg` (same draws, output only) | +0.20 (0.01 to 0.38) |
  | Sequential | `base` on another seed | +0.10 (-0.09 to 0.29) |
  | Keyed | `rmplus` | +0.17 (-0.03 to 0.35) |
  | Keyed | `linear` | -0.02 (-0.21 to 0.18) |
  | Keyed | `linavg` (same draws, output only) | +0.27 (0.08 to 0.44) |
  | Keyed | `base` on another seed | +0.05 (-0.15 to 0.24) |

  - Under the rule declared before the run (keyed r ≤ 0.2 on both `rmplus` and `linear`),
    **matched seeds are dropped**: runs of different configurations are treated as
    independent, and keyed streams are not built for the six-max trainer.
  - Keyed streams don't change accuracy: `base` exploitability 2.202e-2 (sd 1.66e-3) keyed
    against 2.172e-2 (sd 1.76e-3) sequential, Welch z 1.24.
  - The surprise is `linavg`. Its regrets and draws are identical to `base` on the same seed,
    and only the averaging weights differ. Yet the two exploitabilities correlate at 0.20 to
    0.27, where the declaration guessed "high". The run-to-run spread of the average strategy's
    exploitability depends on how the iterates are weighted, not mainly on the sampled path. So
    even perfectly synchronized streams would leave little pairing for any change that touches
    the average. Pairing is weak at the source, not only through the streams.

- **On 4 threads** pairing is impossible either way: the races are not seeded.

### 5.5 What the bank's estimate is worth

The pooled t takes the bank's degrees of freedom. With n bank runs and m candidate runs it has
m + n - 2. A 95% interval on σ_T² from K runs spans a factor of:

- about 1,000 at K = 3 (where we were before E1);
- 13 at K = 5;
- 5.7 at K = 8;
- 3.5 at K = 12.

So the bank's first five runs (K = 8 with I, A and D) are where the information is. E1 has
K = 9 on LBR6-wide-T and BR6, 8 on LBR6 fcpa6, 6 on the fresh wide-T deals and 5 contrasts on
the arena and the tables.

## 6. Decisions: PASS, FAIL, INCONCLUSIVE

For every case-B comparison, written in its pre-registration before any candidate run:

1. **The primary metric and its margin δ**: the smallest gain worth paying for, in bb/100, with
   its reason. Proposed defaults below; Kevin sets them.
2. **The safety metrics and their non-inferiority margins ν**: how much worse the candidate may
   be on each and still pass.
3. **α** (one-sided, overall across the looks) and the looks.

| Outcome | Rule (Δ = candidate minus bank, the pooled t's bounds) |
| --- | --- |
| **PASS** | At some look, Δ's lower one-sided bound (at the look's calibrated level) is above 0 on the primary metric, **and** on every safety metric Δ's lower 1 - α bound is above -ν |
| **FAIL** | At some look, the primary metric's upper bound is under δ (a gain worth paying for is ruled out: 95% bound at looks 1 and 3, 80% at the last), **or** a safety metric's upper 1 - α bound is under -ν (credibly worse by more than its margin) |
| **INCONCLUSIVE** | Neither by the last look. The reference stays; the comparison may be redesigned (a new pre-registration, never more runs on the old one) |

- **Multiplicity across metrics.**
  - PASS needs every condition, an intersection-union test: no adjustment is needed for the
    false PASS.
  - FAIL on any safety metric adds false FAILs across metrics. As in section 2.2, one
    family-wise false-FAIL rate is shared. Proposed: 20% over every safety metric and look,
    each NI bound at its share, 1 - 0.8^(1/k).
- **Many candidates against one bank** (S1b.0): one-sided p values against a common
  reference are positively correlated. Benjamini-Hochberg at q = 0.10 (2.3) stays valid under
  that dependence (PRDS). The bank is never re-drawn to favour a candidate.
- **Interim looks.** The looks are fixed in advance (1, 3, 5 candidate runs). One level a look
  is calibrated by simulation so the overall false PASS is α. Under the null the pooled t
  doesn't depend on the variances, so one calibration serves every metric: 0.0107 a look for
  α = 0.025 with a bank of 5 (0.0153 with the guard).
  - **Beside A2** (group-sequential reading, adopted by Kevin on 3 Dec 2026: rule 1 in
    `README.md`, `runs/sequential/README.md`). A2's looks are over evaluation deals in a gate
    comparing fixed files (case A). These looks are over training runs (case B).
  - They are not stacked uncorrected. In a case-B comparison each run is read on a fixed
    number of deals, set in the pre-registration, with no early stop over deals; early stopping
    happens only across runs, at the levels calibrated here.
  - The levels assume exactly that: `calibrate.py` gives each run's evaluation error a fixed sd.
    Recomputed with its own functions after A2's adoption, they stand: 0.0107 a look, 0.0154
    with the guard (`runs/sequential/compat.md`, part 1).
  - Read with A2's looks inside the candidate runs, the same procedure no longer holds its
    level: on the blueprint arena its false PASS rose from 2.5% to 2.55 to 2.76% on the same
    draws (`compat.md`, part 2). So anyone who later wants both at once calibrates the
    combined error rate by simulation first, in the pre-registration.
  - A2's z bars apply only to case-A gates. The case-A gates that a case-B PASS leads to ("No
    winner's curse", below) are separate gates on fixed files and may use them.
- **No winner's curse.** A configuration that PASSes is quoted at its full-gate figure on the
  file it produced (case A), never at the screen's estimate.
- **The repeat** in case B is the training replication itself. The bank's and candidates' runs
  are read on one fixed set of evaluation deals for pairing. A PASS is re-read on fresh deals
  for all runs (evaluation only, cheap) and must PASS again.

**Proposed margins** (each with its reason; Kevin decides):

| Metric | δ (primary) or ν (safety) | Reason, from our data or rules |
| --- | --- | --- |
| Arena among blueprints (equilibrium board) | δ 1 bb/100; ν 2 | Section 3's blueprint arena is sized for 1; the no-worse bar's -2.0 (rule 1) |
| BR6 (safety, same menu only) | ν 4.2 bb/100 | The tolerance pre-registered for the layout (D within ±4.2 of I and A); the snapshot mean's +39 is ten times it |
| LBR6 fcpa6 (safety) | ν 5 bb/100 | The free check's C minus I +5.0 was read as a material loss (it stopped the first plan) |
| LBR6-wide-T (safety at lab scale; primary only for off-menu fixes) | ν 20 bb/100 (provisional) | Kevin's example Te of +20 (2.2), pending the pilot. 6% of the reference's +330 |
| Training tables (pooled) | δ 2 bb/100 | The safeguards' 2 bb/100 line; S1b's table condition is sized for 2 |

## 7. Tiers, power and cost

### 7.1 Runs needed for 80% power (pooled t, m = n; `calibrate.py`, table 3)

With the lab bank's σ_T (E1; `bank/analysis.txt`): its point estimate, then the upper end of
its 95% interval. The earlier counts, from I, A and D alone, put LBR6-wide-T at 10 runs an arm
(σ_T 13); they are replaced.

| Metric | σ_T | δ | one-sided α 0.05 | 0.025 | 0.0062 |
| --- | ---: | ---: | ---: | ---: | ---: |
| LBR6-wide-T, 3,000 deals | 7.0 (point) | 20 | 5 | **6** | 8 |
| LBR6-wide-T, 3,000 deals | 7.0 | 33 (10% of +330) | 3 | 3 | 5 |
| LBR6-wide-T, 3,000 deals | 18 (upper) | 20 | 13 | 16 | 23 |
| LBR6-wide-T, 6,000 deals (post hoc) | 7.0 | 20 | 4 | **5** | 6 |
| LBR6-wide-T, 6,000 deals | 18 | 20 | 12 | 15 | 22 |
| BR6 | 0 (point) | 4.2 | 3 | 3 | 4 |
| BR6 | 1.65 (upper) | 4.2 | 4 | 5 | 7 |
| LBR6 fcpa6, 40,000 deals | 1.0 (point) | 5 | 3 | 4 | 5 |
| LBR6 fcpa6 | 3.0 (upper) | 5 | 7 | 8 | 12 |
| Arena, 400,000 deals | 0 (point) | 1 | 4 | 4 | 6 |
| Arena | 0.69 (upper) | 1 | 9 | 12 | 16 |
| Tables, mean of seven (post hoc, rows' covariance) | 0.76 (point) | 5 (illustrative) | 3 | 4 | 6 |
| Tables, mean of seven | 5.25 (upper) | 5 | 16 | 21 | 30 |

The tables have no margin fixed yet; 5 bb/100 is an illustration (at 3, 8 runs an arm at the
point estimate).

**Comparisons without pruning** (S1b.0's included) use E1b's bank and its counts, proposed:
`experiments.md`, "S0: E1b, the no-pruning lab bank, results (6 Dec 2026)". At α 0.025, at
σ_T's point estimate and its upper end:
- LBR6-wide-T, 6,000 deals: 3 and 10 runs an arm at 20 bb/100;
- LBR6-wide-T, 3,000 deals: 6 and 30;
- BR6: 3 at 4.2;
- LBR6 fcpa6: 3 at 5;
- the arena: 4 and 7 at 1;
- the tables' mean: 4 and 23 at 5.

**Decided (Kevin, 7 Dec 2026)**: when S1b.0 compares two trainings, 3 runs an arm, read on
LBR6-wide-T at 6,000 deals (E1b's count at σ_T's point estimate); Te 20 for its LBR6-wide-T
guard (`runs/s1b/b_lab/pf/NEXT.md`).

### 7.2 The three-look procedure (looks at 1, 3, 5 candidate runs; a bank of 5; α 0.025)

`calibrate.py`, table 4, with the bank's σ_T (point; the upper end in brackets for the true
effect at the margin):

| Metric | True Δ | PASS | FAIL | INCONCLUSIVE | Mean candidate runs |
| --- | ---: | ---: | ---: | ---: | ---: |
| LBR6-wide-T (σ_T 7.0, δ 20) | 0 | 2.1% | 97.0% | 0.9% | 2.5 |
| | +20 | 63.6% (22.4% at σ_T 18) | 17.9% | 18.5% (55.7%) | 3.6 |
| | +40 | 99.7% | 0.1% | 0.2% | 2.0 |
| BR6 (0, δ 4.2) | 0 | 1.2% | 98.8% | 0% | 1.3 |
| | +4.2 | 95.2% (67.9% at 1.65) | 4.6% | 0.1% (15.2%) | 2.1 |
| LBR6 fcpa6 (1.0, δ 5) | 0 | 1.5% | 98.5% | 0% | 1.5 |
| | +5 | 91.9% (44.3% at 3.0) | 7.1% | 0.9% (35.1%) | 2.5 |
| Arena (0, δ 1) | 0 | 1.7% | 98.2% | 0.1% | 2.0 |
| | +1 | 81.4% (31.1% at 0.69) | 12.7% | 5.9% (47.1%) | 3.0 |

So (proposed for Kevin):

- **On BR6, LBR6 fcpa6 and the arena**, the review's 1, then 3, then 5 is right at the point
  estimates: a clear effect or a clear null stops after 1 to 3 runs on average. At the upper
  ends of their intervals, five runs leave 15% to 47% of true effects at the margin
  INCONCLUSIVE; the bank can't yet rule that out.
- **On LBR6-wide-T at a 20 bb/100 margin**, 80% power needs 6 runs an arm at 3,000 deals. By the
  rule fixed before E1 ran (at most 5), it **stays a safety metric (non-inferiority) at lab scale**,
  not a primary one. Reading 6,000 deals a run instead (both of the bank's deal sets, 0.11 h more a
  run) brings it to 5. E2 adds that its level rises with training (section 8), so it compares
  files at equal budgets only. **Manager decision, 3 Dec 2026, under Kevin's guidance** (Kevin can
  overturn it):
  - plans pre-registered from now on read LBR6-wide-T on 6,000 deals a run;
  - they keep the 20 bb/100 margin, the stricter of the two options, so the margin does not
    move to 33;
  - the decision is post hoc to E1, and E1's verdict at 3,000 deals ("no, narrowly") stands
    as written.
- **The tier counts** are set per metric from 7.1, the largest of the metrics a comparison
  judges, at the point estimates; the upper ends say how wrong they can be with this bank.

### 7.3 Deals or runs

For a run, the variance is σ_T² + s²/N and the cost c_train + c_eval N. The cheapest variance
per hour takes N* = sqrt(c_train s² / (c_eval σ_T²)) evaluation deals. On LBR6-wide-T at lab
scale, with the bank's measured costs:

- c_train = 0.85 h (64M, dense layout, 4 threads, with the stops at 16M and 32M);
- c_eval = 0.11 h per 3,000 deals;
- s² = 7.42² x 3,000;
- σ_T = 7.0.

That gives N* of about **8,800 deals** (3,400 at σ_T 18; more as σ_T falls). 3,000 is below
the optimum: up to about 9,000, add deals before runs. (Before E1, with σ_T 13 and the free
check's costs, this read 2,000 to 2,700.)

### 7.4 Cheaper tiers

The review's provisional stages, as proposed here (counts from 7.1 and 7.2 once the bank has
measured σ_T):

| Review's stage | Here |
| --- | --- |
| 0: a bank of about 5 references | E1: six new lab runs plus I, A and D's stored readings (section 8) |
| 1: one seed, cheap evaluation, no promotion on it | Look 1: one candidate run on the bank's deals. It may FAIL (early rejection), and PASS only past the calibrated level, which a single run rarely reaches; nothing is promoted on a screen |
| 2: three seeds | Look 3 |
| 3: five or more seeds, fresh evaluation data, independent exploiters | Look 5 (more where 7.1 asks it: LBR6-wide-T at δ 20 needs 6 at 3,000 deals, 5 at 6,000), then the re-read on fresh deals and the held-out tables (section 8, "Reusing the bank") |
| 4: promote only on the revised criteria | A case-B PASS selects a configuration. The file it produces is then promoted, or not, by the case-A gates (section 6, "No winner's curse") |

- **Shared-checkpoint branching** (two variants continued from one checkpoint, or read from
  one run's snapshots): never counted as independent runs.
  - The free check's `var-*` schedules, all from one dense run, pair 1.5 to 2 times tighter
    on LBR6 fcpa6 than separate runs do (SE 1.2 to 1.7 against 2.5).
  - Branches are valid for one thing: a change that acts only after the branch point. An
    *output-only* change (how the average is formed, how a file is compressed or
    serialized) on one trajectory is exactly that, and is then nearly a case-A comparison.
    The interaction with the trajectory needs a second trajectory to check.
  - Everything else needs separate trainings.
- **Short budgets** (fewer iterations): σ_T is likely larger and effects may change with the
  budget (a bigger tree is further from converged at equal compute, ROADMAP 4.2 (c)(ii)).
  - A short-budget screen may FAIL only gross losses, never PASS a configuration for a longer
    run.
  - E2 (done, from the bank's 16M and 32M checkpoints): σ_T reads 0 at both on LBR6-wide-T
    and LBR6 fcpa6 (six runs), so no budget law is measured. LBR6-wide-T's level rises with
    the budget (+14.6 ± 4.9 bb/100 from 16M to 64M, all six runs, post hoc), so a short-budget
    screen on it favours less trained files: one more reason it may never PASS.
- **AIVAT**: cuts evaluation variance only (the arena's per-run σ_E from 0.29 to 0.20 here).
  - It never touches σ_T.
  - Per `CLAUDE.md`, gates may decide on it only for blueprint agents in the configurations
    its validation covered, with the plain figure beside it.
  - In the bank: the arena's runs are scored both ways, AIVAT deciding only where covered.
- **Early rejection**: look 1's FAIL. A candidate whose single run is far below the bank
  stops there (BR6, LBR6 fcpa6, the arena: 1.0 to 1.1 runs on average at Δ = -δ/2). Its
  false-FAIL share at Δ = δ is inside the table's FAIL column (5 to 8% on those metrics).

## 8. The reference bank

**What it is**: n trainings of the reference configuration, distinct training seeds, each read
on every metric of the comparisons it serves, on one fixed set of evaluation deals. Its runs
supply the reference arm's mean and the pooled σ_T.

**Cost, both ways.**

| Scale | One member | Five members | Basis |
| --- | --- | --- | --- |
| **Lab** (`six-lean`, k10, 100bb, 64M, the cloud trainer's settings scaled by 1/16, dense, 4 threads) | 1.4 to 2.0 container-hours, $0 (E1 measured 1.75: training 0.85, BR6 0.52, two wide-T deal sets 0.22, the rest 0.16) | 7 to 10 container-hours, $0 (E1: six members in 10.4 h) | Training 0.70 h (D: 25,240 iterations a second, 2,538 s); BR6 0.4 to 0.9 h (1,429 s on D, 2,790 to 3,270 s on I and A); LBR6-wide-T 3,000 deals 436 to 889 s; LBR6 fcpa6 2 x 20,000 deals about 100 s; the arena 400,000 deals about 3 min; seven tables about 5 min (`free_check/steps.jsonl`). Peak memory 3.1 GB |
| **Mark 3's spec** (`six-lean`, k200, 1,024M) | about $4: training about 64 core-hours ($1.50 plus a $0.60 boot), evaluation about $2 | about $20 | ROADMAP 2.5's measured bases; BR6 618 s a seat on 64 cores |
| **S1b's scale** (the repaired tree, 10 to 15 times `six-lean`'s information sets) | $22 to $145 for training, central $56 (ROADMAP 4.3), plus about $5 of evaluation | about $300 central ($135 to $750) | Over the $100 |

**Recommendation.**

1. **Build the lab bank now** (E1, $0, pre-registered in `experiments.md`): five new runs plus
   I, A and D, so K = 8. **Done** (3 Dec 2026): six new runs (R and B1 to B5) with I, A and D's
   stored readings, K = 9 (section 3.1).
   - Its readings are kept with their per-deal rows (`runs/s0/evaluation/bank/results/`); a
     candidate read on the same deals and settings is tested against them.
   - Its strategy files (six of 321 MB at 64M, plus the 16M and 32M files) are in E1's container
     only. A re-read on fresh deals or a new metric needs them, or a new bank (four-thread training
     doesn't repeat bit for bit). **Manager decision, 3 Dec 2026, under Kevin's guidance** (Kevin
     can overturn it): they are not kept. A new bank of the same configuration costs $0, about 10
     container-hours, and would hold new runs of the configuration, not these files. Its inputs:
     - the specs, `runs/s0/evaluation/bank/specs/` (R and B1 to B5);
     - the binaries' sha256 and k10's build log, in its `results/`;
     - the driver, `run.sh`.
   - Its runs train with pruning at -3M, the cloud trainer's settings when it started. Kevin chose
     no pruning for S1b (3 Dec 2026, ROADMAP section 13 item 30). At 64M on the lab, -3M prunes
     about 1.7% of nodes (`runs/phase8b/cfr_pruning/AUDIT.md`): not identical, so by the rules below
     a no-pruning configuration is a different one. The bank serves comparisons that keep pruning at
     -3M. For a no-pruning plan its σ_T is a stated assumption, never data in the test. **Manager
     decision, 3 Dec 2026, under Kevin's guidance** (Kevin can overturn it): the no-pruning bank
     was built separately, as E1b (`experiments.md`, "S0: E1b, the no-pruning lab bank", results
     6 Dec 2026), and this bank stays the one for comparisons that keep pruning.
2. **Test whether lab-scale noise predicts full scale**, in two steps:
   - **$0, E2 (done)**: σ_T at 16M, 32M and 64M from the bank's own checkpoints (R and B1 to
     B5, `experiments.md`, "S0: E2"). It was to show whether σ_T falls with the budget roughly
     as 1/sqrt(iterations per information set). It can't: σ_T reads 0 at 16M and 32M on
     LBR6-wide-T and fcpa6, and at 64M too on fcpa6 (4.4 on wide-T), so the slope has at most
     one point. The training sd is below what six runs separate from evaluation error at every
     budget, and the lab figure can't be scaled by a measured budget law.
   - E2, post hoc: LBR6-wide-T's level rises with training, +14.6 ± 4.9 bb/100 from 16M to 64M
     (z +2.99, all six runs), while fcpa6 doesn't move (+0.9 ± 1.2). It is Phase 5's "LBR
     rises as the strategy converges" (section 3's robust row; Johanson et al. 2011) in
     six-max. So wide-T is not a measure of training progress: files at different budgets
     can't be compared on it.
   - There is an argument it transfers: the lab spec has **0.85 iterations per information
     set** (64M over 75.5M), and Mark 3 has **0.74** (1,024M over 1,385M). The depth of
     training per information set is about the same (hypothesis).
   - **Paid, E4, only if Kevin wants a full-scale case-B decision**: two replicate trainings of
     Mark 3's spec on new seeds (Mark 3 itself is the third), each read on LBR6-wide-T, BR6,
     LBR6 fcpa6 and the arena at lab-bank sizes. About $8 to $10.
   - The lab predicts full scale if the full-scale σ_T on each metric falls inside the lab
     bank's 95% interval (unscaled: E2 measured no budget law, so equal depth per information
     set is the stated assumption), and if the effects already measured at both scales (none
     yet) agree in sign.
3. **At S1b's scale there is no bank.** A case-B question there is answered at lab scale, with
   a stated transfer factor (2.10), or not at all. A paid S1b run is judged as a file (case A).

**What invalidates a bank** (each member records the commit, the spec's hash, the trainer's
settings, the evaluators' versions and settings, and the seeds; a comparison may use the bank
only if all of them match its reference arm):

- the spec: game, players, stack, menu, limp rule, abstraction and its bucket tables, rake;
- the training settings: iterations, linear weighting, the regret floor, pruning, averaging,
  the number of threads, the trainer's code. Any change not proved identical bit for bit on
  one thread invalidates it; a proved one (as the dense layout) does not;
- the evaluators: LBR6's settings and grid, BR6's iterations and hands, the arena's field,
  the tables' bots, `compare.py`'s pooling, and their code;
- the evaluation seeds (a re-read on fresh deals is a new reading of the same runs, not a new
  bank);
- the budget (a bank at 64M says nothing at 128M; on LBR6-wide-T the level itself moves with
  the budget, E2).

A bank's σ_T may inform a *related* configuration's plan as a stated assumption, never as data
in its test.

**Reusing the bank without tuning on it** (the review's item 3). The bank's evaluation deals are
read again and again, by every candidate. Choosing among many candidates on them can fit their
luck. So:

- the bank's fixed deals screen; they never confirm. A candidate chosen on them is re-read, with
  the bank, on fresh deals (a new seed from the allocation) and must PASS again there;
- the final stage adds opponents the screen didn't use: the held-out tables (never tuned on,
  `CLAUDE.md`) and BR6 where the menus match;
- each pre-registration counts the comparisons already made on the bank's deals, and the
  multiplicity correction (section 6) covers them.

## 9. Applying it to the decisions in front of us

- **S1b.0** (ROADMAP 4.2): each lab candidate is trained in the three-look procedure against
  the lab bank, on the training tables and LBR6-wide-T plus BR6 and LBR6 fcpa6 as safety
  metrics. The survivors' p values are read with Benjamini-Hochberg as planned. The candidate
  trees differ from R0's, so each candidate's runs are its own arm, and the guard applies.
- **Leave-one-out of training-time components** (2.9): the same, the full combination as the
  reference.
- **The storage rule** (section 13, item 3), for changes not proved identical: BR6 and
  LBR6-wide-T read in the three-look procedure against the bank with their ν, instead of one
  reference run.
- **Fixed-file promotions** (S1b's gates, search): unchanged. Case A, 2.5 SE, repeat on fresh
  seeds; from 3 Dec 2026 at A2's looks over deals where the pre-registration fixes them (rule 1),
  never inside a case-B comparison (section 6).

## 10. Literature, checked

Checked on 3 Dec 2026 by a helper session against the papers (full report with quotes and
links: `runs/s0/evaluation/literature.md`). [T] training variance, [E] evaluation variance,
[G] general statistics.

**The review's citation.** "Gibson et al. 2012 (NIPS), five runs" holds in substance: Gibson,
Burch, Lanctot and Szafron, "Efficient Monte Carlo Counterfactual Regret Minimization in Games
with Many Player Actions", NIPS 2012, average every MCCFR point "over five runs with different
random seeds", with 95% confidence bars [T]. Two corrections:
- The NIPS paper has four authors, without Bowling. The five-author list belongs to the AAAI
  2012 paper ("Generalized Sampling and Variance in CFR"), which also uses five runs.
- Neither paper reports a between-run sd or says why five. The "variance" in the AAAI title is
  the estimator's variance inside a run.

**Training variance in MCCFR and poker** [T]:

| Source | Runs |
| --- | --- |
| VR-MCCFR (Schmid et al., AAAI 2019) | 100 (Leduc) |
| Davis, Schmid and Bowling (ICML 2020) | 20 |
| DCFR (Brown and Sandholm, AAAI 2019) | 100 (a HUNL subgame) |
| Libratus (2018), DeepStack (2017), Pluribus (2019) | One training each: they report evaluation variance only (AIVAT for DeepStack and Pluribus) |

The replicated papers use small games and exact exploitability. Our question, replication at
a scale where every run costs hours, has no precedent in the poker literature we found.

**Training variance in ML** [T]:
- **Henderson et al.** (AAAI 2018): two groups of 5 seeds of one algorithm differ "significantly"
  (t = -9.09, p = 0.0016).
- **Colas, Sigaud and Oudeyer** (arXiv 2018, 2019): prefer Welch's t to the bootstrap; t tests
  with fewer than 5 seeds "usually" give high false positives.
- **Agarwal et al.** (NeurIPS 2021): 3 to 5 runs are too few for bootstrap intervals (20 to 30
  a task). Their remedies pool runs across many tasks.
- **Patterson et al.** (JMLR 2024): "in almost all cases 5 runs is insufficient to make strong
  claims". They recommend pairing.
- **Bouthillier et al.** (MLSys 2021): randomize every source of variance; judge on the
  probability that one run outperforms another.

**Evaluation variance** [E]:
- **AIVAT** (Burch, Schmid, Moravčík, Morrill and Bowling, AAAI 2018): provably unbiased; 85%
  less sd on DeepStack's match. Validated in the paper on heads-up games only.
- **Common random numbers** (Glasserman and Yao 1992; L'Ecuyer et al. 2002): synchronize one
  stream per source of randomness. They warn that CRN can fail where the response isn't
  monotone in the inputs.

**General** [G]:
- **Random effects with few studies**: DerSimonian-Laird's intervals can be far too narrow (error
  rates over 30% at a nominal 5%, IntHout et al. 2014). The t-based Hartung-Knapp-Sidik-Jonkman
  method at most doubles them, and needs care with very unequal precisions (Röver et al. 2015).
- **Non-inferiority**: Schuirmann's two one-sided tests (1987); margins fixed in advance (FDA 2016
  guidance, ICH E9).
- **Group-sequential boundaries**: Pocock 1977, O'Brien and Fleming 1979, Lan and DeMets 1983.
- **Multiple tests**: Benjamini-Hochberg 1995, Holm 1979. BH's validity under positive dependence
  (Benjamini and Yekutieli 2001) is from memory, not checked here.

**Where we part from the literature, and why.**
- Colas's and Patterson's warnings are about a candidate arm's variance estimated from its own
  3 to 5 heavy-tailed runs. Our design borrows the variance from the bank (more degrees of
  freedom) and assumes near-normal run scores. The simulation holds its error rate with
  training effects t-distributed on 3 df (2.27% at 2.5%).
- What our 3 runs can't show is a skewed or two-mode distribution of run scores. The bank (8
  runs) is the first look at it, and its pre-registration reports the scores one by one.
- Patterson's pairing advice fails for MCCFR: same-seed runs don't stay paired (5.4), which is
  the non-monotone case Glasserman and Yao warn about.

## 11. Next experiments, ranked by information per dollar

| Rank | Experiment | Cost | What it buys |
| --- | --- | --- | --- |
| 1 | **E1, the lab bank** (**done**, section 3.1): five more trainings of the lab reference (new seeds), every metric including the training tables, on the free check's evaluation deals; amended before any run: a sixth, R, replaces I (whose file is gone) as the arena's and tables' reference (`experiments.md`) | $0, 7 to 10 container-hours (took 10.4) | σ_T per metric with 8 df on wide-T and BR6 (before: 2 or 1, or none for the tables); every case-B count in section 7 comes from it |
| 2 | **E2, σ_T against the budget** (**done**, section 8): the bank's 16M and 32M checkpoints read on LBR6-wide-T and fcpa6 | $0, about 3 more container-hours of evaluation (took 1.6) | Whether σ_T falls with training depth. It reads 0 at 16M and 32M, so no slope; post hoc, wide-T's level rises with training |
| 3 | **E3, the heads-up bucket re-check**: two more trainings each of 100bb standard-k50 and standard-k200, head to head | $0, about 5 container-hours | Whether "200 buckets beat 50 in play" holds as a configuration claim (it decided Phase 6's buckets); heads-up arena σ_T |
| 4 | **E4, the transfer check at Mark 3's scale**: two replicate trainings of Mark 3's spec | about $8 to $10 (paid, Kevin) | Full-scale σ_T against the lab's |

Dropped: keyed random streams in the six-max trainer (they would only pay if same-seed runs
stayed paired, and on Leduc they don't; section 5.4, `declared.md` D1).

## 12. The reporting template

Every important algorithm comparison (case B) reports the review's item 11 list, in this order;
a case-A result reports the same with one run an arm and no training part. Items 1 to 13 are
the review's; 14 to 18 are ours.

1. **Independent reference runs**: their number, and the bank used (its tags).
2. **Independent candidate runs**: their number, and at which look the comparison stopped.
3. **Training seeds** of every run, both arms.
4. **Each blueprint's score** on each metric, run by run, with its evaluation SE.
5. **Mean and median** of each arm, per metric.
6. **Within-run evaluation uncertainty**: the evaluation sd a run, from the per-deal rows (or
   the reported SEs where no rows are kept), and how the runs' shared deals were accounted for.
7. **Between-run training variance**: σ_T, pooled over the bank and the candidate's runs, with
   its 95% interval, and the candidate's run sd against the bank's (the guard).
8. **Combined uncertainty**: the SE of the difference of arm means, with its degrees of
   freedom, split into its training and evaluation parts.
9. **Effect size**: candidate minus reference, in bb/100, and as a share of the margin.
10. **CI**: the one-sided bounds the rule uses (at the look's calibrated level), and the
    two-sided 95% interval beside them.
11. **Practical significance**: the margin δ (or ν for a safety metric), fixed before the data,
    and where the interval sits against it.
12. **Compute cost**: container-hours and dollars, training and evaluation apart.
13. **PASS, FAIL or INCONCLUSIVE**, by the pre-registered rule, with the false PASS and false
    FAIL rates the rule was calibrated for.
14. **Pre-registration**: the commit and date, written before the data; any deviation, with
    its reason.
15. **Arms and evaluation**: each arm's spec hash, training settings, budget and threads; each
    metric's settings, deals, seeds and evaluator versions. For AIVAT, its estimator's sha256
    and the plain figure beside it.
16. **Checks**: the re-read on fresh deals; multiplicity (how many metrics, candidates and
    looks, and the correction used); the power the run counts had (the effect they would have
    seen 80% of the time).
17. **What it does not show**: transfer to full scale, opponents not met, sizes not tested.
    LBR6-wide-T stays an approximate exploitation measure: never the exact six-player
    exploitability, nor a full measure of robustness. The same holds for LBR6 and BR6.
18. **Files**: where the raw rows are, and the command that reproduces each figure.

## 13. Changes proposed elsewhere

- ROADMAP 2.11 (new, proposed): the two questions, the bank, the method and the three outcomes,
  pointing here. 2.1's "Repeat" bullet gains "in case B, the repeat is training replication
  (2.11)".
- ROADMAP section 3: a column note that every row is case A except S1b.0, leave-one-out of
  training-time components, and storage changes not proved identical, which follow 2.11.
- ROADMAP 4.2: "Phase 5 found more buckets didn't show in LBR heads-up at 20bb (established)"
  becomes "(one training per arm: can't tell; EVALUATION.md section 4)".
- `experiments.md`: this work's entry (the measurements, D1 and D2) and E1's pre-registration.
