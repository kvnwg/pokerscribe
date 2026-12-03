# The pruning audit's experiments: what is run and read (declared 3 Dec 2026)

Written before any run below was started. Manager Fred's audit brief (3 Dec 2026), items 4 to 6:
settle importance-weighted pruning (IW) before any paid run, all $0, in this container. The
objective is the strongest and cheapest pruning for the six-max engine, not to validate IW.

## The code

A scratch copy of the `cfr` crate with probe hooks, kept here as a record and not compiled in
the repository (`probe/audit_probe.diff`), and the example that drives it (`probe/audit.rs`).
The hooks read and write the tables, run one external sampling traversal from the current tables
with a coin chosen by the caller, and turn on "mode 3" (below). The traversal itself is the
committed one. Three checks before any reading, reported with the results:

1. `cargo test --release -p cfr --test golden` passes on the probe build (the run fingerprints).
2. `audit check`: a run in chunks of 10,000 iterations with a read of the tables after each
   ends with the same bits as the unchunked run (arms A, B and C below, seeds 53 and 110).
3. Seeds 53 and 110 give the exploitabilities of `logs/pruning_example.log` under none, plain
   and IW.

**Mode 3** (probe only): in an unpruned importance-weighted traversal, the strategy sums added
at the other player's sets under a boosted action are weighted by 1 / (1 - p) too. The
committed code (mode 2) adds them with weight 1.

## 1. The frozen-policy estimator test (item 4)

Leduc, one thread, float regrets unless said. Each state is warmed with the four-thread test's
settings with plain pruning (linear weighting to 400,000 in steps of 20,000, pruning from
100,000 with probability 0.95), then frozen:

