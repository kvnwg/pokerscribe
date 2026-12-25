# cfr: the CFR core

Counterfactual regret minimization for PokerScribe's solver-based agent (Modicum first, then
Pluribus). The crate has no dependencies. The test games live next to it in `../toygames`.
`../toygames/src/rl.rs` gives learners those games as tensors and scores a policy table with
`exploitability` (N0, `tools/n0/README.md`).

## What is in it

- `Game` trait (`src/game.rs`): n players, chance nodes with explicit probabilities, information
  set keys (`u64`), legal actions, terminal utilities. Lists are written into buffers the caller
  owns. Optional hooks: `sample_chance` (deal without listing the deck), `prune_exempt` (no
  pruning on the last betting round, as in Pluribus), and two for speed that change no result:
  `look` (look something up only once a position needs it) and `visit` (play a move and take it
  back, instead of playing it on a copy).
- Full-width solvers (`Cfr`, `src/cfr.rs`): `Variant::Vanilla`, `CfrPlus`, `Linear`, and
  `Discounted { alpha, beta, gamma }` with `Variant::DCFR` = alpha 1.5, beta 0, gamma 2. Updates
  alternate between players, as in OpenSpiel's `CFRSolver`.
- Monte Carlo CFR (`Mccfr`, `src/mccfr.rs`), configured with `MccfrConfig`:
  - `Sampling::External` and `Sampling::Outcome { epsilon }` (`Sampling::OUTCOME` is epsilon 0.6).
  - `.linear(interval, until)`: linear weighting as Pluribus did it. Every `interval` iterations,
    up to iteration `until`, regrets and strategy sums are multiplied by k / (k + 1).
  - `.pruning(warmup, threshold, probability)`: Pluribus-style negative-regret pruning (external
    sampling only). After `warmup` iterations, a traversal is pruned with probability
    `probability`, and it skips the traverser's actions whose regret is below `threshold`,
    except actions that end the game and nodes the game marks exempt. Plain pruning is biased:
    see "Pruning" below.
  - `.importance_weighted()` after `.pruning(..)`: unpruned traversals weight the regret updates
    that pruned ones skip by 1 / (1 - probability), so pruning is unbiased. Off by default.
  - `.regret_floor(x)`: regrets never go below `x` (Pluribus used -310 million).
  - `.threads(n)`: external sampling on `n` threads that share the tables without locks, as
    Pluribus ran it. One thread (the default) is deterministic. See "Threads" below.
  - `.compact(scale)`: regrets as 32-bit integers with a floor in place of 64-bit floats. See
    "Integer regrets" below.
- Batched Monte Carlo CFR (`BatchedMccfr`, `src/batched.rs`, Phase 8b), configured with
  `BatchConfig`: external sampling with linear weighting, the same run bit for bit on any
  number of threads. See "Batched MCCFR" below.
- Checkpoints (`src/checkpoint.rs`, `src/signal.rs`): `Mccfr::save`, `Mccfr::resume`, and
  `Mccfr::train`, which runs with a save every N minutes, at the end, and on SIGTERM. See
  "Checkpoints" below.
- Evaluation (`src/eval.rs`): `expected_values`, `best_response_value`, `nash_conv`,
  `exploitability` (NashConv / players, OpenSpiel's definition). All exact, for games small enough
  to walk.
- `Solver` trait over every solver: `iterate`, `run`, `average_policy`, `info_sets`,
  `nodes_touched`.

```rust
use cfr::{exploitability, Cfr, Mccfr, MccfrConfig, Sampling, Solver, Variant};
use toygames::Leduc;

let mut dcfr = Cfr::new(Leduc::new(2), Variant::DCFR);
dcfr.run(1_000);
let expl = exploitability(&Leduc::new(2), &dcfr.average_policy());

let cfg = MccfrConfig::new(Sampling::External, 7).linear(100, 100_000);
let mut es = Mccfr::new(Leduc::new(2), cfg);
es.run(1_000_000);
```

## Built for scale

- Regrets and strategy sums are flat per-action arrays. An index maps each information set key to
  its slots (offset, action count). MCCFR adds information sets the first time it reaches them,
  so it never needs the whole tree. `reserve` pre-sizes the index and the arrays.
- The Monte Carlo solver's arrays grow in blocks that double (4,096 slots, then 8,192, and so
  on) and never move, so threads can keep reading while the arrays grow (`src/store.rs`). Its
  index is a hash table in 1,024 parts: looking a key up takes no lock, adding a key locks one
  part (`src/shared.rs`). The parts are also the unit of parallel reading:
  `Mccfr::for_each_set_in(part, f)` visits one part's information sets, so an export can run a
  part a thread (`set_parts()` of them) with no copy of the tables.
- A resumed index is the size a fresh run's is at the same point (`SharedTable::for_restore`,
  Phase 8): each part starts at the power of two for its share of the saved sets, less four
  standard deviations, and the few with more grow while they are restored, by the rule they
  grow by in training (double when three quarters full). Before, a resume sized every part at
  twice its share rounded up to a power of two, up to twice the fresh index: 7.22 GB against
  5.06 for the Phase 6 game, 34 GB more for the six-max blueprint. A test checks the parts
  come out as a fresh run's for several sizes.
- Huge pages (`src/huge_pages.rs`, Phase 8): on Linux every array of 2 MiB or more that a
  solver allocates (a segment of regrets or sums, a part of the index) is marked
  `MADV_HUGEPAGE` before it is written, so the kernel backs it with 2 MiB pages where
  transparent huge pages are `always` or `madvise`, and random reads and writes miss the TLB
  far less. Nothing to set on the machine; `huge_pages::set_enabled(false)` turns it off for
  measuring. On the six-max bench game (`blueprint bench`, six-lean at 100bb, a 1.07 GB table,
  4 threads) 0.77 GB was marked and 0.50 to 0.57 GB backed with huge pages, and training was
  4% faster (ABBA, 90 seconds each: 9.92 and 10.18 million states a second against 9.56 and
  9.75). `tests/huge_pages.rs` checks the marking and that the results are the same either way.
  On Linux before 6.13 an array that is read before it is written gets hardly any huge pages.
  `Mccfr::write_first` backs the dense arrays before the first round; they then take their whole
  size in memory from the start.
