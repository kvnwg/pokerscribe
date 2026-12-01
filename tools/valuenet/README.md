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
    --prune 0.001 --out ARRAYS --name f-train --best-response on
python -m tools.valuenet train --data ARRAYS --set f-train --size M --seed 5252 --kind flop_end --out f-M.psvnet
$S o1 --work WORK --net f-M.psvnet --out O1          # the offline check O1
```

## Stage 1 in one command

```
python -m tools.valuenet stage1 --plan docs/research/runs/phase9/phase9.json --work WORK --out OUT --threads 64
python docs/research/runs/phase9/gate.py 1 OUT          # every decision read again
```

`stage1.py` runs the steps above in order from the plan (`phase9.json`: the data job's config,
the sizes and seeds, the training settings): the data job, T's arrays, T in each of
`networks.t_sizes`, the size kept, the learning curve (the kept size on the first
`learning_curve_first` rows), T's test error, the label noise, F's labels from the kept T at
the harvested training states and the random ones of `f_states.random_seed`, F in each of
`f_sizes`, O1 with the kept F, and `OUT/stage1.json` and `stage1.md` with what comes next by
the plan's rules (Stage 2, Stage 1+ proposed, or stopping the line). A step whose files are
there is skipped, so a stopped run goes on. The data job's files and the arrays stay in WORK;
OUT holds the networks, their training reports, the arrays' descriptions and O1. Its log, one
JSON line a step on standard output, carries the engine's progress lines as they come
(`{"time", "engine"}`), so the data job's hours are not silent.
`docs/research/runs/phase9/gate.py` checks each network was trained as registered, the
schedule and the kept epoch, the sizes kept, that F's labels came from the kept T, the
learning curve and O1 from its lines.

## On the cloud machine

```
python3 -m tools.valuenet.job --config phase9.json --checkpoint-dir D [--resume] [--threads 64]
```

`job.py` is Stage 1 under `tools/cloud`'s trainer contract
(`docs/research/runs/phase9/cloud-stage1.env.example`, `LAUNCH_STAGE1.md`). D is WORK and OUT
at once, so every file the data job finishes and every result is a top-level file the supervisor
uploads and puts back on a new machine; the arrays (`D/arrays`) and O1's scratch (`D/o1`) stay
on the machine and are made again after a move. Its engine is the `search` binary `tools/cloud`
built (`PSCLOUD_ENGINE_BIN`). Every file is written whole and then renamed. A SIGTERM goes to
the engine command running (the data job saves its unit) or stops the Python step at once, and
the job exits 75; the step is done again at the next start. Progress lines count the ten steps
(`{"iterations", "target_iterations", "step"}`). Exit codes: 0 done, 75 stopped, 2 refused (no
engine, or D holds another plan's data job), 1 failed.

## The pieces

- **The arrays.** A set `NAME` is `NAME-x.npy` (float32, rows x 2,705: both ranges adding up to
  1, the board one-hot, the pot's share of the chips), `NAME-y.npy` (float32, rows x 2,652: both
  players' counterfactual values), `NAME-m.npy` (uint8: 1 where a value is a solved label, 2
  where it is a best response's, for a hand the solve left out, 0 where there is none) and
  `NAME-meta.npy` (int64: index, set, source, turn card, iterations, exploitability in millionths
  of the pot, origin, key). They are in the network's standard naming of the suits, made by the
  engine (`valuenet::standard_row`), and are read memory-mapped: taking a set's rows copies
  nothing (`Rows.take` keeps the rows' numbers) and a batch reads only its rows, so a set
  larger than memory trains (F's 1M rows are about 24 GB).
- **The network** (`model.py`): linear layers with ReLU between them, then DeepStack's
  zero-sum layer, the engine's forward pass layer for layer. Sizes S (4 x 512), M (6 x 1,024)
  and L (6 x 1,536).
- **Training** (`train.py`):
  - Adam at 0.001, batches of 1,024, and a Huber loss (delta 1) over the labelled values only:
    a solved label at weight 1, a best response's at `--best-response-weight` (1.0 by default
    and in `phase9.json`; 0 leaves them out). Each epoch also reports the validation loss over
    each kind of label alone.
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
- A best response's label counts with its weight in the training and validation losses; at
  weight 0 its values change nothing; the range-weighted error ignores it.
- Training learns, repeats with the same seed, stops early and keeps the best epoch.
- The validation split is one in ten and stable across subsets.
- The size rule.
- The error measure, by hand.
- The label noise's pairing.
- The command line, end to end.
- Taking rows copies nothing, and a batch reads the rows asked for.

`tools/valuenet/tests/test_plan.py`: `phase9.json` against the plan's README (section 10's
seeds row by row, section 1's sizes, the counts, targets, bounds and rules of sections 2, 5, 6
and 7, read from its text) and against Phase 7's agent and tables.

`tools/valuenet/tests/test_gate.py`: `gate.py`'s rules (N and the README's figures for it, the
size rule, the schedule, O1 as the engine reads it); Stage 1's pipeline end to end with the
engine's commands replaced by stand-ins (each tested in Rust), `gate.py` agreeing with it, a
second run doing nothing again, and each kind of tampering caught (another size kept, another
seed, a learning rate off the schedule, not the best epoch, labels from another T, O1 with
another F or read otherwise, other arrays); Stages 2 and 3 on made-up results (N, G1 on AIVAT
or the plain figure, G2, G3, the stops, the no-worse bar, O3, O4).

`tools/valuenet/tests/test_job.py`: the cloud job with the engine replaced by
`fake_search.py` (the data job in units, as the real one): Stage 1 in one folder with every
result and data file top-level and matched by the settings example's patterns, and `gate.py`
agreeing; SIGTERM in the data job (exit 75, the unit given up, the restart keeping the units
done), in training (the network given up and trained again, the results equal to a run that
never stopped) and many times while stopping (still 75); the refusals; the settings example;
and a run under the real supervisor, with a local folder as the bucket, that moves machine
twice and ends with every result in the bucket and `gate.py` agreeing.
