# Plain against importance-weighted pruning on the lab: what is run and read (declared 3 Dec 2026)

Written before either run below was started. Manager Fred, 3 Dec 2026: evidence for Kevin's
choice before S1a's paid run (train with importance-weighted pruning or not). $0, this
container's 4 cores. Reported, not judged: nothing here passes or fails, and no decision follows
from it on its own. Background: the cfr README, "Pruning", and
`runs/phase8b/cfr_pruning/RESULT.md`.

## Why a new threshold

At S1a's -3M the lab hardly prunes: at 64M on k10, 943 of 9.5M prunable pairs were below -3M,
none preflop, holding 250 of 7.3e9 of the average weight. An A/B at -3M would compare two runs
that are nearly the same. The A/B needs a threshold that fires in the lab, inside the regret
noise of actions the runs play, as -10,000 is in Leduc (where such regrets reach about -20,800 by
4M).

**The threshold: -300,000 big blinds**, picked from the free check's 64M runs I and A (actions
both play at 1% or more, set weight 1,000 or more):

| Street | In-support regrets, lowest | Run-to-run noise, extreme | The same, 1 in 10,000 |
| --- | ---: | ---: | ---: |
| Preflop | -0.11M | -52,000 | -25,000 |
| Flop | -0.63M | -299,000 | -233,000 |
| Turn | -1.47M | -785,000 | -367,000 |

-300,000 lies inside the turn's noise band and at the edge of the flop's, and below anything
preflop plays. So pruning should catch dominated actions on every street and, on the flop and
the turn, some actions the runs play. The river is never pruned. Nothing else changes: the floor
stays at -3.1M, as in S1a.

## The runs

The free check's index spec (`runs/phase8b/s1a/free_check/index.json`: `six-lean`, 100 big
blinds, six players, k10, seed 1, 4 threads, integer regrets at scale 100, floor -3.1M, linear
weighting every 437,500 to 17.5M, pruning from 8.75M with probability 0.95), the threshold set to
-300,000, trained to 64M iterations by `blueprint train`, with this branch's build:

- **P**: plain pruning (`pruning_p.json`).
- **W**: the same with `"importance_weighted": true` (`pruning_w.json`).

P first, then W, alone on the 4 cores. With 4 threads a run is not repeatable to the bit, so P
and W differ by the threads' timing as well as by the option; the free check's I and A (two runs
of one spec at -3M) show how much that alone moves each reading.

**Seeds.** Training seed 1, as I and A. BR6 uses the free check's seeds (its allocation
`s1a-layout-free-check`: 1,301,907 to train the response, 1,301,908 to value it), used again
on purpose, as the full-average check did, so P, W, I and A are read on the same deals.
`respond` trains its response with pruning off, where this branch's cfr is the free check's bit
for bit (cfr's `golden.rs` fingerprints), so BR6 here reads as it read I and A.

## What is read and reported

1. **How much pruning fired**, from the trainer's lines (`train.jsonl`, the runs'
   `log.jsonl`): pruned traversals and actions, and by street the share of prunable regrets
   below -300,000 and at the floor, at each save and at 64M.
2. **What it froze:** on P's and W's 64M checkpoints, by street, the prunable pairs below the
   threshold, and of them those the run's own average plays at 1% or more (set weight 1,000 or
   more), with the average weight they hold. The scratch reader of the investigation
   (`runs/phase8b/cfr_pruning/probe/probe_regrets.rs`, `regrets`), unchanged, and beside it one
   more function in a copy of that file (`frozen`, kept in this folder): `regrets` applies no
   set-weight filter and doesn't sum the weight, so `frozen` adds those two. (Corrected on 3 Dec
   2026 at about 02:35 UTC, during P's training, before any reading: the first version said
   `regrets` alone did both.)
3. **BR6** on P's and W's 64M files with the free check's settings: `blueprint respond`, 256M
   iterations, 4 threads, seed 1,301,907, 1M valuation hands, valuation seed 1,301,908. Beside
   them, the free check's I (+3.89 ± 1.19 bb/100) and A (+5.51 ± 1.19), not rerun.
   Reported: each BR6 with its SE, and W minus P with the SE of the difference
   (sqrt(SE_P² + SE_W²)), next to I minus A (-1.61 ± 1.68).
4. **Time:** each run's training seconds and iterations a second, next to I's and A's.

If a run dies (the container's 2-hour limit on a background command), it is resumed from its
last save with the same command, as A was, and the resume is noted. Nothing is rerun on other
seeds.

## The trade-off (safeguard 1)

Named in `ROADMAP.md`, section 7, as T29: plain or importance-weighted pruning for S1a's paid
run. Neither saves time or memory over the other. Plain keeps a bias that can freeze actions the
equilibrium plays where the threshold lies inside their regret noise (in S1a, projected as a
tail risk late in long runs, on the turn). Importance weighting removes the bias at the price of
more variance on the actions below the line (in Leduc +0.40e-3 ± 0.10e-3 exploitability at 4M,
against 1.07e-2 without pruning). Its cost at scale is unknown until a run uses it: to Kevin.
