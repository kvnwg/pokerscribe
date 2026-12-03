# cfr pruning: frozen regrets, and importance-weighted pruning (3 Dec 2026)

Manager Fred's #36, then the cfr PR he approved. $0, this container. Code:
`engine/crates/cfr/src/mccfr.rs` (`Pruning`), the tests in `engine/crates/cfr/tests/pruning.rs`
and `tests/parallel.rs`, the figures from `cargo run --release -p cfr --example pruning`.

## The question

The four-thread Leduc check with pruning (`tests/parallel.rs`: linear weighting to 400,000 in
steps of 20,000, pruning from iteration 100,000 at -10,000 with probability 0.95, 4 million
iterations, bound 2.5e-2 on exploitability) failed now and then: one run in 50 above the bound
(2.83e-2). The manager's guess: stale averages under pruned actions, since a pruned traversal
still adds the other player's strategy to the average. The brief: look deterministically (one
thread) at bad seeds against a good one, per information set; measure remedies on Leduc; check
whether the blueprint trainer has the same structure; then set the test from what is found.

## Method

An instrumented copy of `Mccfr` in a scratch worktree (`probe/mccfr_probe.diff`, never pushed
as code; the tests that drove it are `probe/probe_mech.rs` and, for the lab files,
`probe/probe_regrets.rs`). With the instrumentation off it reproduces seed 53's 2.5015e-2 bit for
bit. One thread throughout, so every run is the same each time and seeds pair.
- Bad seeds: 53 at 4M (2.50e-2), 40 at 4M (2.30e-2), 2 at 8M (2.92e-2).
- Good seed: 41 (0.998e-2). Typical seed: 1 (1.44e-2).
- Logs: `logs/probe/` (`mech_*.log`, `paths_*.log`, the threshold sweeps `cfr_*.log`, the
  first 200-seed table in `seeds200/`).

## Stale averages: refuted

- Only 6 to 13 traverser (information set, action) pairs are ever pruned after the warm-up.
- No averaged set gets even half of its unpruned post-warm-up updates through a would-be-pruned
  action (0 of about 930 sets, every seed). Those updates are 0.1% to 0.5% of all post-warm-up
  average updates.
- The same regret paths, averaged four other ways (unpruned traversals only; that,
  importance-weighted; post-warm-up only; the updates under would-be-pruned actions weighted by
  20): none fixes a bad seed. Seed 53's 2.50e-2 becomes 2.51e-2 to 2.89e-2; seed 2's 2.92e-2 at
  8M becomes 2.93e-2 to 4.12e-2; good seed 41's 0.998e-2 becomes 0.999e-2 to 1.25e-2. Fewer
  samples, no gain.

## The cause: frozen regrets of actions the equilibrium plays

**Where the best response gains.** On the bad seeds it is player 0's gain, and most of it sits in
one information set: a jack, checked, facing a raise in round 1.

| Seed | Share of player 0's best-response gain | The average there | The best response | Its regret at the end | Skipped, of the set's post-warm-up visits |
| --- | ---: | --- | --- | ---: | ---: |
| 53 (4M) | 65% (2.41e-2 of 3.72e-2) | folds 95% | calls | -10,214 | 43.5% |
| 40 (4M) | 58% | folds | re-raises | call -8,203, raise -3,092 | 47.6% |
| 2 (8M) | 54%, and 9% in the other jack set | folds | calls | -10,406 | 47.3% |

Seed 41 (good): no pruned action among its top sets, and its largest set holds 5% of the gain.
Seed 1 (typical): the same jack set comes first, with 15%, pruned 8%.

**Why.** -10,000 sits inside the regret noise of actions the equilibrium plays.
- Without pruning (seed 53, the same settings otherwise), the same jack actions go down to
  -20,800 by 4M and come back on their own (1.16e-2 at the end). Their lowest regret divided by
  sqrt(t) is about -17 to -19, at 4M and at 16M: noise that grows like sqrt(t).
- With pruning, once such an action crosses the line its regret moves only in the 5% of
  traversals that are unpruned: a twentieth of its natural rate, while the opponent adapts to
  its absence. Plain pruning's expected regret update is biased: it is (1 - p) times the
  unpruned one for an action below the line.
- This explains the earlier data: more iterations make it worse (the noise band grows past a
  fixed line); -15,000 and -20,000 keep the tail; -30,000 prunes in some runs only, and -100,000
  and below prune nothing.

