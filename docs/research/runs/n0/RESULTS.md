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

M2 is MMD with Sokota et al.'s schedule: entropy α(t) = 0.05 sqrt(A / t), reverse KL to the
previous policy β(t) = 20 sqrt(t / A), learning rate 2.5e-4, A = L.

## What the harness showed working

- **Exact scoring**: the uniform policy scores as the `cfr` crate does on every game (Kuhn 2p
  0.4583, 3p 0.6875, Leduc 2p 2.3736, 3p 4.2037), a CFR+ equilibrium scores under 1e-4, and the
  environment's tensors are the scored ones (tests).
- **Resume** (5.0): each game's first screen run and first gate run were stopped by SIGTERM
  60 s in and resumed from their saved state. The first screen run of each game was rerun
  uninterrupted with the same configuration and seed: its 17 checkpoints (decisions,
  exploitability, entropy) equal the resumed run's exactly (Kuhn 2p, Kuhn 3p; Leduc 2p below).
- **Speed**: about 20,000 decisions a second on one core on every game run so far, scoring
  included: 2^24 decisions in 0.21 to 0.23 core-hours, far inside the caps (4 core-hours for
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
0.0038, 0.0359, 0.0377, 0.0192), entropy steady at 0.26 to 0.27 nats.

## 3-player Kuhn

**Screen** (PREREG Addendum 3). The same picture as 2-player Kuhn: every configuration other
than M2 fell under 5% of its starting entropy at some checkpoint while far above the target;
M2 kept 0.14 to 0.16 nats and ended at 0.024 and 0.016 (best checkpoints 0.013 and 0.015).

**Gate** (M2, seeds 1,304,011 to 1,304,013):

| Read at | Seed 1,304,011 | Seed 1,304,012 | Seed 1,304,013 | Median | Undertrained | Flags |
| --- | ---: | ---: | ---: | ---: | --- | --- |
| L = 2^24 (0.21 core-hours a seed) | 0.0209 | 0.0152 | 0.0128 | 0.0152 | 2 of 3 | divergence (3 of 3), cycling |
| 2L = 2^25 (0.43 to 0.48 core-hours a seed) | 0.0119 | 0.0242 | 0.0207 | **0.0207** | 1 of 3 | divergence, cycling |

**Fail.** Between L and 2L the checkpoints ranged from 0.008 to 0.051, entropy 0.10 to 0.12 nats.

## Diagnosis of the Kuhn failures (2.8: capacity, data, algorithm or compute)

- **Not capacity.** Single checkpoints of the gate runs reach 0.0038 (2-player) and 0.0064 and
  0.0078 (3-player), under both targets: the network represents policies that pass.
- **Not compute.** Doubling the length made both medians worse (0.0108 to 0.0253; 0.0152 to
  0.0207), and the 2L curves show no downward trend; the runs used about 12% of their caps.
- **Algorithm and data: the last iterate moves too much.** From one checkpoint to the next
  (2^20 decisions, about 270 to 430 updates apart) the exploitability changes by up to a factor
  of 5 in both directions while the entropy stays put: the policy wanders around the
  equilibrium at a floor of about 0.01 to 0.03, which fits noise from the sampled updates (1,024
  episodes an update, advantages normalized to unit scale in each minibatch, a constant
  learning rate). The entropy term's own bias (the regularized equilibrium's exploitability at
  α = 0.035 to 0.05) was not measured separately; the dips to 0.004 suggest it is not what
  holds the median up. The screen's other finding is that without a strong proximal term the
  self-play iterate cycles into near-pure policies: every PPO configuration and every MMD
  configuration but M2 collapsed on both games, including entropy 0.05 held constant (P1, M1).
- **Recorded as (a), implementation failure** (5.0's default: tuning and hyperparameters; the arm
  stays eligible). Nothing here shows a limit that persists across reasonable implementations
  and budgets. Candidates for a later attempt, none tested here and each needing its own
  pre-registration: larger batches or a decaying learning rate (the registered grid kept the
  rate constant so a run could continue past L), a faster-growing β, no per-minibatch advantage
  normalization late in training, or reading an average of recent iterates (5.1 scores the
  current policy, so this would be a change of the gate, the project owner's decision).