- No allocation in steady state: tree walks take per-depth buffers and put them back. A test
  (`tests/no_alloc.rs`) counts allocations with a custom global allocator and requires zero for
  warmed-up iterations of every solver.
- Deterministic on one thread: the crate has its own xoshiro256++ generator, so a seed gives the
  same run bit for bit (`tests/determinism.rs`) on any machine and with any dependency versions.
  `tests/golden.rs` pins 15 runs (3 games, 5 settings) to fingerprints recorded before the
  solver learned to use threads: one thread with float regrets is still exactly that run.

## Checkpoints

A multi-day run on a machine that can be taken away has to survive being stopped.

```rust
use cfr::{signal, Checkpoints, Mccfr, MccfrConfig, Sampling, Stop};

signal::watch_sigterm()?;                       // SIGTERM sets a flag; the process lives on
let saves = Checkpoints::new("blueprint.ckpt").every_minutes(10.0);
let mut solver = match Mccfr::resume(game, saves.path()) {
    Ok(solver) => solver,                       // continue the saved run
    Err(e) if e.kind() == std::io::ErrorKind::NotFound => {
        Mccfr::new(game, MccfrConfig::new(Sampling::External, 1).threads(64).compact(1.0))
    }
    Err(e) => return Err(e),                    // damaged: don't start over silently
};
if solver.train(1_000_000_000, Some(&saves))?.stop == Stop::Requested {
    // SIGTERM: the state is on disk. Exit; the next start resumes.
}
```

- **What is saved:** the settings, the iteration count, every thread's random generator state
  and counters, and every information set's key, regrets and strategy sums as raw bits.
- **Bit for bit:** a run on one thread that is saved, loaded and continued ends exactly where the
  uninterrupted run with the same seed ends. `tests/checkpoint.rs` checks every regret, strategy
  sum, generator state and counter, for external and outcome sampling, with linear weighting,
  pruning, a floor, and integer regrets. A run on several threads is saved and resumed whole
  too, but it depends on timing, so it has no "same run" to compare with.
- **A crash never costs the last checkpoint:** `save` writes `<path>.tmp`, flushes it to the
  disk, then renames it over `<path>`, which the file system does in one step. `<path>` is
  always the old checkpoint or the new one, whole. The disk needs room for two checkpoints.
- **Damage is noticed:** the file ends with a checksum. `resume` refuses a file that is cut
  short, altered, of another game (player count), or not a checkpoint, with an `InvalidData`
  error. A missing file is `NotFound`, so "start fresh" and "something is wrong" stay apart.
- **Save every N minutes:** `Checkpoints::every_minutes(n)`. The threads finish their current
  traversal, the run is saved, and they go on. Saves change nothing about the run (tested).
- **SIGTERM:** after `signal::watch_sigterm()`, the signal sets a flag. `train` sees it after
  the current traversal, saves, and returns `Stop::Requested`. `tests/sigterm.rs` sends the
  process a real SIGTERM in the middle of a run and resumes it to the same end as an
  uninterrupted one. `signal::request_stop()` does the same by hand, and `watch_sigint()`
  covers Ctrl-C. No dependency: the handler is registered through the C library's `signal`.
- **Another machine:** `resume` keeps the saved thread count; `set_threads(n)` changes it.

The file is 19 bytes for each information set plus 16 bytes for each action slot (12 with
integer regrets). The format is in the module text of `src/checkpoint.rs`. Both arrays are
written front to back in large blocks, so saving runs at the speed of the disk:

| Wide, 2.69 million information sets | File | Save | Load |
|---|---:|---:|---:|
| Float regrets | 151.7 MB | 0.24 s (642 MB/s) | 0.19 s (800 MB/s) |
| Integer regrets | 126.6 MB | 0.28 s (444 MB/s) | 0.22 s (588 MB/s) |

Into memory instead of onto the disk, saving runs at 1.0 to 1.4 GB/s, so the disk is the limit.

**The 30-second warning has a size limit.** Google stops a Spot machine about 30 seconds after
SIGTERM. A save that isn't finished by then is lost, and the last timed checkpoint is what the
next start resumes from (it stays whole). What fits in the window is the disk's write speed
times about 25 seconds: 10 GB at 400 MB/s. A blueprint of 100 million information sets with 3
actions each and integer regrets is 5.5 GB. For a bigger one, either take a faster disk (a
local SSD) or accept losing up to one save interval of work on each shutdown. Check the save
time on the real machine before relying on it: `train` returns it (`TrainReport::longest_save`)
and the `scale` example prints it.

## Threads

`MccfrConfig::threads(n)` runs external sampling on `n` threads, as Pluribus did on 64 cores:

- The threads share the regret and strategy sum arrays and update them without locks. An update
  is "read, add, write", so two threads that update the same slot at the same moment can lose
  one of the two updates. Monte Carlo CFR tolerates that: the lost update is one noisy sample
  among millions. Nothing is ever torn: every value is one whole 32-bit or 64-bit word.
- Each thread has its own random stream (xoshiro256++ `jump`, streams 2^128 draws apart), its
  own buffers and its own counters, kept on separate cache lines.
- Iteration numbers come from one shared counter. For linear weighting the threads stop
  together at each discount, one thread applies it, and they go on, so the discount is exact.
