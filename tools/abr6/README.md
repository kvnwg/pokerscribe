# tools/abr6: the learned exploiter ABR6

ABR6 (`docs/research/ROADMAP.md`, S0.2; Timbers et al., IJCAI 2022, "Approximate
exploitability: learning a best response") trains a policy by reinforcement learning against a
frozen target, in the real game, the target playing every other seat. What the policy wins is a
lower bound on the target's exploitability. The pre-registration is
`docs/research/runs/s0/abr6/PREREG.md`; results are in `docs/research/runs/s0/abr6/README.md`
and `docs/research/experiments.md`.

## Design

The games stay in Rust, the learning is PyTorch, as for N0 (`tools/n0/README.md`). On 3-player
Leduc the environment is the engine's `ToyEnv` with the fixed strategy's seats played in
Python (`leduc.py`), and every checkpoint is scored exactly by the engine (`ToyGame.score`). At
six-max the environment is the engine's `TableEnv` (`engine/crates/abr6`), which plays the
target's seats inside the engine; the policy is saved as JSON at every checkpoint and played in
the arena by the `abr6` program, whose forward pass is tested against PyTorch's.

The learner is PPO (Schulman et al., arXiv 1707.06347) on N0's networks and objective, with GAE
(arXiv 1506.02438) and exploring decisions: with chance 0.1, at most once a hand, a uniformly
random legal action, left out of the update with the hand's earlier decisions. PREREG section 2
has the settings and why.

The size grid is a parameter: `wide-t` (LBR6-wide-T's sizes), `fcpa`, `menu` (the target's own
raises at the decision) and `wide-h` (LBR6-wide-H's held-out sizes). `wide-h` is refused, here
and in the engine, unless `--gate` names a `gate-...` allocation of `docs/research/seeds.json`:
ROADMAP 2.6 holds that grid back for gates.

## Files

| File | What |
| --- | --- |
| `spec.py` | The pre-registered settings (L2 and T2), lengths, the five Leduc strategies and the reported one, the lab files and grids, every seed and match size. |
| `leduc.py` | 3-player Leduc against a fixed strategy: the strategies (uniform, call, raise, Dirichlet, ES-MCCFR), their exact references, the environment. |
| `table.py` | A thin wrapper over the engine's `TableEnv` and `abr6_policy_probs`. |
| `train.py` | One run: rollouts, PPO updates, checkpoints (Leduc scored exactly; six-max policies saved), state saved every checkpoint, every 10 minutes and on SIGTERM; resumed bit for bit. |
| `campaign.py` | The counted runs as one queue on this machine's cores, with the deliberate stop and resume. |
| `report.py` | Reads the counted runs against PREREG's rules: the Leduc medians and verdict, the lab ranking with paired SEs from the deal rows. |
| `diagnose.py` | Where a Leduc run falls short (exploratory): the immediate counterfactual regret at each of the learner's sets from an exact walk, by round, and the second round's raises with and without a pair. |
| `tests/test_abr6.py` | 11 tests: the strategies and references, the Leduc environment's payoffs against the exact values, GAE's closed forms, the table's repeat and resume, the held-out grid refused, the engine's forward pass against PyTorch's, the learner beating always-call, a run stopped and resumed ending bit for bit where an uninterrupted one does, a table run's policies read by the engine. |

## Running

```
cargo build --release --bin abr6 --bin lbr6                # engine/
cargo build --release -p blueprint --example six_max_lab   # engine/, for BR6 and lab files
pip install ./engine/crates/py                             # the bindings

python -m tools.abr6.train leduc --strategy dirichlet --seed 1300551 --out RUN
python -m tools.abr6.train table --against blueprint:LAB/strategy-16000000.bps \
    --grid wide-t --seed 1300561 --out RUN
python -m tools.abr6.campaign --root OUT --lab LAB --workers 4
python -m tools.abr6.report --root OUT --json results.json --md results.md
python -m tools.abr6.diagnose OUT/leduc-*/ --json diagnosis.json
```

One run uses one core (one PyTorch thread). A run stopped with SIGTERM saves and exits with 75;
the same command resumes it.
