# Pruning audit: is pruning worth keeping? (3 Dec 2026)

Kevin's refocus (relayed by Manager Fred, 3 Dec 2026) set the question: is pruning worth keeping
at all? Three arms: **none**; **plain**, as Pluribus (one coin per traversal, p 0.95, skip the
actions whose regret is below a line C); **importance-weighted (IW)**, plain with the updates of
the unpruned 5% of traversals multiplied by 1 / (1 - p) below the line and under it (cfr's
option, Appendix A). Kevin's provisional bands, on compute saved at matched quality: under 5%,
strongly favour no pruning; 5 to 15%, needs real evidence that the saving is worth the risk; 15 to
30%, worth serious consideration; over 30%, prioritise validating the corrected pruning.

All of it ran in this container at $0. Every figure is **screening** in the terms of
`EVALUATION.md`: single runs, branches of one saved run, Leduc. None is algorithm-level proof.
What was run, and how each reading would be read, was written down first: `audit/declared.md`
(the Leduc experiments), `audit/savings_declared.md` (the savings and the threshold),
`audit/iw30k/README.md` (step 3's run). Raw lines are in `audit/results/branches/` (step 2),
`audit/iw30k/results/` (step 3) and `audit/logs/leduc/` (step 4); the probe code is a record in
`audit/probe/` (not compiled in the repository), and `audit/mapping.py` and
`audit/summarize_tails.py` read the lines.

## Summary

- **Recommendation: no pruning in S1b**, by route A (one paid run, the arm chosen on this free
  evidence). Kevin decides (T29 in `ROADMAP.md`).
- **What pruning saves (step 2).** At Pluribus's line (-3M), in a run trained to its stop rule as
  S1b will be: **about 2% of nodes, 1.5% of CPU** (Mark 3's counters to its 1,024M file; a lab
  branch agrees: 1.7% of nodes), about $1 of S1b's $56. Over a run four times as long (Mark 3's
  calibration to 4,096M, the declared reading): 6.7% of nodes, ceiling 14.6%, about 5 to 12% of
  CPU. No memory saved. In Kevin's bands: under 5% for S1b.
- **The A/B (step 1).** Plain (P) and IW (W) at -300,000 on the lab pruned 95% of traversals,
  about 20 actions an iteration; BR6 W minus P -0.69 ± 1.67 bb/100, within two runs of one spec.
- **The threshold (step 3).** The saving rises steeply with the line (a 64M lab state: 1.7% of
  nodes at -3M, 21% at -300,000, 60% at -30,000), and IW costs nothing measurable over plain. But
  IW at -30,000 (one lab run, a screen) trained 22% faster and gave a file BR6 exploits **4.5 ±
  1.7 bb/100 more than W at matched compute (z 2.6)**: the large savings are not available at
  matched quality on this evidence.
- **Leduc (step 4).** The frozen-policy test confirms that IW's traverser regrets have the
  unpruned expectation exactly (class A); plain's are 1 - p times it below the line. Both keep a
  bias in the average strategy (63 to 79% of the add at sets reached through pruned actions),
  which the probe's mode 3 removes. On 1,000 paired seeds: plain 28 runs above the test's bound,
  IW 0, none 0, confirmed on fresh seeds 1,001 to 1,500 (plain 7 of 500, IW 0, one-sided Fisher p
  0.008); IW costs 4.6% more exploitability than none at 4M. The screen of alternatives (all
  four passed stage 1's drop rule; 1,000 seeds): every variant stays above none. A floor at
  Pluribus's 1.033 times the line cuts plain's failures from 28 to 1 but leaves it 9.1% above
  none; with IW it makes the freezes ten times shorter than none's (3.7% above none) but prunes
  71% fewer actions. p 0.90 (3.1%) and the probe's mode 3 (4.0%) each close a measurable part
  of IW's gap; unconfirmed on fresh seeds.
- **Routes (step 6).** A, one run: $0 extra, recommended. B1, option B (a branch of Mark 3's late
  checkpoint, about $2.20, cap $3): measures savings at scale but would not change the -3M
  decision. C, two full runs: about +$74 central, and one run an arm cannot resolve a difference
  this small.
- **If pruning is kept anyway (step 7):** IW rather than plain, at -3M with the floor at 1.033
  times the line, and only after a $0 override to switch pruning off at resume (valid, not
  possible today) and the monitoring of section 7 are built.

Every figure is screening (`EVALUATION.md`): single runs, branches of one run, and Leduc.

## 1. The A/B, as declared (step 1)

`runs/phase8b/s1a/pruning_ab/RESULT.md` has the readings. P (plain) and W (IW) at -300,000 big
blinds on the lab (`six-lean`, 100bb, k10, 64M iterations, 4 threads); BR6 on both. **Exposure:**
both pruned 95.0% of traversals after the warm-up, about 20 actions an iteration, 3.5 actions a
traversal that pruned. At 64M, 0.03% of prunable preflop pairs were below the line, 0.22% of flop
pairs and 0.39 to 0.43% of turn pairs (the river is never pruned). Of these, 26 (flop) and 326
(turn) pairs under P that its own average plays at 1% or more (W: 25 and 379), at sets 8,000 to
100,000 times lighter than the average prunable pair. No set with an action below the line and no
positive regret (the uniform fallback); no regret at the 32-bit cap. **Quality:** BR6, W minus P
-0.69 ± 1.67 bb/100; all four lab files (P, W, and the free check's I and A, two runs of one spec
that pruned almost nothing) within 1.62 bb/100 of each other. **Savings, unpaired:** P and W
trained in about 15% less time than I and A, with about 10% fewer nodes an iteration over the run;
measured paired in section 2. **Memory:** the same tables (0.60 GB) in all four.

## 2. What pruning saves (step 2)

### 2.1 At lab states: the branches

As declared (`savings_declared.md`, section 2): each part loads a saved lab run (64M, k10,
`six-lean`), sets the arm, trains more iterations on 4 threads without saving, and reads the
process's CPU time, nodes, pruned traversals and actions, the information sets and the table
bytes. Every part of a base starts from the same state and generators. P64 and W64 are the A/B's
P and W, A64 the free check's second run (`index_aa`, which pruned almost nothing). Each arm ran
twice, the second time in reverse order; the saving is 1 minus the ratio of the means. Raw
lines: `audit/results/branches/`.

| Base, arm | Iterations a second | CPU-hours a million | Nodes an iteration | Traversals pruned | Pruned actions an iteration | Saving, CPU | Saving, nodes |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| P64, none | 15,568 | 0.0708 | 811.4 | 0.0% | 0.00 |  |  |
| P64, plain -300,000 | 18,418 | 0.0596 | 648.0 | 95.0% | 30.40 | 15.8% | 20.1% |
| W64, none | 14,345 | 0.0770 | 820.0 | 0.0% | 0.00 |  |  |
| W64, IW -300,000 | 17,181 | 0.0645 | 652.0 | 95.0% | 31.02 | 16.1% | 20.5% |
| A64, none | 17,010 | 0.0649 | 807.9 | 0.0% | 0.00 |  |  |
| A64, plain -3,000,000 | 17,000 | 0.0651 | 794.1 | 95.0% | 5.61 | -0.3% | 1.7% |
| A64, plain -1,000,000 | 16,117 | 0.0684 | 737.5 | 95.0% | 17.29 | -5.4% | 8.7% |
| A64, plain -300,000 | 18,608 | 0.0591 | 639.0 | 95.0% | 30.52 | 9.0% | 20.9% |
| A64, plain -100,000 | 22,920 | 0.0481 | 511.0 | 95.0% | 39.30 | 25.9% | 36.7% |
| A64, plain -30,000 | 34,638 | 0.0319 | 322.1 | 95.0% | 33.95 | 50.9% | 60.1% |
| A64, plain -10,000 | 43,024 | 0.0256 | 237.7 | 95.0% | 29.37 | 60.5% | 70.6% |
| A64, IW -300,000 | 18,131 | 0.0610 | 640.0 | 95.0% | 30.46 | 6.1% | 20.8% |
| A64, IW -30,000 | 34,025 | 0.0325 | 324.6 | 95.0% | 34.12 | 49.9% | 59.8% |

**Noise.** The node counts repeat to 0.1%: the parts share their deals. Time does not: the two
runs of one arm at A64 (1M iterations, about a minute) differ by up to 8% in CPU, which is the
size of the savings at -3M and -1M. P64 and W64 (2M a part) differ by under 2% for P, up to 13% for
W. So nodes are the reliable reading, and CPU follows them at about 0.8 times (P64 0.79, W64
0.79; A64 0.70 to 0.86 where the saving is large enough to read): a part of each iteration
(dealing, bucketing, the river) is not skipped.

**By street** (one more part an arm with the street counters on, not timed). At A64 without
pruning a traversal visits, an iteration, 82.4 player nodes preflop, 56.3 on the flop, 117.6 on
the turn and 215.1 on the river. At -3M the pruned actions are all on the flop and turn (2.8
each an iteration) and skip about 6 player nodes. As the line rises, preflop actions are pruned
too (1.5 an iteration at -1M, 3.4 at -300,000, 10 to 12 at -30,000 and -10,000), and a pruned
preflop action skips far more: a least-squares fit over the eight lines gives about 47 nodes a
pruned preflop action against a few on the flop and turn (those two are not well separated).
That is why the nodes saved per pruned action rise from 2.5 at -3M to 19.4 at -10,000, and why
the production estimate depends on how much of production's pruning is preflop, which Mark 3's
logs don't say (2.3). About half the player nodes skipped are on the river, which is never
pruned itself: the skipped subtrees end there.

**IW's own cost.** At equal states IW and plain prune the same actions; W64's saving (16.1% CPU,
20.5% nodes) and P64's (15.8%, 20.1%) and the two at A64 (-300,000: 6.1% and 9.0% CPU, 20.8% and
20.9% nodes; -30,000: 49.9% and 50.9%, 59.8% and 60.1%) agree within the noise. The A/B's W took
0.7% longer than P to 64M. IW's weighting costs nothing measurable.

