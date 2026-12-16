# tools/n0: the neural ladder's first rung, arm (a)

N0 (`docs/research/ROADMAP.md`, sections 5.0 and 5.1) asks whether a network trained by
self-play reaches the tabular methods' exploitability on games small enough to score exactly.
Arm (a) is PPO and MMD (magnetic mirror descent) self-play. Everything here follows the
pre-registration, `docs/research/runs/n0/PREREG.md`: the targets, budgets, seeds, the twelve
configurations, the stopping rules and how results are read. Results go to
`docs/research/runs/n0/results/` and `docs/research/runs/n0/RESULTS.md`; every run is logged in
`docs/research/experiments.md`.

## Design

The games and the scoring are Rust, the learning is PyTorch. `ToyGame` and `ToyEnv` in the
engine's Python module (`engine/crates/py/README.md`, "Toy games for learners") wrap the
`toygames` crate: the environment plays 1024 games side by side, and the score is
`cfr::exploitability` on the full tree, the same NashConv / players the tabular references
report. The environment and the scorer share one encoding of the information sets
(`engine/crates/toygames/src/rl.rs`), so the network is scored on exactly the inputs it trained
on. This is the roadmap's question 11 proposal (games in Rust through bindings, PyTorch only
for learning); a pure Python game would be a second copy of the rules to keep in step, and a
pure Rust learner would need a second autodiff stack.

The learners are written from the papers: PPO from Schulman et al. (arXiv 1707.06347) with the
usual implementation details (separate policy and value networks, orthogonal initialization,
per-minibatch advantage normalization, gradient clipping), and MMD from Sokota et al.
(arXiv 2206.05825): the PPO objective plus a reverse KL to the previous policy and an entropy
term toward the uniform magnet, with the paper's deep-learning schedule. No code from other
implementations was copied.

## Files

| File | What |
| --- | --- |
| `spec.py` | The pre-registered games (target, L, cap, seeds), the twelve configurations P1 to M6 and the schedules. |
| `train.py` | One run: rollouts, PPO or MMD updates, a checkpoint every L/16 decisions scored exactly, window logs, saved state, resume. |
| `flags.py` | Section 5.0's flags (divergence, collapse, cycling, NaN) and section 2.8's undertrained and stalled. |
| `queue.py` | Runs the screen, the gate and the resume check as subprocesses, with the deliberate stop and resume. |
| `report.py` | Ranks a screen, reads a gate (median of 3 seeds, flags, extension due), reads the diagnosis (Addendum 5, 5.6: findings F1 to F3, rules 1 to 4) and the gate on the linear average (Addendum 6, 6.5). |
| `average.py` | Reach-weighted averages of a run's policies (uniform, linear, exponential), the behavioral form of mixing sequence-form strategies; scored beside the last iterate. |
| `aqre.py` | Part A of the diagnosis: the logit agent quantal response equilibrium at a temperature, solved exactly on the full tree (Newton steps along a homotopy; matrix-free above 5,000 logits) and scored. |
| `tests/test_n0.py` | The harness's tests (run in CI). |

## Running

```
python -m pip install ./engine/crates/py          # the engine module, with ToyGame and ToyEnv
python -m tools.n0.queue screen --game kuhn2 --workers 4
python -m tools.n0.report screen --game kuhn2     # the ranking; the first config goes to an addendum
python -m tools.n0.queue gate --game kuhn2 --config M2 --workers 3
python -m tools.n0.queue check --game kuhn2       # the first screen run again, uninterrupted
python -m tools.n0.report gate --game kuhn2 --config M2

# section 2.8's diagnosis (PREREG Addendum 5)
python -m tools.n0.aqre --game kuhn2                             # Part A's grid
python -m tools.n0.queue diag --games kuhn2 kuhn3 leduc2 --workers 4   # arms D0 to D4, 2 seeds
python -m tools.n0.report diag --game kuhn2                      # tau, findings, diagnosis
python -m tools.n0.aqre --game kuhn2 --taus 0.04246              # the floor at a measured tau
python -m tools.n0.queue diag --games kuhn2 --arms D0 --extend   # an extension due, to 2L

# the gate on the linear average (PREREG Addendum 6)
python -m tools.n0.queue gate-avg --games kuhn2 kuhn3 leduc2 leduc3 --workers 4
python -m tools.n0.report gate-avg --game kuhn3                  # median, flags, extension due
python -m tools.n0.queue gate-avg --games kuhn3 --doublings 1     # section 5's extension, to 2R
```

The diagnosis arms D0 to D4 are M2 with the changes in `spec.DIAG` (late learning-rate decay,
larger batches, a moving magnet copied from the policy at each checkpoint). Every run also
snapshots its policy and each information set's own reach every A / 1024 decisions
(`ToyGame.walk`, one exact tree walk) and scores the three averages at each checkpoint
(`avg_uniform`, `avg_linear`, `avg_exp` in `metrics.jsonl`, with each one's mean entropy over
information sets in `avg_<kind>_entropy`); the windows log the advantage scale σ that sets M2's
temperature τ = α σ M.

The gate on the linear average (Addendum 6) runs one arm a game (`spec.GATE_AVG`: Kuhn 2p D3,
Kuhn 3p D1, Leduc 2p D0, Leduc 3p D1) on fresh seeds at its read length R, with the schedules
anchored at the game's L, and scores `avg_linear`: the median of 3 seeds under the target, with
section 7's flags read on the average's own series (collapse with its own entropy). The last
iterate is reported beside it.

A run folder holds `manifest.json` (the configuration, seed, commit, extensions),
`metrics.jsonl` (checkpoints and windows), `log.txt`, `done.json` when it ends, and `state.pt`
(the saved state, not committed). A run saves at every checkpoint, every 10 minutes and on
SIGTERM (exit 75), and starts again from its saved state with the same command; a resumed run
ends bit for bit where an uninterrupted one does (tested). The queue sends SIGTERM on purpose to
each game's first screen run and first gate run once, records `interrupted.json`, and resumes
it. A run that ended is not run again; passing a longer `--length` with the same anchor extends
it (the 2.8 extension).

Limits are process CPU time, one thread per run (`torch.set_num_threads(1)`), checked at each
update: a run that reaches its cap scores a final checkpoint and ends with status `cap`.
