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

**The fix** (`docs/research/runs/s0/abr6/PREREG_FIX.md`, 19 Dec 2026): L2 failed the Leduc
check on always-call and ES-MCCFR 10^4, because an action abandoned early is never learned
again. L3 (and T3 at the table) also puts the exploring decision in the policy's clipped
surrogate. Its weight is clip(pi_old(a) / mu(a), f, 1) when its normalized advantage is above
0, and the importance weight min(pi_old(a) / mu(a), 1) when not. The floor f falls from 1 to 0
over the run. L3 passes the check, and T3 still ranks the lab files as BR6 does. The options
(`explore_learn`, `explore_floor`, `explore_floor_down`, `explore_floor_end`, `entropy_floor`)
are off in L2 and T2, which run bit for bit as before.

The size grid is a parameter: `wide-t` (LBR6-wide-T's sizes), `fcpa`, `menu` (the target's own
raises at the decision) and `wide-h` (LBR6-wide-H's held-out sizes). `wide-h` is refused, here
and in the engine, unless `--gate` names a `gate-...` allocation of `docs/research/seeds.json`:
ROADMAP 2.6 holds that grid back for gates.

## Files

| File | What |
| --- | --- |
| `spec.py` | The pre-registered settings (L2 and T2; the fix's L3 and T3), lengths, the five Leduc strategies and the reported one, the lab files and grids, every seed and match size (the fix's seeds too). |
| `leduc.py` | 3-player Leduc against a fixed strategy: the strategies (uniform, call, raise, Dirichlet, ES-MCCFR), their exact references, the environment. |
| `table.py` | A thin wrapper over the engine's `TableEnv` and `abr6_policy_probs`. |
| `train.py` | One run: rollouts, PPO updates, checkpoints (Leduc scored exactly; six-max policies saved), state saved every checkpoint, every 10 minutes and on SIGTERM; resumed bit for bit. |
| `campaign.py` | The counted runs as one queue on this machine's cores, with the deliberate stop and resume. |
| `report.py` | Reads the counted runs against PREREG's rules: the Leduc medians and verdict, the lab ranking with paired SEs from the deal rows. |
| `fix.py` | The fix (PREREG_FIX): the screen's arms and stages on development seeds, the counted Leduc runs and lab rerun (the original campaign's names, the fix's seeds and configurations), and their report with T2 beside T3. |
| `diagnose.py` | Where a Leduc run falls short (exploratory): the immediate counterfactual regret at each of the learner's sets from an exact walk, by round, and the second round's raises with and without a pair. |
| `tests/test_abr6.py` | 14 tests (20 cases): the strategies and references, the Leduc environment's payoffs against the exact values, GAE's closed forms, the table's repeat and resume, the held-out grid refused, the engine's forward pass against PyTorch's, the learner beating always-call, a run stopped and resumed ending bit for bit where an uninterrupted one does (with the fix too), a table run's policies read by the engine; the fix off in L2 and T2 and its schedules, its loss on on-policy decisions equal to N0's, the explored weight, the fixed learner raising a pair against always-call. |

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

# the fix (PREREG_FIX): the screen, then the counted runs and their report
python -m tools.abr6.fix screen --root SCREEN --stage 1
python -m tools.abr6.fix leduc --root FIX
python -m tools.abr6.fix lab --root FIX --lab LAB
python -m tools.abr6.fix report --root FIX --json results.json --md results.md
```

One run uses one core (one PyTorch thread). A run stopped with SIGTERM saves and exits with 75;
the same command resumes it.