**Memory.** None saved. Pruning skips work, not storage: the tables are allocated for every
information set (601.5 to 604.2 MB here, the same in every arm to 0.1%), and a skipped subtree
adds a few thousand fewer new sets (11.82M against 11.83M after 1M iterations at A64, -10,000
against none).

### 2.2 Mark 3's own counters

Mark 3's calibration (`runs/phase8/results/calibration/stages.jsonl`; plain at -3M from 140M,
p 0.95, k200, 64 threads) logged at every stage the nodes touched and the pruned actions and
traversals. By interval, with the two production estimates of section 2.3:

| Iterations | Nodes an iteration | Pruned actions an iteration | (i) saving, nodes | (ii) ceiling |
| --- | ---: | ---: | ---: | ---: |
| 0 to 128M | 592 to 799 | 0 (warm-up to 140M) | 0 | 0 |
| 128M to 256M | 817.0 | 0.68 | 0.3% | 0 |
| 256M to 512M | 826.0 | 2.27 | 1.1% | 0 |
| 512M to 1,024M | 826.5 (the peak) | 5.42 | 2.6% | 0 |
| 1,024M to 2,048M | 763.8 | 11.16 | 5.6% | 7.6% |
| 2,048M to 4,096M | 623.6 | 16.92 | 9.9% | 24.5% |
| **From 128M to 1,024M** (Mark 3's file) | | | **1.9%** | **0** |
| **From 128M to 4,096M** (the calibration, as declared) | | | **6.7%** | **14.6%** |

Below-line shares of all regret slots (folds included, which are never pruned) at 1,024M:
preflop 0.028%, flop 0.010%, turn 0.007%, river 0.008%; at 4,096M: 0.122%, 0.060%, 0.063%,
0.058%.

### 2.3 The production estimate

**As declared** (`audit/mapping.py`). (i): the ladder line whose pruned actions an iteration are
nearest Mark 3's last interval (16.9) is plain at -1M (17.3), where a pruned action saves 4.07
nodes; times Mark 3's pruned actions in each interval, against its nodes. (ii): one minus Mark 3's
nodes an iteration over its peak, on the assumption that without pruning they would have stayed
there. Over the calibration from 128M: **(i) 6.7% of nodes, (ii) 14.6%**. Both in the 5 to 15%
band, so step 4 runs, as declared.

**But Mark 3's file is its 1,024M stage.** The stop rule (a change of at most 0.08) was first met
there, and the gate, Phase 8b and the app use that file (`experiments.md`, 30 Nov 2026); the
calibration went on to 4,096M only because it was set to. A paid run trains to its stop rule. To
1,024M the same readings give **(i) 1.9% of nodes from 128M** (1.6% of the whole run), and **(ii)
0**: Mark 3's nodes an iteration were still at their peak in 512M to 1,024M and fell only after
it. In CPU, about 0.8 times as much: about 1.5%. The lab agrees: A64's postflop shares below -3M
(0.011% of flop slots, 0.008% of turn slots) are close to Mark 3's at 1,024M, and plain at -3M
saves 1.7% of nodes there and no measurable CPU.

**Sensitivity.** Nodes saved per pruned action rise with the line, from 2.5 at -3M to 19.4 at
-10,000, as the pruned actions move up the tree (more of them preflop, each skipping a larger
subtree). Mark 3's late pruning has more of its below-line pairs preflop than the lab's at -1M,
because the lab's preflop is production's and lags (2.4). With the ladder's largest figure, (i)
would be 8.3% to 1,024M and 25.6% to 4,096M; its smallest gives 1.1% and 4.2%. (ii) caps the
first at about 0 (if nodes would have kept to their peak without pruning) and the second at
14.6%. Option B (2.5) would replace the assumption with a measurement.

**Which length S1b is expected to run.** S1b trains to its stop rule: the change measure at
0.08 or the doubling curve's bar, whichever comes first (`ROADMAP.md`, section 1). Its training
is priced at about 25 times Mark 3's work to its stop stage (central $56; section 4, S1b's cost),
with the work an iteration about doubled: roughly 12 times Mark 3's 1,024M iterations, on a tree
with 10 to 15 times the information sets. That is about as many visits a set at its stop as Mark 3
had at 1,024M, so **the 1,024M reading is the one that applies to S1b**, and the regrets reach
-3M about as late. An expectation from the plan's own figures, not a measurement; the run's own
counters would show it (section 7).

**The band.** Plain or IW at Pluribus's -3M, in a run to its stop rule: **under 5%** (about 2% of
nodes, 1.5% of CPU). In a run four times longer than its stop rule, as the calibration was: 5 to
15%. Pruning at -3M survives step 2 only on the declared reading, and only just.

### 2.4 How long a lab run must be

The lab and production share the preflop (k10 changes the buckets only after the flop: 6.21M
against 6.06M preflop slots at 64M), so a preflop set is visited as often an iteration in both and
reaches a line at about the same iteration count. After the flop k10 has about 20 times fewer
buckets, so its sets are visited about 20 times as often and reach a line about 20 times sooner.
The counts agree: at 64M the lab has 0.011% of flop and 0.008% of turn slots below -3M, Mark 3 at
1,024M 0.010% and 0.007% (of all slots, folds included, so upper bounds on its prunable shares);
preflop the lab has none below -3M, Mark 3 at 1,024M 0.028%. So **after the flop, the lab at 64M
is already representative of production's stop stage; preflop, a lab run needs production's own
count: 1,024M for the stop stage (about 15 hours on this container's 4 cores), 4,096M for the
calibration's end (about 60 hours).** No lab length matches every street at once. The ladder
stands in with a higher line at 64M, at the cost of the street mix (2.3).

### 2.5 Option B: a branch of Mark 3's own checkpoint (costed, not launched)

**What exists.** Mark 3's calibration kept its last two checkpoints in the bucket
(`KEEP_CHECKPOINTS=2`, `cloud-calibration.env.example`), so most likely at 2,048M and 4,096M; the
stop stage's training checkpoint (1,024M) is probably not kept (its strategy file is). Not checked
here: the bucket is not touched. Its tables were 9.6 GB in memory; the calibration's resume loaded
them in 11 s.

**The run.** One c4a-highcpu-64 Spot machine: boot, the Rust build and the bucket tables (about
0.5 h, as in the calibration); the checkpoint downloaded inside the region; then parts of 5
minutes on 64 threads, each loading the checkpoint, setting the arm and training without saving:
none, plain at -3M, IW at -3M, IW at -300,000 and IW at -30,000, then the same reversed. Read as
in the lab, with the street counters in one more part per arm.

| Item | Time | Cost |
| --- | ---: | ---: |
| Boot, build, tables | 0.5 h | $0.75 |
| Checkpoint download and 10 parts of 5 minutes, with loads | 1.0 h | $1.45 |
| **In all** | **about 1.5 h** | **about $2.20; cap $3** |

**What it needs first ($0, here):** a pruning override at resume (section 7: also the
prerequisite for switching pruning off in a paid run), the branch parts as a `tools/cloud` job
with a launch brief, and a check that main's trainer resumes Mark 3's checkpoint (version 1, the
index layout): Mark 3's spec must give the same game with S1a's new fields at their defaults
(main's tree for that spec against the stage log's 1,384,710,084 information sets).

**What it would settle.** The saving at production's own tree, abstraction and machine, from a
state past the stop stage (2,048M or 4,096M): how much of Mark 3's late fall in nodes is pruning
and how much is the strategy, and what a higher IW line saves at scale. **What it would not:**
the saving at the stop stage (its checkpoint is probably not kept; Mark 3's counters already show
little pruning there); quality (minutes of training change nothing measurable, and branches of
one checkpoint are one trajectory in `EVALUATION.md`); S1a's layout (averages everywhere, so a
skipped subtree also skips its adds: the saving in time may be somewhat larger). **Would it change
the decision?** Not for -3M in a stop-rule-length run: both production readings already put that
under 5%. It would matter only if a higher IW line is pursued (section 8).

## 3. The threshold, part of each arm (step 3)

**How the lines were chosen, before any branch ran** (`savings_declared.md`, section 4):

