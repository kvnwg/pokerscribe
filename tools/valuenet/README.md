# tools/valuenet: Phase 9's value networks in PyTorch

Trains the counterfactual value networks of Phase 9 (`docs/research/runs/phase9/README.md`) and
exports them to the engine's file (`engine/crates/valuenet`), which the search plays in Rust.
PyTorch is used only here, to train. Everything that touches suits, cards or the poker game is
done by the engine, so the networks train on exactly the inputs they get in play.

## Install

```
# Linux (CI, the cloud machine): the CPU build from PyTorch's index
python -m pip install -r tools/valuenet/requirements.txt --index-url https://download.pytorch.org/whl/cpu
# macOS
python -m pip install -r tools/valuenet/requirements.txt
# the engine's programs (in engine/)
cargo build --release --locked --bin search --bin valuenet
```

## From the data job to a network

```
S=engine/target/release/search
$S valuedata --config data.json --work WORK            # the examples (search::valuedata)
$S netdata --work WORK --out ARRAYS                    # T's arrays: t-train, t-test, t-noise
python -m tools.valuenet train --data ARRAYS --set t-train --size M --seed 5252 --kind turn --out t-M.psvnet
python -m tools.valuenet choose t-S.psvnet.json t-M.psvnet.json t-L.psvnet.json
python -m tools.valuenet evaluate --net t-M.psvnet --data ARRAYS --set t-test
python -m tools.valuenet noise --data ARRAYS
# F's labels: T averaged over the turn card at flop-end states, as the flop search asks
$S netvalues --net t-M.psvnet --states WORK/pool-train.pbs,WORK/random-train-5261-000.pbs \
    --prune 0.001 --out ARRAYS --name f-train
python -m tools.valuenet train --data ARRAYS --set f-train --size M --seed 5252 --kind flop_end --out f-M.psvnet
$S o1 --work WORK --net f-M.psvnet --out O1          # the offline check O1
```

- **The arrays.** A set `NAME` is `NAME-x.npy` (float32, rows x 2,705: both ranges adding up to
  1, the board one-hot, the pot's share of the chips), `NAME-y.npy` (float32, rows x 2,652: both
  players' counterfactual values), `NAME-m.npy` (uint8: 1 where a value is a label) and
  `NAME-meta.npy` (int64: index, set, source, turn card, iterations, exploitability in millionths
  of the pot, origin, key). They are in the network's standard naming of the suits, made by the
  engine (`valuenet::standard_row`), and are read memory-mapped, so a set larger than memory
  trains.
- **The network** (`model.py`): linear layers with ReLU between them, then DeepStack's
  zero-sum layer, the engine's forward pass layer for layer. Sizes S (4 x 512), M (6 x 1,024)
  and L (6 x 1,536).
- **Training** (`train.py`):
  - Adam at 0.001, batches of 1,024, and a Huber loss (delta 1) over the labelled values only.
  - The learning rate is halved after 4 epochs without a better validation loss. Training stops
    after 10, or at 200 epochs, and keeps the best epoch's weights.
  - The validation part is one state in ten by a hash of its key, so a state is on the same side
    in every run and every subset (`--first N` for the learning curve trains on the first N rows
    and validates on the same part).
  - The seed sets the first weights and the order. A run repeats on the same machine with the
    same threads.
- **The size** (`choose`): the lowest validation loss, except that a size within 2% of the best
  loses to a smaller one (section 1).
- **The file**: `train` writes the network and `NET.json` (the training report: every epoch's
  losses, the best epoch, the validation error). The network's `data_sha256` is the sha256 of the
  arrays' description (`t.json`, or the `.json` of `search netvalues`), which leads back to the
  data job's manifest.
- **The error** (`data.weighted_error`, the engine's `search::netdata::weighted_error`): for
  each player, the mean squared error over the labelled combos weighted by the player's range,
  then half the sum over the two players. `evaluate` gives it on a set, `noise` the label noise
  (the test examples solved again to a tighter target against their first solves), and O1 uses it
  against the example's flop-end estimate.

## Tests

`tools/valuenet/tests/test_valuenet.py` (PyTorch and the engine's `valuenet` program; the Python
workflow installs both):

- The engine's forward pass equals PyTorch's on 1,000 fixed inputs to 1e-5 (section 9, item 1).
  Measured: at most 3e-8 apart, on outputs of sd 0.06. It is also the same on 1 and 3 threads.
- The engine reads PyTorch's file, and PyTorch reads the engine's file and gives its outputs.
- A damaged file is refused.
- The two players' weighted values add up to 0.
- The loss counts labelled values only, and nonsense in unlabelled values changes nothing.
- Training learns, repeats with the same seed, stops early and keeps the best epoch.
- The validation split is one in ten and stable across subsets.
- The size rule.
- The error measure, by hand.
- The label noise's pairing.
- The command line, end to end.
