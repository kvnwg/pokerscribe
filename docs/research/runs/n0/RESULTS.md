# N0, arm (a): results

The neural ladder's first rung (`docs/research/ROADMAP.md`, 5.0 and 5.1), arm (a) only: PPO and
MMD self-play, one network pair shared by every seat, scored at each checkpoint by the exact
exploitability (NashConv / players, `cfr::exploitability` on the full tree) of the network's
current policy. Everything was fixed in advance in `PREREG.md` (committed before any run; its
addenda record each game's measured speed, screen and gate configuration before that game's
gate). $0, run in a cloud session's container (4 cores, one thread a run). Harness:
`tools/n0/README.md`. Per-run files: `results/` (metrics, manifests, logs; the saved training
states are not committed). Logged in `docs/research/experiments.md`, "N0".

## Summary

| Game | Target | Gate config | Length read | Seeds' final exploitability | Median | Flags | Result |
| --- | ---: | --- | --- | --- | ---: | --- | --- |
| Kuhn, 2 players | 0.005 | M2 | 2L = 2^25 (extended once) | 0.0192, 0.0253, 0.0253 | 0.0253 | divergence, cycling | **Fail** |
| Kuhn, 3 players | 0.01 | M2 | 2L = 2^25 (extended once) | 0.0119, 0.0242, 0.0207 | 0.0207 | divergence, cycling | **Fail** |
| Leduc, 2 players | 0.10 | M2 | L = 2^26 (no extension due) | 0.354, 0.326, 0.199 | 0.326 | divergence, cycling | **Fail** |
| Leduc, 3 players | 0.0688 | | | not run in this session | | | not run |

Arm (a) as registered passes none of the three games run. Each failure is recorded as (a),
implementation failure (5.0's default; the arm stays eligible): see the diagnoses below.

**Section 2.8's diagnosis** (PREREG Addendum 5, 16 Dec 2026; below) keeps every failure at (a)
and measures its causes. M2's fixed point is a logit quantal response equilibrium whose
exploitability, computed exactly, is a material part of each target (and above the 2-player
Kuhn target at L), and the sampled updates keep the last iterate 2 to 4 times above the
average of its own policies. Averages reach the targets on both Kuhn games (2-player: the moving magnet's linear
average, 0.0011 and 0.0020; 3-player: late learning-rate decay's, 0.0076 and 0.0073); no last
iterate does. On both Leduc games, late learning-rate decay halves the last iterate or better
(2-player 0.419 to 0.158, target 0.10; 3-player, run as time allowed, 0.602 to 0.296, target
0.0688), and nothing reaches the target in one L.

**The gate on the linear average** (PREREG Addendum 6, 16 and 17 Dec 2026; below) scores each
run's linear reach-weighted average instead of the network's current policy, one arm a game
from the diagnosis's screen, 3 fresh seeds, read where M2's annealing puts the entropy floor
under half the target. **3-player Kuhn passes** (median 0.00460 against 0.01) and **2-player
Leduc passes narrowly** (0.0954 against 0.10, one seed above). **2-player Kuhn fails as
written**: all three averages are under the target (median 0.00228), but one seed's cycles at
its last checkpoint, the noise-floor property section 7 noted. **3-player Leduc fails**: its
averages reach their lows at L (0.19 to 0.20, as on the screen) and then diverge, ending at a
median of 0.341 against 0.0688. The last iterate, reported beside the average, is flagged in every seed of every game.

**The fix of 2-player Kuhn and the diagnosis of 3-player Leduc** (PREREG Addendum 7, 18 Dec
2026; below). 2-player Kuhn's cycling came from its arm's moving magnet, which has no fixed point
for training to settle on (method, not a bug). Addendum 7 gave that game the arm that passed on
3-player Kuhn (D1), read at 8L by Addendum 6's own rule: **2-player Kuhn passes** (median 0.00270
against 0.005, no flag). 3-player Leduc's divergence is method too, with no bug: sampled
self-play moves each information set at the rate it is visited, the sets a best response steers
into are reached in at most one game in 100 to one in 10,000 (the most common, about one in
four), and the common ones settle against the rare ones' unsettled play, which grows more exploitable. No fix is registered; one
needs a change of arm (a)'s sampling method, Kevin's decision. **N0 stands at three games of
four**, 3-player Leduc failed as (a).

**A sampling or update method for 3-player Leduc** (18 and 19 Dec 2026; below): developed and
checked at $0, with no candidate reaching the target, so no Addendum 8 and no gate. Exact
flows show that moving every information set at the same pace takes the dynamics to the floor
while sampled self-play's visit-rate pace drifts; but reweighting samples cannot buy that pace
under a fixed learning budget, a critic learned from samples is too inaccurate at the rare
sets, and even exact values fitted into the network evenly were slow or unstable. Exploration
corrected back to the policy lowers the average up to L (3%: 0.151) but the drift after L
returns in all three runs read past L (slowly in one); they end 2.7 to 3.1 times the target.
N0 stays at three games of four, which Kevin read as enough for N1 on 18 Dec 2026; arm (a) is
unchanged, so N1 needs no rerun.

M2 is MMD with Sokota et al.'s schedule: entropy α(t) = 0.05 sqrt(A / t), reverse KL to the
previous policy β(t) = 20 sqrt(t / A), learning rate 2.5e-4, A = L.

## What the harness showed working

- **Exact scoring**: the uniform policy scores as the `cfr` crate does on every game (Kuhn 2p
  0.4583, 3p 0.6875, Leduc 2p 2.3736, 3p 4.2037), a CFR+ equilibrium scores under 1e-4, and the
  environment's tensors are the scored ones (tests).
- **Resume** (5.0): each game's first screen run and first gate run were stopped by SIGTERM
  60 s in and resumed from their saved state. The first screen run of each game was rerun
  uninterrupted with the same configuration and seed: its 17 checkpoints (decisions,
  exploitability, entropy) equal the resumed run's exactly (Kuhn 2p, Kuhn 3p, Leduc 2p).
- **Speed**: 18,000 to 22,000 decisions a second on one core on every game run, scoring
  included: 2^24 decisions in 0.21 to 0.26 core-hours, far inside the caps (4 core-hours for
  Kuhn, 40 for Leduc 2p). No run reached its cap.

## 2-player Kuhn

**Screen** (12 configurations x 2 seeds, 2^22 decisions; PREREG Addendum 2). Every
configuration carries a flag. Every PPO configuration (P1 to P6) and every MMD configuration
other than M2 fell to a near-deterministic policy at some checkpoint (entropy under 5% of its
start while far above the target; several ended at 0.4167, a pure policy's exploitability). M2
alone kept its entropy (0.25 to 0.29 nats, from 0.69) and reached 0.035 to 0.047 at the end
(best checkpoints 0.012 and 0.014).

**Gate** (M2, seeds 1,304,001 to 1,304,003):

| Read at | Seed 1,304,001 | Seed 1,304,002 | Seed 1,304,003 | Median | Undertrained | Flags |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| L = 2^24 (0.22 core-hours a seed) | 0.0064 | 0.0108 | 0.0126 | 0.0108 | 2 of 3 | divergence (2 of 3) |
| 2L = 2^25 (0.45 core-hours a seed) | 0.0192 | 0.0253 | 0.0253 | **0.0253** | 0 of 3 | divergence, cycling |

The extension was due at L (median above the target, 2 of 3 seeds undertrained) and fitted the
cap; at 2L no seed was undertrained, so the gate is read there. **Fail.**

Between L and 2L the checkpoints of each seed ranged from 0.004 to 0.059 (seed 1,304,001: 0.0064,
0.0082, 0.0100, 0.0184, 0.0085, 0.0115, 0.0126, 0.0086, 0.0271, 0.0221, 0.0349, 0.0246, 0.0175,
0.0038, 0.0359, 0.0377, 0.0192), entropy between 0.25 and 0.28 nats.

## 3-player Kuhn

**Screen** (PREREG Addendum 3). The same picture as 2-player Kuhn: every configuration other
than M2 fell under 5% of its starting entropy at some checkpoint while far above the target;
M2 kept 0.14 to 0.16 nats and ended at 0.024 and 0.016 (best checkpoints 0.013 and 0.015).

**Gate** (M2, seeds 1,304,011 to 1,304,013):

| Read at | Seed 1,304,011 | Seed 1,304,012 | Seed 1,304,013 | Median | Undertrained | Flags |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| L = 2^24 (0.21 core-hours a seed) | 0.0209 | 0.0152 | 0.0128 | 0.0152 | 2 of 3 | divergence (3 of 3), cycling |
| 2L = 2^25 (0.43 to 0.48 core-hours a seed) | 0.0119 | 0.0242 | 0.0207 | **0.0207** | 1 of 3 | divergence, cycling |

**Fail.** Between L and 2L the checkpoints ranged from 0.008 to 0.051, entropy 0.10 to 0.15 nats.

## Diagnosis of the Kuhn failures (2.8: capacity, data, algorithm or compute)

- **Not capacity.** Single checkpoints of the gate runs reach 0.0038 (2-player) and 0.0064 and
  0.0078 (3-player), under both targets: the network represents policies that pass.
- **Not compute.** Doubling the length made both medians worse (0.0108 to 0.0253; 0.0152 to
  0.0207), and the 2L curves show no downward trend; the runs used about 12% of their caps.
- **Algorithm and data: the last iterate moves too much.** From one checkpoint to the next
  (2^20 decisions, about 270 to 430 updates apart) the exploitability changes by up to 9 times
  (2-player) and 3.6 times (3-player), in both directions, while the entropy moves little: the
  policy wanders around the equilibrium at a floor of about 0.01 to 0.03, which fits noise from
  the sampled updates (1,024 episodes an update, advantages normalized to unit scale in each
  minibatch, a constant learning rate). The entropy term's own bias (the regularized equilibrium's exploitability at
  α = 0.035 to 0.05) was not measured separately; the dips to 0.004 suggest it is not what
  holds the median up. (Measured since, in section 2.8's diagnosis below: at M2's measured τ it is
  0.0058 at L and 0.0039 at 2L on 2-player Kuhn, 0.0074 at L on 3-player Kuhn: a material part
  of each target, and above the 2-player target at L.) The screen's other finding is that without a strong proximal term the
  self-play iterate cycles into near-pure policies: every PPO configuration and every MMD
  configuration but M2 collapsed on both games, including entropy 0.05 held constant (P1, M1).
- **Recorded as (a), implementation failure** (5.0's default: tuning and hyperparameters; the arm
  stays eligible). Nothing here shows a limit that persists across reasonable implementations
  and budgets. Candidates for a later attempt, none tested here and each needing its own
  pre-registration: larger batches or a decaying learning rate (the registered grid kept the
  rate constant so a run could continue past L), a faster-growing β, no per-minibatch advantage
  normalization late in training, or reading an average of recent iterates (5.1 scores the
  current policy, so this would be a change of the gate, the project owner's decision).

## 2-player Leduc

**Screen** (PREREG Addendum 4; 2^24 decisions a run, 0.21 to 0.26 core-hours). Leduc separates
the configurations less sharply than Kuhn: five are not ranked last. M2 first (0.238 and 0.411,
geometric mean 0.313), then P6 (0.90), P1 (0.94), P2 (1.03) and M4 (1.73); the other seven
diverged in both seeds or collapsed. The uniform policy is 2.37.

**Gate** (M2, seeds 1,304,021 to 1,304,023, L = 2^26, about 15,000 updates, 0.88 to 1.00
core-hours a seed against the cap of 40):

| Seed | Checkpoints L/4, L/2, L | Final | Undertrained | Stalled | Flags |
| --- | --- | ---: | --- | --- | --- |
| 1,304,021 | 0.256, 0.183, 0.354 | 0.354 | no | no | divergence, cycling |
| 1,304,022 | 0.237, 0.268, 0.326 | 0.326 | no | yes | divergence |
| 1,304,023 | 0.298, 0.392, 0.199 | 0.199 | yes | no | divergence |

**Median 0.326 against 0.10: fail**, with divergence (3 of 3) and cycling. Only one seed was
undertrained, so no extension was due. From L/8 on, every seed's checkpoints stayed between
0.16 and 0.46, entropy between 0.26 and 0.39 nats (falling slowly).

**Diagnosis.** The same picture as Kuhn at a higher floor: no downward trend over the last
three quarters of the run (not compute, at 2.5% of the cap), and the checkpoints change by up to
2.4 times between neighbours while the entropy moves little, which fits noise from the sampled
updates.
Unlike Kuhn, no checkpoint reached the target (best 0.164), so capacity is not ruled out by
these runs, though a 2 x 256 network for 936 information sets is unlikely to be the limit.
Recorded as (a), implementation failure.

## Section 2.8's diagnosis of arm (a) (PREREG Addendum 5, 16 Dec 2026)

Run as pre-registered in Addendum 5 (committed before any diagnosis run), on fresh seeds
(`n0-diagnosis`, 1,304,401 on), $0 in this container. It asks why M2's last iterate stays above
the target: the bias of M2's own fixed point, the noise of the sampled updates, or the length.
Targets unchanged. A screen of 2 seeds never promotes (2.3), so nothing here passes or fails a
gate. Per-game readings: `diagnosis/report_<game>.md` (`python -m tools.n0.report diag`); runs
in `results/diagnosis/`; the exact floors in `diagnosis/aqre_<game>.json`.

### What was run

- **Part A, the exact floor.** M2's expected update is stationary where every information set
  plays softmax(q / τ), q the action values given the set is reached: the logit agent quantal
  response equilibrium (AQRE), at τ = α σ M chips (α M2's entropy weight, σ the scale its
  per-minibatch advantage normalization divides by, M the largest payoff: 2 in Kuhn 2p, 4 in
  Kuhn 3p, 13 in Leduc 2p, 26 in Leduc 3p). `tools/n0/aqre.py` computes it on the full tree and
  scores it with the gate's scorer. Every point converged (largest residual 8e-8 against the
  tolerance of 1e-7; on Leduc 3p, solved matrix-free, 4.7e-6 against 1e-5). The solver takes
  Newton steps instead of the registered damped iteration: the same equation and residual
  test, recorded as a deviation (Addendum 5, 5.11).
- **The screen**: five arms, 2 seeds each (Leduc 3p: D0 and D1 only, as time allowed), at
  each game's L (A = L), every checkpoint scoring
  the last iterate and three reach-weighted averages of the policies (snapshots every A / 1024
  decisions; uniform, **linear (the primary)**, and exponential with a half-life of A / 16).

  | Arm | Change from M2 |
  | --- | --- |
  | D0 | none: the control on fresh seeds |
  | D1 | the learning rate decays as 1 / t from A / 16 (1/16 of it at A, 1/32 at 2A) |
  | D2 | 4,096 episodes an update instead of 1,024 |
  | D3 | moving magnet: α KL(π, ρ) in place of -α H(π), ρ a frozen copy of the policy replaced at every checkpoint (A / 16) |
  | D4 | D1 and D3 together |

- **Extensions** (2.8, at most one doubling, for an arm above the target with both seeds
  undertrained): Kuhn 2p D0, D1 and D4, Kuhn 3p D1. None was due on either Leduc game.
- **Resume**: the first job (Kuhn 2p D0, seed 1,304,401) was stopped by SIGTERM 60 s in and
  resumed from its saved state; every extension resumed from the state saved at L.

### Part A: the AQRE's exploitability against τ (chips)

| τ | Kuhn 2p | Kuhn 3p | Leduc 2p | Leduc 3p |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 0.170 | 0.205 | 0.457 | 0.470 |
| 0.5 | 0.112 | 0.132 | 0.225 | 0.236 |
| 0.3 | 0.0690 | 0.0737 | 0.129 | 0.129 |
| 0.2 | 0.0436 | 0.0437 | 0.0837 | 0.0793 |
| 0.15 | 0.0312 | 0.0305 | 0.0610 | |
| 0.1 | 0.0189 | 0.0188 | 0.0371 | |
| 0.07 | 0.0115 | 0.0125 | 0.0240 | |
| 0.05 | 0.00720 | 0.00859 | 0.0167 | |
| 0.035 | 0.00456 | 0.00567 | 0.0115 | |
| 0.025 | 0.00313 | 0.00367 | 0.00818 | |
| 0.017 | 0.00211 | 0.00213 | 0.00557 | |
| 0.012 | 0.00149 | 0.00135 | 0.00392 | |
| 0.008 | 0.00099 | 0.00085 | 0.00260 | |
| 0.005 | 0.00062 | 0.00053 | 0.00162 | |

Leduc 3p's grid stops at 0.2 (`diagnosis/aqre_leduc3_grid.log`; below it the matrix-free
steps slow down, 42 Newton steps for the last one to τ 0.1753); its floors at the measured τ
were solved directly (`diagnosis/aqre_leduc3.json`).