| State | Seed | Warmed to | Threshold | Notes |
| --- | ---: | ---: | ---: | --- |
| S53 | 53 | 2M | -10,000 | a seed where plain pruning froze actions |
| S110 | 110 | 3M | -10,000 | the same |
| S1dense | 1 | 1M | -2,000 | a line high enough to put many pairs below it, nested ones included |
| S1dense+fallback | 1 | 1M | -2,000 | one set edited: the most visited round-1 set of player 0 with a prunable action below the line and a positive regret gets every positive regret set to -1, so regret matching falls back to uniform there |
| S53i32floor | 53 | 2M | -10,000 | integer regrets at scale 1,000, floor -10,330 (Pluribus's ratio, 1.033 times the line) |

For each state, p 0.95 and 0.90, and players 0 and 1 (20 jobs): 2,000,000 independent draws
per mode of one traversal for that player from the frozen tables, restored after each. Each draw
tosses the pruning coin as the solver does (one coin per traversal). Modes: none (no coin);
plain; IW, with mode 3 on (its regret updates are mode 2's; its strategy sums are mode 3's).
Mode 2's strategy sums are plain's (the same draws in distribution).

**Exact expectations:** a full-width walk of the frozen tables (each chance outcome weighted by
its probability, each other-player action by its current probability, every traverser action
explored), following the traversal's rules for each coin, gives per slot the expected regret
update and the expected strategy-sum add under none, plain, IW mode 2 and mode 3.

**Categories.** Traverser regrets: *pruned* (below the line and prunable: round 1, the child not
terminal), *nested* (pruned, under another pruned action), *descendant* (under a pruned action,
not below itself), *sibling* (at a set with a pruned action), *fallback set*, *fallback
ancestor* (the traverser's sets above the edited one), *other*. Strategy sums of the other
player: *under (all)* (all of the expected add comes through a pruned traverser action), *under
(mixed)*, *clear*.

**Read per job and category:** slots; R = the expected update of the category relative to
none's (sum over slots of sign(E_none) times the update, over the sum of abs(E_none)), sampled
with its standard error for none, plain and IW, and exact for plain and IW; for IW, per slot z
= (sampled mean - E_none) / SE, as chi-square over degrees of freedom and the largest abs(z);
the walker check (sampled means against the walk's expectation for that mode, chi-square over
df, for plain and IW); the variance of the per-traversal update under plain and IW over none's.
Slots that move in fewer than 200 draws are left out of the z-scores.

**Read as confirming A for traverser regrets** (stated now): in S53, S110 and S1dense, the exact
IW R is 1 within 1e-9 in every regret category; the sampled IW R is within 3 SE of 1 in each;
the walker chi-square over df is below 1.5 for both modes (the walk matches the code); and no
IW abs(z) against E_none exceeds 6. **Refuting it:** any of those failing in those states.
Expected, stated now: plain's R is about 1 - p (0.05, 0.10) in pruned, nested and descendant,
and 1 elsewhere; the fallback set and its ancestors are biased under both plain and IW; in
S53i32floor IW's pruned R is above 1 for pairs near the floor; mode 2's sums under pruned
actions have R about 1 - p times the share under, and mode 3's R is 1. Z-scores within a
category share draws, so chi-square over df is a summary, not a test with exact levels.

## 2. Leduc tails at 1,000 seeds (item 5)

Arms: **A** none; **B** plain, p 0.95; **C** IW (mode 2), p 0.95. The four-thread test's settings
on one thread (threshold -10,000, warm-up 100,000, linear to 400,000 in steps of 20,000,
4,000,000 iterations). Seeds 1 to 1,000, each seed under all three (paired). Runs go in chunks of
10,000 iterations with a read of the tables after each (check 2 above).

**Failure:** exploitability at 4M above 2.5e-2 (the test's bound).

**Read per arm:** at 4M the mean, median, sd, p90, p95, p99 and max of exploitability; failures
with an exact (Clopper-Pearson) 95% interval; the same summary at 1M and 2M; mean CPU seconds of
a run's thread and wall seconds; pruned actions and traversals. Paired by seed: B - C, C - A and
B - A with standard errors.

**Freeze tracking.** Prunable pairs (round 1, child not terminal), read every 10,000 iterations
from the warm-up on. A pair is below when its regret is under the line; an episode is a run of
reads below; it recovers when a read finds it back at or above the line (censored at 4M
otherwise). In-support pair: a reference equilibrium (CFR+, 20,000 iterations) plays it at 1% or
more at a set it reaches with probability 1e-3 or more. Read per arm: pairs ever below (all,
in-support); in-support episodes per run; their length (median, p90, max); the share that
recover; in-support pairs that come back into play after an episode (current probability 5% or
more at a later read); the mean share of prunable pairs below the line; reads that find a set
with an action below the line and no positive regret (the uniform fallback). Episodes shorter
than 10,000 iterations can fall between reads.

**Timing:** runs go four at a time on the four cores, so the CPU seconds are the comparison.
Also a quiet check: seeds 1 to 10 of each arm, one run at a time on an idle container.

**The main conclusion to confirm** (stated now, whatever the 1,000 seeds show): "IW (C) fails
less often than plain (B), and C's p99 is below B's." **Fresh seeds** 1,001 to 1,500 under B and
C: confirmed if B's failures exceed C's with a one-sided Fisher exact p below 0.05 and C's p99 is
below B's. If seeds 1 to 1,000 show something else as the main finding, it is stated before the
fresh seeds run and checked there the same way.

## 3. Screening the alternatives (item 6)

On item 5's settings, paired by seed with A, B and C:

- **D:** plain, p 0.95, floor -10,330 (1.033 times the line, Pluribus's ratio).
- **E:** IW, p 0.95, floor -10,330.
- **F:** IW, p 0.90.
- **C3:** IW with mode 3, p 0.95 (the completed estimator of item 9).

**Stage 1:** seeds 1 to 200. **Drop rule (stated now):** an arm is dropped if, on seeds 1 to 200,
it fails 3 times or more (above 2.5e-2), or its mean exploitability at 4M exceeds C's by more
than 3 standard errors (paired by seed). Survivors run seeds 201 to 1,000 and are read as A to C.
Stage 1 is reported for every arm.

**Not run, with the reasons:**
- **G, a scaled or visit-normalised threshold:** with IW the threshold no longer biases the
  regret updates, only trades variance for traversal work, and `RESULT.md` found no threshold,
  fixed or scaled with t or sqrt(t), that separates Leduc's dominated actions from the
  in-support excursions. Neither item 1 nor the literature gives a rule to test (the dynamic
  thresholding of Brown, Kroer and Sandholm 2017 is on action probabilities in full-width CFR
  and, by its authors, prunes little with regret matching).
- **H, VR-MCCFR baselines (Schmid et al. 2019):** a variance reduction for sampled values,
  published for outcome sampling on Leduc. It keeps a baseline per (set, action) and does not
  cut traversal work, so it cannot beat C per CPU-second in a pruning role.
- **A fix for the uniform fallback** (prune only actions at probability 0): the fallback state
  is not reachable on one thread in exact arithmetic (AUDIT.md, item 1), so it would change no
  seed here; its effect is read in the frozen test, and the tail runs count the reads that find
  it.

## Compute (all in this container, $0)

| Experiment | Runs | Core-hours, estimated |
| --- | ---: | ---: |
| Frozen test | 20 jobs, 6M traversals each | about 0.5 |
| Tails A, B, C | 3,000 | about 7.5 (9 s a run) |
| Fresh seeds B, C | 1,000 | about 2.5 |
| Screen stage 1 | 800 | about 2 |
| Screen stage 2 | up to 3,200 | up to 8 |
| Quiet timing | 30 | under 0.1 |

The actual core-hours are reported with the results.