**Leduc has nothing safe to prune.** Its only clearly dominated prunable actions (a king
checking behind, two sets) lose 0.005 to 0.014 an iteration without pruning: about -50,000 at
4M and -73,000 to -123,000 at 16M. That is the same band as the in-support excursions (about
-34,000 at 4M and -77,000 at 16M). No threshold, fixed or scaled with t or sqrt(t), separates
them at these lengths.

## Remedies

- **Averages on full traversals only, or importance-weighted:** measured above on identical
  regret paths. No gain (worse: fewer samples).
- **No pruning on traversals that update averages:** in external sampling every traversal
  updates the other player's averages, so this is no pruning.
- **A periodic unpruned pass:** there is one already (5% of traversals at random, as in
  Pluribus). The twenty-times-slower recovery is that pass's rate; raising its share is a
  parameter move.
- **A threshold scaled by the iteration count:** it would make freezes temporary, but Leduc
  gives no factor that prunes without catching the noise (above). Not run.
- **Importance-weighted pruning**, the remedy that targets the cause. Built (below).

## Importance-weighted pruning

`MccfrConfig::pruning(..).importance_weighted()`, off by default. In an unpruned traversal after
the warm-up, the regret update of each action that a pruned traversal would have skipped is
multiplied by 1 / (1 - p) (20 at 0.95), and so is every regret update of the traverser below it.
- **Unbiased.** One draw decides the whole traversal. An update that happens only in unpruned
  traversals happens with probability 1 - p, and its weight 1 / (1 - p) makes its expected size
  the unpruned one; every other update happens in every traversal, with weight 1. So the
  expected regret update is the unpruned one everywhere, and pruned MCCFR's guarantee holds.
- **Once per traversal.** An action below the line under another one is reached in the unpruned
  traversals only, like everything under the first, so its weight is 1 / (1 - p), not its
  square. The probe multiplied the weights (1 / (1 - p) squared there); the committed code
  counts each traversal once, and `tests/pruning.rs` pins it on a one-player ladder where two
  such actions sit one under the other (with the squared weight the test fails: -19,932 against
  -9,966). This PR's first draft squared it too; the review caught it before any figure here was
  taken. On seeds 53 and 110 the committed code gives the same exploitability with and
  without the squared weight, to the last digit, so the nested case is rare in Leduc.
- **Averages are unchanged** (the probe's "mode 3", which also weighted the average updates
  under such actions, added nothing measurable: mean 1.111e-2 against 1.113e-2, and was
  dropped).
- **Cost:** no extra traversal work; a per-action weight on the traverser's regret update where
  it applies. The extra variance stays on the actions below the line.
- **Off, nothing changes:** a run is the plain one bit for bit (the `golden.rs` fingerprints,
  recorded before the change, and `tests/pruning.rs`, which also checks that the option changes
  nothing before the warm-up or with a threshold no regret reaches, with float and integer
  regrets). Checkpoints write pruning as 0 none, 1 plain, 2 importance-weighted; a build before
  this one refuses a checkpoint with 2.

## The figures (the committed code)

Leduc under the four-thread test's settings, one thread, seeds 1 to 200, each seed under all
three (`cargo run --release -p cfr --example pruning`, `logs/pruning_example.log`):

| Pruning | Mean | sd | Max | Over 2.5e-2 | Over 1.8e-2 | Fewest pruned actions | Largest value gap |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| None | 1.073e-2 | 0.81e-3 | 1.326e-2 | 0 | 0 | 0 | 0.0019 |
| Plain | 1.454e-2 | 3.91e-3 | 3.961e-2 | 6 | 23 | 522,183 | 0.0019 |
| Importance-weighted | 1.113e-2 | 1.10e-3 | 1.503e-2 | 0 | 0 | 314,777 | 0.0019 |

- **Paired by seed** (standard errors): plain minus importance-weighted +3.41e-3 ± 0.28e-3
  (z 12.3); importance-weighted minus none +0.40e-3 ± 0.10e-3 (z 4.1), the price of the extra
  variance on the actions below the line; plain minus none +3.81e-3 ± 0.28e-3.
- **The six seeds over the bound with plain pruning** end at 1.13e-2 to 1.24e-2 with importance
  weighting:

  | Seed | Plain | Importance-weighted |
  | ---: | ---: | ---: |
  | 53 | 2.501e-2 | 1.166e-2 |
  | 103 | 2.515e-2 | 1.154e-2 |
  | 110 | 3.961e-2 | 1.131e-2 |
  | 127 | 3.081e-2 | 1.235e-2 |
  | 144 | 2.619e-2 | 1.155e-2 |
  | 179 | 2.641e-2 | 1.161e-2 |

