# N0: the diagnosis behind PREREG Addendum 7 (18 Dec 2026)

Development work of the session that fixed 2-player Kuhn's cycling and diagnosed 3-player
Leduc's divergence in the gate on the linear average (PREREG Addendum 6). Nothing here is a
gate or screen result. Runs that train use the `n0-fix-development` seeds (1,304,501 to
1,304,600, `docs/research/seeds.json`); the exact computations use none. The findings are in
`../RESULTS.md`, "Fixing 2-player Kuhn's cycling and diagnosing 3-player Leduc's divergence".

Each script puts the repository on its path, so it runs from anywhere:

| Script | What it does |
| --- | --- |
| `envcheck.py GAME PLAYERS EPISODES ...` | Plays a fixed random policy in `ToyEnv` and compares the mean payoffs, each set's visit frequency and the mean return after each (set, action) with the exact values of `ToyGame.score` and `ToyGame.walk`: does the training environment play the game the scorer scores? |
| `flow.py --game G --tau T` | The exact tabular MMD flow, z' = q(softmax z) - τ z (uniform magnet), by RK4: its fixed point is Part A's AQRE. `--init` starts it from a saved policy, `--form pg` weights each set's update by its self-play reach (the policy-gradient form). |
| `mflow.py --game G --tau T --rule copy/avg` | The same flow with a moving magnet: a copy of the policy every `--period`, or the running reach-weighted average. |
| `distill.py --game G --target Z.npy` | The capacity check: fits train.py's policy network to a target policy table over every information set by full-batch KL (each set weighted equally, or by its self-play reach) and scores the fit exactly. |
| `devrun.py --tables DIR <train.py's arguments>` | train.py's run, unchanged, that also saves the network's table and the linear average's at each checkpoint. `--fork FROM/state.pt` starts from another run's saved state; `--hold-alpha-from T` and `--hold-lr-from T` hold α or the learning rate from T decisions on; `--set-weight GAMMA` weights each sample's policy terms by n^(-GAMMA), n its set's samples in the minibatch; `--explore EPS` samples every seat's actions from (1 - EPS) π + EPS uniform, with each advantage weighted by π(a) / μ(a). Development variations, not configurations of the arm. |
| `tabular.py --optimizer adam/sgd ...` | train.py's run with the policy network replaced by a table of logits (stopped early: at the network's learning rate a table learns far more slowly, so it did not separate the causes). |
| `regret.py --game G TABLE.npy ...` | Each information set's immediate counterfactual regret, grouped by self-play reach. |
| `reachan.py GAME REFERENCE.npy TABLE.npy ...` | A table against a reference (the AQRE): regret, entropy and L1 distance by counterfactual and by own reach. |

`logs/` holds each computation's output as printed (one JSON line a report for the flows; one
line a checkpoint for the training runs).

## Seeds used (`n0-fix-development`)

| Seed | Run |
| --- | --- |
| 1,304,501 | Leduc 3p, D1 (tables at every checkpoint), paused at 1.44L to free a core for the gate and stopped there; the fork from its state at L with α held (`--hold-alpha-from`), stopped at 1.5L; also the `distill.py` initialization |
| 1,304,502 | Kuhn 2p, D1, the supporting run of Addendum 7, 7.2 (paused at 3.6L to free a core for the gate, then resumed); done at 8L, linear average 0.00280 |
| 1,304,503 | Kuhn 3p, the average magnet A1 and A2 (`average_magnet.md`) |
| 1,304,504 | Kuhn 2p, `tabular.py` smoke runs |
| 1,304,505, 1,304,506 | Leduc 3p, `tabular.py` with Adam and with plain gradient steps (stopped at L / 8) |
| 1,304,507 | Leduc 3p, D1 with `--set-weight 1` (stopped at 3L / 8) |
| 1,304,508 | 40,000-decision checks that `--set-weight 0` and `--explore 0` reproduce train.py exactly |
| 1,304,509 | Leduc 3p, D1 with `--explore 0.03` to L (`dev_l3_E1_1304509.log`), then continued from its state at L (`--fork`) to 1.5L, stopped there (`dev_l3_E1c_1304509.log`) |

The rest of the block is held.