- **Plain** is judged at Pluribus's -3M only. A higher line saves more but freezes more: in
  Leduc, plain at -10,000 put 6 of 200 seeds above the test's bound (none and IW: 0;
  `RESULT.md`), and no rule for a safe higher line is known (`declared.md`, G: no fixed or
  scaled line separates Leduc's dominated actions from the excursions of the actions the
  equilibrium plays).
- **IW** removes the freeze in expectation (Appendix A): a pair below the line keeps its unpruned
  expected update. What a higher line costs it is variance: that update arrives 20 times as large
  in 5% of traversals, on every pair below the line and under it. Its candidate was one decade
  above the A/B's line, **-30,000 on the lab**, with a lab training run only if plain at -3M's
  production estimate came out under 15% and IW at -30,000 saved at least 5 points more than at
  -300,000 at A64. Both held (`iw30k/README.md`: 6.7%; 59.8% of nodes against 20.8%).

**What the ladder shows** (2.1). At a 64M lab state the saving climbs steeply with the line:
nodes 1.7% at -3M, 8.7% at -1M, 20.9% at -300,000, 36.7% at -100,000, 60.1% at -30,000, 70.6%
at -10,000 (CPU about 0.8 times these). IW and plain at the same line save the same. So the
threshold, not the choice between plain and IW, decides what pruning is worth; and the choice
between plain and IW decides whether a line that saves much can be used at all.

**Which production line is comparable?** A line is a regret in big blinds, and a production set
is visited fewer times than a lab set, so the same line prunes less there. By the share of
slots below it: the lab's -30,000 at 64M has 0.27% of preflop slots, 0.59% of flop and 1.23% of
turn slots below it (prunable pairs); Mark 3 at its stop stage (1,024M) had 0.81%, 0.61% and
0.97% of all slots below -100,000 and 3.0%, 2.7% and 4.6% below -10,000 (folds included). So a
production line of about -100,000 to -30,000 would prune about as large a share at the stop
stage as the lab's -30,000. Untested at scale.

### 3.1 The IW run at -30,000 (one run, a screen)

