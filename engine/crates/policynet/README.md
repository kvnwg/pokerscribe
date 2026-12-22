# policynet: neural agents for heads-up short stacks (N1)

The engine side of the neural ladder's rung N1 (`docs/research/runs/n1/PREREG.md`): the game a
network trains on, the observation it reads, a plain Rust forward pass of the trained network,
and the agent that plays a mixture of networks in the arena and against LBR.

- `game`: the four games, `pf20`, `pf10` (push-or-fold at 20 and 10 big blinds) and `hu20`,
  `hu10` (the full game with Phase 5's small menu, `Menus::small()`), blinds 50 and 100. The
  action head has 5 columns: fold, check or call, the menu's first and second raise size, all
  in. `column_actions` maps a state's menu actions (`Menus::labelled_actions`) onto them.
- `encode`: the observation, 389 numbers: 7 card slots of 18 (suits renamed to a standard
  form, so hands that differ only by suits read the same), 10 hand features (strength and made
  hand's category, exact), 24 action slots of 10 (raises by their real size, so a bet off the
  menu is seen as it is) and 13 state numbers (street, button, pot, both stacks behind, the
  amount to call, raises this street, both players' chips committed).
- `env`: `HuEnv`, many hands side by side for training (the Python module's `HuEnv`). When both
  players are all in before the river the payoff is the equity over the rest of the board
  (exact from the flop, 128 sampled boards before it, as `arena::all_in_equity` scores it).
- `net`: the network file (PSNET1: a JSON header of tensor names and shapes with a sha256 of the
  data, then little-endian f32s) and the forward pass of both forms, the feed-forward network
  (2 tanh layers) and the small transformer (pre-LayerNorm blocks, GELU in its tanh form),
  checked against PyTorch to 1e-5 (`tools/n1/tests`).
- `mixture`: `Mixture`, a weighted set of networks. In the arena one network is drawn per hand
  and plays it whole; as an `lbr::Strategy` it gives the reach-weighted average policy, the
  same strategy, computed exactly along the hand's history.

## The program

```
policynet h2h --candidate MIX --opponent BP.bps|builtin:NAME --deals N --seed S [--threads T] [--latency]
policynet lbr --strategy MIX|blueprint:BP.bps --settings fcpa14,b56_14 --hands N --seed S [--deals DIR]
policynet minus A.deals B.deals
```

`MIX` is a mixture file (`{"game": "hu20", "networks": [{"file": "ckpt-9.psnet", "weight": 9}, ...]}`,
files relative to it) or one network file with `--game`. `h2h` plays the candidate against a
tabular blueprint, duplicate, the plain figure (no AIVAT); `builtin:NAME` (an arena test agent)
is for the tests only. `--latency` times every decision the candidate makes. `lbr` is
`blueprint lbr`'s measurement against a mixture or a blueprint, saving each deal's result;
`minus` gives the paired difference of two such files on the same deals. Each prints one JSON
line.

Build: `cargo build --release --bin policynet` in `engine/`. Tests: `cargo test --release -p
policynet` (the encoding against `abstract_game`, all-in equity against brute force, the forward
pass on batches and split layers, the mixture's range query against a direct computation).
