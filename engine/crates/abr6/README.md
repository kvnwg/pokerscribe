# abr6: the learned exploiter's table and evaluation

ABR6 is the roadmap's learned best response (`docs/research/ROADMAP.md`, S0.2; Timbers et al.,
IJCAI 2022, "Approximate exploitability: learning a best response"): a policy trained by
reinforcement learning against a frozen target, in the real game, the target playing every other
seat. Its value against the target is a lower bound on the target's exploitability, as LBR6's
is. This crate is the Rust half: the table the learner trains at, what its network reads, the
size grids it chooses among, the network's forward pass and the evaluation match. The learning
is PyTorch (`tools/abr6`). Pre-registration and results: `docs/research/runs/s0/abr6/`.

## What is here

| File | What |
| --- | --- |
| `src/env.rs` | `TableEnv`: a batch of No-Limit Hold'em hands in lockstep, the learner in one seat (rotating hand by hand), the target in the others, played to the learner's next decision inside the engine. Deals and the target's draws come from one `cfr::Rng`, saved and restored for resume. The learner's reward is its real chips. |
| `src/features.rs` | `encode`: 704 values (`abr6-features/1`) from the learner's own cards and the public state only. The file's doc comment has the layout. |
| `src/grid.rs` | `Grid`: the learner's columns. Fold, check or call, then one column a raise: LBR6's size grids (`wide-t`, `fcpa`) made legal as LBR6 makes them, or the target's own menu at the decision (`menu`). `wide-t-before` and `wide-t-after` are the size grid on one side of the flop and the menu on the other. `wide-h`, LBR6-wide-H's held-out grid, is refused unless a registered gate asked for it (ROADMAP 2.6). |
| `src/target.rs` | The frozen target: a blueprint file (`blueprint:FILE`), or a fixed agent (`call`, `fold`, ...) for tests, or any agent name of `search::agents` (`any:NAME`, through `agent_target`; the trainer's binding knows it), behind one `Target` trait that also gives the menu at a decision. `small:SPEC` is SPEC with its folds to tiny bets after the flop cut to what such a bet deserves, `big:SPEC` SPEC with its calls of raises before the flop cut that are bigger than its menu knows, both measuring instruments. |
| `src/mlp.rs` | `Mlp`: the policy file (JSON written by `tools/abr6/train.py`) and its forward pass, tanh layers and a masked softmax. |
| `src/agent.rs` | The policy as an arena player: it rebuilds what it may see (`lbr6::visible_state`), encodes it and plays a column, sampled or greedy. |
| `src/eval.rs` | `evaluate`: the policy in one seat and the target in the others, every deal replayed from every seat (the arena's duplicate play), scored by LBR6's scorer: all-in equity (the main figure), the real chips and A6, each in bb/100 with its SE over deals; per-deal rows on request. |
| `src/cli.rs`, `src/bin/abr6.rs` | The `abr6` program. |
| `tests/env.rs` | 12 tests (below). |

## The program

```
cargo build --release --bin abr6
target/release/abr6 columns --grid wide-t
target/release/abr6 eval --policy policy-16.json --against blueprint:strategy-16000000.bps \
    --grid wide-t --deals 100000 --seed 1300571 --threads 4 --pick sample \
    --out eval.json --deal-rows eval.csv
```

`--grid wide-h` needs `--gate gate-NAME` naming an allocation of `docs/research/seeds.json`
whose name starts with `gate-`; anything else is refused before a hand is dealt.

`examples/moves.rs` shows what a trained policy does against a target and what each of its bets brings
(`docs/research/runs/adapting/README.md`).

## Tests

`cargo test --release -p abr6`:

- the features see no hidden card: every hidden card swapped, every value the same bit for bit;
- the arena player reads what the table reads: the same vector from `TableEnv` and from the
  arena's view;
- every grid's columns are legal and distinct, on random hands;
- the held-out grid needs a registered gate;
- the table repeats exactly from a seed and resumes from its saved generator;
- the learner sits in every seat;
- the menu grid offers exactly the target's own raises (a 3-player lab blueprint);
- the policy file is read as written;
- checking down against a caller is exactly even (actual and all-in equity 0; A6 within 4 SE);
- raising against a folder wins the blinds (exactly 125 bb/100 six-handed);
- a mixed grid is the size grid on its side of the flop and the menu on the other;
- `small:` changes nothing but folds to small bets after the flop, in the right proportion, for one hand as for a range.
- `big:` changes nothing but calls (and folds) against raises before the flop that are bigger than the menu's, likewise.

The Python side's tests (the trainer, resume bit for bit, the engine's forward pass against
PyTorch's) are in `tools/abr6/tests`.