As declared (`iw30k/README.md`): the A/B's W spec with the line at -30,000, its seed and settings,
64M iterations on the 4 cores, alone, the A/B's binary; then BR6 with the A/B's settings, at 64M
(matched iterations) and at 83M (matched compute: 64M times W's 3,373.2 training seconds over
this run's 2,626.6, rounded up to the next million). Raw lines: `iw30k/results/`.

| Run | Line | Training seconds to 64M | Iterations a second | Nodes an iteration | Pruned actions an iteration after the warm-up | Actions a traversal that pruned |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| P | plain, -300,000 | 3,350.3 | 19,107 | 690.8 | 19.8 | 3.48 |
| W | IW, -300,000 | 3,373.2 | 18,979 | 690.5 | 20.2 | 3.55 |
| **W30** | **IW, -30,000** | **2,626.6** | **24,373** | **466.3** | **34.5** | **6.05** |
| I | -3M (almost none) | 3,951.7 | 16,196 | 767.5 | | |

**Over its own course** W30 trained 64M in 22.1% less time than W, with 32.5% fewer nodes an
iteration (against I, run on another day: 33.5% and 39.2%). That is less than the branch from A64
showed for the same line (50% CPU, 60% nodes): the line fires only after the warm-up (8.75M) and
on more pairs as the regrets fall, so a run's saving is smaller than its saving at a late state.

**What it pruned and froze** (from the 64M checkpoint, as the A/B's readings 1 and 2):

| Street | Prunable pairs below -30,000 | Of them played at 1% or more (sets of weight 1,000 or more) | Mean set weight: below and played, all prunable pairs | At the floor |
| --- | ---: | ---: | --- | ---: |
| Preflop | 16,265 of 3,648,724 (0.45%) | 97 | 1.0e6, 2.5e9 | 0 |
| Flop | 21,189 of 1,983,820 (1.07%) | 1,905 | 7.9e6, 1.0e9 | 104 |
| Turn | 87,131 of 3,642,819 (2.39%) | 12,053 | 2.2e7, 1.4e9 | 132 |

Ten times the A/B's line puts 5 to 13 times as many pairs below it (W: 1,219, 4,625 and
16,034) and 30 to 80 times as many played ones (W: 0, 25 and 379), and the played ones sit at
sets 60 to 2,400 times lighter than the average prunable pair (8,000 to 100,000 at -300,000):
the line now reaches sets that are visited often. Under IW such a pair keeps its
expected update; it gets it in 5% of traversals, 20 times as large. No set with an action below
the line and no positive regret (the uniform fallback), no regret at the 32-bit cap; the largest
regrets by street 14,869, 68,059, 73,940 and 70,709 big blinds (W: 10,431 to 57,795).

**BR6** (the A/B's settings and seeds):

| File | Iterations | BR6, bb/100 | Minus W (IW, -300,000, 64M) |
| --- | ---: | ---: | ---: |
| W30 | 64M (matched iterations) | +6.97 ± 1.27 | +2.93 ± 1.73 (z 1.69) |
| W30 | 83M (matched compute) | +8.53 ± 1.22 | +4.48 ± 1.70 (z 2.64) |
| W | 64M | +4.04 ± 1.18 | |
| P | 64M | +4.74 ± 1.18 | |
| I, A (free check, -3M) | 64M | +3.89 ± 1.19, +5.51 ± 1.19 | |

At matched iterations W30 is 2.9 bb/100 more exploitable than W (z 1.69); at matched compute
4.5 (z 2.64), and 3.0 to 4.6 above each of the four 64M lab files (z 1.77 to 2.72). Its own
19M more iterations did not bring it down (+1.56 ± 1.76 from 64M to 83M). BR6's training sd at
lab scale is 0 to 0.8 bb/100 (95% upper end 5.0, `EVALUATION.md`), and the four 64M files lie
within 1.62 of each other. **One run: a screen, look 1, which can show a gross loss and never
shows an arm better.** Read that way, it points to a loss: IW at a line ten times higher saved
22% of the run's time and gave a file BR6 exploits more, even at matched compute. The mechanism
fits: at -30,000 the line reaches pairs the average plays at sets visited millions of times, and
there IW replaces each update by one 20 times as large in 5% of traversals (section 4.1: 20
times the variance), on 6 actions a pruned traversal. Not repeated on a second training seed;
the resume part (64M to 83M) ran beside the Leduc runs, so its speed (15,775 iterations a
second) is not a reading.

## 4. Leduc (step 4)

Pruning survived step 2 on the declared reading (6.7%), and the manager confirmed step 4 as
declared (3 Dec): it is also the evidence IW at a higher line needs. Checks 1 to 3 of
`declared.md` passed first: the `golden` fingerprints on the probe build; arms A, B and C in
chunks of 10,000 iterations ending with the same bits as unchunked (seeds 53 and 110); and
seeds 53 and 110 giving the logged exploitabilities under none, plain and IW. Logs:
`audit/logs/leduc/` (the tails as `tails_<arm>.jsonl.gz`, which `audit/summarize_tails.py`
reads).

### 4.1 The frozen-policy estimator test

As declared: five frozen Leduc states, p 0.9 and 0.95, both players (20 jobs), 2,000,000
traversals a mode from the frozen tables, against a full-width walk of the same tables that gives
each mode's exact expected update. R is a category's expected update relative to no pruning's
(1 means unbiased).

**Deviation, found in the first reading:** the 20 jobs ran four at a time in one process, and
the probe's mode 3 is a process-wide switch, so other jobs turned it on and off during the IW
streams: their strategy sums read 0.90 to 0.97 of the exact expectation. The test was run again
one job at a time (26 minutes); the regret rows are identical in both runs to the last digit
(mode 3 changes only sums), and the sums below are from the second run (`frozen.md`; the first is
`frozen_parallel.md`). The
tails are unaffected: each arm runs in its own process.

| State | Plain R, pruned and descendant (exact) | IW R, every regret category (exact) | IW sampled R, farthest from 1 | IW largest abs z against none | Walker chi2/df pooled over the regret rows, plain, IW |
| --- | --- | --- | ---: | ---: | --- |
| S53 (2M, -10,000) | 1 - p | 1 (to 6e-17) | 1.85 SE | 3.77 | 0.99, 1.06 (1,753 df) |
| S110 (3M, -10,000) | 1 - p | 1 | 2.57 SE | 3.60 | 1.11, 1.03 (1,529 df) |
| S1dense (1M, -2,000) | 1 - p | 1 | 1.85 SE | 3.80 | 1.00, 1.06 (1,681 df) |
| S1dense with a forced fallback | 1 - p; the fallback set 1.33 to 1.35 | 1; the fallback set 1.78 to 1.82 | 2.17 SE elsewhere | 240 at the fallback set | 0.98, 1.02 (1,719 df) |

- **Variance.** Under the line and below it, IW's per-traversal variance is 9.9 to 10.2 times
  no pruning's at p 0.9 and 19.6 to 20.7 times at p 0.95: 1 / (1 - p), as predicted. Plain's is
  (1 - p) times. Elsewhere both are 1.
- **Read against the declared criterion** (A for traverser regrets is confirmed if, in S53,
  S110 and S1dense, the exact IW R is 1 within 1e-9 in every regret category, the sampled IW R
  is within 3 SE of 1, the walker chi2/df is below 1.5 for both modes, and no IW abs z exceeds
  6): **confirmed**, with one change of reading made after seeing the data and stated as such.
  Pooled over each state's regret rows the walker chi2/df is 0.99 to 1.11, but 11 single rows
  exceed 1.5: nine with 1 to 3 degrees of freedom (the largest 7.18, one slot, plain) and two
  with 18 and 33 (1.87 and 1.68). A row with one degree of freedom exceeds 1.5 about 22% of the
  time by chance, so the per-row form of the criterion was badly chosen.
- **Nested pairs** (a pruned pair under another pruned action): none of the five states has one
  (Leduc prunes only in its first round, at most 3 pairs a player here), so the frozen test does
  not reach them. The proof (A.3) and `tests/pruning.rs` cover them.
- **The forced fallback** (one set with no positive regret, so regret matching plays uniformly
  and a skipped action had probability 1/n): biased under both, as A.4 says. A free guard
  removes it: prune only actions whose current probability is 0.
- **Strategy sums**, at the other player's sets reached partly through a pruned traverser
  action ("under, mixed"): plain and IW (mode 2, the committed code) add **63 to 79%** of the
  unpruned expected amount (exact 0.631 to 0.787 over the 18 jobs); mode 3 adds all of it
  (sampled 0.997 to 1.003, walker chi2/df 0.63 to 1.69). This is the average-strategy bias of
  A.4, measured: it is in IW's committed form as much as in plain's.
- **The floor with integer regrets** (S53i32floor: scale 1,000, floor -10,330): the float walk
  has no floor, and every mode, none included, reads below it where pairs sit at the floor
  ("other": R 0.39 to 0.52 in all three), so the modes are read against none's sampled R here.
  Descendants: none 0.23, IW 0.23 to 0.24, plain 0.01 to 0.02 (about 1 - p times none's).
  Pruned pairs: none 0.83 to 0.84, plain 0.05 to 0.09, **IW -1.09 to -1.19**: near the floor,
  IW's mean update points up where none's points down. The upward bias was predicted (A.4: the
  clamp cuts IW's 20-times steps more often); the declaration put it as "IW's pruned R above 1",
  which had R's sign wrong (an upward bias lowers R for a pair whose update is negative). The
  band between the line and the floor here (330) is narrow against 20 times Leduc's steps; in
  S1a it is 100,000 big blinds against 20 times a few hundred.

### 4.2 The tails at 1,000 seeds

As declared: A none, B plain, C IW (mode 2), p 0.95, the four-thread test's settings on one
thread (line -10,000, warm-up 100,000, linear weighting to 400,000, 4M iterations), seeds 1 to
1,000 under all three (paired). Failure: exploitability at 4M above 2.5e-2.

| Arm | Mean at 4M | sd | p95 | p99 | Max | Above 2.5e-2 (95% interval) | Above at 2M |
| --- | ---: | ---: | ---: | ---: | ---: | --- | ---: |
| A, none | 1.075e-2 | 0.83e-3 | 1.22e-2 | 1.30e-2 | 1.36e-2 | 0 (0 to 0.37%) | 0 |
| B, plain | 1.462e-2 | 3.95e-3 | 2.17e-2 | 2.94e-2 | 3.96e-2 | **28** (1.9 to 4.0%) | 12 |
| C, IW | 1.124e-2 | 1.12e-3 | 1.32e-2 | 1.47e-2 | 1.68e-2 | **0** (0 to 0.37%) | 1 |

- **Paired by seed at 4M:** B minus C +3.38e-3 ± 0.13e-3; C minus A **+4.94e-4 ± 0.45e-4**
  (z 11: IW's variance costs about 4.6% of the exploitability at 4M, the 200-seed figure
  confirmed); B minus A +3.87e-3 ± 0.13e-3.
- **Freezes of in-support pairs** (read every 10,000 iterations): about 6 in-support pairs a run
  dip below the line in every arm, none included (about 18 episodes a run). Under plain they stay
  longer: episode length p90 460,000 iterations and 10.0% still below at 4M, against 290,000 and
  6.9% (none) and 290,000 and 6.6% (IW). IW's episodes are none's.
- **The uniform fallback:** no read found a set with an action below the line and no positive
  regret, in any arm (F4: unreachable on one thread).
- **Time:** CPU seconds a run 9.14 (A), 9.04 (B), 9.16 (C), four at a time beside other work.
  Quiet, one run at a time on the idle container (seeds 1 to 10 of each): 9.17, 8.91 and 8.62;
  paired against none, plain -2.4% ± 3.2% and IW -5.6% ± 2.2%. Each quiet run gave its logged
  exploitability to the last digit. Pruning saves a few percent at most in Leduc, whose tree is
  too small to skip much.
- **The main conclusion, as declared:** "IW (C) fails less often than plain (B), and C's p99 is
  below B's." Seeds 1 to 1,000: 0 against 28 (one-sided Fisher exact p 3e-9), p99 1.47e-2
  against 2.94e-2. **Fresh seeds 1,001 to 1,500: confirmed.** Plain 7 of 500 above the bound
  (0.6 to 2.9%), IW 0 (0 to 0.74%): one-sided Fisher exact p 0.008, below 0.05; p99 2.54e-2
  against 1.54e-2; B minus C +3.49e-3 ± 0.18e-3. Over all 1,500 seeds: plain 35 failures, IW 0.

### 4.3 The screen of the alternatives (secondary checks)

As declared (`declared.md`, section 3), on the tails' settings, paired by seed with A, B and C.
**Stage 1**, seeds 1 to 200, with the drop rule: 3 failures or more, or a mean at 4M more than 3
standard errors above C's (paired). A, B and C are their own seeds 1 to 200 from 4.2.

| Arm | Settings | Above 2.5e-2 (of 200) | Mean at 4M | p99 | Minus C, paired | Freeze episodes: p90 length, still below at 4M | Drop rule |
| --- | --- | ---: | ---: | ---: | --- | --- | --- |
| A | none | 0 | 1.073e-2 | 1.29e-2 | -4.00e-4 ± 0.97e-4 | 290,000, 6.7% | |
| B | plain, p 0.95 | 6 | 1.454e-2 | 2.65e-2 | +3.41e-3 ± 0.28e-3 | 490,000, 10.7% | |
| C | IW, p 0.95 | 0 | 1.113e-2 | 1.40e-2 | | 300,000, 6.3% | |
| D | plain, floor -10,330 | 1 | 1.157e-2 | 1.59e-2 | +4.39e-4 ± 1.84e-4 (+2.4 SE) | 330,000, 6.8% | continues |
| E | IW, floor -10,330 | 0 | 1.103e-2 | 1.30e-2 | -1.04e-4 ± 0.96e-4 (-1.1 SE) | **30,000, 0.7%** | continues |
| F | IW, p 0.90 | 0 | 1.107e-2 | 1.36e-2 | -0.65e-4 ± 1.04e-4 (-0.6 SE) | 300,000, 6.5% | continues |
| C3 | IW, sums boosted too (mode 3) | 0 | 1.111e-2 | 1.39e-2 | -0.26e-4 ± 0.42e-4 (-0.6 SE) | 300,000, 6.3% | continues |

All four passed, so **stage 2** ran them to seed 1,000, read as A to C (`logs/leduc/`, all seven
arms on seeds 1 to 1,000):

| Arm | Settings | Above 2.5e-2 (of 1,000) | Mean at 4M | Above none | p99 | Minus C, paired | Freeze episodes: p90 length, still below at 4M | Pruned actions a run |
| --- | --- | ---: | ---: | ---: | ---: | --- | --- | ---: |
| A | none | 0 | 1.075e-2 | | 1.30e-2 | -4.94e-4 ± 0.45e-4 | 290,000, 6.9% | 0 |
| B | plain, p 0.95 | 28 | 1.462e-2 | 36.0% | 2.94e-2 | +3.38e-3 ± 0.13e-3 | 460,000, 10.0% | 879,000 |
| C | IW, p 0.95 | 0 | 1.124e-2 | 4.6% | 1.47e-2 | | 290,000, 6.6% | 721,000 |
| D | plain, floor -10,330 | 1 | 1.172e-2 | 9.1% | 1.73e-2 | +4.80e-4 ± 0.64e-4 (+7.5 SE) | 340,000, 6.7% | 731,000 |
| E | IW, floor -10,330 | 0 | 1.115e-2 | 3.7% | 1.34e-2 | -0.95e-4 ± 0.44e-4 (-2.2 SE) | **30,000, 0.8%** | 212,000 |
| F | IW, p 0.90 | 0 | 1.108e-2 | 3.1% | 1.41e-2 | -1.60e-4 ± 0.48e-4 (-3.3 SE) | 290,000, 6.8% | 706,000 |
| C3 | IW, sums boosted too (mode 3) | 0 | 1.117e-2 | 4.0% | 1.45e-2 | -0.68e-4 ± 0.19e-4 (-3.7 SE) | 290,000, 6.6% | 721,000 |

Every variant stays above none (A minus D, E, F, C3: -9.74e-4 ± 0.59e-4, -3.99e-4 ± 0.38e-4,
-3.34e-4 ± 0.42e-4, -4.26e-4 ± 0.44e-4). The variants against each other were not declared as
tests: read as 21 pairs among seven arms, F's and C3's differences from C (z above 3.3) survive a
Bonferroni correction (two-sided 0.05 / 21, z 3.04), and so does D's (+7.5); E's (2.2) does not.
Screening, in `EVALUATION.md`'s terms.

- **The floor** (D, E: regrets held at 1.033 times the line, Pluribus's ratio): a pair below the
  line sits at most 330 below it. Under plain (D) it removes nearly all of B's failures (1 of
  1,000 against 28, one-sided Fisher p 5e-8; p99 1.73e-2 against 2.94e-2) and brings its freeze
  episodes near none's (p90 340,000 against 290,000), but the mean stays 9.1% above none's, twice
  IW's (D minus C +7.5 SE; at this size it would fail stage 1's mean criterion), and D prunes as
  much as C. Under IW (E), episodes are ten times shorter than none's (p90 30,000; 0.8% still
  below at 4M), the mean is 3.7% above none's, and **E prunes 71% fewer actions than C** (212,000
  against 721,000 a run): with IW's boosted steps, a pair held 330 below the line crosses back
  within a few updates. So part of E's gain is less pruning. The production spec has this floor
  (-3.1M against -3M), and section 2's -3M savings were measured with it; the lab ladder's higher
  lines kept the floor at -3.1M (W30: line -30,000), so a floor scaled to the line would cut
  those savings, by an amount not measured.
- **p 0.90** (F): stage 1 saw nothing; at 1,000 seeds it closes about a third of IW's gap to none
  (3.1% against 4.6%, -3.3 SE against C). Half the boost (10 rather than 20) halves the variance
  below the line, for 5% fewer pruned traversals (7.02M against 7.41M a run) and so 5% less
  saving: at -3M in production, 1.9% of nodes rather than 2%.
- **Mode 3** (C3: IW with the strategy sums boosted too, which removes the average's bias of 4.1)
  runs C's regrets exactly (the same pruned actions and freezes, to the last count); only the
  average differs. Stage 1 saw nothing; at 1,000 seeds it lowers C's exploitability at 4M by
  0.6% (-3.7 SE), about 14% of IW's gap to none. So the bias of 4.1 is real in Leduc's tails but
  small there. Mode 3 is in the probe only, not in the committed code.
- **What it changes.** Not the recommendation (section 8): every variant stays 3 to 4% above none
  in Leduc, and at -3M none saves more than 2% in production. If pruning is kept, IW with the
  floor (the production spec's) stays the choice; p 0.90 and mode 3 each closed a measurable part
  of IW's gap here, alone, untested together, at scale or on fresh seeds: candidates, not changes
  now (strategy-changing settings wait for gate approval, Kevin's rule of 2 Dec), and fresh
  seeds 1,001 to 1,500 would come first if either is proposed.

## 5. What this evidence can and cannot show

Kevin has adopted the review's rule that two single blueprints never prove an algorithm better;
`EVALUATION.md` (3 Dec, #151) gives the procedure. Read against it:

- **Savings** are a property of compute at a given state, not of a training's luck. The
  branches measure them with pruning on and off from the same state and generators, each arm
  twice in reversed order, which `EVALUATION.md` counts as valid for a change that acts only
  after the branch point. They cannot give a run's saving from one state: that depends on how far
  the regrets have fallen, so it is built interval by interval from Mark 3's counters (2.3).
- **Quality** has one training run an arm (P, W, the IW run at -30,000; I and A are two runs of
  "none"): a screen, look 1 of `EVALUATION.md`, which may show a gross loss and never shows that
  an arm is better. BR6's training sd at lab scale is 0 to 0.8 bb/100 (95% upper end 5.0); the
  A/B's differences lie within it. LBR6 and LBR6-wide-T were not read.
- **Nothing on quality at full scale.** Mark 3 is one run with plain pruning at -3M, which
  pruned little before its stop stage; no unpruned six-max run of its size exists, and none
  with a higher line.
- **Leduc** speaks about Leduc: it shows the mechanisms (plain's freeze, IW's variance) and
  their direction, not their size in six-max.
- **The mapping to production** (2.3) assumes that a pruned action saves about as many nodes in
  the lab as in production, because both play the same betting tree (k10 and k200 change the
  buckets, not the tree). The ladder shows that figure varies with where the pruned actions
  are; the ceiling (ii) bounds the error, and option B would replace the assumption with a
  measurement.

Every figure in this audit is screening.

## 6. Three routes, costed (step 6)

S1b's training to its stop rule is planned at **$56 central ($22 to $145)**, about 1,600
core-hours on the 512 GB machine at $0.035 a core-hour (`ROADMAP.md`, section 4, S1b's cost),
and its gate at $18 central. The counted items already come to about $120 against the $100
(section 12). The arms' cost difference in that run is pruning's saving to the stop rule: about
2% (2.3), **about $1 at the central estimate ($0.50 to $3)**.

| Route | Extra cost | Information gained | Uncertainty left | Risk of choosing the worse arm | Would it change the decision? |
| --- | --- | --- | --- | --- | --- |
| **A**: choose on the free evidence, one paid run, monitored (Kevin's preference; the addendum's (i)) | $0 (if the run prunes: two $0 builds first, section 7) | The run's own counters (its saving at scale) and its doubling curve; with pruning, the section 7 readings | Whether another arm would have trained a better file: unmeasured. At -3M the arms act on under 0.03% of the regret slots up to the stop stage (Mark 3 at 1,024M) | Low in stakes: at -3M the arms touch few pairs and differ by about $1 | It is the decision |
| **B1**: option B, a branch of Mark 3's late checkpoint (2.5) | about $2.20, cap $3 | Each arm's and line's saving at production's tree and machine, past the stop stage | Quality (not measured); the saving at the stop stage (checkpoint probably not kept) | As A | Not at -3M (both readings already under 5% to the stop rule); only for a higher IW line |
| **B2**: two shorter paid runs at a matched smaller budget (say a quarter of S1b's, about $14 each) | about $28, plus their evaluation | One run an arm on S1b's tree: a screen (look 1) | At a quarter of the stop rule's compute, -3M prunes almost nothing (Mark 3 to 256M: 0.3%), so the arms barely differ; the training noise at scale is unknown | As A | No at -3M; for a higher IW line it could show a gross loss, no more |
| **C**: two full-budget runs (the addendum's (ii), a paid A/B) | about +$74 central (+$35 to +$170): a second training and gate | One full run an arm: still a screen in `EVALUATION.md` | The difference sought acts on under 0.03% of slots, far below the training noise of the readings that could see it (LBR6-wide-T's sd about 13 bb/100 a run) | About a coin flip on noise, plus the cost | No: one run an arm cannot resolve a difference this small; it also takes the plan further over the $100 |

**The addendum's two routes.** (i), choosing on $0 evidence and running S1b once with pruning
exposure logged, is route A. (ii), a paid A/B at matched compute, is route C, or B2 at a smaller
budget. At -3M a paid A/B buys almost no information: the arms differ on a sliver of the tree and
by about $1 of compute, and a single run an arm can't see it. **Recommended: route A**, with the
arm of section 8.

## 7. If the paid run prunes: resuming with pruning off, and monitoring (step 7)

### 7.1 Can a run resume or branch with pruning off?

**Valid, yes.** A run's state is its regret and strategy-sum tables, the iteration count and the
generators. Pruning only decides, traversal by traversal, which subtrees are skipped. Switched
off, every later traversal is a standard external-sampling traversal from the current tables, so
its expected update is the unpruned one; plain pruning's frozen pairs then move at the unpruned
rate again. Plain to IW, IW to none and none to IW are valid in the same way. Two things carry
over: the averages already summed (plain's or IW's weighting of past iterates stays in them),
and the linear weighting schedule, which pruning doesn't touch.

**Possible today, no.** A resumed run must be given the spec it started with (threads may
differ): `Trainer::open` refuses any other, and the checkpoint carries the pruning settings
(`cfr::checkpoint`, "pruning u8 (0 none, 1 plain, 2 importance-weighted), warm-up, threshold,
probability"), which the resume uses. Turning pruning off mid-run needs a small change: a
deliberate override at resume (for example `train --pruning none|plain|iw[:line]`), written to
the run's log and its spec, with a test that a run resumed with pruning off continues as a run
that never pruned would from those tables. The probe used here (`probe_set_pruning`) shows it
works mechanically: every branch part of section 2.1 loaded a lab checkpoint (index layout) and
trained on under another arm; it is not production code. **This is a
prerequisite of any paid run that prunes**: without it, the intervention criteria below can only
stop the run, not switch pruning off and continue.

### 7.2 Monitoring a paid run that prunes

What the trainer already logs at every stage (`stages.jsonl`, `log.jsonl`): nodes touched,
pruned traversals and actions, iterations and nodes a second, and the regrets by street (shares
below 1e3 to 1e6 and the line, at the floor, the lowest). What is missing and should be added
before such a run (small, $0): the highest regret and the count at or near the i32 cap by
street; the count of sets with an action below the line and no positive regret (regret matching's
uniform fallback); NaN or infinite counts in the sums; for IW, the largest boosted update per
interval; and a fixed sample of prunable pairs (say one million, chosen by seed at the first
stage after the warm-up) whose regret is logged at every stage, to count pairs that go below the
line, stay below, and come back.

Read at every stage:

1. **Pruning rate**: pruned traversals over traversals (p after the warm-up), pruned actions per
   iteration, and the below-line shares by street.
2. **Savings**: nodes per iteration and iterations a second against the last interval before the
   warm-up, beside the lab and Mark 3 predictions.
3. **Recoveries and persistent freezes**: of the sampled pairs below the line at a stage, the
   share still below at the next, and the share back above. Under plain pruning a pair below
   moves only in 5% of traversals; under IW it moves at the unpruned rate on average.
4. **IW update sizes**: the largest boosted update and its ratio to the line.
5. **Numerical stability**: regrets at the cap, NaN or infinite values, the fallback count, the
   floor's occupancy by street.
6. **Quality**: the stage files' change measure (it should keep falling), and S1b's planned
   doubling matches (each file among five of the one before, the training tables, LBR6-wide-T).

**Intervention criteria, fixed before the run:**

- Any NaN or infinite value, or any regret at the cap: stop, and resume from the last good
  checkpoint with pruning off (the override above).
- The fallback count above 0.01% of the sets with a below-line action at two consecutive stages:
  pruning off from the next checkpoint.
- The change measure rising between two consecutive stages after the warm-up, or a doubling
  match where the newer file loses at z <= -2.5: pruning off from the latest checkpoint, and the
  report goes to Kevin before more money is spent.
- Pruning saving under 2% of nodes per iteration at the run's middle stage: nothing to do (it
  costs nothing), reported.

## 8. Recommendation (step 8)

**None: no pruning in S1b** (and in any run of its kind, trained to its stop rule), by route A,
on strength per dollar:

- **What pruning would save.** At Pluribus's -3M, in a run to its stop rule, about 2% of nodes
  and 1.5% of CPU (2.3): Kevin's under-5% band, "strongly favour no pruning". About $1 of S1b's
  $56 central ($0.50 to $3). The declared reading over a run four times longer (6.7% of nodes,
  ceiling 14.6%) does not describe S1b.
- **What it would cost.** Plain pruning's freeze (Leduc: 28 of 1,000 seeds above the bound,
  against none for no pruning; 4.2), and in every pruned arm, IW included, the bias of the
  average strategy at sets reached through pruned actions (4.1: 63 to 79% of the add there).
  With IW: a code path untested at scale and 20 times the variance below the line. Before a
  paid run that prunes: the resume override and the extra monitoring (7), $0 but real work.
- **What a higher line would buy.** Much more saving (section 3: 20 to 70% of nodes at a lab
  state), but plain freezes, and IW, the corrected form, lost on BR6 at matched compute in the one
  lab screen (W30, +4.5 ± 1.7 bb/100 against W, z 2.6). So the saving is not available at
  matched quality on the evidence we have.

**Kevin's bands, challenged.** They hold up, with two refinements the data suggest. Read them on
the run's real length, to its stop rule, not on a late state: the same counters give 2% or 7%
by length alone (2.3). And read them in money as well as percent: for a $56 run, 5% is about
$3 and 15% about $8, below the cost of building and watching the safeguards a pruned paid run
needs; the bands matter more for the larger runs of the $1,000 envelope.

**If Kevin keeps pruning at -3M anyway** (for example to train S1b as Mark 3 was): IW rather than
plain, with the floor at Pluribus's 1.033 times the line, as the production spec already has. It
saves the same (2.1), its traverser regrets are unbiased (4.1), and in Leduc it never failed in
1,500 seeds where plain failed 35 times, at 4.6% more exploitability than none at 4M (4.2); with
the tight floor its freezes were ten times shorter than none's and its cost 3.7% (4.3). Only with
section 7's override and monitoring built first. p 0.90 and the probe's mode 3 each closed part of
IW's gap in Leduc (4.3); they are candidates for a gate, unconfirmed on fresh seeds, not changes
now.

**PIR-1.** PIR-1.0's spec (`ROADMAP.md`, section 6) trains its blueprint with Pluribus's pruning.
S1b without pruning is one more difference between the two (beside the full-average layout),
to be listed as a deviation wherever PIR-1 is run on S1b's blueprint.

**Higher lines: not now.** If a later run is long enough that -3M saves over 15% (more than
about four times its stop rule), the narrow experiment would be replicated lab runs as
`EVALUATION.md` prescribes (looks at 3 and 5 training seeds): none against IW at a lab line of
-30,000 to -100,000 with the floor scaled to the line (4.3; W30's was 100 times its line; in
Leduc the scaled floor pruned 71% fewer actions, so the saving must be measured with it), at
matched compute, BR6 and LBR6-wide-T, $0, about 1.5 container-hours a run here; then option B
($2.20, cap $3) for the saving at scale. Not before.

## Appendix A. The mathematics

### A.1 What the solver does

`cfr::Mccfr` with external sampling (ES), as Pluribus. One traversal per player per iteration.
At a node of the traverser (player i) in information set I, every action a is explored and
returns a sampled value u(a); the node's value is v = sum over a of sigma(a) u(a), where sigma is
regret matching on the stored regrets (in proportion to the positive regrets, uniform if none is
positive); each regret R(I, a) gets u(a) - v. Chance and the other players are sampled, the other
players by their current strategy, and at each of their nodes their current strategy is added to
their strategy sums with weight 1 ("stochastically weighted averaging").

**Pruning (plain, as Pluribus):** after the warm-up, one coin per traversal; with probability p
(0.95) the traversal skips every traverser action with R(I, a) below the threshold C, except on
the last betting round and except actions whose child is terminal. A skipped action gets no
regret update, and nothing under it is visited.

**IW (the committed option, "mode 2"):** in a traversal the coin leaves unpruned, the regret
update of each action a pruned traversal would skip is multiplied by 1 / (1 - p), and so is every
regret update of the traverser below it, once however many such actions lie on the path.
Strategy sums are unchanged. **Mode 3** (probe only) also multiplies the strategy sums added
under such an action by 1 / (1 - p).

### A.2 Four facts the argument uses

- **F1, perfect recall.** A traverser information set is reached at most once per traversal
  (two of its histories first differ at a chance or other-player node, where ES samples one
  outcome), and all its histories carry the same traverser actions. So "under a pruned action"
  is the same for every history of a traverser set.
- **F2, one coin.** The coin is drawn once per traversal, independently of the sampled path.
- **F3, zero probability.** C is negative, so an action below the line has negative regret and
  regret matching gives it probability 0, unless no regret at its set is positive (the uniform
  fallback).
- **F4, the fallback is unreachable on one thread.** Once a set has a positive regret it keeps
  one. Proof: sigma is proportional to the positive regrets and the update is u(a) - v with v
  the sigma-weighted mean, so the sum over positive-regret actions of R(a) (u(a) - v) is 0, and
  some action with positive regret gets an update of 0 or more. Under IW the weights of the
  actions with positive probability are all equal (all 1, or all 1 / (1 - p) under a boosted
  action), so the same holds. The floor only raises negative regrets; the linear discount
  multiplies by k / (k + 1), at least 1/2, and an integer regret of 1 or more stays 1 or more
  after rounding (half away from zero); rounding a non-negative update keeps it non-negative. A
  set starts with all regrets 0 (uniform, nothing below the line), and its first non-zero update
  sums to 0 over its actions, so it creates a positive regret. Hence "an action below the line
  at a set with no positive regret" cannot occur on one thread in exact arithmetic. It can occur
  through a floating-point tie at the 1e-16 level, or through a race between threads (a thread
  reads regrets another is writing, which breaks the zero sum). The tail runs count it (section
  4.2) and the lab checkpoints were scanned for it (section 1).

### A.3 The expected update, by coin

Fix the tables (regrets, strategies) and look at one traversal for player i.

- **Unpruned traversal (probability 1 - p).** It is the ES traversal. The update of a pair
  (I, a) is w times the ES update, with w = 1 / (1 - p) under IW where (I, a) is below the line
  and prunable or I lies under such an action (F1 makes this a property of I), and w = 1
  otherwise. Plain: w = 1 everywhere.
- **Pruned traversal (probability p).** The skipped actions have probability 0 (F3, F4), so
  every v, and every value returned upward, is the value ES would compute on the same sampled
  path: the skipped terms are multiplied by 0. So the update of every pair that is not below the
  line and not under it has the ES distribution. Pairs below the line or under one get nothing.

Expected updates, with r the ES expected update (the counterfactual regret of sigma):

| Pair | ES | Plain | IW (mode 2) |
| --- | --- | --- | --- |
| Below the line (pruned) | r | (1 - p) r | (1 - p) (1 / (1 - p)) r + p 0 = r |
| Under a pruned action (descendant) | r | (1 - p) r | r |
| Pruned and under another (nested) | r | (1 - p) r | r: reached only in unpruned traversals, so one factor, not its square |
| Sibling of a pruned action | r | r | r |
| Anything else | r | r | r |

**Every traverser regret update of IW has the expected value of the full unpruned ES update**,
on every state one thread can reach, in exact arithmetic without a floor. Plain pruning's is
(1 - p) times it below the line and under it, a bias of -p r there: at p 0.95, a pruned action's
regret moves at a twentieth of its rate, in both directions.

### A.4 The manager's checklist, item by item

- **Descendants reached only through pruned ancestors.** Unbiased under IW (the table above),
  biased by -p under plain. By F1 a traverser set is either always under a pruned action or
  never, on every history.
- **Continuation values of unpruned siblings.** Exact in distribution in pruned traversals,
  because what is skipped has probability 0 (F3, F4). Unbiased under plain and IW alike, except
  at the uniform fallback.
- **Average-strategy accumulation under unequal visits.** ES adds sigma(J) to the other
  player's sums at J with weight 1. The expected add per iteration is that player's own reach
  of J times a constant of J (the chance probability of its histories), which cancels when the
  average is normalised: it is CFR's average. Under pruning (plain and mode 2), adds under a
  pruned traverser action are lost in pruned traversals, so the expected add at J becomes
  (1 - p) times the unpruned one on the histories of J under a pruned action. Whether a history
  of J is under one depends on the traverser's private cards and changes over the run. So the
  average at J weights its iterates unequally (up to 20 to 1), by a factor that depends on the
  traverser's regrets: **a bias of the average strategy**, not of the regrets. It vanishes where
  the pruned status of J's histories never changes (a constant factor cancels). Mode 3 makes the
  expected add the unpruned one, by the same argument as for the regrets. Pluribus does not have
  this bias: it updates its preflop average in a separate unpruned pass and uses snapshots of
  the current strategy after the preflop (Appendix C). Our trainer adds averages in every
  traversal wherever the layout keeps them, and Kevin's adopted S1a layout keeps them everywhere
  (`ROADMAP.md`, section 13). Its size is measured in sections 4.1 and 4.3.
- **Linear weighting and the switch to plain.** The discount multiplies every regret and sum by
  the same factor between iterations, so the per-traversal expectations above are unchanged.
  What changes is the meaning of a fixed line. While the discount runs, regrets stay at the
  scale of a weighted average; after it, they accumulate: dominated actions drift down like t,
  in-support excursions like sqrt(t) (`RESULT.md`: the lowest in-support R / sqrt(t) is about -17
  to -19 in Leduc). A fixed C is crossed by actions the equilibrium plays once the noise reaches
  it, later in long runs. Plain pruning then slows them twentyfold (the freeze). IW keeps their
  expected update and pays in variance: a pruned action's update is 20 times larger in 5% of
  traversals, so its variance is 20 times larger (and its subtree's, for every update below it).
- **The floor.** R becomes max(F, R + w d). The clamp is not linear: for a pair within 20 |d|
  of the floor, IW's large negative steps are cut more often than ES's small ones, so IW's
  expected update there is above ES's (an upward bias, toward recovery). Plain is (1 - p) times
  ES's clamped step. With F at 1.033 C (S1a, Pluribus), the band below the line is 0.033 |C|
  wide: in S1a 100,000 big blinds, against 20 times a step of at most a few hundred big blinds,
  so the clamp touches only the bottom of the band. The floor itself is a deliberate bias in
  every mode (relative to no floor), outside every theorem cited below.
- **Integer rounding.** Each update rounds (u - v) w times the scale (half away from zero): an
  error of at most 0.5 units per update, 0.005 big blinds at S1a's scale of 100. Under IW the
  expected rounding error of a boosted update is (1 - p) times 0.5, so IW is at least as close
  to the exact expectation as ES itself there. Deterministic rounding is a bias, but of the
  size of the last digit kept.
- **Saturation and overflow with the 20x factor.** A step is computed in 64 bits and the regret
  clamped to [floor, i32::MAX]. S1a's largest step is 20 times a swing of at most a few hundred
  big blinds at scale 100, about 1e6 units against 2.1e9: no overflow, and the 64-bit sum cannot
  overflow. The upper clamp (21.5M big blinds) is a bias where a regret reaches it; the 20x
  factor does not change expected regrets, only their spread (the lab maxima are in section 1).
- **The regret-matching fallback.** Unreachable on one thread (F4). Where it occurs (thread
  races, or forced as in the frozen test), sigma is uniform and a skipped action had probability
  1/n, so the pruned traversal's v misses sigma(a*) u(a*): the siblings' updates and every
  ancestor's value are biased by about p (1/n) u(a*), under plain and IW alike. Pluribus's
  published pseudocode has the same gap (Appendix C). A free completion: prune only actions whose
  current probability is 0. It changes nothing on any state one thread reaches.
- **One coin per traversal, and the nested factor.** One coin makes the exploration of every
  pruned subtree in a traversal one event: a pair under k nested pruned actions is reached with
  probability 1 - p, not (1 - p)^k, so its weight is 1 / (1 - p) once. The first draft squared
  it (biased: under the inner action the expected update was 20 times too large); the committed
  code counts it once and `tests/pruning.rs` pins it. Per-action coins (Libratus,
  BabyTartanian8) would need the product of the factors along the path. One coin also makes the
  boosted updates arrive together in 5% of traversals: more correlated, not biased.
- **Threads.** The tables are shared without locks. A traversal's expectation is over its own
  reads, which other threads may change mid-traversal. Not analysed further; the four-thread
  Leduc checks are empirical.

### A.5 Where IW sits in the theory

IW is Monte Carlo CFR with a sampling scheme for the traverser's own actions: under a pruned
action, every terminal history is reached with probability 1 - p times ES's, elsewhere with
ES's; the weight 1 / (1 - p) is MCCFR's 1 / q(z) correction (Lanctot et al. 2009, Eq. 6; Gibson
et al. 2012, AAAI, Algorithm 1, line 44). At a pruned action's own set it differs from the
textbook estimator in one way: MCCFR would update a skipped action by -v (its value zeroed) and an
explored one by u / (1 - p) - v; IW updates it by 0 and (u - v) / (1 - p). Both have the right
expectation. IW's is v + (u - v) 1[explored] / (1 - p) minus v: a control variate with the
set's own sampled value as the baseline (the form of VR-MCCFR's Eq. 9), with lower variance when
u and v move together, as they do on a shared sampled path. So IW is an instance of the
generalized-sampling framework of Gibson et al. (AAAI 2012): bounded, unbiased (given the past)
estimates of counterfactual values. Their Theorem 2 then bounds the average regret, with a
constant that grows with the estimator's variance; the worst-case factor of Gibson et al. (NIPS
2012, Theorem 6) is 1 / delta with delta the smallest sampling probability, here 1 - p: 20
times ES's bound. The adaptive prune set (it depends on the current regrets) is covered: the
proofs condition on the current strategy (Gibson et al. NIPS 2012's Average Strategy Sampling
also samples by the run's own history). For plain pruning, Gibson et al.'s Lemma 1 leaves a term
in the bound that does not shrink with T when the estimates are biased. These are per-player
regret bounds; they give an equilibrium only in two-player zero-sum games. **Six-max CFR has no
such guarantee, with or without IW.**

### A.6 Classification

- **Traverser regrets, mode 2 (the committed code): A**, in exact arithmetic on every state one
  thread reaches: the expected update equals the full unpruned ES update at every traverser
  pair (pruned, nested, descendant, sibling, other). Proved above; the frozen test (section 4.1)
  confirmed it on five Leduc states. Exceptions: the floor (an upward bias within 20 |d| of it);
  integer rounding (at most half a unit per update, less than ES's own); the uniform fallback
  (unreachable on one thread, biased like plain where forced).
- **Strategy sums, mode 2: not A.** They keep plain pruning's bias (adds under pruned actions at
  (1 - p) of the unpruned rate; 4.1 measured 63 to 79% of the unpruned add at the other player's
  sets reached partly through a pruned action). So **mode 2 as a whole is B in the brief's
  terms**, with the bias left not downstream in the regrets but in a different quantity, the
  average.
- **Mode 3: A for the whole ES update** (regrets and sums), with the same exceptions (4.1: sums
  at 0.997 to 1.003 of the unpruned add).
- **Not C:** IW is an exact importance-sampling correction, not a heuristic.

The manager's hypotheses, checked: "an action below the threshold has sigma 0, so skipping it
leaves the parent's value exact, hence A for traverser regrets": right, and F4 shows the
fallback is not reachable on one thread, so that exception holds only for forced or raced
states. "The floor isn't linear": right, an upward bias near it. "Integer rounding": right, and
IW's rounding error is smaller than ES's own. "Opponents' average sums under pruned subtrees,
which mode 3 would fix": right.

## Appendix B. The literature

Primary sources, read on 3 Dec 2026 (PDFs from author or proceedings sites; pages are the
printed ones). Theorems apart from empirical findings.

| Source | What it proves (theorem) | What it finds (empirical) |
| --- | --- | --- |
| Lanctot, Waugh, Zinkevich and Bowling, "Monte Carlo Sampling for Regret Minimization in Extensive Games", NIPS 22 (2009), pp. 1078-1086 | Lemma 1: the sampled counterfactual value is unbiased for any block scheme. Theorem 4: ES's average regret bound with probability 1 - p; appendix Theorem 18 for any MCCFR scheme, with 1 / delta. (Erratum to Eq. 11 in the supplement; Gibson et al. NIPS 2012 correct a step of the proof.) | ES and outcome sampling against CFR in Goofspiel, One-Card Poker, Princess and Monster and Latent Tic-Tac-Toe: far fewer nodes touched to a given exploitability |
| Gibson, Lanctot, Burch, Szafron and Bowling, "Generalized Sampling and Variance in Counterfactual Regret Minimization", AAAI-12, pp. 1355-1361 | Lemma 1: a regret bound for any bounded estimator, with a term that does not shrink with T if biased. Theorem 2: any bounded unbiased estimator gives a bound that grows with its variance. Proposition 1: probing is unbiased. Their scheme samples the traverser's own actions below probability 1 and divides by it. | Probing: 31%, 10% and 18% faster than MCCFR (Goofspiel, Bluff, hold'em) |
| Gibson, Burch, Lanctot and Szafron, "Efficient Monte Carlo Counterfactual Regret Minimization in Games with Many Player Actions", NIPS 25 (2012), pp. 1880-1888 | Theorem 6 (and 6' in the supplement): the bound for CS, ES, OS and Average Strategy Sampling (AS), with 1 / delta, delta the smallest probability of sampling the traverser's own actions; AS samples them by the run's own history | AS faster in no-limit hold'em and Bluff |
| Brown and Sandholm, "Regret-Based Pruning in Extensive-Form Games", NIPS 28 (2015), pp. 1972-1980 | Theorem 1: in exact CFR, an action with regret at most 0 can be skipped for a computed number of iterations without changing other regrets; convergence kept. No sampling, no fixed threshold | Leduc: more than 8 times faster with CFR, about 2 times with CFR+ |
| Brown, Kroer and Sandholm, "Dynamic Thresholding and Pruning for Regret Minimization", AAAI-17, pp. 421-429 | Thresholds on action probability shrinking like 1/sqrt(t), for Hedge and regret matching in full-width CFR, at a constant factor in the bound. For regret matching "very little, if any, additional pruning" | 2 to 7 times faster in Leduc-5 (EGT, CFR with Hedge) |
| Brown and Sandholm, "Reduced Space and Faster Convergence in Imperfect-Information Games via Pruning", ICML 2017, PMLR 70, pp. 596-604 | Best-response pruning in exact CFR: asymptotically prunes actions outside every best response to an equilibrium; space and time bounds | 7 times less space |
| Schmid, Burch, Lanctot, Moravcik, Kadlec and Bowling, "Variance Reduction in Monte Carlo Counterfactual Regret Minimization (VR-MCCFR) for Extensive Form Games Using Baselines", AAAI-19, 33(01), pp. 2157-2164 | Lemma 2: the baseline-corrected value is unbiased; convergence from Gibson et al.'s Theorem 2 | Outcome sampling on Leduc only: an order of magnitude faster, 250 times with CFR+ |
| Brown and Sandholm, "Superhuman AI for multiplayer poker", Science 365(6456):885-890 (2019), and its supplementary materials | None about pruning (an engineering description) | Pruning "about a factor of 2" with the other changes ("We suspect") |

**Is IW published?** Nothing found that publishes the 1 / (1 - p) reweighting for Pluribus-style
pruning or proves that pruning unbiased (searched papers, Brown's thesis, the BabyTartanian8 and
Libratus papers; absence of evidence, not proof). Brown's thesis (CMU-CS-20-132, 2020, Ch. 7)
names it an open question: "whether regret-based pruning or best-response pruning can be adapted
to Monte Carlo variants of CFR in a theoretically sound way. ... forms of regret-based pruning for
Monte Carlo CFR were used in BabyTartanian8, Libratus, and Pluribus ... its use was not
theoretically sound." The BabyTartanian8 paper (IJCAI-16) reports its sampled pruning "may have
led to decreased performance when closer to convergence" and was turned off for the last five
days. Libratus (Science 2018, note 39) sampled below-threshold actions with probability
K / (K + C - R(a)) and does not say whether it reweighted.

**Judgement.** IW is an instance of Gibson et al.'s generalized sampling (the manager's guess is
right): the theory is not new. What is ours is the application (a fixed regret line, one coin per
traversal, Pluribus's exemptions), the per-action control-variate form, and the diagnosis that
plain pruning's fixed line freezes in-support actions once their noise reaches it. That could
make a short technical note (two pages: the bias, the one-line fix, the Leduc tails), not a
paper. Worth writing only if the freeze is shown to matter at scale (sections 2 and 3).

## Appendix C. Against Pluribus

From the supplementary materials (pages as printed):

| Pluribus | Verified | Ours (S1a) |
| --- | --- | --- |
| 95% of iterations pruned, after the first 200 minutes (p. 14) | yes | 95% after 8.75M iterations, half of the discount phase as in Pluribus |
| One coin per iteration and traverser (Algorithm 1, MCCFR-P; p. 3: "for the entire iteration" rather than per action as in Libratus) | yes | one per traversal: the same |
| No pruning on the last betting round, nor of actions leading to a terminal node (p. 3, p. 14) | yes (not in Algorithm 1, which tests only R > C) | the same (`Game::prune_exempt`, the terminal check) |
| C = -300,000,000 (p. 14, Algorithm 1) | yes | -3,000,000 big blinds |
| Floor -310,000,000, "to unprune actions that were initially pruned but later improved", and against overflow (p. 15) | yes (not in Algorithm 1) | -3,100,000 big blinds |
| 4-byte integer regrets (p. 15) | yes | integers at 0.01 big blinds |
| Linear CFR: every 10 minutes for the first 400, factor (T/10) / (T/10 + 1) on regrets and averages (p. 14) | yes | every 437,500 iterations to 17.5M: the same 40 steps |
| Average only on the first betting round, updated every 10,000 iterations by a separate pass that samples the player's own action (UPDATE-STRATEGY); after it, snapshots of the current strategy every 200 minutes after 800, averaged (p. 15) | yes | an average kept everywhere, added in every traversal at the other players' sets (ES) |
| No reweighting in the 5% of unpruned iterations (Algorithm 1) | yes | plain: the same; IW: reweighted |
| Uniform strategy when no regret is positive, and a skipped action left out of v (Algorithm 1, CALCULATE-STRATEGY) | yes | the same gap (A.4) |
| 8 days, 64 cores, 12,400 core-hours; no iteration count published | yes | S1a lab: 64M iterations in about an hour on 4 cores |

**Units.** The supplement never states the regrets' unit. Algorithm 1 accumulates values built
from the payoffs, so they are in chips; at $50 / $100 blinds with 10,000 chips (p. 4), 100 chips
make a big blind, so C is -3M big blinds and the floor -3.1M: S1a's numbers. The i32 range is the
same in both (plus or minus 21.5M big blinds). What the units do not fix is the meaning of the
line, which depends on how many times a set is visited: Pluribus published no iteration count,
and its abstraction (665M action sequences, 413M ever reached) differs from ours. So **the lines
cannot be compared in visits**, only in big blinds and in their schedule (both lines are fixed
after a discount phase of the same shape).

**What we include, exclude or do differently.**
- Included as in Pluribus: p, the warm-up's place, one coin, both exemptions, C, the floor, the
  integer regrets, the discount schedule's shape.
- Different: **averaging** (Pluribus's average is a separate unpruned pass on the preflop and
  current-strategy snapshots later, so pruning cannot bias it; ours is added inside the
  traversals, so plain pruning and mode 2 bias it, A.4); **IW** (ours, optional).
- Left out of Pluribus's description and ours alike: any guard on the uniform fallback.

**Does the floor bear on the freeze?** The floor bounds how deep a pruned action sinks: at 1.033
C, 3.3% of the line below it. In Leduc (no floor in the tests) the frozen in-support actions sat
just under the line: their regrets at the end were -10,214 (seed 53), -8,203 and -3,092 (seed
40, above the line again), and -10,406 (seed 2), against a line at -10,000 (`RESULT.md`). The
probe's path log of seed 53 (`logs/probe/paths_53.log`, one read every 200,000 iterations) shows
the frozen call between -10,135 and -11,121 from 1.8M to 3.0M, at most 11% below the line, then
back to +264 at 3.4M and under the line again by 4M; seed 40's between -10,114 and -10,540 from
3.4M to 3.8M. So depth was not the problem: the twentyfold slower movement was. A floor bounds the
time spent sinking, not the rate of climbing back, so it should help plain pruning little. Arm D
of the screen (plain with the floor at 1.033 C) tests that directly (section 4.3). **The
prediction was wrong:** on 1,000 seeds the floor cut plain's failures from 28 to 1, its p99 from
2.94e-2 to 1.73e-2 and its mean from 36% above none to 9.1%. A climb of at most 330 is short
enough even at a twentieth of the rate, so depth mattered after all. D still costs twice IW's
4.6%.