- **4 threads** (the test's own run: seed 1, so only the threads' timing differs), 200 runs with
  importance weighting: mean 1.141e-2, sd 1.27e-3, max 1.550e-2, none above 1.8e-2, at least
  433,070 actions pruned in each, every value within 0.0021 of -0.085606. Plain pruning in the
  same run, from the investigation: 50 runs, max 2.83e-2, one above the bound.
- **Time:** a run takes the same time on one core with no pruning, plain or importance-weighted
  (8 to 9 s, seeds 1 to 4 in turn, `logs/timing_one_core.log`). Pruning saves nothing in Leduc.
- **Against the probe:** plain pruning's figures are the probe's to the digit (plain is
  unchanged). Importance weighting's match the probe's within rounding (mean 1.113e-2, max
  1.50e-2). "None" here is no pruning at all; the probe's -1e8 threshold drew the pruning coin
  and so walked other random paths (mean 1.066e-2, max 1.25e-2).

## The trainer and S1a

`blueprint::train` builds `cfr::Mccfr` from the spec's pruning, so the traversal is the same
code: averages added at the other players' nodes in pruned traversals too, the river exempt, no
correction. S1a also has the floor at -3.1M, 100,000 below the line, and integer regrets. Lab
check on the free check's two 64M index runs (I and A: k10, S1a's schedule scaled by 1/16,
-3M, floor -3.1M; `probe/probe_regrets.rs`):
- **At 64M pruning catches almost nothing.** 943 of 9.5M prunable pairs are below -3M, none
  preflop, with negligible average weight (250 of 7.3e9 before the river). None of them is
  played at 1% or more by the other run (set weight 1,000 or more).
- **Actions both runs play at 1% or more** (set weight 1,000 or more) bottom out at -0.11M
  preflop, -0.63M on the flop and -1.47M on the turn. The run-to-run noise
  (|R_I - R_A| / sqrt 2) reaches -52,000, -299,000 and -785,000 at the extreme, and -25,000,
  -233,000 and -367,000 at 1 in 10,000.
- **Projection, with the noise growing like sqrt(t):** at S1a's 1,024M (4 times the lab's
  length) the turn's extreme reaches about -3.1M on k10, which is the line. k200's 20-times-finer
  postflop buckets cut that by about sqrt 20, to about -0.7M. At the nominal 8e9 it is about
  -2.0M on k200. So for S1a the freeze is a tail risk late in long runs, on the turn, and absent
  at lab scale.
- **Stale averages in S1a:** lines that every bucket prunes get 5% of their average updates. If
  today's drifts run on linearly to 1,024M, 1,126 edges have 90% or more of their buckets below
  the line; their subtrees hold at most 8.9% of today's average weight (an upper bound). The
  other players' regrets under a line its owner no longer plays are frozen with or without
  pruning, so pruning changes how often a frozen strategy is added, not what is added. In Leduc,
  re-averaging showed nothing.

Phase 6's heads-up blueprint was trained with plain pruning (-3M big blinds, 512M iterations)
and passed its gate; nothing here re-judges it.

**Not decided here:** whether S1a's paid run uses importance-weighted pruning. That is Kevin's
choice before the run (Manager Fred, 3 Dec 2026), since the option changes the strategy wherever
pruning fires. For: it removes the bias, at no time cost. Against: untested at scale. The $0 lab
A/B that gives him evidence (a threshold that fires in the lab, plain against importance-weighted
on the same seeds, BR6 on both, and how much pruning fired) is pre-noted and run separately
(experiments.md).

## Files

- `probe/`: the probe (`mccfr_probe.diff`) and its two drivers, a record (not compiled).
- `logs/probe/`: the probe's logs. `seeds200/` is the first 200-seed table (`m0` plain, `m2`
  importance-weighted with the squared weight on nested actions, `m3` also weighting averages,
  `np` "no pruning" as a threshold of -1e8, which draws the pruning coin and so walks another
  random path than no pruning at all; `t4_m2.log` the 200 four-thread runs). The probe applied
  the weight in another order (to the action's value, not its regret step), so its figures
  differ from the committed code's in the last digits even where nothing is nested.
- `logs/pruning_example.log`: the committed example's output, the figures above.
