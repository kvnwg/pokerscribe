# (b)'s budgets at lab scale: the timing calibration (pre-registered, 3 Dec 2026, $0)

Objective: fixed iteration counts by kind of decision (flop, turn, river; pot of two or
multiway) at which Mark 4 (`search6`) takes about 1 s a solve on one container core, on the
purified lab R0 (PR #167's `p_lab` spec at 64M, purified, `read=never-all-in`), for the S1b
worker's comparison of candidate (b). The counts are flags (`iters=`, `miters=`) recorded in
every report. This sets a budget; it claims nothing about strength.

Method:
- Set: `search table-latency record`, six lab R0 seats (`blueprint:lab_r0.bps?read=never-all-in`),
  60 deals from seed 900 (never one of the S1b runs' seeds), 100 big blinds, every seat's
  flop, turn and river decisions.
- Runs: `search table-latency run`, the agent at every point in order (each seat's earlier
  solves cached, as in play), one thread (`--threads 1`, rayon's pool 1), guard 60 s (so no
  fallback), clock guard off, its leaf tables (16 lanes, 20,000 deals a leaf). The machine
  otherwise idle (4 cores; nothing else running).
- A solving decision is one over 50 ms (a cached solve answers in milliseconds); its time
  includes the ranges it needs.
- Step 1: the gate's pot-of-two iterations (400/300/1000 with its exploitability targets) and
  `multi=average` at the minimum, `miters=4096/4096/4096`.
- Step 2, from step 1's median solving time by kind: pot-of-two caps scaled by 1 s over the
  measured median (only down, never above the gate's); multiway iterations scaled the same
  way, rounded down to a multiple of 64 (the batch), never under the minimum 4,096 (if the
  minimum takes over 1 s, it is reported, not changed: the minimum is a strategy setting).
- Step 3: the step-2 counts run once on the same set: reported by kind (n, mean, median,
  p95, max), solves, fallbacks by cause, `unmet`, and `past_leaf` over decisions.

Decision rule: the step-2 counts are the proposal when every kind with at least 10 solving
decisions has its median solving time within 0.7 to 1.3 s in step 3; otherwise step 3's
figures are reported as they are, with the kinds outside the band named. Either way the S1b
worker chooses the counts for its pre-registration.

## Step 1's result and an addition (3 Dec 2026, 22:57 UTC, before step 3)

Step 1 (141 decisions, 60 deals): solving medians flop/two-player 268 ms, turn/two-player
3,745 ms, river/two-player 97 ms, flop/multiway 584 ms at 4,096 iterations; no multiway turn
or river in the set. Step 2 by the rule: `iters=400/80/1000` (the turn's 300 x 1000/3745,
rounded down; the flop and river stay at the gate's), `miters=6976/4096/4096` (the flop's
4,096 x 1000/584 rounded down to a multiple of 64; the turn and river unmeasured, kept at the
minimum).

Added: step 3b, the step-2 counts on a second, larger set (300 deals from seed 901), for the
multiway turns and rivers step 1 lacked and a larger sample of every kind. Its multiway turn
and river medians are reported; any count they would change is a proposal to the S1b worker,
not a change made here.

## Probe (3 Dec 2026, 23:15 UTC, after step 3b; a measurement, not a proposal)

Step 3 left the two-player turn at 3.76 s with a cap of 80, as at 300 in step 1: the 2%
exploitability target stops those solves first. One run with `iters=400/20/1000` on step 1's
set shows whether the turn's time follows its iterations below the target's stopping point.
