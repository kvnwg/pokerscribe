# N0: a sampling or update method for 3-player Leduc (18 and 19 Dec 2026)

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

| `summary.py` | The development runs beside the D1 references at matching checkpoints (the table in `../RESULTS.md`) |

`flows/` holds each flow's output (one JSON line a report; the `.npy` start points are not
kept); `runs/` each run's log and metrics (the saved states are not kept); `checks/` the
critic check.

## The development runs (3-player Leduc, `n0-fix-development` seeds)

Every run is D1 (`../fix/`, Addendum 7) plus the options named, started with `dev.sh` (the
oracle runs with `oracle.py`) at length 2L with A = L, and stopped by hand once clearly behind
D1 at the same point (each state saved), except the last three. Never a result.

| Seed | Run | Options |
| ---: | --- | --- |
| 1,304,510 | S1 | set weights ν^-0.5 |
| 1,304,511 | S2 | set weights ν^-1, floor 10^-4 |
| 1,304,512 | X1 | corrected exploration 10% |
| 1,304,513 | X2 | corrected exploration 10%, set weights ν^-0.5 |
| 1,304,514 | X3 | corrected exploration 30% |
| 1,304,515 | C1 | critic form, exploration 10%, 1,024 sets an update |
| 1,304,516 | C2 | the same, 4,096 sets |
| 1,304,517 | O1 | C1 with the exact action values (`oracle.py`, refreshed every 4 updates) |
| 1,304,518 | O2 | O1 with 4,096 sets and β's scale 5 (a quarter of D1's 20) |
| 1,304,519 | C3 | C2 with the critic's regression weighted by ν^-1 (floor 10^-4) and β's scale 5 |
| 1,304,520 | O3 | O2 with a constant learning rate |
| 1,304,521 | O4 | O1 with a constant learning rate |
| 1,304,522 | T1 | O4 with per-set sample means of the corrected returns in place of the exact values (`oracle.py --tabular 8192`) |
| 1,304,523 | X1 | X1's second seed, to 1.5L |
| 1,304,524 | X4 | corrected exploration 3% (E1's rate, unbiased), to 1.5L |

Smoke runs and tests used 1,304,999 of `n0-development`.
