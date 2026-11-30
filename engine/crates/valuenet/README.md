# valuenet: counterfactual value networks (Phase 9)

The value network that Phase 9 puts at the search's depth limit
(`docs/research/runs/phase9/README.md`): the network file, a batched forward pass in plain Rust,
the suit renaming and DeepStack's zero-sum layer. Training is in Python (`tools/valuenet`, which
writes the file); playing is here, with no outside model runtime. The search uses it through
`search::netleaf` (`Settings::leaf_source` `fnet` or `tnet`).

## What a network computes

A network takes a public belief state at a round boundary and gives every combo's
counterfactual value for both players.

- **Input**, `INPUTS` = 2,705 numbers: player 0's range over the 1,326 combos (normalized to add
  up to 1, combos that share a board card 0), player 1's, the board as 52 one-hot numbers, and
  the pot as a share of all the chips (the pot plus both stacks behind).
- **Output**, `OUTPUTS` = 2,652 numbers: player 0's 1,326 values, then player 1's. A combo's
  value is what it wins over the rest of the hand as a share of the pot at the boundary less one
  half, summed over the other player's range normalized to 1 (combos that share a card with it
  are left out of the sum, not of the normalization).
- **Zero-sum layer** (`zero_sum`): with shares less one half, the two players' values weighted by
  their own ranges add up to exactly 0 in the true game. The layer takes half of
  `sum r0 v0 + sum r1 v1` off every output, so the network's do too.
- **Kinds** (`Kind`): `flop_end` (F, 3 board cards: the end of the flop's betting, before the
  turn card), `turn` (T, 4: the start of the turn) and `river` (R, 5).

## Suit renaming (`suits.rs`)

The 24 renamings of the suits are the same game, so a state is put in a standard naming before
the network sees it and the values are named back (`Net::evaluate`). The standard naming
(version `SUIT_RENAMING` = 1, written in every file) is the renaming whose sorted board is
smallest and, among those, whose renamed ranges are smallest combo by combo; every renaming of a
state gives the network the same input bit for bit. When several renamings leave the state as it
is (a monotone board with symmetric ranges, for example), the values are averaged over them, so
hands the state can't tell apart get the same value.

## The file

Little-endian: the 8 bytes `PSVNET1\n`, the header's length (u32), the header (JSON, `Header`),
then each layer's weights (`[out][in]`, as PyTorch's `nn.Linear` holds them) and biases as f32.
The header holds the format, the kind, the sizes, the hidden layers' widths (ReLU after each),
the suit renaming's version, the sha256 of the description of its training arrays (`t.json` or
the `.json` of `search netvalues`, which lead back to the data job's manifest; "" for an untrained
network), the sha256 of the weights and a note. `Net::load` refuses a file whose format, sizes,
suit renaming version, length or weights checksum doesn't match.

## The forward pass

`Net::forward` is batched: each layer is `y = x W^T + b` (then ReLU), cut into fixed blocks of 64
outputs, each block a single-threaded `sgemm` of the `matrixmultiply` crate, the blocks shared
among rayon's threads. How the threads share the blocks changes nothing, so the result is the
same on any number of threads. Machines of one kind give the same bits; a machine with other
vector instructions can differ in the last bits.

Speed on made-up weights (`examples/speed.rs`, the plan's three sizes):

```
cargo run --release -p valuenet --example speed [-- --threads N]
```

Measured 30 Nov 2026 on this repository's 4-thread Xeon (2.1 GHz) cloud machine, 4 threads, ms a
batch (a flop solve asks with every leaf at once, so tens of rows a call; 960 is the
plan's larger batches). An earlier run gave 1.24 ms for S at batch 20: about 15% between runs.

| Size | Parameters | Batch 1 | Batch 20 | Batch 960 |
| --- | ---: | ---: | ---: | ---: |
| S, 4 x 512 | 3.5M | 0.99 | 1.43 | 28.0 |
| M, 6 x 1,024 | 10.7M | 2.40 | 3.50 | 83.4 |
| L, 6 x 1,536 | 20.0M | 3.77 | 5.52 | 117.0 |

`search netfile --kind flop_end --hidden 1024,1024,1024 --seed 1 --out f.psvnet` writes an
untrained network (`Net::random`) for timing the agent before a network is trained.

## Use

```rust
use valuenet::{Net, State};
let net = Net::load(std::path::Path::new("f.psvnet"))?;
let values = net.evaluate(&[State { board: &[0, 17, 42], pot_share: 0.1, ranges: [&r0, &r1] }]);
// values[0][p][combo]: player p's counterfactual value of each combo, 0 where a combo
// shares a board card, in the state's own naming of the suits.
```

Cards are `rank * 4 + suit` (2c is 0, As is 51); a combo of cards `lo < hi` is
`hi * (hi - 1) / 2 + lo` (lbr's numbering, `combo_index`, `combo_cards`).

## Tests

- `src/lib.rs`: a saved network loads as it was, and a damaged one (a changed weight, a byte
  missing) is refused; the forward pass is the plain sum (each output against a loop in f64),
  the same on 1 and 4 threads bit for bit; the two players' weighted values add up to 0; all 24
  renamings of a state give the same values, named back, on boards with and without symmetry.
- `src/suits.rs`: combos number as lbr's do; each renaming moves every combo to a different one;
  every renaming of a state has the same standard naming.
- `../search/tests/phase9.rs`: the agent with a network at the flop's leaves plays legal actions,
  and a network of the wrong kind is refused.
- `src/npy.rs`: arrays read back as written, with a header numpy reads; the wrong type and a file
  cut short are refused.
- `src/lib.rs`, `standard_row`: every renaming of an example (board, ranges, values, mask) gives
  the same training row, and a network answering the row's values gives the example's back.
- `tools/valuenet/tests` (Python, PyTorch, the `valuenet` program): the forward pass's outputs
  equal PyTorch's on 1,000 fixed inputs to 1e-5 (measured: at most 3e-8 apart, outputs of sd
  0.06), the same on 1 and 3 threads; the engine reads PyTorch's file and PyTorch the engine's.

## The `valuenet` program

```
valuenet info FILE                                     the header, as JSON
valuenet forward --net FILE --inputs X.npy --out Y.npy [--threads T]
valuenet random --kind flop_end|turn|river --hidden 64,64 --seed S --out FILE
```

`forward` runs the network as it is (the zero-sum layer included) on rows already in the
standard naming, as `.npy` files (`src/npy.rs`).