The floor B at D0's measured τ (the mean of its two seeds over the last L / 16 decisions of
its read length):

| Game | Target | D0's τ | B | F1 (5.6) |
| --- | ---: | --- | --- | --- |
| Kuhn 2p | 0.005 | 0.0425 at L; 0.0302 at 2L, its read length | 0.0058 at L; **0.0039** at 2L | at L above the target; at 2L a material part |
| Kuhn 3p | 0.01 | 0.0437 at L | **0.0074** | a material part |
| Leduc 2p | 0.10 | 0.175 at L | **0.072** | a material part |
| Leduc 3p | 0.0688 | 0.175 at L | **0.0673** | a material part (98% of the target) |

**On Kuhn the floor is where the uniform-magnet runs actually go.** Their exponential
averages, which smooth the noise away, end next to it: Kuhn 2p D0 0.0064 and 0.0056 at L (B 0.0058) and 0.0037
and 0.0051 at 2L (B 0.0039); Kuhn 3p D0 0.0075 and 0.0084 (B 0.0074) and D1 at 2L 0.0058 and
0.0045 (B 0.0048). On the Leduc games the averages have not reached it: Leduc 2p's are still
falling at L (D0 0.101 and 0.113, B 0.072), and Leduc 3p's stopped falling at about L / 2 and
ended between 0.27 and 0.41 (B 0.067), so there the noise, not the floor, holds them up. M2's iterates scatter around
a point whose exploitability is B: less noise brings the last iterate toward B, not under it,
and on Kuhn 2p at L, B alone is above the target.

### 2-player Kuhn (target 0.005)

| Arm | Read at | Last iterate | Geo. mean | Flags (seed 1; seed 2) | Linear average | Exponential | Uniform | Reaches the target | CPU hours |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| D0 | 2L | 0.0127, 0.0133 | 0.0130 | divergence; divergence | 0.0056, 0.0057 | 0.0037, 0.0051 (flagged) | 0.0098, 0.0098 | no | 0.48, 0.51 |
| D1 | 2L | 0.0191, 0.0256 | 0.0221 | divergence; divergence, cycling | 0.0058, 0.0059 | 0.0035, 0.0042 | 0.0098, 0.0098 | exponential | 0.49, 0.48 |
| D2 | L | 0.0225, 0.0174 | 0.0198 | divergence, cycling; divergence | 0.0100, 0.0094 | 0.0091, 0.0075 | 0.0158, 0.0156 | no | 0.25, 0.25 |
| D3 | L | 0.0134, 0.0289 | 0.0197 | divergence; divergence | **0.0011, 0.0020** | 0.0015, 0.0016 (divergence) | 0.0053, 0.0053 | **linear** | 0.26, 0.27 |
| D4 | 2L | 0.0121, 0.0246 | 0.0173 | divergence; divergence, cycling | 0.0016, 0.0013 (cycling in seed 2) | 0.0016, 0.0011 (flagged) | 0.0032, 0.0031 | uniform | 0.48, 0.49 |

At L, before the extensions: D0 0.0156 and 0.0139 (linear average 0.0096 and 0.0088), D1 0.0188
and 0.0120, D4 0.0125 and 0.0141 (linear average 0.0020 and 0.0020).

- **F1, bias**: B is 0.0058 at L, above the target, and 0.0039 at 2L, a material part.
- **F2, noise**: at 2L D0's linear average (0.0057) is under half its last iterate (0.0130), so
  the noise is a material cause (at L, 0.0092 against 0.0147: not quite half). Neither fix
  halves the last iterate: decay makes it worse at 2L (0.0221; 0.0150 at L), larger batches do
  not change it (0.0198).
- **F3, the magnet**: no arm halves D0's last iterate (D3 0.0197, D4 0.0173), but the moving
  magnet takes the averages far under the floor: D3's linear average 0.0011 and 0.0020, D4's
  0.0020 at L and 0.0016 and 0.0013 at 2L.
- **Diagnosis: rule 2, (a).** Only averages reach the target: D3's linear average (the
  primary), D4's uniform and D1's exponential. The last iterate needs further work, or the gate
  scores an average, which changes 5.1's measure and is the project owner's decision.

### 3-player Kuhn (target 0.01)