- One thread takes the old path: same draws, same arithmetic, same bits (`tests/golden.rs`).
  Tests that need a repeatable run use one thread.
- Outcome sampling stays on one thread (`threads(2)` with it panics).

Speed, external sampling from scratch, on the 4-core cloud container (so "all cores" is 4 here):

| Game | Information sets | 1 thread | 2 threads | 4 threads (all cores) |
|---|---:|---:|---:|---:|
| Kuhn, 3 players | 48 | 879,000 it/s | 975,000 (1.11x) | 1,366,000 (1.55x) |
| Leduc, 2 players | 936 | 531,000 it/s | 613,000 (1.15x) | 929,000 (1.75x) |
| Leduc, 3 players | 25,600 | 197,000 it/s | 240,000 (1.22x) | 411,000 (2.08x) |
| Wide (Leduc betting, 300 cards) | 2,690,000 | 109,000 it/s | 197,000 (1.80x) | 371,000 (3.40x) |

- The bigger the game, the better the threads scale. On the toy games every thread writes the
  same few hundred regrets, so the cores spend their time passing the same cache lines around.
  "Wide" is a synthetic game (in `examples/scale.rs`) with enough information sets that the
  threads rarely meet, which is the blueprint's situation. Expect its row, not Kuhn's.
- One thread costs nothing against the code before threads: 2,193,000 against 2,126,000
  iterations/s on 2-player Kuhn, 838,000 against 862,000 on 3-player Kuhn, 550,000 against
  552,000 on Leduc, with identical exploitability at every checkpoint.
- The container is a shared machine and the figures move by about 15% between runs (4 threads
  on Leduc gave 1.75x to 2.07x).
- **Not measured: more than 4 cores.** The 64-core figure has to come from the rented machine:
  `cargo run --release -p cfr --example scale` prints these tables for 1, 2, 4 and all cores.

It still converges (`tests/parallel.rs`, 4 threads, 4 million iterations of Leduc, bound 2.5e-2
on exploitability and 5e-2 on the value; one thread is at about 1.05e-2 after the same work):

| Leduc, 4 threads, 4 million iterations | Exploitability | Value (equilibrium -0.085606) |
|---|---:|---:|
| ES-MCCFR | 1.30e-2 | -0.087267 |
| ES, linear to 400,000 | 1.10e-2 | -0.087053 |
| ES, linear, importance-weighted pruning | 1.00e-2 | -0.087012 |
| ES, integer regrets | 1.11e-2 | -0.087093 |

These are single runs and change a little every time, because the threads' timing does. With
plain pruning the same run ended above the bound about once in 50; with importance weighting the
largest of 200 runs was 1.55e-2 ("Pruning" below).

## Batched MCCFR

