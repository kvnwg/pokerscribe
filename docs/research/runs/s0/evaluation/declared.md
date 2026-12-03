# Declared before the runs (3 Dec 2026)

Written and committed before any of the runs below produced a number. $0, this container.

## D1. Do same-seed training runs stay paired when the algorithm changes? (Leduc)

**Question.** Fred's point 3: with one thread a run is deterministic per seed. Does a candidate
trained on the same seed as its reference stay correlated with it, or does a change of
algorithm decorrelate it? And would random streams keyed on the history (chance and sampled
actions drawn from a hash of seed, iteration, traverser and the history) keep the pairing?

**Already known (seen before this declaration).** `runs/phase8b/cfr_pruning/logs/pruning_example.log`:
Leduc, one thread, 4M iterations, seeds 1 to 200, the crate's sequential stream. The
correlation of exploitability across seeds between no pruning and importance-weighted pruning
is -0.018, between none and plain -0.017, between plain and importance-weighted +0.124. So with
today's streams, a change that alters the trajectory leaves no pairing.

**Tool.** `engine/crates/cfr/examples/crn.rs`: a small external-sampling MCCFR on two-player
Leduc whose draws can come from one sequential stream (as the crate) or keyed on the history.
Variants: `base` (regret matching, the plain average), `linavg` (the average weighted by the
iteration: same draws, the control), `rmplus` (regrets floored at zero) and `linear` (regret
updates weighted by the iteration). `base` on seed + 1,000,000 is the independent reference.

**Run.** `cargo run --release -p cfr --example crn -- 201 300 1000000`: seeds 201 to 300 and
1,000,201 to 1,000,300 (outside the roadmap's block, as the pruning study's seeds 1 to 200
were; not used before), 1M iterations, one thread a run, the 4 cores in parallel. Log:
`crn_leduc.log`.

**Read.** For each stream and variant: the correlation r with `base` on the same seed, with a
95% interval (Fisher z, n = 100), and 1 - r as the share of the unpaired variance a paired
difference keeps.

**Expected** (a guess, not a test): sequential, `rmplus` and `linear` near 0 (|r| < 0.25),
`linavg` high (same trajectory); `base` on the other seed near 0 in both.

**What it decides.**
- Keyed r ≥ 0.5 on both `rmplus` and `linear`: keyed streams go into EVALUATION.md's ranked
  list as a lab experiment on the six-max trainer (an option, off by default, measured on the
  lab spec before any use; never in a paid run without Kevin).
- Keyed r ≤ 0.2 on both: matched seeds are dropped from the design; runs of different
  algorithms are treated as independent.
- Between: reported, with the cost of finding out at lab scale.
- Leduc is not six-max. Whatever the result, it says how the mechanism behaves, not the size
  of the correlation at six-max scale.
- Keyed `base` against sequential `base`: if their mean exploitabilities differ by more than
  2.5 SE (Welch), keyed streams change the algorithm's accuracy and that is reported first.

## D2. Training variance from the stored runs (post hoc, stated as such)

Not a test: the runs were read before (Fred's facts, `runs/phase8b/s1a/full_average/RESULT.md`),
so these are estimates, labelled post hoc. Method fixed here before the script runs: the
one-way random-effects model per metric, score of run k = algorithm mean + training effect
(sd σ_T) + evaluation error, the evaluation covariance of the run means taken from the
per-deal rows where they are kept (LBR6-wide-T: I, A, D on seed 1,301,909's 3,000 deals) and
from the reported standard errors elsewhere; σ_T² by the method of moments (truncated at 0),
its 95% interval by inverting the test of each σ_T on a grid (parametric simulation of the
statistic, 20,000 draws a grid point). Only runs of the same algorithm enter: I, A and D (the
full average; D equals I bit for bit on one thread). The snapshot means (C and `var-*`) are a
different algorithm and are left out of every estimate.