| Arm | Read at | Last iterate | Geo. mean | Flags (seed 1; seed 2) | Linear average | Exponential | Uniform | Reaches the target | CPU hours |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| D0 | L | 0.0191, 0.0197 | 0.0194 | divergence, cycling; divergence, cycling | 0.0103, 0.0110 | 0.0075, 0.0084 | 0.0174, 0.0180 | exponential | 0.21, 0.21 |
| D1 | 2L | 0.0114, 0.0105 | 0.0110 | divergence, cycling; divergence | **0.0076, 0.0073** | 0.0058, 0.0045 | 0.0124, 0.0121 | **linear**, exponential | 0.50, 0.46 |
| D2 | L | 0.0193, 0.0156 | 0.0173 | divergence, cycling; divergence, cycling | 0.0127, 0.0109 | 0.0094, 0.0086 (cycling in seed 2) | 0.0220, 0.0206 | no | 0.21, 0.20 |
| D3 | L | 0.0659, 0.0680 | 0.0670 | divergence, cycling; divergence, cycling | 0.0045, 0.0332 (flagged) | 0.0335, 0.0583 | 0.0061, 0.0184 | no | 0.23, 0.23 |
| D4 | L | 0.0061, 0.0468 | 0.0169 | divergence; divergence | 0.0019, 0.0072 (flagged in seed 2) | 0.0019, 0.0345 | 0.0064, 0.0068 | uniform | 0.23, 0.23 |

D1 at L: 0.0144 and 0.0096 (linear average 0.0111 and 0.0112).

- **F1**: B 0.0074, a material part.
- **F2**: D0's linear average (0.0107) is just over half its last iterate (0.0194); D1 (0.0110
  at 2L) and D2 (0.0173) do not halve it.
- **F3**: with three players the moving magnet alone is unstable: D3's last iterate swings
  between 0.010 and 0.066 from checkpoint to checkpoint (seed 1,304,427) and ends at 0.066 and
  0.068; its linear
  average is 0.0045 in one seed and 0.033 in the other. With decay (D4), one seed reaches 0.0061
  (linear average 0.0019) and the other ends at 0.047.
- **Diagnosis: rule 2, (a).** D1's linear average (the primary, 0.0076 and 0.0073 at 2L)
  reaches the target, as do D1's and D0's exponential averages and D4's uniform average. D1's
  last iterate at 2L, 0.0114 and 0.0105, is the nearest any last iterate came to a target.

### 2-player Leduc (target 0.10)

| Arm | Read at | Last iterate | Geo. mean | Flags (seed 1; seed 2) | Linear average | Exponential | Uniform | Reaches the target | CPU hours |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| D0 | L | 0.394, 0.446 | 0.419 | divergence, cycling; divergence, cycling | 0.124, 0.119 | 0.101, 0.113 | 0.175, 0.170 | no | 0.93, 0.97 |
| D1 | L | 0.151, 0.166 | **0.158** | none; none | 0.130, 0.170 | 0.115, 0.161 | 0.177, 0.213 | no | 1.16, 0.97 |
| D2 | L | 0.266, 0.208 | 0.235 | none; none | 0.185, 0.155 | 0.186, 0.146 | 0.205, 0.195 | no | 1.06, 0.86 |
| D3 | L | 0.805, 0.776 | 0.790 | divergence; divergence | 0.389, 0.315 | 0.481, 0.517 | 0.294, 0.230 | no | 0.97, 0.98 |
| D4 | L | 0.399, 0.419 | 0.409 | divergence; divergence | 0.250, 0.283 | 0.282, 0.414 | 0.209, 0.222 | no | 0.94, 0.98 |

- **F1**: B 0.072 at τ 0.175, a material part; D0's averages have not reached it at L.
- **F2**: here the noise is the main cause. D0's last iterate is 3.5 times its linear average.
  Decay (D1) cuts the last iterate 2.65 times, to 0.151 and 0.166, with no flag; larger
  batches (D2) 1.8 times.
- **F3**: the moving magnet fails. Once the magnet is copied from the current policy, the next
  iterates are pulled toward that noisy copy and drift: D3's last iterate (seed 1,304,447) goes
  0.41, 0.23, then 0.47 to 0.88 and ends at 0.80 (the other seed 0.78), and its averages climb
  with it; D4 ends at 0.40 and 0.42. The
  registered magnet, a hard copy of the last iterate every A / 16 (trade-off T7: one setting),
  chases the iterate's noise when that noise is large; Sokota et al.'s moves by geometric
  mixing.
- **Diagnosis: rule 3, (a), undertrained or mistuned**, in the direction of the step size and
  averaging: D1's last iterate improves on D0's 2.65 times, and D0's own linear average is 3.5
  times better than its last iterate. (The report's list also names D2: as written before the
  runs, it compares an arm's linear average, 0.169 for D2, with D0's last iterate, 0.419.) No
  arm or average reached the target; only one D1 seed was undertrained, so no extension.

### 3-player Leduc (target 0.0688), two arms

Run because time allowed (5.8): D0 and D1 (the first-ranked arm on 2-player Leduc other than
D0), 2 seeds each at L = 2^27 (A = L), about 20,000 decisions a second, 1.85 to 1.87
core-hours a run against the cap of 100. No arm (a) run had trained on 3-player Leduc before;
these two arms are a diagnosis, not its registered screen or gate.

| Arm | Read at | Last iterate | Geo. mean | Flags (seed 1; seed 2) | Linear average | Exponential | Uniform | Reaches the target | CPU hours |
| --- | --- | --- | ---: | --- | --- | --- | --- | --- | --- |
| D0 | L | 0.614, 0.590 | 0.602 | divergence, cycling; divergence | 0.277, 0.306 | 0.348, 0.413 (divergence in seed 2) | 0.271, 0.275 | no | 1.85, 1.86 |
| D1 | L | 0.329, 0.267 | **0.296** | cycling; none | 0.198, 0.200 | 0.232, 0.254 | 0.233, 0.237 | no | 1.86, 1.87 |