`BatchedMccfr` (Phase 8b's multiway search, `search::multi`) is external sampling whose run
depends only on the game, the seed and the batch size, never on the threads or their timing:

- Iterations run in batches of `BatchConfig::batch` (64 by default). Every iteration of a batch
  reads the regrets as they were when the batch started and lists its own changes; at the
  batch's end the lists are added in iteration order, and information sets met for the first
  time join the table in that order. Iteration `t` draws from its own generator, made from the
  seed and `t`. A batch's iterations are handed out in chunks to `BatchConfig::threads`
  threads, kept for the whole run; each thread then applies the changes of the information
  sets it owns, in iteration order, so every sum gets the same additions in the same order as
  on one thread (`tests/batched.rs` checks runs against S3a's to the bit on 1, 2, 3 and 8).
- One iteration is one traversal per player, as in `Mccfr`; the average strategy is "simple"
  (at the other players' decisions). A game of one player (the multiway search's spots where
  every other seat is all in) has no other traverser, so its player accumulates its own
  average at its own decisions, weighted by its own reach (before 2 Dec 2026 it stayed
  uniform; `tests/batched.rs` works a case out by hand). Weights: iteration `t` adds with `min(t, until)`
  (`linear_until`: Linear CFR to `until`, then flat, as Pluribus stopped discounting; `None`
  flat throughout; the default is linear throughout). No pruning.
- **The focus** (`Game::focus`, `Game::focused`; the multiway search's fix,
  `docs/research/runs/s1b/multiway_fix/DESIGN.md`): a game that names a player and a root gets
  one more traversal an iteration, after the players' own, that player's from that root (the
  game draws there what it focuses on: the searcher's real hand). In it the player learns only
  where `focused` says, its regrets as in its own traversals and its average weighted by its
  own reach (as a lone player's); nobody else accumulates. Without a focus (every game so far)
  the run is as before, to the bit (`tests/focus.rs`: a hand of a guessing game learns once
  more an iteration and nobody else does; the same run on 1, 2, 3 and 8 threads).
- **Counts** (`BatchConfig::count_updates`, off by default): each information set's regret and
  average updates, read by `updates(key)`; they change no sum (`tests/focus.rs`).
- `current(key)` and `average(key)` read one information set (uniform where never met).
- `run_batches_while(iterations, go_on)` asks `go_on` before each batch, with the game, the
  iterations and the nodes touched so far; `false` ends the run there. The threads wait
  between batches, so a stopped run is the same to the bit as a run of the iterations it
  reached (`search::multi`'s work cap and clock guard, Phase 8b's 10 s limit).

The price is a lag: an iteration doesn't see the rest of its batch. It is at its worst where
every information set is met at every iteration (`cargo run --release -p cfr --example batched`,
seeds 1 to 5, linear to 10^5):

| 2-player Kuhn, 2M iterations, exploitability | Seeds 1 to 5 | Median |
|---|---|---:|
| Batches of 1 | 5.9e-4, 8.8e-4, 5.6e-4, 5.4e-4, 7.4e-4 | 5.9e-4 |
| Batches of 64 | 1.6e-3, 1.3e-3, 1.2e-3, 1.5e-3, 1.7e-3 | 1.5e-3 |
| Plain external sampling (`Mccfr`) | 3.0e-4, 5.1e-4, 6.5e-4, 5.1e-4, 7.8e-4 | 5.1e-4 |

| 3-player Kuhn, 16M iterations, NashConv | Seeds 11 to 15 | Median |
|---|---|---:|
| Batches of 1 | 1.9e-3, 1.2e-3, 2.7e-4, 1.0e-3, 9.2e-4 | 1.0e-3 |
| Batches of 8 | 1.2e-3, 5.5e-4, 6.0e-4, 1.3e-3, 2.8e-3 | 1.2e-3 |
| Batches of 64 | 1.4e-3, 2.6e-3, 1.2e-3, 7.2e-4, 1.3e-3 | 1.3e-3 |
| Plain external sampling | 6.8e-4, 5.2e-4, 1.2e-3, 2.4e-3, 6.1e-4 | 6.8e-4 |

- On 2-player Kuhn batches of 64 cost about 2.5 times the exploitability at the same
  iterations; batches of one match plain external sampling (`tests/batched.rs` holds them to
  plain's own bar, under 1e-3 after 2M). On Leduc (936 information sets), 4 threads in
  batches of 64 are at 1.69e-2 after 2M iterations, plain at 1.44e-2.
- On 3-player Kuhn every variant sits at external sampling's noise floor, about 3e-4 to 3e-3
  from seed to seed at 16M iterations, with or without batches. Linear weighting throughout
  (the default) gave 3.3e-4, 7.9e-4 and 2.8e-3 at 64M (seeds 1 to 3). Under 1e-3 is not
  reached on every seed by any of them.
- In a search subgame an information set is a (decision, hand) pair, met far more rarely
  than every iteration, so a batch's lag is a small fraction of its visits. Phase 8b's Q1
  check (two-player river spots against `subgame`) measures it where it matters.
- **Speed** (S3e, this 4-core session): on Leduc, 405,000 iterations/s on 1 thread and
  1,279,000 on 4 in batches of 1,024 (768,000 in batches of 64), against S3a's 293,000 and
  513,000 (244,000). On a three-way river (R1 menu, 200 hands a player, pot 900 at 100bb,
  `docs/research/runs/phase8b/river_rate.md`), 1,048,576 iterations in batches of 1,024 take
  8.5 to 9.5 s on 1 thread, 5.4 s on 2 and 2.8 to 3.1 s on 4 (2.7 s in batches of 4,096),
  about 3.1 times one thread. What is left: a thread's walk is about a fifth slower than
  alone (it reads the sums the other threads just wrote), and the threads meet four times a
  batch. Phase 8b's bench (S7) measures 16 threads.

## Integer regrets

`MccfrConfig::compact(scale)` stores each regret as a 32-bit integer, `round(regret * scale)`,
in place of a 64-bit float: 4 bytes a slot, not 8. Pluribus did this to fit its blueprint in
memory.

- The integer never wraps. It stops at `regret_floor * scale` below if a floor is set (at
  -2^31 otherwise) and at 2^31 - 1 above.
- Picking `scale`: one typical regret update should be many units, and regrets times `scale`
  should stay well under two billion. A game with payoffs in whole chips can use 1, as Pluribus
  did. Kuhn and Leduc, whose payoffs are a few units, use 1,000 in the tests.
- With integer regrets Kuhn and Leduc pass the gates of the float ones (`tests/parallel.rs`):
  Kuhn 6.2e-4 and 7.2e-4 with linear weighting (gate 1e-3, value exact to 1e-3), Leduc 1.97e-2
  after a million iterations (floats: 2.05e-2).
- Strategy sums stay 64-bit floats.

Memory in use for each information set (`Mccfr::memory()`):

| Game | Information sets | Slots | Index | Regrets, float / integer | Strategy sums | Total, float / integer |
|---|---:|---:|---:|---:|---:|---:|
| Wide | 2,692,644 | 6,282,888 | 24.9 B | 18.7 / 9.3 B | 18.7 B | 62.3 / 52.9 B |
| Leduc, 3 players | 25,639 | 58,726 | 33.6 B | 18.3 / 9.2 B | 18.3 B | 70.2 / 61.0 B |
| Leduc, 2 players | 936 | 2,184 | 140.9 B | 18.7 / 9.3 B | 18.7 B | 178.3 / 168.9 B |
| Kuhn, 3 players | 48 | 96 | 2,730.7 B | 16.0 / 8.0 B | 16.0 B | 2,762.7 / 2,754.7 B |

- For each action slot: 16 bytes with float regrets, 12 with integer ones. An information set
  with `a` actions takes 16a or 12a bytes plus its share of the index.
- The index is 16 bytes a cell and a quarter to three quarters full, so 21 to 64 bytes for
  each information set, and never smaller than about 128 KB in all (that floor is the whole
  figure for Kuhn and most of it for 2-player Leduc).
- The arrays grow by doubling, so up to half of the address space they hold is untouched pages
  that take no memory. `Memory::reserved_bytes` reports it.
- Integer regrets save 15% in total here, because the strategy sums are now the bigger half.
  That is the next thing to shrink.

## The dense layout (Pluribus's, Phase 8b)

`Mccfr::dense(game, cfg, layout)` finds each information set by arithmetic on its key instead
of through the index, and keeps strategy sums only where the game asks for them
(`src/dense.rs`; ROADMAP 4.1 item 4). A game whose information sets come in groups of one shape
numbers its keys `member * groups + group`, and a `DenseLayout` lists the groups in order
(`DenseGroup`: how many sets, their actions, the player, whether to keep the average). Both
abstract games number their keys this way: a decision point is a group, a bucket of its street
a member. `blueprint` builds a table game's layout with the average kept everywhere, so a
table run on it is the index run (`blueprint::dense`; its first version kept the average
preflop only, as Pluribus did, and averaged snapshots after the flop: dropped on 2 Dec 2026,
it failed BR6). It is an efficiency change, never a strength claim.

- **Memory:** 4 bytes a regret slot with integer regrets (8 with floats), 8 a strategy sum
  slot where sums are kept, and a 24-byte record a group. No index. The arrays are the
  store's segments, all of them allocated zeroed when the solver is made: pages never written
  take no memory, so the sets play never reaches cost address space only. A group never
  straddles two segments (`store::fit`); the slots skipped are zeros. `Mccfr::memory()`
  reports the layout's totals; `reserve` doesn't apply.
- **Numbers from elsewhere:** `Mccfr::edit_dense_sets` changes a run's regrets and strategy sums in
  place, set by set in the layout's order, so that a run can start from another run's numbers or
  from estimated ones (`docs/research/runs/trainer_hands/train_on/`). No training calls it.
- **The same run where the algorithm is the same:** on one thread every regret, every kept
  strategy sum, every generator draw and every counter is the index run's, bit for bit
  (`tests/dense.rs`: Leduc under four settings, floats and integers, linear weighting,
  pruning and a floor, with the average kept everywhere and on the first round only). A set
  that keeps no sums has none, and its average is its current strategy (`average_policy`;
  `for_each_set_in` passes it empty sums).
- **What the read-outs list:** the layout can't tell a set whose numbers are all zero from one
  never reached, so `for_each_set_in` visits the sets with a number that isn't zero. The index
  lists every set reached; the difference is sets whose numbers are all still zero.
- **Checkpoints** are version 2: the layout's fingerprint, then the whole regret and sum arrays
  front to back, then the checksum (version 1, the index's, is unchanged). Loading skips
  blocks that are all zeros, so a resume leaves the pages of unreached sets unwritten too. A
  dense checkpoint is refused by `Mccfr::resume`, an index one by `Mccfr::resume_dense`, and
  one of another layout by both. A dense run resumes bit for bit, to the checkpoint's last
  byte (`tests/dense.rs`).
- **No hidden writes:** `tests/dense_memory.rs` adds 16 million sets that play never reaches
  (384 MB of integer regrets and sums if written, 512 MB with floats) and reads the process's
  resident memory after training, a save, a resume and linear weighting's discounts: at most
  160 MB more (measured: 0.2 to 17 MB with integers, 64 MB with floats, which is the C
  library raising its allocation threshold after a large free). Each of four mutations that
  writes the unreached arrays (training, discounting, saving or loading all of it) adds 262
  to 787 MB and fails it.
- **Threads** share the arrays as they share the index's: Leduc on 4 threads converges as the
  index run does (`tests/dense.rs`).

## Every hand at once (`Sampling::EveryHand`)

`Mccfr::every_hand(game, cfg, layout)` runs external sampling on every hand the trained player
could hold (`src/hands.rs`). A traversal deals the other players' hands and the board, draws the
others' actions from their strategy, and works out, for each hand of the trained player, what every
action is worth. It then adds the exact regrets of all of them. Today's traversal does that for the
one hand it dealt. The expected updates are the same; there are many more of them for each walk of
the tree, and they carry less luck.

- **The game** implements `HandGame`: a tree of decision points without cards, the deal, each hand's
  card group in a round, and what an ending pays. `toygames` has Kuhn and Leduc, `abstract_game` the
  hold'em tables.
- **Storage** is the dense layout, one row of groups and actions for each decision point. Regrets,
  sums, the average (added at the other players' decisions, weight 1), linear weighting, checkpoints
  and exports are the ones above. A checkpoint says which traversal made it, and the other refuses
  it.
- **Work is done by group.** A decision point's strategy is the same for every hand of a group, so
  the walk carries up to 256 numbers a row, not 1,225 hands, and goes back to single hands only where
  a new card falls and the groups change.
- **Threads never lose an update.** A thread holds a lock on a decision point while it adds to its
  numbers, and only then; reading takes no lock. `Mccfr::lock_waits` counts how often one was taken.
  The tests count every update at the first decision point on 2, 4 and 8 threads. One thread takes no
  locks and repeats bit for bit.
- **Many threads** (`Mccfr::set_sharing`, off by default): every traversal passes the same few
  decision points before the flop, and on 64 cores the threads queued for them. With `merge_every`
  each thread keeps copies of the points it passes most (`src/copies.rs`) and merges them into the
  shared rows every that many of its rounds, and always before the threads stop, so a save, a
  discount and a strategy file see every update. A row lacks at most `threads x merge_every` rounds
  of the others' updates, and never more than a sixteenth of the training so far. `patient` locks
  look less and less often while they wait, and there are more of them. The tests compare every
  whole number added with what the rows hold, at every stop. One thread's run is unchanged bit for
  bit. What the lag costs falls with rounds / (`threads x merge_every`), the times the busiest rows'
  strategies can change in a run: `docs/research/runs/many_cores/`, "What a lag costs".
- **Threads that take turns** (`Mccfr::take_turns`, for tests and measurements): a run's 64 threads
  on 1 to 4 real ones, round by round, so a small machine learns with the lag of a big one. On one
  core the lag is exact and the run repeats bit for bit.
- **Limits**: no pruning; at most 256 groups and 16 actions at a decision point, 1,024 hands, 4
  rounds and 9 seats.
- **Some of the hands** (`MccfrConfig::hands_per_deal`, off by default): a traversal draws that many
  of the hands at random and updates only those. Its rows hold only the groups those hands fall into,
  so a deal is cheaper. With as many hands as there are, or more, the run is the one without the
  setting, bit for bit. A checkpoint records the number, and older builds refuse such a file. What it
  is worth: `docs/research/runs/trainer_hands/`.
- **A trembling hand** (`Mccfr::set_tremble`, `Tremble`, off by default, an experiment): the *others'*
  move is drawn evenly with a small chance, and from the strategy otherwise, so moves that nobody makes
  get trained. Plain, it solves another game, one whose players err. With `corrected` the drawn move
  counts its strategy over the chance it was drawn with, and the updates behind it as much plus a least
  weight: nearly the game itself. Off, a run is bit for bit the one without it. A checkpoint doesn't
  record it. `tests/tremble.rs`; what it does to a file: `docs/research/runs/trainer_hands/tremble/`.
- **Visitors** (`Mccfr::set_visitors`, the traits `Visitors` and `Visiting`, off by default, an experiment):
  for a whole deal some of the others may be played from outside, by somebody else's rules. They learn
  nothing and add nothing to the average, and the traversing player isn't told who they are. So the play that
  comes out answers the mixture of itself and of them. That isn't the restricted Nash response, where a free
  opponent does nothing but punish our strategy: attackers win more from this. One move is drawn for each
  decision of another player, so a visitor is only asked about its own two cards. Off, a run is bit for bit the
  one without them. A checkpoint records only their mark (`Visitors::mark`), and a resumed run doesn't train
  until visitors of that mark are set again. `tests/visitors.rs`; who visits: `blueprint::WeakSeats`.
- **Free opponents** (`MccfrConfig::free_opponents`, `FreeOpponents`, off by default, an experiment): a second
  strategy with regrets of its own, whose only job is to win from ours. Rounds take turns. In a round of ours, ours
  learns against visitors and free opponents: one of these at the table and copies of ours in the other seats
  (`alone`), or one in every seat without a visitor. In a round of theirs a free opponent learns against ours alone,
  and only there is ours added to its average. With two players that is the restricted Nash response, and
  `tests/free_opponents.rs` finds it within 0.03 chips of the exact one in Leduc. With three, a perfect attacker alone
  among ours wins a fraction of what it wins without them, and less with `alone`. Their regrets lie behind ours
  (`DenseLayout::with_free`): 4 bytes a slot more, no average, and nothing of them reaches a file. The layout's
  fingerprint is another one, a checkpoint records the settings, and off, a run is bit for bit the one it was.
  `docs/research/runs/trainer_hands/weak_seats/TWO_SETS.md`.

`tests/every_hand.rs` checks it against a slow version that plays each hand by itself in 64-bit
numbers, and against known answers:

| Game | Iterations | Every hand | One hand | |
|---|---|---|---|---|
| Leduc, 2 players | 20,000 | 0.144 | 0.406 | exploitability, lower is better |
| Leduc, 2 players | 1,000,000 | 0.0161 | 0.0431 | the same, mean of three seeds |
| Leduc, 3 players | 10,000 | 1.33 | 2.92 | distance from an equilibrium (NashConv) |
| Leduc, 3 players | 300,000 | 0.114 | 0.359 | the same |

Leduc's value for the first player comes out at -0.0867 to -0.0868 (known: -0.0856), Kuhn's at
-1/18. Iterations of the two ways cost different amounts of work, so the table shows that it
converges, not how much faster it is.

## Pruning

`.pruning(warmup, threshold, probability)` is Pluribus's negative-regret pruning: after
`warmup` iterations, a traversal is pruned with probability `probability`, and it skips the
traverser's actions whose regret is below `threshold` (except actions that end the game, and
nodes the game marks exempt). Strategy sums are added in every traversal, pruned or not.

**Plain pruning is biased, and in Leduc it freezes actions the equilibrium plays** (Phase 8b;
`docs/research/runs/phase8b/cfr_pruning/RESULT.md`).
- An action below the threshold has its regret updated only in the unpruned traversals, a
  twentieth of them at 0.95. Once there, its regret recovers twenty times slower than it would
  without pruning, and the average plays it too little while the opponent adapts to its absence.
- In Leduc, -10,000 lies inside the regret noise of actions the equilibrium plays. Without
  pruning, such regrets go down to about -20,800 by 4 million iterations and come back on their
  own. The noise grows like the square root of the iteration count, so more iterations make it
  worse, not better.
- Where plain pruning ends far above the rest, most of the best response's gain sits in one
  information set: a jack that checked and faces a raise in round 1 (65% of player 0's gain on
  seed 53). The average folds 95% there, the best response calls, and the call's regret is at
  -10,214, skipped in 44% of the set's visits after the warm-up.
- Stale averages are not the cause: averaging the same regret paths four other ways fixed no
  such seed.
- Leduc has nothing safe to prune: its clearly dominated prunable actions (a king checking
  behind) lose about as fast as the in-support ones wander (about -50,000 at 4 million
  iterations), so no threshold, fixed or scaled with t or sqrt(t), separates them at these
  lengths.

**`.importance_weighted()` removes the bias.** In an unpruned traversal after the warm-up, the
regret update of each action a pruned traversal would have skipped is multiplied by
1 / (1 - probability), and so is every regret update of the traverser below it. One draw decides
the whole traversal, so the factor applies once however many such actions lie on the path. The
expected update of every regret is then the unpruned one. Strategy sums are added as before.
It costs no extra traversal work. Off (the default), a run is the plain one bit for bit
(`tests/golden.rs`, `tests/pruning.rs`). Checkpoints record it (pruning 2); an older build
refuses such a checkpoint.

Leduc under the four-thread test's settings (linear to 400,000 in steps of 20,000; pruning from
100,000 at -10,000 with probability 0.95; 4 million iterations), one thread, seeds 1 to 200, each
seed under all three (`cargo run --release -p cfr --example pruning`):

| Pruning | Mean | sd | Max | Over 2.5e-2 | Over 1.8e-2 | Fewest pruned actions |
|---|---:|---:|---:|---:|---:|---:|
| None | 1.073e-2 | 0.81e-3 | 1.326e-2 | 0 | 0 | 0 |
| Plain | 1.454e-2 | 3.91e-3 | 3.961e-2 | 6 | 23 | 522,183 |
| Importance-weighted | 1.113e-2 | 1.10e-3 | 1.503e-2 | 0 | 0 | 314,777 |

- Paired by seed (standard errors): plain minus importance-weighted +3.41e-3 ± 0.28e-3;
  importance-weighted minus none +0.40e-3 ± 0.10e-3, the price of the extra variance on the
  actions below the line; plain minus none +3.81e-3 ± 0.28e-3.
- The six seeds where plain pruning ends above 2.5e-2 (53, 103, 110, 127, 144 and 179, at
  2.50e-2 to 3.96e-2) end at 1.13e-2 to 1.24e-2 with importance weighting.
- On 4 threads (the test's own run, seed 1, so only the threads' timing differs), 200 runs with
  importance weighting: mean 1.141e-2, sd 1.27e-3, max 1.550e-2, none above 1.8e-2, at least
  433,070 actions pruned in each. Plain pruning in the same run, earlier: 50 runs, max 2.83e-2,
  one above the bound.
- Every value is within 0.0021 of Leduc's -0.085606. A run takes the same time on one core
  with no pruning, plain or importance-weighted (8 to 9 s): pruning saves nothing in Leduc.

What the tests hold:
- `tests/parallel.rs`: the four-thread run, importance-weighted, under 2.5e-2, with the value,
  the pruned share and pruned actions > 0.
- `tests/pruning.rs`, one thread:
  - plain pruning on seed 1 (1.44e-2): a regression check on one seed, not proof that -10,000
    is safe;
  - importance weighting on seeds 53 and 110, where plain pruning ends at 2.50e-2 and 3.96e-2;
  - the weight counted once a traversal, on a one-player ladder with one pruned action under
    another (the squared weight fails it);
  - the option off by default, and the plain run bit for bit wherever it boosts nothing.
- `tests/kuhn2.rs`: plain pruning converges on Kuhn (8 million iterations) and skips work.

No test here shows that a fixed threshold is safe. The blueprint trainer (`blueprint`) builds
this solver with plain pruning; importance weighting for a table run is Kevin's decision.

## Next steps for Phase 6

- Run `--example scale` on the rented machine: the thread table above stops at 4 cores.
- Smaller strategy sums: 32-bit sums would bring a slot from 12 bytes to 8, for the index and
  the dense layout (which keeps every sum since 2 Dec 2026: sums preflop only, with snapshots
  after the flop, failed BR6).
- If the blueprint outgrows what the disk can take in 25 seconds, write the checkpoint from
  several threads into several files, or save only what changed.
- NUMA: on a two-socket machine the arrays should be spread over both sockets' memory.

## Results

All numbers in this section are from `cargo run --release -p cfr --example bench` on the 4-core
cloud container these were built in, one thread. Exploitability is NashConv divided by the number of players.

### Leduc hold'em against OpenSpiel

`tools/reference/openspiel_leduc.py` runs OpenSpiel 2.0.2's vanilla CFR (the Python `CFRSolver`;
the C++ one gives identical numbers) and stores the result in `tests/data/openspiel_leduc.json`.
Both games have 936 information sets (468 per player) and the same NashConv for the uniform policy.

| Iterations | OpenSpiel exploitability | Ours | OpenSpiel value (player 0) | Ours |
|---:|---:|---:|---:|---:|
| 1 | 2.373611111111 | 2.373611111111 | -0.078125000000 | -0.078125000000 |
| 10 | 0.888578983169 | 0.888578983169 | -0.444830940935 | -0.444830940935 |
| 100 | 0.095716353005 | 0.095716353005 | -0.113975303068 | -0.113975303068 |
| 1000 | 0.011817810260 | 0.011817810260 | -0.087223602948 | -0.087223602948 |

The test (`tests/leduc_openspiel.rs`) requires agreement to 1e-12. Matching at iteration 1000
needed the same floating-point order as OpenSpiel: one reach probability per player (not one
running product) and regret matching that divides by the sum instead of multiplying by its
inverse. Before those two changes the runs agreed to 1e-15 up to iteration 100, then drifted
apart by about a factor of 1000 every 100 iterations, to 2e-5 relative at iteration 1000. CFR
amplifies rounding differences; the algorithm was already the same.

OpenSpiel's equilibrium value for player 0 (C++ CFR+, 20,000 iterations, exploitability 4e-6) is
-0.085606. Our CFR+ and DCFR reach it within 1e-5:

| Leduc | 10 | 100 | 1,000 | 10,000 | value at 10,000 | iterations/s |
|---|---:|---:|---:|---:|---:|---:|
| CFR | 8.89e-1 | 9.57e-2 | 1.18e-2 | 2.04e-3 | -0.085807 | 2,079 |
| CFR+ | 6.10e-1 | 1.34e-2 | 2.57e-4 | 6.46e-6 | -0.085606 | 1,564 |
| Linear CFR | 7.21e-1 | 3.45e-2 | 4.83e-3 | 1.11e-3 | -0.085622 | 1,897 |
| DCFR | 7.79e-1 | 7.75e-3 | 1.43e-4 | 5.70e-6 | -0.085606 | 1,891 |

| Leduc | 10^4 | 10^5 | 10^6 | 10^7 | iterations/s |
|---|---:|---:|---:|---:|---:|
| ES-MCCFR | 3.18e-1 | 8.22e-2 | 2.05e-2 | 5.92e-3 | 549,000 |
| ES, linear to 10^5 | 2.54e-1 | 7.13e-2 | 2.15e-2 | 7.91e-3 | 552,000 |
| ES, pruning | 3.18e-1 | 7.38e-2 | 2.15e-2 | 1.28e-2 | 580,000 |
| OS-MCCFR | 1.08 | 4.76e-1 | 1.40e-1 | 6.80e-2 | 1,453,000 |
| OS, linear to 10^7 | 1.02 | 4.46e-1 | 1.38e-1 | 1.44e-1 | 1,462,000 |

One full-width iteration walks the tree once per player (about 16,000 nodes); one MCCFR iteration
is one sampled traversal per player. Every solver runs at 22 to 34 million nodes per second.

### Kuhn poker, 2 players

Game value -1/18 = -0.055556 for player 0. The tests (`tests/kuhn2.rs`) require exploitability
under 0.001 and value within 0.001 for every solver:

| Solver | Iterations in the test | Exploitability then | Speed (iterations/s) |
|---|---:|---:|---:|
| CFR | 2,000 | 5.4e-4 | 305,000 |
| CFR+ | 1,000 | 8.7e-5 | 306,000 |
| Linear CFR | 1,000 | 9.4e-5 | 294,000 |
| DCFR | 1,000 | 1.5e-4 | 301,000 |
| ES-MCCFR | 2,000,000 | 5.4e-4 | 2,190,000 |
| ES, linear to 10^5 | 2,000,000 | 3.0e-4 | 2,216,000 |
| ES, pruning (warm-up 10^4, threshold -10^4) | 8,000,000 | 2.1e-4 | 2,251,000 |
| OS-MCCFR, linear to 10^7 | 60,000,000 | 3.1e-4 | 2,725,000 |

The Monte Carlo budgets were chosen so four different seeds all pass, not just the one in the
test. Worst of the four: 6.3e-4, 6.5e-4, 3.7e-4 and 7.2e-4. Outcome sampling needs by far the
most iterations: it hovers around 1e-3 for tens of millions of them, and some seeds get worse
between 2 x 10^7 and 6 x 10^7 before improving.

### Kuhn poker, 3 players

There is no convergence guarantee with three players, but NashConv falls in practice
(`tests/kuhn3.rs`). Exploitability:

| Kuhn 3p | 10^4 | 10^5 | 10^6 | 10^7 | iterations/s |
|---|---:|---:|---:|---:|---:|
| ES-MCCFR | 8.61e-3 | 2.54e-3 | 1.85e-3 | 5.31e-4 | 859,000 |
| ES, linear to 10^5 | 1.53e-2 | 3.85e-3 | 8.96e-4 | 2.04e-4 | 826,000 |
| ES, pruning | 8.61e-3 | 3.28e-3 | 1.12e-3 | 6.09e-4 | 1,002,000 |
| OS-MCCFR | 5.96e-2 | 9.72e-3 | 1.78e-2 | 4.63e-4 | 1,172,000 |
| OS, linear to 10^7 | 2.45e-2 | 8.13e-3 | 1.02e-2 | 1.13e-2 | 1,196,000 |

Full-width CFR on 3-player Kuhn: 1.2e-4 after 10,000 iterations, DCFR 1.3e-8.

## What the numbers say

- On small games, CFR+ and DCFR beat everything else by orders of magnitude. DCFR is slightly
  ahead of CFR+ here and is the natural default for Modicum-style depth-limited solving.
- External sampling is the Monte Carlo method to build on (Pluribus used it). Outcome sampling is
  much noisier. On 3-player Kuhn it is not even monotone: OpenSpiel's own C++ outcome sampling
  does the same (one seed goes from 2.2e-3 at 10^6 to 1.0e-2 at 4 x 10^6), so this is the
  algorithm, not this code. Linear weighting helps early but hurts if it runs too long with
  outcome sampling: the average then leans on the most recent iterates, which are noisy (Leduc
  and 3-player Kuhn above). Pluribus only applied it for the first 400 minutes. Variance
  reduction with baselines (VR-MCCFR) would be the fix if outcome sampling is ever needed.
- Pruning saves little on these games: they have few clearly bad actions with subtrees behind
  them, Leduc's second round is exempt, and an aggressive threshold (-1 or -1000 on Kuhn) slows
  convergence per iteration. It is there for big trees, where Pluribus reported large speedups.
  Choose the threshold relative to the regret scale of the game, below the regret noise of
  every action the equilibrium plays: plain pruning freezes such actions otherwise, and the
  noise grows with the run ("Pruning" above).
- Exploitability here is exact. Evaluation walks the full tree, so it is limited to games of
  roughly Leduc's size; bigger games will need sampled or abstracted best responses.

## Running

From `engine/`:

```
cargo test --release            # everything, about 80 s
cargo test                      # debug build: skips the 15 long Monte Carlo tests of this crate
cargo run --release -p cfr --example bench              # the Results tables, about 3 minutes
cargo run --release -p cfr --example bench -- leduc es  # one game, one solver
cargo run --release -p cfr --example scale              # threads, memory, checkpoint: 5 minutes
cargo run --release -p cfr --example scale -- wide      # one part: kuhn3, leduc, leduc3, wide,
                                                        # memory or checkpoint
cargo run --release -p cfr --example batched -- kuhn2 2000000 1,64    # batched MCCFR's tables,
cargo run --release -p cfr --example batched -- kuhn3 16000000 1,8,64 # about 2 and 6 minutes
cargo run --release -p cfr --example pruning    # the Pruning tables, about 40 minutes
```

To regenerate the OpenSpiel reference (about 2 minutes, mostly the Python CFR):

```
python3 -m venv /tmp/osenv && /tmp/osenv/bin/pip install open_spiel
/tmp/osenv/bin/python tools/reference/openspiel_leduc.py
```
