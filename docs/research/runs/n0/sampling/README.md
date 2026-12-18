# N0: a sampling or update method for 3-player Leduc (18 to 20 Dec 2026)

Development work toward arm (a) learning the rarely reached information sets of 3-player
Leduc at the frequent sets' pace with unbiased beliefs (the manager's brief of 18 Dec 2026,
after PREREG Addendum 7). Nothing here is a gate or screen result. Runs that train use the
`n0-fix-development` seeds (1,304,510 on, `docs/research/seeds.json`; smoke runs 1,304,999 of
`n0-development`); the exact computations use none. The findings are in `../RESULTS.md`,
"A sampling or update method for 3-player Leduc".

## What is in `tools/n0` (every option off by default; the registered configurations unchanged)

| Option (`spec.Config`) | What it does |
| --- | --- |
| `set_weight`, `count_floor`, `count_halflife` | Each sample's policy terms weighted by max(ν(I), floor)^-γ, ν(I) its set's visits an episode (a running count). In the critic form they weight the critic's regression instead |
| `explore`, `belief_halflife` | Every seat plays μ = (1 - ε) π + ε uniform; the beliefs (the other players' earlier actions), the action and the play after it are weighted back to π, the belief weight normalized per set by its running mean, so a set keeps exploration's extra visits but has π's beliefs and π's action values |
| `update: "critic"`, `policy_sets` | The critic form of the MMD update: an action-value network trained on the sampled decisions with the exploration weights; each update the policy is fitted, on `policy_sets` sets drawn uniformly from those seen, to MMD's closed-form step in logit space from the critic's advantages, so every set moves at the same pace |

Tests: `tools/n0/tests/test_n0.py` (the exploration ratios, the corrected action values against
the exact walk, the set weights, unit weights, the registered configurations unchanged, MMD's
closed-form step, the critic learning a fixed policy's values, bit-for-bit resume of both).

## Scripts

Each puts the repository on its path, so it runs from anywhere.

| Script | What it does |
| --- | --- |
| `dev.sh GAME CONFIG SEED LENGTH [ANCHOR]` | One development run of `configs/CONFIG.json` (D1 plus options) to `runs/GAME/CONFIG-SEED` |
| `watch.py [GAME]` | Each run's checkpoints: last iterate, linear average, entropy, τ and the sampling statistics |
| `visits.py GAME RUN...` | Where self-play's visits go by visit rate, the share set weights would give each band, and the immediate counterfactual regret there |
| `flow.py --game G --tau T --form pg/mmd/mmdw` | Exact expected dynamics (RK4): `pg` the reach-weighted policy gradient (what sampled self-play does in expectation), `mmd` mirror descent with every set at the same pace, `mmdw` mirror descent weighted by visit rate; `--explore`, `--trembling`, `--set-weight`, `--ceiling` change the rates or the values as the sampled options would; the rates are scaled to the on-policy total (a fixed learning budget) |
| `dump.py RUN OUT.npy` | A run's current policy as logits, for `flow.py --init` |
| `critic_check.py RUN` | A critic run's action values against the exact ones of its current policy, by visit rate |
| `oracle.py CONFIG SEED LENGTH OUT` | Diagnostic only: the critic form with the exact action values in place of the critic |

`flows/` holds each flow's output (one JSON line a report); `runs/` each run's log and
metrics (the saved states are not kept).