- **F1**: B 0.0673 at D0's τ (0.175): a material part, at 98% of the target, so M2's own
  fixed point at L sits just under it (0.0639 at D1's τ, 0.168). The runs are nowhere near
  it: their best average (D1's linear, 0.198 and 0.200) is about 3 times the target.
- **F2**: D0's linear average (0.291) is just under half its last iterate (0.602): the noise
  is a material cause. D0's last iterate was best around L / 4 (0.272 and 0.285) and rose over
  the second half (0.43 to 0.92), and its averages stopped falling at about L / 2.
- **Diagnosis: rule 3, (a), undertrained or mistuned**: decay (D1) halves D0's last iterate
  (2.03 times) and D0's linear average is 2.07 times better than its last iterate. No seed of
  either arm was undertrained, so no extension; the averages had stopped falling, so length
  alone is not what is missing at this setting.

### What the diagnosis shows

- **Every failure is (a), and its causes are now measured.** M2 as registered has two: its
  fixed point is a quantal response equilibrium whose exploitability (0.0039 to 0.0074 on Kuhn
  at the read lengths, 0.072 on Leduc 2p, 0.067 on Leduc 3p) is a material part of each
  target and on Kuhn 2p at L is above it; and the sampled updates keep the last iterate well
  above the average of its own policies (2.5 to 4 times its exponential average on Kuhn and
  Leduc 2p, 2 times its linear average on Leduc 3p). Nothing here shows a limit of the
  method (5.0's (b) needs one that persists across reasonable implementations and budgets): on
  both Kuhn games an arm reaches the target with an average, and on both Leduc games the
  screen's best change halves the last iterate.
- **What reached a target**: averages only. On Kuhn 2p, the moving magnet with the linear
  average (0.0011 and 0.0020, under a fifth of the target with both seeds); on Kuhn 3p, decay
  with the linear average (0.0076 and 0.0073). No last iterate did (nearest: Kuhn 3p D1, 0.0114
  and 0.0105 against 0.01).
- **What did not work as registered**: the moving magnet copied from a noisy last iterate
  (Kuhn 3p, Leduc 2p), and larger batches (no gain on Kuhn, 1.8 times on Leduc 2p).
  Decay helps the last iterate on both Leduc games (2.65 and 2.03 times) and Kuhn 3p, and
  hurts it on Kuhn 2p at 2L.
- **Next steps, each needing its own addendum** (none run here): whether a gate may score an
  average (5.1's measure; the project owner's decision); a magnet that does not chase noise
  (copied from the running average, or mixed in slowly as in Sokota et al.); decay together
  with averaging on both Leduc games, where no setting here came near the target; then a
  re-registered gate on 3 fresh seeds (`gate-n0`'s repeat span, 1,304,051 on).

### Deviations and checks

- Part A's solver: Newton steps on the registered equation (Addendum 5, 5.11). Leduc 3p's
  linear solves are matrix-free (GMRES on finite-difference products), tested against the dense
  solve on Kuhn 2p and 3p and matched on Leduc 2p (0.129032188 at τ 0.3, 0.037147637 at 0.1).
- Order: the Kuhn extensions ran beside Leduc 2p's last runs, and Leduc 3p D0 started before
  Leduc 2p's last D4 run ended (D0 does not depend on the ranking; the second Leduc 3p arm was
  chosen after it). Runs are deterministic given their seeds, so the order changed only the wall
  time.
- Leduc 2p's Part A leaves 4 information sets unreached (their counterfactual reach underflows)
  at τ 0.008 and 0.005 only, far below any measured τ; a set no opponent reaches cannot change
  the score.
- The harness's registered configurations train exactly as on main (a regression test with
  figures from main; checked bit for bit at full size on 2^18 decisions).

## The gate on the linear average (PREREG Addendum 6, 16 and 17 Dec 2026)

A $0 gate worker session, after section 2.8's diagnosis (PR #274). Addendum 6 was committed
(9ff0ab9) before any of its code or runs; its harness (6.6) is commit 1141b19. Runs started
later record the later commit then checked out; those commits changed only documents and run
files (each report's note), so every run used the same code. It registers a new gate of arm (a), 3 fresh seeds a game from `gate-n0`'s
repeat span, and reinterprets nothing: the gate runs above stay failed as recorded.

- **The policy scored**: each run's linear reach-weighted average (`avg_linear`), scored exactly
  at every checkpoint. The network's own policy (the last iterate) is scored beside it and
  reported, never judged (6.1; trade-off T11: a pass needs the run's snapshots, or a distilled
  average, to play).
- **One arm a game, from the screen** (6.2): Kuhn 2p D3 (moving magnet), Kuhn 3p D1 (learning
  rate decayed as 1/t from A / 16), Leduc 2p D0 (M2), Leduc 3p D1.
- **The read length** (6.3): where M2's own annealing puts the predicted AQRE floor at most half
  the target: 4L on Kuhn 3p and both Leduc games; L on Kuhn 2p, whose moving magnet does not
  have that floor as its fixed point.
- Targets, gate (median of 3 under the target, no instability flag), section 7's flags and
  section 5's extension rule unchanged; flags read on the scored average's own series (6.5).
  Each game read once (`python -m tools.n0.report gate-avg --game <game>`), its report saved
  as `gate_avg/report_<game>.md`; runs in `results/gate_avg/`.

### Summary

| Game | Target | Arm | Read at | Seeds' linear averages | Median | Gate flags | Result |
| --- | ---: | --- | --- | --- | ---: | --- | --- |
| Kuhn, 2 players | 0.005 | D3 | L = 2^24 | 0.00228, 0.00396, 0.00164 | 0.00228 | cycling (seed 1,304,051) | **Fail** |
| Kuhn, 3 players | 0.01 | D1 | 4L = 2^26 | 0.00468, 0.00460, 0.00455 | 0.00460 | none | **Pass** |
| Leduc, 2 players | 0.10 | D0 | 4L = 2^28 | 0.0893, 0.0954, 0.1085 | 0.0954 | none | **Pass** |
| Leduc, 3 players | 0.0688 | D1 | 4L = 2^29 | 0.448, 0.341, 0.337 | 0.341 | divergence (all three seeds) | **Fail** |

### 2-player Kuhn (target 0.005): fail, by the cycling flag

| Seed | Linear average | Its flags | Last iterate | Its flags (reported) | Uniform avg. | Exponential avg. | CPU hours |
| --- | ---: | --- | ---: | --- | ---: | ---: | ---: |
| 1,304,051 (stopped and resumed) | 0.00228 | cycling | 0.0179 | divergence | 0.00468 | 0.00378 | 0.344 |
| 1,304,052 | 0.00396 | none | 0.0286 | divergence | 0.00552 | 0.00582 | 0.328 |
| 1,304,053 | 0.00164 | none | 0.0304 | divergence, cycling | 0.00555 | 0.00119 | 0.344 |

- All three averages are under the target (median 0.00228, under half of it), and the moving
  magnet's averages repeat the screen's (0.0011 and 0.0020).
- **The gate fails as written**: seed 1,304,051's average cycles at its final checkpoint. Its
  last four checkpoints are 0.00161, 0.00258, 0.00226 and 0.00228: a range of 0.44 of their mean
  (the bar is 0.30) with a rising slope. This is the property section 7 noted once before any
  run ("a run already far under its target that fluctuates at its noise floor (say between
  0.0015 and 0.0025 on Kuhn) can raise them"), and it is applied as written. Recorded as (a).
- No extension: section 5 extends only a median above the target. The averages fell from R / 4
  to R / 2 (0.0055 to 0.0024, 0.0060 to 0.0035, 0.0052 to 0.0017) and then flattened (0.0023,
  0.0040, 0.0016 at R): none is undertrained or stalled.
- The last iterates stay 8 to 18 times the averages (0.018 to 0.030), each flagged for
  divergence. The averages' entropy is 0.25 to 0.26 against the network's 0.693 at t = 0.
- τ at the read length 0.0405 chips; Part A's floor does not apply (moving magnet, 6.3).

### 3-player Kuhn (target 0.01): pass

| Seed | Linear average | Its flags | Last iterate | Its flags (reported) | Uniform avg. | Exponential avg. | CPU hours |
| --- | ---: | --- | ---: | --- | ---: | ---: | ---: |
| 1,304,061 (stopped and resumed) | 0.00468 | none | 0.00618 | divergence | 0.00804 | 0.00302 | 1.194 |
| 1,304,062 | 0.00460 | none | 0.0112 | divergence, cycling | 0.00801 | 0.00384 | 1.188 |
| 1,304,063 | 0.00455 | none | 0.00475 | divergence | 0.00791 | 0.00294 | 1.187 |

- **Median 0.00460 against 0.01, no flag on the scored series: the gate passes** for 3-player
  Kuhn, arm (a), with the linear average as the measure (6.1, 6.5). The three seeds agree to
  within 3% (0.00455 to 0.00468), and the prediction registered in 6.3 was 0.0046.
- Every seed is still improving (2.8's undertrained, reported): 0.0112 to 0.0114 at R / 4,
  0.0073 to 0.0074 at R / 2, 0.0046 to 0.0047 at R.
- **The floor at the measured τ**: τ 0.0212 chips at the read length (predicted 0.0215); the
  AQRE there scores 0.00291 (`gate_avg/aqre_kuhn3.json`, Newton, residual 4e-11; predicted
  0.0030). The linear averages end 1.58 times it (the screen's ratio was 1.56).
- The last iterates are 0.0062, 0.0112 and 0.0048 (two under the target), each with divergence
  on its own series and one cycling: reported, not judged. The averages' entropy is 0.126 to
  0.128 against 0.693 at t = 0.
- CPU 1.19 core-hours a run (projected 1.0; cap 4).

### 2-player Leduc (target 0.10): pass, narrowly

| Seed | Linear average | Its flags | Last iterate | Its flags (reported) | Uniform avg. | Exponential avg. | CPU hours |
| --- | ---: | --- | ---: | --- | ---: | ---: | ---: |
| 1,304,071 (stopped and resumed) | 0.0893 | none | 0.485 | divergence, cycling | 0.101 | 0.148 | 5.37 |
| 1,304,072 | 0.0954 | none | 0.731 | divergence, cycling | 0.103 | 0.153 | 5.01 |
| 1,304,073 | 0.1085 | none | 0.414 | divergence | 0.0970 | 0.179 | 4.53 |

- **Median 0.0954 against 0.10, no flag on the scored series: the gate passes** for 2-player
  Leduc, arm (a), with the linear average as the measure. The margin is thin: the median is
  4.6% under the target and one seed (1,304,073) ends above it.
- The averages fell to R / 2 (0.099, 0.098, 0.088; 0.17 to 0.19 at R / 8), reached their lows
  between R / 2 and 3R / 4 (0.084, 0.086, 0.083) and ended a little above them; none is
  undertrained or stalled by 2.8's tests. Seed 1,304,073's last four checkpoints fall (0.120,
  0.117, 0.114, 0.109), so no cycling.
- **Above the prediction**: 6.3 expected 0.053 (the screen's ratio of 1.67 to the floor). The
  floor at the measured τ 0.0858 chips (predicted 0.0874) is 0.0307 (`gate_avg/aqre_leduc2.json`,
  Newton, residual 2e-11; predicted 0.0315), and the averages ended 2.9 to 3.5 times it. On
  Leduc the noise, not the entropy floor, holds the average up, as the diagnosis found at L.
- The last iterates stay at 0.41 to 0.73 (4 to 8 times the averages), each flagged; reported,
  not judged. The averages' entropy is 0.29 against 0.828 at t = 0.
- CPU 4.5 to 5.4 core-hours a run (projected 3.9; cap 40).

### 3-player Leduc (target 0.0688): fail, by divergence after L

| Seed | Linear average | Its flags | Last iterate | Its flags (reported) | Uniform avg. | Exponential avg. | CPU hours |
| --- | ---: | --- | ---: | --- | ---: | ---: | ---: |
| 1,304,081 (stopped and resumed) | 0.448 | divergence | 0.581 | divergence | 0.340 | 0.541 | 8.38 |
| 1,304,082 | 0.341 | divergence | 0.290 | divergence | 0.298 | 0.276 | 7.74 |
| 1,304,083 | 0.337 | divergence | 0.454 | divergence | 0.272 | 0.426 | 7.77 |

- **Median 0.341 against 0.0688, divergence in all three seeds' averages: fail.** Recorded as
  (a). No extension: the median is above the target but no seed is undertrained (all three are
  stalled by 2.8's test, having got worse over the last two doublings).
- **The averages turn at L.** They fall to their lows at L = R / 4 (0.187, 0.199, 0.187, where
  the screen's D1 ended at L: 0.198 and 0.200), then rise through 2L (0.307, 0.356, 0.298) to 4L
  (0.448, 0.341, 0.337). Trade-off T14 named this risk (4L had not been run; the screen stopped
  at L on this game) and the flags on the scored series catch it. The last iterates drift the
  same way: their mean over L / 2 to L is 0.27 to 0.28, over the last quarter of the run 0.32 to
  0.59 (range 0.22 to 0.76 over the run). The updates shrink as registered (D1's learning rate
  falls as 1/t, β grows; the KL each update moves falls from 1.2e-5 near L to 1.8e-6 near 4L),
  so the drift is slow and steady, not a jump; the linear average, which gives the late
  snapshots most of its weight, follows it.
- **The floor is not what holds it up.** τ at the read length 0.0756 chips (predicted 0.0842).
  Part A's homotopy converged at τ 0.1 (AQRE 0.0349) and failed at every point below it (0.09 to
  0.068, residuals 0.33 to 1.0; none is reported; `gate_avg/aqre_leduc3.json`, 5.8 core-hours),
  so the floor at 0.0756 is at most 0.0349 if it rises with τ as on every grid solved, and about
  0.025 by estimate (Leduc 2p's AQRE at that τ times the two games' ratio at τ 0.1, 0.939).
  The averages end 10 to 18 times that.
- The averages' entropy is 0.16 against 0.81 at t = 0. CPU 7.7 to 8.4 core-hours a run
  (projected 7.5; cap 100).

### Deviations and checks

- **Speed**: with four runs at a time, one core each, Kuhn 2p ran at about 13,500 decisions a
  second and Kuhn 3p at 15,700 (the first gate runs measured 18,000 to 22,000), so the Kuhn 3p
  runs took 1.19 core-hours each against the 1.0 projected; Leduc 2p took 4.5 to 5.4 core-hours
  a run against 3.9 projected, Leduc 3p 7.7 to 8.4 against 7.5. Every run stays far inside its cap (4, 40, 100).
- **The extension's flag is named `--doublings`** in `tools/n0/queue.py`, not `--extend` as
  6.6 wrote; it does what section 5 says (each doubling is its own call, read at the last length
  reached).
- **Floors are computed after each reading** into `gate_avg/aqre_<game>.json`, so the
  diagnosis's Part A files stay as the diagnosis left them; the report prints "not computed"
  for them, and the floor is added below each report as a note.
- Each game's first seed was stopped by SIGTERM 60 s in and resumed from its saved state (exit
  75, then resumed): Kuhn 2p, Kuhn 3p, Leduc 2p and Leduc 3p.
- **A container restart** at about 00:45 on 17 Dec ended every process (Leduc 2p seeds
  1,304,072 and 1,304,073 near their read length, Leduc 3p 1,304,081 near half of it and
  1,304,082 early). The queue was started again at 00:46 with the same command; each run
  resumed from the state saved at its last scored checkpoint, the lines written after it
  dropped (`train.py`). Runs are deterministic given their saved state (the resume checks
  above), so the restart changes only wall time; the CPU spent between the last checkpoint and
  the restart (under 5 minutes a run) was redone and is not in the runs' CPU figures.

## Fixing 2-player Kuhn's cycling and diagnosing 3-player Leduc's divergence (PREREG Addendum 7, 18 Dec 2026)

A $0 worker session in its container (4 cores), after the gate on the linear average. Its brief:
find why 2-player Kuhn cycled and 3-player Leduc diverged, say which part is method and which
is implementation, fix a plain bug with a regression test, register any change of method or
configuration as a new addendum before its gate, and run that gate. Development runs use a new
allocation, `n0-fix-development` (1,304,501 to 1,304,600); scripts and logs are in
`fix/` (`fix/README.md`). Nothing earlier is rescored: Addendum 6's gate stays as recorded.

### Summary

**2-player Kuhn: the cause is the method (the moving magnet), and the registered change
passes.** D3's magnet is a recent copy of the policy, so once the copy catches up nothing pulls
the policy toward a fixed point: the network's own policy never settles, and the linear average
flattens where the iterates' noise holds it (0.0016 to 0.0040). At that level a few ten
thousandths of a chip are 30% of the average, and the cycling test, read on the last four
checkpoints, tripped by chance in one seed of three. No bug: the averages and flags are
computed as registered. Addendum 7 (committed as 51070a5 with its harness and tests before any
of its runs) gives Kuhn 2p the arm that passed on 3-player Kuhn, D1 (uniform magnet, learning
rate decayed as 1/t from A / 16), read at 8L = 2^27 decisions by Addendum 6's own read-length
rule. **The gate passes: median 0.00270 against 0.005, no flag on any seed's scored series**,
within 4% of the registered prediction (0.0028).

**3-player Leduc: no bug; the cause is the method, and no fix is registered.** The training
environment plays the game the scorer scores, the exact dynamics of M2 converge to the floor
from the network's own policy, and the network can represent a policy at the target. What fails
is how sampled self-play spreads its updates. Each information set moves in proportion to how
often self-play visits it, and in 3-player Leduc the sets a best-responding opponent steers into
(its owner reaches them often, the other two players rarely lead there) are reached in at most
one game in 100 to one in 10,000, the most common in about one in four. The often-visited sets
settle first, tuned against the rarely visited ones' unsettled play; a best response exploits
that combination, and the policy gets more exploitable as training goes on. Holding the
temperature fixed does not stop it, so the annealing is not the trigger. Exploring 3% of the
time (a development run) lowers the average (0.124 at 1.5L) and delays the turn without removing
the drift. A fix needs a different sampling scheme, a change of method for which there is no tested candidate yet: section "What a
fix needs" below, and a decision for Kevin.

### 2-player Kuhn (target 0.005): why it cycled, and the gate of Addendum 7 (pass)

**Cause: method, the magnet.** D3 (Addendum 5) pulls the policy toward a copy of itself taken
every A / 16, not toward the uniform policy. When the copy equals the policy the pull is zero
whatever the action values are, so the dynamics have no fixed point at the AQRE (Addendum 6,
6.3) and the network's own policy keeps moving: on Addendum 6's gate it stayed at 0.018 to
0.030, 8 to 18 times the averages. The linear average fell to 0.0017 to 0.0035 by R / 2 and then
flattened at the iterates' noise. Section 7's cycling flag (range of the last four checkpoints
over 0.30 of their mean, slope not falling) measures that noise once the average is flat; one
seed of three crossed it (0.44). Section 7 noted this before any run. Nothing was miscomputed:
the averages and the flags are what their tests check, and the screen and the gate agree.

**The uniform-magnet arms do not cycle.** Their fixed point is the AQRE, whose floor falls as α
anneals, and on the screen their averages fell steadily (D0 and D1: 0.0088 to 0.0096 at L,
0.0056 to 0.0059 at 2L, no flag in any seed). They had not reached 0.005 by 2L because the floor
there (0.0038) is too close to the target; Addendum 6 read the other games at the length where
the floor is at most half the target and Kuhn 2p at L, because its arm had no such floor.

**The change (Addendum 7)**: Kuhn 2p runs D1 (as 3-player Kuhn did), read where 6.3's rule puts
it. With σM = 0.850 from D1's screen, the floor at 1.1 times the predicted τ is 1.32 of the
target at L, 0.85 at 2L, 0.58 at 4L and 0.41 at 8L, so R = 8L = 2^27 decisions, about 2.7
core-hours a run against the 4-hour cap. D1 rather than D0 because D1's learning rate falls as
1/t (128 times lower by 8L), so its iterates' noise shrinks as the floor falls, which 6.3's
prediction assumes. One game's change is legitimate under section 8 (each game is screened on
its own) and Addendum 6's choice of one arm a game, and within 5.0's rules: it drops no arm,
keeps every target and gate rule, and is a correctness gate like the others. D3 is not rerun and
nothing of Addendum 6's seeds is reused or rescored (7.3). Seeds 1,304,054 to 1,304,056, the
unused end of `gate-n0`'s repeat span. Read once with `python -m tools.n0.report gate-a7 --game
kuhn2`, the report saved as `gate_a7/report_kuhn2.md`; runs in `results/gate_a7/`.

| Seed | Linear average | Its flags | Last iterate | Its flags (reported) | Uniform avg. | Exponential avg. | CPU hours |
| --- | ---: | --- | ---: | --- | ---: | ---: | ---: |
| 1,304,054 (stopped and resumed) | 0.00270 | none | 0.0225 | divergence, cycling | 0.00452 | 0.00151 | 3.04 |
| 1,304,055 | 0.00262 | none | 0.0169 | divergence | 0.00443 | 0.00228 | 2.60 |
| 1,304,056 | 0.00279 | none | 0.0185 | divergence, cycling | 0.00460 | 0.00203 | 2.73 |

- **Median 0.00270 against 0.005, no flag on the scored series: the gate passes** for 2-player
  Kuhn, arm (a), with the linear average as the measure (Addendum 6, 6.1 and 6.5). The seeds
  agree within 6% (0.00262 to 0.00279), and 7.2's prediction was 0.0028.
- The averages fall at every doubling, as the development run did: 0.0090 to 0.0095 at L,
  0.0060 to 0.0062 at 2L, 0.0037 to 0.0041 at 4L, 0.0026 to 0.0028 at 8L. Every seed is still
  improving (2.8's undertrained, reported); no extension, since the median is under the target.
- **The floor at the measured τ**: τ 0.01494 chips at the read length (predicted 0.0150); the
  AQRE there scores 0.00185 (`gate_a7/aqre_kuhn2.json`, Newton, residual 1.7e-8; predicted
  0.00186). The averages end 1.42 to 1.50 times it (D1's screen ratio at 2L was 1.53).
- The last iterates stay at 0.017 to 0.023 (6 to 8 times the averages), each flagged for
  divergence and two for cycling: reported, not judged. The averages' entropy is 0.266 against
  0.693 at t = 0.
- CPU 2.6 to 3.0 core-hours a run (projected 2.7; cap 4). Every manifest records commit 51070a5,
  clean. Seed 1,304,054 was stopped by SIGTERM 60 s in and resumed (exit 75, then resumed).

### 3-player Leduc: why it diverges

**What was ruled out (no bug).**

- **The environment plays the scorer's game.** A fixed random policy was played in `ToyEnv`
  and compared with the exact values of `ToyGame.score` and `ToyGame.walk` (`fix/envcheck.py`):
  3-player Kuhn and 2-player Leduc on 400,000 games each, 3-player Leduc on 8 million. Mean
  payoffs, each set's visit frequency and the mean return after each (set, action) agree with
  the exact values within sampling error (3-player Leduc: payoffs within about 2 standard
  errors; the largest visit z-score 4.06 over 25,800 sets, the largest action-value z-score 4.5
  over 19,995 pairs, as expected for maxima over that many tests).
- **M2's exact dynamics converge to Part A's floor.** The tabular MMD flow, z' = q(softmax z) -
  τ z integrated exactly (`fix/flow.py`), reaches Part A's AQRE on every game: Kuhn 2p at τ
  0.0425, 0.00581 (Part A 0.0058); Kuhn 3p at 0.0437, 0.00738; Leduc 2p at 0.175 and 0.0858,
  0.0724 and 0.0307; Leduc 3p at 0.168, 0.0637 (Part A 0.0639). Below about τ 0.1 on Leduc 3p
  the flow stops settling (at 0.1 it wanders between 0.0353 and 0.0366 around the AQRE's
  0.0349; at 0.0756 between 0.026 and 0.031), but it stays near the floor, far under the
  target and far under the network.
- **The network's policy is in the flow's basin.** Started from the development run's policy
  at L / 2 (exploitability 0.239), the exact flow at that checkpoint's τ (0.238) goes to the
  same point as from the uniform policy: 0.0978 both.
- **Capacity is enough.** The 2 x 256 policy network was fitted to the AQRE at τ 0.168 (0.0637)
  by full-batch KL over every set (`fix/distill.py`): with every set weighted equally it scores
  0.0661 after 3,000 steps and 0.0626 after 6,000. Weighted by self-play reach (the weight
  sampled training gives a set), the same fit is slow: 0.508, 0.182, 0.093 and 0.081 after
  1,000, 2,000, 4,000 and 5,000 steps. The network can hold the floor; reach-weighted training
  reaches the rarely visited sets last.

**Where the excess sits.** Each set's immediate counterfactual regret (the most its owner
gains by changing play there alone, weighted by how often the others lead there; its sum over
a player's sets bounds that player's best-response gain) on the development run D1, seed
1,304,501, against the AQRE at τ 0.168, grouped by the set's counterfactual reach under each
policy (`fix/reachan.py`; regret in chips):

| Counterfactual reach | AQRE, τ 0.168 | Network at L / 4 | L / 2 | 3L / 4 | L |
| --- | ---: | ---: | ---: | ---: | ---: |
| under 10^-4 | 0.002 | 0.130 | 0.169 | 0.212 | 0.266 |
| 10^-4 to 10^-3 | 0.027 | 0.963 | 0.901 | 0.886 | 1.205 |
| 10^-3 to 10^-2 | 0.117 | 1.091 | 0.953 | 0.896 | 1.686 |
| 10^-2 to 0.1 | 0.135 | 0.407 | 0.238 | 0.200 | 0.137 |
| 0.1 and over | 0.034 | 0.103 | 0.059 | 0.039 | 0.025 |
| Exploitability | 0.0637 | 0.289 | 0.239 | 0.230 | 0.417 |

The sets the others often lead to (reach 0.01 and over, about 130 of 25,800) reach the AQRE's level
by L. The sets they rarely lead to keep 8 to 150 times the AQRE's regret, and that regret grows
from 3L / 4 to L while the frequent sets settle. By the owner's own reach, the regret sits where
the owner plays often (own reach 0.01 and over: 3.10 of 3.32 at L): the lines a best response
steers into by playing what the others' policies rarely see. The rise is in one seat's
best-response gain above all (seat 1: 0.20 at L / 2, 0.60 at L, 0.69 at 1.1L; seats 0 and 2
move from 0.27 and 0.25 to 0.35 and 0.30).

**Why it gets worse after L: the frequent sets settle against the rare ones.** Sampled policy
gradient moves each set in proportion to its self-play reach, so the frequent sets converge many
times faster than the rare ones. Once they have, they are tuned to the rare sets' unsettled
play, and that pairing is more exploitable than either the uniform policy or the AQRE. Three
checks:

- **Exact, no noise, no network.** Started at the AQRE for τ 0.168 (0.0637), the exact flow was
  run at τ 0.1 with only the frequently reached sets allowed to move (`fix/flow.py
  --move-above`). With the 130 sets of reach 0.01 and over moving, exploitability rises to
  0.0703, 0.0790, 0.0828, 0.0838 and 0.0844 at times 10 to 50, while the full flow at τ 0.1
  falls to about 0.036. With the 2,846 sets of reach 0.001 and over moving, it first falls to
  0.0549 and then rises to 0.0700 by time 50. Sharpening the frequent sets while the rare ones
  lag raises exploitability above both floors.
- **The temperature is not the trigger.** From the development run's saved state at L, a fork
  held α at its value at L (τ fixed) while the run itself continued M2's annealing, same
  seed and generators (`fix/devrun.py --fork --hold-alpha-from`). Their linear averages stay
  together: 0.215 at L, 0.221 and 0.220 at 1.06L, 0.237 both at 1.25L, 0.259 and 0.257 at
  1.44L; the last iterates scatter the same way (0.29 to 0.52). Addendum 6's three gate seeds
  were at 0.233 to 0.283 at 1.5L. The rise does not come from the falling temperature.
- **It starts at a fixed amount of learning.** Addendum 5's runs found D0 (constant learning
  rate) turning near L / 4 and D1 (its rate decayed from L / 16) near L, about the same
  cumulative learning rate: the clock of the dynamics, as the two-speed picture predicts.

**What was tried toward a fix, at $0 on development seeds.**

| Try | Seed | What it does | Result |
| --- | --- | --- | --- |
| Equal weight per set (`--set-weight 1`) | 1,304,507 | each set in a minibatch counts once, whatever its number of samples | no change to 3L / 8 (linear average 0.270 against D1's 0.267; last iterate 0.297 against 0.257); stopped. A minibatch has about 1,250 samples, so it rebalances only sets visited about once a minibatch or more; the problem sets are rarer |
| Exploration with the action reweighted (`--explore 0.03`) | 1,304,509 | every seat plays a uniform action 3% of the time, so rarely led-to sets are visited more; the advantage is weighted by π(a) / μ(a) | lower than plain D1 throughout. At L the linear average is 0.149 and the last iterate 0.164 (plain D1: 0.187 to 0.215 and 0.28 to 0.42). Continued from its state at L, the average kept falling to 0.124 at 1.44L and stayed there at 1.5L, where plain D1's had risen to 0.233 to 0.283; but its last iterate drifted up from 0.13 to 0.16 just after L to 0.18 to 0.21 by 1.5L, the drift plain D1 shows from L. Stopped at 1.5L (CPU 3.90 h in all). Exploration lowers the level and delays the turn; it does not remove the drift, and 0.124 is 1.8 times the target. It is also biased: the actions after each one are played by the exploring policy, so the action values are the explored play's, not π's |
| Hold the temperature at L | 1,304,501 (fork) | above | no change |
| Average magnet (Addendum 5's candidate) | 1,304,503 | magnet = the run's linear average, α 0.05 constant (A1) or 0.1 (A2), Kuhn 3p | A1 collapsed (entropy 0.03 to 0.07, the average rising to 0.50); A2 stalled at 0.16 to 0.19; the exact flow of the same rule on Leduc 3p at τ 0.3 does reach 0.018 (time 220), but the network version anchors to its poor early average. Not pursued |
| Tabular policy | 1,304,505, 1,304,506 | train.py with the network replaced by a table of logits (Adam, or plain gradient steps) | at the network's learning rate a table learns far more slowly (1.72 at L / 8 against the network's 0.37), so it could not separate the causes; stopped |

**What a fix needs.** The rarely led-to sets must learn on the frequent sets' clock while their
action values keep the beliefs of the policy being learned. The exploration run shows coverage
is part of it: more visits to the rarely led-to sets lower the average and delay the turn.
Exploration raises their visits, but exploring opponents also change the beliefs at those sets
(which hands reach them), so an unbiased version needs importance weights on the opponents'
earlier actions; applied in full, those weights take the visits back. The candidates are a
per-set self-normalized correction of those weights (exact in the toy games, where sets repeat;
in No-Limit only through an abstraction's buckets) or a different estimator altogether (a
counterfactual-value learner, as in deep CFR variants). Either is a change of arm (a)'s method,
not of its configuration, and it has not been tested here. Whether to develop one for N0, and
whether N0 may be read with 3-player Leduc failed, are Kevin's decisions (below).

### Deviations and checks

- **Development runs beside the gate.** When the gate started, the Leduc 3p development run
  (1,304,501), its fork with α held, the equal-weight run (1,304,507) and the Kuhn 2p
  development run (1,304,502) were running too, a load of about 7 on 4 cores. The fork and the
  equal-weight run were stopped, and the two development runs paused; later the exploration run
  (1,304,509) and the resumed Kuhn 2p development run ran beside the gate's three. Runs are
  charged by their own CPU time, so this changed only wall time (the gate took 3 h 55 min).
- **A commit during the gate.** 6628f1b (the diagnosis's scripts, logs and this folder's notes,
  `fix/`) was pushed while the gate ran. It changed no code the gate uses, and every gate
  manifest records 51070a5, clean.
- **The supporting development run** (Kuhn 2p, D1, 1,304,502, not a result) kept falling at
  every checkpoint after Addendum 7 was written: 0.0092 at L, 0.0058 at 2L, 0.0039 at 4L, 0.0033
  at 6L and 0.0028 at 8L (2.71 core-hours), in line with the gate's three seeds.
- **No OpenSpiel run.** The diagnosis checked the environment against the exact tree of the
  repository's own scorer (`cfr::exploitability`, checked against OpenSpiel in Phase 3), which is
  what the gate reads.

### What is left, and the decisions that are Kevin's

N0 stands at three games of four: 2-player Kuhn (Addendum 7), 3-player Kuhn and 2-player Leduc
(Addendum 6) pass on the linear average; 3-player Leduc fails (Addendum 6), recorded as (a),
implementation failure, with the arm eligible (5.0). It is not (b): the diagnosis names a change
of implementation (the sampling) that has not been tried. Nothing registered here would change
that result, so no Leduc 3p gate was run, and N1 was not started.

1. **Whether to develop a new sampling method for arm (a) on 3-player Leduc** (a per-set
   correction of explored play, or a counterfactual-value learner), with its own screen on
   development seeds and then its own addendum and gate. It is a change of the arm's method,
   not of its configuration, so it is not a routine choice within Addendum 6. $0 in a container;
   one Leduc 3p run to 4L is about 8 core-hours.
2. **Whether N0 may be read with 3-player Leduc failed**, and so whether N1 (section 5.2) may
   start. Section 5.1's gate is per game; the roadmap does not say whether a rung with one game
   failed as (a) is cleared.

## A sampling or update method for 3-player Leduc (18 and 19 Dec 2026)

A $0 worker session in its container (4 cores), after Addendum 7. Its brief: develop and test
a sampling or update method for arm (a) that lets 3-player Leduc's rarely reached information
sets learn at the frequent sets' pace with unbiased beliefs; check a candidate with the exact
tools before any gate; register one that works as Addendum 8, committed before its gate, and
gate it; otherwise write up what was tried and why it failed, in about two days. Development
runs use `n0-fix-development` seeds 1,304,510 to 1,304,524; code, scripts and logs are in
`sampling/` (`sampling/README.md`). Nothing earlier is rescored.

### Summary

**No method reached the target, so there is no Addendum 8 and no gate run.** N0 stays at three
games of four.

In plain words: sampled self-play moves each situation in proportion to how often it comes up.
Exact calculations (no sampling, no network) show that this alone drives 3-player Leduc's
drift. Started from a trained network's policy, the expected dynamics of sampled self-play get
more exploitable over time, in the same seat the real runs do, while the same dynamics with
every situation moving at the same pace go straight to the floor (that temperature's exact
equilibrium). So the fix is clear in principle: equal pace. Doing it from samples needs good
value estimates in situations that come up once in 1,000 games or less (most of the 25,800),
and a network that can be moved on all of them evenly. Neither held here. A learned critic's
errors in the rare situations are a third to a half of the size of what it measures, and even
with the exact values supplied (a diagnostic, not a method), fitting the network at an even
pace was slow at MMD's own step size and unstable when sped up. Reweighting the samples (by
visit rate, with a cap, or by exploring) cannot do it under a fixed learning budget: in the
exact dynamics it only slows everything, and the drift remains. Exploring with the explored
play weighted back to the policy (unbiased) helps in part: at 3% the linear average at L is
0.151 (plain D1: 0.187 to 0.215), the same as Addendum 7's biased 3% run (0.149), so that
run's gain did not come from its bias. But after L the drift returns: at 1.5L the averages
are 0.196 (3%), 0.179 and 0.216 (10%, two seeds), against D1's 0.233 to 0.283, with last
iterates up to 0.40 to 0.42. The lowest of them, 0.179, is 2.6 times the target, so a gate
would fail.

### What was built (`tools/n0`, every option off by default)

The registered configurations, their saved states and their readings are unchanged (tested);
46 tests pass.

- **Set weights** (`set_weight`, `count_floor`): each sample's policy terms weighted by
  max(ν(I), floor)^-γ, ν(I) its set's visits an episode from a running count. A weight that is
  constant over a set scales the set's whole update, so it changes how fast the set moves, not
  where it settles.
- **Corrected exploration** (`explore`): every seat plays μ = (1 - ε) π + ε uniform. For a
  decision at I, the product of π / μ over the other players' earlier actions (the beliefs at
  I) is divided by its running mean at I, so the set keeps exploration's extra visits but has
  π's beliefs; the advantage is weighted by π / μ for the action and every later one, so it
  estimates π's own action values. Checked against the exact walk on 3-player Kuhn (91
  set-action pairs: mean |z| 0.40, largest 2.40; without the correction, mean 11 and largest
  142) and in CI.
- **The critic form** (`update: "critic"`): an action-value network trained on the sampled
  decisions with those weights; each update the policy network is fitted, on 1,024 (or 4,096)
  sets drawn uniformly from those seen, to MMD's closed-form step in logit space, softmax((A /
  σ + β log π_old) / (α + β)), whose fixed point is the same AQRE. Every set moves at the same
  pace, and a logit moves by its action's advantage, whatever the action's probability.

### The exact dynamics

`sampling/flow.py` integrates the expected dynamics of the sampled updates on the full tree
(RK4, no sampling, no network). "Reach-weighted policy gradient" is what sampled self-play does
in expectation: each set moves in proportion to its visit rate, each logit in proportion to its
action's probability. Rates are scaled to the on-policy total, a fixed learning budget, so
times compare across rows. Started from the network policy of a development run at 0.47L
(S1, exploitability 0.409; seat gains 0.381, 0.563, 0.284), at that run's τ (0.287; the AQRE
there scores 0.122):

| Dynamics | Exploitability (time) | Seat 1's gain | What it shows |
| --- | --- | ---: | --- |
| Reach-weighted policy gradient (sampled self-play) | 0.409, 0.417 (120), 0.415 (200) | 0.563 to 0.607 | the drift is in the expected dynamics, in the seat that rises in the runs |
| Mirror descent, every set at the same pace (MMD's own flow) | 0.146 (2), 0.123 (10), 0.122 (34) | 0.563 to 0.125 | equal pace goes straight to the floor |
| Mirror descent weighted by visit rate | 0.409, 0.425 (140) | 0.563 to 0.610 | the logit form alone does not fix it: the pace does |
| The same with 10% corrected exploration | 0.408 (5), 0.409 (10) | 0.563 to 0.577 | exploration raises rare sets' visit rates a little; seat 1 still rises (stopped at time 10) |
| Policy gradient, set weights ν^-0.5, ν^-0.75, ν^-1 | 0.4096, 0.4087, 0.4096 (200) | 0.582, 0.570, 0.566 | under a fixed budget, weights only slow everything; seat 1 still rises |
| Visit rate capped at 10^-2 or 10^-3 (mirror descent), 10^-3 (gradient) | 0.407, 0.408, 0.409 (25) | 0.572, 0.568, 0.565 | the same |
| Policy gradient on the explored play's values and beliefs (Addendum 7's E1, which reweighted only the action), 3% and 10% | 0.424, 0.444 (150) | 0.610, 0.614 | E1's kind of exploration does not help in expectation either |

From Part A's AQRE at τ 0.168 run at τ 0.1, the reach-weighted gradient falls slowly (0.0637 to
0.0623 by time 200), with corrected exploration of 0, 10% or 30% alike (0.0628, 0.0627 and
0.0626 at time 40): near the floor the dynamics are stable; the drift comes from where the
network's training takes them. From the uniform policy at τ 0.168, exploration changes nothing
early (1.325 with 10% and 1.380 with 30% at time 1,000, against 1.321 without, from Addendum
7's `fix/logs/l3_pgflow_0.168.log`).

### Development runs (3-player Leduc, last iterate / linear average)

D1 plus the option named; L = 2^27; references: plain D1 on six seeds (the development run of
Addendum 7, the diagnosis's two to L, Addendum 6's gate's three to 4L) and Addendum 7's
3% exploration with only the action reweighted (E1, biased). Development seeds, never results.

| Run | 0.25L | 0.5L | 0.75L | 1L | 1.25L | 1.5L | 2L | Furthest checkpoint |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| D1 1,304,501 (fix/) | 0.289 / 0.336 | 0.239 / 0.239 | 0.230 / 0.210 | 0.417 / 0.215 | 0.442 / 0.237 |  |  | 1.4375L: 0.427 / 0.259 |
| E1 1,304,509, 3% uncorrected (fix/) | 0.281 / 0.345 | 0.212 / 0.218 | 0.187 / 0.174 | 0.164 / 0.149 | 0.161 / 0.131 | 0.202 / 0.124 |  | 1.5L: 0.202 / 0.124 |
| D1 1,304,463 (diagnosis) | 0.285 / 0.334 | 0.229 / 0.237 | 0.252 / 0.207 | 0.329 / 0.198 |  |  |  | 1L: 0.329 / 0.198 |
| D1 1,304,464 (diagnosis) | 0.274 / 0.338 | 0.217 / 0.237 | 0.246 / 0.200 | 0.267 / 0.200 |  |  |  | 1L: 0.267 / 0.200 |
| D1 1,304,081 (gate_avg) | 0.282 / 0.329 | 0.220 / 0.231 | 0.232 / 0.200 | 0.281 / 0.187 | 0.544 / 0.203 | 0.462 / 0.233 | 0.554 / 0.307 | 4L: 0.581 / 0.448 |
| D1 1,304,082 (gate_avg) | 0.265 / 0.333 | 0.243 / 0.231 | 0.239 / 0.200 | 0.376 / 0.206 | 0.376 / 0.242 | 0.490 / 0.283 | 0.502 / 0.356 | 4L: 0.290 / 0.341 |
| D1 1,304,083 (gate_avg) | 0.292 / 0.326 | 0.223 / 0.226 | 0.268 / 0.195 | 0.326 / 0.189 | 0.449 / 0.218 | 0.401 / 0.248 | 0.410 / 0.298 | 4L: 0.454 / 0.337 |
| C1 1,304,515 | 0.440 / 0.448 | 0.641 / 0.450 |  |  |  |  |  | 0.5L: 0.641 / 0.450 |
| C2 1,304,516 | 0.459 / 0.436 |  |  |  |  |  |  | 0.25L: 0.459 / 0.436 |
| C3 1,304,519 | 0.966 / 0.651 |  |  |  |  |  |  | 0.25L: 0.966 / 0.651 |
| O1 1,304,517 | 0.474 / 0.575 | 0.419 / 0.473 |  |  |  |  |  | 0.5625L: 0.394 / 0.453 |
| O2 1,304,518 |  |  |  |  |  |  |  | 0.1875L: 0.466 / 0.592 |
| O3 1,304,520 | 0.389 / 0.517 |  |  |  |  |  |  | 0.375L: 0.619 / 0.430 |
| O4 1,304,521 | 0.499 / 0.575 | 0.368 / 0.433 |  |  |  |  |  | 0.625L: 0.448 / 0.398 |
| S1 1,304,510 | 0.351 / 0.335 |  |  |  |  |  |  | 0.4375L: 0.454 / 0.264 |
| S2 1,304,511 | 0.546 / 0.400 |  |  |  |  |  |  | 0.3125L: 0.547 / 0.379 |
| T1 1,304,522 | 0.679 / 0.616 |  |  |  |  |  |  | 0.3125L: 0.762 / 0.612 |
| X1 1,304,512 | 0.269 / 0.336 | 0.288 / 0.238 | 0.198 / 0.212 | 0.229 / 0.191 | 0.236 / 0.182 | 0.280 / 0.179 | 0.281 / 0.187 | 2L: 0.281 / 0.187 |
| X1 1,304,523 | 0.255 / 0.335 | 0.224 / 0.223 | 0.241 / 0.194 | 0.332 / 0.191 | 0.341 / 0.205 | 0.391 / 0.216 |  | 1.5L: 0.391 / 0.216 |
| X2 1,304,513 | 0.361 / 0.348 |  |  |  |  |  |  | 0.4375L: 0.448 / 0.269 |
| X3 1,304,514 |  |  |  |  |  |  |  | 0.1875L: 0.374 / 0.447 |
| X4 1,304,524 | 0.287 / 0.331 | 0.191 / 0.219 | 0.229 / 0.170 | 0.249 / 0.151 | 0.366 / 0.169 | 0.400 / 0.196 |  | 1.5L: 0.400 / 0.196 |

- **Set weights** (S1, ν^-0.5; S2, ν^-1 with floor 10^-4; X2, ν^-0.5 with 10% exploration):
  each worse than plain D1 at the same point (S1 0.454 / 0.264 and X2 0.448 / 0.269 at 0.44L,
  where D1 is at 0.197 to 0.299 / 0.240 to 0.250; S2 0.547 / 0.379 at 0.31L against 0.249 to
  0.280 / 0.288 to 0.296). Weighting up a rarely visited set's few samples multiplies their
  noise, and the flows show the even pace bought this way costs the frequent sets more than it
  gives the rare ones.
- **Corrected exploration** at 10% (X1, two seeds), 3% (X4) and 30% (X3). Up to L it lowers
  the average a little at 10% (0.191 on both seeds; D1 0.187 to 0.215) and clearly at 3%
  (0.151, the same as E1's 0.149, so E1's gain to L did not come from its bias). After L the
  drift returns, later and more slowly than in D1: X1's first seed stayed near its low (0.179
  at 1.5L and 1.56L) and then rose slowly (0.187 at 2L); its second seed rose from L (0.205 at
  1.25L, 0.216 at 1.5L); X4 rose from 1.125L (0.169 at 1.25L, 0.196 at 1.5L, where E1 stayed
  at 0.124). D1's seeds read there: 0.203 to 0.242 at 1.25L, 0.233 to 0.283 at 1.5L, 0.298 to
  0.356 at 2L. The last iterates after L are 0.24 to 0.42 (D1 0.38 to 0.55), the highest at
  the end of each run that rose (0.39 and 0.40 at 1.5L). X3 (30%) learned more slowly
  (average 0.447 at 0.19L, where D1 is at 0.384 to 0.396) at about half again the CPU, and was
  stopped.
- **The critic form** (C1, 1,024 sets an update; C2, 4,096; C3, 4,096 with the critic's
  regression set-weighted and β a quarter): worse than D1 from the start (C1 0.44 / 0.45 at
  L / 4, 0.64 / 0.45 at L / 2; C3 diverged to 0.97). On C1's last state, at L / 2
  (`critic_check.py`, `checks/critic_check_C1_0.5L.log`; a check at 0.31L gave much the same),
  the critic's advantage errors (mean, in the units of the normalized advantage) are 0.010 to
  0.011 for sets visited more than once in 100 episodes, 0.029 between 10^-3 and 10^-2, and
  0.054, 0.079 and 0.102 in the three bins below 10^-3 (25,112 of the 25,800 sets), where the
  true advantages average 0.12, 0.19 and 0.29: the critic, a regression on the same samples,
  also learns each set at its visit rate. Weighting its regression by 1/ν (C3) made it diverge.
- **Exact values in place of the critic** (oracle diagnostics O1 to O4, `oracle.py`; not a
  method): the policy improves steadily at MMD's step size but slowly (O1's last iterate: 0.79,
  0.62, 0.52 and 0.47 at L / 16 to L / 4, 0.42 at L / 2, 0.39 at 0.56L; D1's is 0.22 to 0.24
  at L / 2), barely faster at four times the sets and a quarter of β (O2: 0.466 at 0.19L
  against O1's 0.519), unstable at that pace with a constant learning rate (O3: 0.33 at
  0.31L, then 0.62), and noisy at the original pace with a constant learning rate (O4: 0.37 to
  0.45 from L / 2). Per-set sample means of the corrected returns in place of the exact values
  (T1, an ideal sample-average critic with no network) did worse (0.68 at L / 4, 0.76 at 0.31L). So
  even exact values do not give the flow's result: fitting one network to a fresh draw of a few
  thousand sets each update, with targets that move, is a second barrier.

### Why it fails, as far as these tries show

1. **The drift is in the expected dynamics.** Sampled self-play's update, averaged over its
   samples, moves each set at its visit rate; from where training takes the network, that
   makes the policy more exploitable in exact arithmetic (first row above). The diagnosis of
   Addendum 7 is confirmed without noise or a network.
2. **Reweighting samples cannot buy an even pace.** The learning budget an update has is
   fixed (Adam scales the step); weighting rare sets up takes it from the frequent ones and
   multiplies the rare ones' noise. In the flows every reweighting only slowed the dynamics,
   with the drift still there; in the runs every one did worse than D1.
3. **An even pace needs per-set values, and those are the hard part.** Rare sets get few
   samples, so a critic trained on samples is poor exactly there (errors a third to a half
   of the signal), and the MMD step built on it wanders.
4. **Even exact values are not enough with this network fit.** Fitting the policy network to
   moving targets on a few thousand of 25,800 sets each update either crawls or swings.

What corrected exploration does in the runs (a lower level, and a drift after L that comes
later and slower) does not show in the expected flows, where it changes almost nothing (the
table above). Its gain is most likely less noise at the rare sets, which it visits more often,
not a change of the expected dynamics, so it narrows the problem without removing it.

### Deviations and checks

- **Development seeds**: 1,304,510 to 1,304,524 of `n0-fix-development` (listed in
  `sampling/README.md`; `seeds.json` updated), plus 1,304,999 of `n0-development` for smoke runs.
  No gate or screen seed was used.
- **Runs stopped early by design**: each development run was stopped (SIGTERM, state saved)
  once it was clearly behind D1 at the same point, to free its core; the furthest checkpoint of
  each is in the table.
- **A container restart** (about 21:00 UTC, 18 Dec) killed the three runs then going (X1 at
  1.81L, X1's second seed and X4 at L / 4). Each was started again with the same command and
  resumed from its state saved at its last checkpoint (the harness drops metric lines written
  after that save), so the work since then, a few minutes a run, was done twice.
- **The registered configurations are unchanged**: the new options are absent from their
  dictionaries, saved states and manifests (tested); no gate code or reading changed.
- **No OpenSpiel run**: every check is against the repository's exact scorer and walk.

### What is left, and the decisions that are Kevin's

N0 stands where Addendum 7 left it: three games of four pass on the linear average; 3-player
Leduc fails (Addendum 6), recorded as (a) with the arm eligible. Nothing here changes that.

1. **N1 needs no rerun.** Kevin decided on 18 Dec 2026 (`docs/research/MANAGER.md`) that the
   ladder moves on to N1 with N0 read at three of four games, this fix continuing in parallel,
   and N1 rerun if the fix changes arm (a) for two-player games. No fix was found and arm (a)
   is unchanged (every option here is off by default), so nothing here calls for a rerun. This
   session did not touch N1.
2. **Whether to continue on 3-player Leduc, and how** (Kevin's decision). What the evidence points to, with what
   each would take ($0, this container):
   - Gating corrected exploration as it is: not proposed. It lowers the level and delays the
     drift, but no run ends below 2.7 times the target, and all three read past L rose.
   - A per-set value estimator that uses rare sets' samples efficiently (the flows show an even
     pace then works): a different learner for arm (a), such as a critic with per-set or
     bucketed statistics, plus a policy fit that tracks every set evenly. Several days of
     development with no assurance; whether its No-Limit version would exist (buckets of an
     abstraction) is itself a question.
   - Arm (c), counterfactual-value learning (Deep CFR or ESCHER): regret matching's play at a
     set depends on the ratio of its regrets, not their size, so a rarely visited set changes
     its play as fast as a frequent one once its regrets are estimated. That is the property
     this work found missing; arm (c) is "low priority, small rungs only" by Kevin's decision
     (5.0), and N0's small games are such rungs.

## Status of the requirements (governance rule 6)

| Requirement | Status |
| --- | --- |
| Pre-registration, committed before any run | completed (`PREREG.md`, addenda 1 to 4 before the runs they govern) |
| Leduc 3p tabular reference (ES-MCCFR, 10^7 iterations, 3 seeds) | completed: median 1.377e-2, target 0.0688 |
| Harness: PPO and MMD, exact scoring at each checkpoint, checkpoint and resume, gradient clipping, entropy, KL and value-loss logging, tests in CI | completed (`tools/n0`, `toygames/src/rl.rs`, `ToyGame` and `ToyEnv`; CI passes) |
| Deliberate stop and resume of each game's first run | completed: first screen and first gate run of Kuhn 2p, Kuhn 3p and Leduc 2p; rerun check exact on all three |
| Kuhn 2p and 3p, 3 seeds, within 4 core-hours a seed | completed: both fail (medians 0.0253 and 0.0207) |
| Leduc 2p, 3 seeds, within 40 core-hours a seed | completed: fails (median 0.326) |
| Leduc 3p screen and gate | done in later sessions: screened in the diagnosis (D0, D1); gated on the average in Addendum 6 (fails). The registered last-iterate gate of M2 was not run |
| The league | unimplemented (PREREG T4): N0 ran plain self-play |
| Arms (b) and (c) | out of scope for this session |
| OpenSpiel numeric cross-check | not done (optional); the scoring is `cfr::exploitability`, checked against OpenSpiel in Phase 3 |
| Independent replication (5.0) | not done |
| Section 2.8's diagnosis, pre-registered (Addendum 5) before any diagnosis run | completed |
| Diagnosis harness (walk, averages, AQRE solver, arms D0 to D4), tests in CI | completed (32 tests in `tools/n0/tests`; registered configurations unchanged) |
| Part A, the exact floor: Kuhn 2p, Kuhn 3p, Leduc 2p | completed (14 temperatures and each arm's measured τ) |
| Screen D0 to D4, Kuhn 2p, Kuhn 3p, Leduc 2p, extensions by the rule | completed: rules 2, 2 and 3; all (a) |
| Leduc 3p, D0 and D1 (if time allowed), and Part A for it | completed: rule 3, (a); Part A at the two arms' τ and down the grid to τ 0.2 (matrix-free; the grid below 0.2 was stopped, unfinished, after 2 core-hours) |
| A re-registered gate for an arm that reaches a target | done as Addendum 6, scoring the linear average (the gate session's brief set the measure) |
| Addendum 6, committed before any of its code or runs | completed (9ff0ab9) |
| Its harness (6.6), tests in CI | completed (1141b19; CI passes) |
| Gate on the average, Kuhn 2p, 3 seeds | completed: fails (cycling on one seed; median 0.00228 against 0.005) |
| Gate on the average, Kuhn 3p, 3 seeds | completed: passes (median 0.00460 against 0.01) |
| Gate on the average, Leduc 2p, 3 seeds | completed: passes (median 0.0954 against 0.10) |
| Gate on the average, Leduc 3p, 3 seeds | completed: fails (divergence in all three seeds; median 0.341 against 0.0688) |
| The floor at each measured τ | Kuhn 3p and Leduc 2p completed; Leduc 3p bounded only (converged at τ 0.1, not below); not applicable to Kuhn 2p (moving magnet) |
| Why Kuhn 2p cycled, method or implementation | completed: method (D3's moving magnet); no bug |
| Why Leduc 3p diverged, method or implementation | completed: method (sampled self-play's uneven update rates across information sets); no bug (environment, exact dynamics, capacity checked) |
| A plain bug's fix and regression test | not applicable: no bug found |
| Addendum 7 (the Kuhn 2p change), committed before any of its runs | completed (51070a5), with new development seeds (`n0-fix-development`) and the gate's seeds in `seeds.json` |
| Its harness (`gate-a7` jobs and readings), tests in CI | completed (51070a5; Addendum 6's readings unchanged; CI passes) |
| Gate of Addendum 7, Kuhn 2p, 3 fresh seeds | completed: passes (median 0.00270 against 0.005, no flag) |
| A fix of Leduc 3p's divergence | blocked: the sampling and update methods developed on 18 and 19 Dec 2026 do not reach the target (below); a different learner would be needed, and whether to pursue one is Kevin's decision. No Leduc 3p configuration registered or gated |
| A sampling or update method for Leduc 3p (the brief of 18 Dec 2026) | completed as development, without a working candidate: set weights, corrected exploration and a critic form with an even-pace MMD fit, in `tools/n0` (off by default, tests in CI), checked by exact flows and 15 development runs |
| Addendum 8 and its gate | not done: no candidate worked, so none was registered (the brief's rule) |
| N0 on all four games | not passed: three of four (Leduc 3p fails, recorded as (a)). Kevin read N0 at three of four on 18 Dec 2026 and N1 proceeds (`docs/research/MANAGER.md`); the sampling work found no fix, so arm (a) is unchanged and N1 needs no rerun |

## Cost

$0: every run in a cloud session's container. CPU used by N0's training runs: about 5.5
core-hours for Kuhn (48 screen runs, 6 gate runs to 2L, 2 rerun checks) and about 8.7 core-hours
for 2-player Leduc (24 screen runs, 3 gate runs, 1 rerun check): 14.2 in all.

The diagnosis (16 Dec 2026), $0 in the same kind of container: 24.0 core-hours of training
(Kuhn 2p 3.96 with its extensions, Kuhn 3p 2.73, Leduc 2p 9.83, Leduc 3p 7.44), about 3.7 for
Part A (Leduc 3p 3.2 of it, Leduc 2p 0.4, Kuhn seconds) and about 0.4 for smoke runs and
the regression checks: about 28 core-hours.

The gate on the linear average (16 and 17 Dec 2026), $0 in the same kind of container: Kuhn 2p
1.02 core-hours (3 runs), Kuhn 3p 3.57, Leduc 2p 14.9, Leduc 3p 23.9: 43.4 core-hours of
training (the CPU redone after the container restart, under 5 minutes a run, not included).
The floors: seconds for Kuhn 3p, 0.12 core-hours for Leduc 2p, 5.8 for Leduc 3p's attempt; a
smoke run and the tests, about 0.2: about 49.5 core-hours in all.

The fix session (18 Dec 2026), $0 in the same kind of container: the gate of Addendum 7, 8.36
core-hours (Kuhn 2p, 3 runs to 8L); development training on `n0-fix-development` seeds, about
13.1 (Leduc 3p: D1 3.50, its fork with α held 1.21, exploration 3.90, equal weight 0.95, tabular
0.40; Kuhn 2p D1 to 8L 2.71; Kuhn 3p average magnet 0.31; smoke and equivalence checks about
0.1); the exact flows, the distillation fits, the environment check and the regret analyses,
about 5 to 6: about 27 core-hours in all.

The sampling development (18 and 19 Dec 2026), $0 in the same kind of container: development
training 18.0 core-hours on 15 runs (S1 1.06, S2 0.72, X1 4.57, X1's second seed 2.98, X2 1.03,
X3 0.71, X4 2.97, C1 0.83, C2 0.56, C3 0.51, O1 0.52, O2 0.24, O3 0.50, O4 0.59, T1 0.19, each
to its last checkpoint; the minutes redone after the container restart not included); the
exact flows, about 5; tests, the critic checks and smoke runs, about 0.5: about 23.5
core-hours in all.
