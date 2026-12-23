# tools/n1: the neural ladder's N1 (heads-up short stacks)

The harness of `docs/research/runs/n1/PREREG.md`: arm (a), N0's MMD self-play
(`tools/n0`), on heads-up short-stack No-Limit Hold'em. $0: everything runs in one container.

| File | What it does |
| --- | --- |
| `spec.py` | the games, seeds, targets, alpha_end's ladder, the arm's settings (`arm`), the rolling late mixture's checkpoints and weights, the length rule |
| `nets.py` | the two forms (feed-forward, small transformer) and the export of a policy to the file the Rust agent plays (`engine/crates/policynet`) |
| `pushfold.py` | push-or-fold's exact score of a policy (`app/solver/pushfold.py`'s game), the logit equilibrium at a temperature and its floor table B(tau), alpha_end's rule |
| `flags.py` | the instability flags and 2.8's undertrained and stalled tests (section 9) |
| `train.py` | one training run: rollouts on `pokerscribe_engine.HuEnv`, N0's objective, checkpoints scored every A / 16, state saved and resumed |
| `queue.py` | the gate's and the screen's runs, several at a time, the first run stopped and resumed once on purpose |
| `plan.py` | Addendum 1's numbers from the development runs (speeds, lengths, sigma M, alpha_end, the safety valve, the exploiter hand counts N_e), written to `docs/research/runs/n1/plan.json` |
| `read.py` | the reads: push-or-fold gates, the screen, the exploiter pilot, the gate's two conditions |

```bash
# one run
python -m tools.n1.train --game pf20 --alpha-end 0.0125 --seed 1305901 --length 33554432 \
    --cap-hours 1.875 --out /tmp/pf20-dev
python -m tools.n1.train --game hu20 --form tf --alpha-end 0.0125 --seed 1305902 --length 1048576 \
    --cap-hours 1 --out /tmp/hu20-dev --blueprint /root/n1/bp/hu20/strategy-64000000.bps
# the registered runs (lengths, alpha_end and budgets from docs/research/runs/n1/plan.json),
# in Addendum 1's order: the screen, then the gate with the push-or-fold gates beside it
python -m tools.n1.plan --write
python -m tools.n1.queue screen --workers 4
python -m tools.n1.read screen
python -m tools.n1.queue gate --game hu20 --form ff --workers 3
python -m tools.n1.queue pf-gate --games pf20 pf10 --workers 1
python -m tools.n1.read pilot --form ff
python -m tools.n1.read pf
python -m tools.n1.read gate-h2h --form ff
python -m tools.n1.read gate-lbr --form ff
python -m tools.n1.read gate --form ff
# or, after the screen's read and Addendum 2, everything from the gate on in one detached chain
setsid nohup tools/n1/chain.sh docs/research/runs/n1/results/chain < /dev/null &
```

The full game's checkpoints play the tabular blueprint (`blueprint train`, section 8 of the
pre-registration) with the program `policynet` (build it with `cargo build --release --bin
policynet` in `engine/`, or point `N1_POLICYNET` at it). A run's folder holds `manifest.json`,
`metrics.jsonl` (checkpoint rows and window rows), `log.txt`, `done.json`, `mixture-<k>.json`
(the rolling mixture at checkpoint k), and, out of git, `state.pt` and the checkpoint weights.
Exit status 75 means the run stopped on SIGTERM with its state saved; start it again to resume.

Tests: `python -m pytest tools/n1/tests` (needs PyTorch, the module `pokerscribe_engine` and the
program `policynet`).
