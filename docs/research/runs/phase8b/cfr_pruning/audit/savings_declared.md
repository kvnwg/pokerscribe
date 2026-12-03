# Is pruning worth keeping? The savings measurement, declared (3 Dec 2026)

Written before any run below started. Manager Fred's refocus (3 Dec 2026, from Kevin) replaces
the order and scope of the audit brief: the central question is whether pruning is worth keeping
at all, comparing three arms, **none**, **plain** (Pluribus's) and **importance-weighted (IW)**,
on compute saved at matched quality. Kevin's provisional bands for the saving: under 5%, strongly
favour no pruning; 5 to 15%, needs real evidence that it is worth the risk; 15 to 30%, worth
serious consideration; over 30%, prioritise validating the corrected pruning.

Every figure below is **screening**, not algorithm-level proof (the refocus, step 5: two single
blueprints never prove an algorithm better). Branches of one saved run are not independent runs.

## What changes in `declared.md`

Its experiments (the frozen-policy test and the Leduc tails at 1,000 seeds, with the screen of
the alternatives) now run **only if pruning survives this step**: if the production estimate
below is 5% or more. Otherwise they are not run, and that is reported. Their design is
unchanged.

## 1. Already recorded: Mark 3's own counters (not a run)

Mark 3's calibration (`runs/phase8/results/calibration/stages.jsonl` and `log.jsonl`; plain
pruning at -3M from 140M, probability 0.95, k200, 64 threads, to 4,096M) logged at every stage
the nodes touched, pruned traversals and pruned actions, and the share of regrets below the line
by street. Read: per stage interval, nodes per iteration, pruned actions per iteration and the
share of traversals that pruned. **Upper bound** on pruning's saving in an interval: one minus
its nodes per iteration over the peak (826.5, 512M to 1,024M, when nodes per iteration had
stopped rising), on the assumption that without pruning nodes per iteration would have stayed at
the peak. The fall could also come from the strategy changing (shorter hands), which this cannot
separate: only a branch with pruning off can (section 3).

## 2. Lab branches ($0, this container, after the A/B's BR6 runs, nothing else running)

The tool: `probe/branch.rs` (a record; it ran as a test of the blueprint crate on the probe
build, `probe/audit_probe.diff`, which adds `probe_set_pruning` and counters by street). Each
part loads a saved lab run from its checkpoint, sets the pruning arm, trains more iterations on 4
threads without saving, and reads: iterations a second; CPU-hours per million iterations (the
process's CPU time); nodes per iteration; the share of traversals that pruned; pruned actions per
iteration; the information sets and table bytes (memory); and, at the start, the prunable pairs
(not the river, the child not terminal) below the arm's line by street. Every part of a base
starts from the same state and the same generators, so its first deals are shared across arms.

**Bases** (all `six-lean`, 100bb, k10, index layout, 64M iterations, the free check's settings):

| Base | Run | Its own pruning |
| --- | --- | --- |
| P64 | the A/B's P | plain, -300,000 |
| W64 | the A/B's W | IW, -300,000 |
| A64 | the free check's second run (`index_aa`) | plain at -3M, which pruned 943 of 9.5M pairs: effectively none |

**Parts.**

- **P64**: arms *on* (plain, -300,000, as trained) and *off* (none), 2M iterations a part, order
  on, off, off, on. **W64**: the same with *on* = IW, -300,000.
- **A64, the ladder**: none; plain at -3M, -1M, -300,000, -100,000, -30,000 and -10,000; IW at
  -300,000 and -30,000. 1M iterations a part. Order: none, the plain lines from -3M down to
  -10,000, IW -300,000, IW -30,000, then the same in reverse, ending with none (each arm twice).
- **By street**: one more part of 1M iterations for each arm above with the street counters on
  (player nodes and pruned actions by street). Not timed: the counting slows the traversal.

**Saving at a state** = 1 - (CPU-hours per million iterations with pruning) / (without), from
the means of each arm's two timed parts; also given in nodes per iteration. Plain and IW prune the
same actions while their regrets agree, so at a branch's start they differ in cost only by IW's
weighting; the parts measure that overhead.

**Mapping to production (screening, stated now).**

- (i) **Nodes saved per pruned action** at A64, read at the ladder line whose pruned actions per
  iteration is nearest Mark 3's in its last interval (2,048M to 4,096M), times Mark 3's pruned
  actions per iteration in each interval, against Mark 3's nodes per iteration: Mark 3's
  estimated saving per interval, and over the run from 140M (iteration-weighted).
- (ii) Mark 3's own upper bound (section 1).
- (iii) P's and W's savings at their own states, beside their pruned actions per iteration,
  against Mark 3's.

The band is read from (i), with (ii) as its ceiling. If (i) and (ii) fall in different bands,
both are reported and option B (section 3) is what would settle it.

**How long would a lab run need?** Stated now, to be checked against the counts: the lab's
preflop is the production preflop (169 hands, the same menu; k10 only changes the buckets after
the flop), so a preflop set is visited as often per iteration in both, and preflop regrets reach
-3M at about production's iteration count; after the flop k10 has about 20 times fewer buckets,
so its sets are visited about 20 times as often and reach a line about 20 times sooner. No lab
length matches production on every street at once at -3M; at this container's speed, production's
4,096M would take about 60 hours of the 4 cores. The parts read the lab's preflop pair count
against Mark 3's preflop slots to check the first claim.

## 3. Option B, costed only (not launched; needs Kevin's cap)

A short branch of Mark 3's own late checkpoint on the 64-core machine, pruning on and off, ABBA.
Whether a checkpoint is kept, what the branch needs (a way to resume with other pruning
settings: today a resumed run must have its first spec and the checkpoint carries the pruning
settings), and the cost are in `AUDIT.md`.

## 4. The threshold as part of each arm (step 3), stated now

- **Plain** is judged at Pluribus's -3M only: its saving rises with a higher line, but so does
  its freeze risk (Leduc, plain at -10,000 on 4 threads: 1 run in 50 above the bound;
  `RESULT.md`), and no rule for a safe higher line exists (`declared.md`, G).
- **IW** removes the freeze; what a higher line costs it is variance (an update 1 / (1 - p) = 20
  times as large in 5% of traversals for pairs below the line). Its candidate is one decade above
  the A/B's line, **-30,000 on the lab** (the A/B's -300,000 divided by 10), chosen now. It gets a
  lab training run (64M, the A/B's settings and seed, then BR6 as in the A/B) **only if** the
  ladder shows plain -3M's production estimate under 15% and IW at -30,000 saving at least 5
  points more than at -300,000 at A64: that is, only if a higher IW line could move pruning into a
  higher band. Otherwise it is not run, and that is reported.

## 5. Not run in this step

Leduc (above), and anything paid.
