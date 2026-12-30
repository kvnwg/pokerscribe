# blueprint: the blueprints (heads-up in Phases 5 and 6, six-max in Phase 8)

A blueprint is a strategy for the whole game, trained in a shrunk version of it and played in
the real one. This crate trains one for heads-up No-Limit Hold'em:

- the game is `abstract_game`'s (a bet menu and a betting tree), with `abstraction`'s bucket
  tables as the card abstraction, through the adapter in that crate's README ("With the
  abstract game");
- training is external-sampling Monte Carlo CFR from `cfr`, on several threads, with
  checkpoints, so a run can be stopped and resumed on the same machine or a bigger one;
- the result is a compact, checked strategy file;
- the file plays as `lbr`'s `Strategy`, with real bets that are not on the menu read by
  `abstract_game`'s pseudo-harmonic mapping, so LBR can measure it and the arena can play it.

The same trainer, file and player work for `abstract_game`'s table games (3 to 6 seats, Phase
8, `docs/research/runs/phase8/README.md`), with BR6, the six-max exploiter, on top: "Table
games" below.

Status, 27 Nov 2026: built and tested; the Phase 5 gate has been run with it ("The Phase 5
gate" below).

In short: bet sizes lower LBR's win rate a lot at 20 big blinds, buckets don't, so the gate
fails (3 of 7 conditions). Phase 6 keeps OCHS on the river and the default reading of small
bets. The Phase 6 game (200bb, a rich preflop, 200 buckets: 97M information sets) needs about 5
to 7 GB, so memory is not what limits it; its training time is uncertain by a factor of about
100 (below).

## Use

```bash
cd engine
cargo build --release -p blueprint
```

Bucket tables first (`engine/crates/abstraction/README.md`): about 1, 3 and 8 minutes on 4
cores for 10, 50 and 200 buckets, 138 MB each, whatever the bucket count.

```bash
./target/release/abstraction-build build --out ~/abstraction/k50 --buckets 50
```

A run is a spec (JSON) and a directory:

```json
{"stack_bb": 20, "menu": "standard", "abstraction": "/root/abstraction/k50",
 "training": {"seed": 1, "threads": 4, "compact_scale": 100.0, "regret_floor": -3100000.0,
              "linear": [200000, 20000000], "pruning": null}}
```

```bash
./target/release/blueprint train --spec spec.json --dir runs/standard-k50 --until 64000000 --every-minutes 10
./target/release/blueprint lbr --strategy runs/standard-k50/strategy-64000000.bps --settings paper --hands 100000
./target/release/blueprint reference --stack 20 --settings paper --hands 100000
./target/release/blueprint gate --plan plan.json
```

| Command | What it does |
| --- | --- |
| `train --spec F --dir D --until N [--every-minutes M] [--threads T]` | Trains the run in `D` to `N` iterations in all, resuming its checkpoint if there is one (the spec must be the same, apart from the threads), saving every `M` minutes and on SIGTERM, then writes `strategy-N.bps`, `latest.txt` and a line in `stages.jsonl`. A table spec (with `players`) trains a table game |
| `lbr --strategy F[,F...] [--label L[,L...]] [--settings LIST] [--hands N] [--seed S] [--deals DIR] [--small-bets smallest\|check-or-call] [--map on\|off]` | LBR against strategy files, one after the other, on every core. `LIST` is short names (`fc14`, `fc34`, `fcpa14`, `fcpa34`, `b56_14`, `b56_34`) or `paper`. Several files in one call share LBR's exact preflop win probabilities, which take minutes the first time (3.5 minutes on 4 cores here). `--map on` memory-maps the files (below) |
| `reference --stack BB ...` | The same for always call, random action and random kind of action |
| `compare --a DEALS --b DEALS` | The difference between two matches on the same deals, with its paired standard error |
| `gate --plan F` | A whole gate plan in one process (`src/gate.rs`): stages, LBR after each, a stop rule, a final measurement. Started again, it carries on where it stopped |
| `bench --spec F [--seconds S] [--warmup S] [--threads 1,2,4] [--players N] [--max-decisions D] [--huge-pages on\|off]` | Training speed and memory. With `--players` (2 to 6), or a table spec, it trains the table game of `abstract_game` (`TableGame`, the spec's menu a table menu such as `six-lean` or a heads-up one), and adds the tree's bytes and the expected betting nodes an iteration under uniform play; with Pluribus's memory layout if the spec's `training.dense` asks for it (below). `huge_pages` in the result: the bytes marked for huge pages and the bytes the kernel backs with them while the solver is alive (`--huge-pages off` to measure without) |
| `speeds --plan F [--out F]` | The every-hand trainer's speed in several ways in one process (`src/speeds.rs`): today's locks or `cfr::Sharing`'s new way, on any number of threads, from new memory or on warmed-up numbers, with memory written first or not. Waits, huge pages, page faults and context switches beside each speed; `count_updates` checks that no update was lost. `docs/research/runs/many_cores/` |
| `size --stack BB --menu NAME --buckets B [--players N [--limp RULE]]` | Information sets and regret slots of a game, without building it. With `--players`, a table game (`--limp` as a spec's `limp`, and then in the line): also the slots by players still in, the street starts, the betting nodes an iteration under uniform play, and the memory a run would need (`memory_gb`: regrets and sums, the index fresh and after a resume, now the same, the checkpoint and the strategy file, and with Pluribus's memory layout (below) the training memory and the checkpoint, `dense` and `dense_checkpoint_file`) |
| `info F` | A strategy file's header |
| `export (--config F \| --spec F) --checkpoint C --out S [--tables DIR]` | The strategy file of any saved checkpoint, off the machine that trained it: the spec (a trainer config or a run's `spec.json`, heads-up or table), the checkpoint, and the tables (`--tables`, or the directory the spec names). A run on Pluribus's memory layout (below) needs nothing more: its checkpoint holds every sum |
| `respond --strategy F --out R (--seconds S \| --iterations N) [--seat K] [--threads T] [--seed S] [--linear I,U] [--value-hands N] [--tables DIR]` | BR6: trains a response to the table strategy file `F` (every seat, or seat `K` with the button 0) and writes it as a strategy file of the same game, with `--value-hands` also what it wins (below) |
| `respond-value --strategy F --response R [--hands N] [--seed S] [--seat K]` | What the response `R` wins against `F` in the abstract game: bb/100 with its standard error, overall and by seat (1M hands from seed 8401 by default) |
| `table-match --strategies F[?read=R],F[,...] [--lineup I,J,...] [--deals N] [--seed S] [--first-deal K] [--rotation R] [--threads T] [--tables DIR] [--aivat on\|off] [--shared-randomness on\|off] [--out R] [--rows FILE] [--map on\|off]` | Table strategy files against each other in the arena, duplicate with AIVAT (below): `--lineup` gives each seat a file by its place in the list (by default the second file in one seat and the first in the rest), 10,000 deals from seed 1 by default. `F?read=R` plays a file with read rules (`ReadRules`, "Playing" below), as an agent apart from `F` without them. Prints the arena's report with the load time and the peak memory; `--out` also saves the report, `--rows` every hand of the first place's file (the arena's "Rows"). `--first-deal K` plays deals K to K + N - 1 of the seed's match, a shard of a longer one (the arena's "Rows"; the line then has `first_deal`). `--rotation R` plays only rotation R of the duplicate match, every deal in order on one thread (`arena::MatchConfig::fixed_rotation`; refused with `--threads` above 1): one stream, for an agent that learns from hand to hand (L3's X in `search table-match`); the line then has `rotation`. `--map on` memory-maps the files (below) and adds `load` and `resident_now` to the report. `--aivat off` leaves AIVAT out: every other figure is the same to the bit (`tests/aivat_opt_in.rs`; the line's decision counts leave out AIVAT's questions), and on the lab blueprints the match ran 7 to 10 times faster (`docs/research/runs/speed/`) |
| `post-process --strategy F --out O --how purify\|threshold:T [--tables DIR]` | A table strategy file for play (`src/post.rs`, Phase 8's check A5): every reached information set thresholded at `T` (actions under it dropped, the rest renormalized, the most likely kept) or purified (the most likely action, ties shared); unreached ones stay uniform. The same bytes on any number of threads; the header's `post` says what was done, and a second post-processing is refused. Prints what changed, overall and by street |
| `post-process --strategy F --out O --how before-the-flop` | Not for play: `F`'s numbers before the flop and none after it (`src/before_flop.rs`), 28 MB instead of 5.9 GB for `six-lean`. LBR6's fcpa6 needs no more of the file it plays. It needs no card tables, nor does the result. Every seat refuses the result, only `lbr6 --play` takes it |
| `pack --strategy F --out O`, `unpack --packed P --out O` | Such a cut file as small as it gets, and the same file again, byte for byte (`src/pack.rs`). The checksum of the strategy file is in the packed one. `pack` unpacks it once before it writes it |
| `small look F`, `small make F O`, `small check F O`, `small undo O F` | A table strategy file in the small form (below, "The small form"): what it holds and how small it gets, without writing; the small file; every number of `F` asked in `O` by the code that plays, a failure if one differs; the ordinary file again, byte for byte. They stream, on every core (`RAYON_NUM_THREADS` for fewer), and write over nothing |
| `small cut F O 1\|2\|3` | Only the first pages of a small file: before the flop, up to the flop, or up to the turn. Whoever asks `O` about a later street gets a stop, never an answer, and the whole file can't be made from it. The council reads on in its own file there (`stranger=`, `docs/research/runs/council/carried_files/README.md`). The card tables of the streets that are gone can stay at home (`abstraction-build name`) |
| `--config F --checkpoint-dir D [--resume] [--threads T]` | The trainer contract of `tools/cloud` (below), for heads-up and table specs |

Every command prints one JSON object per result. Menus by name: `abstract_game`'s
`push_fold`, `minimal`, `small`, `standard` and `wide`, and `rich` (the standard menu after
the flop with the wide menu's preflop: 8 opens, 5 3-bets, 4 4-bets and 2 5-bets, each with
all in), the kind of game the Phase 6 run is planned for.

From Rust:

```rust
use blueprint::{Blueprint, Run, Spec};
use lbr::{play_match, LbrConfig, MatchConfig};

let spec = Spec::from_json(&std::fs::read_to_string("spec.json")?)?;
let mut run = Run::open(spec, "runs/standard-k50".as_ref())?;
run.train(64_000_000, Some(10.0))?;
run.export()?.file.save("strategy.bps".as_ref())?;

let blueprint = Blueprint::load("strategy.bps".as_ref(), None)?; // with the tables it names
let table = MatchConfig { stack: 2_000, ..MatchConfig::acpc(100_000, 1) };
println!("{}", play_match(&blueprint, &LbrConfig::default(), &table));
```

From Python, in the arena (`engine/crates/py/README.md`): the agent `blueprint:<file>`.

```bash
python tools/b0_arena.py blueprint:runs/standard-k50/strategy-64000000.bps --stack-bb 20 --deals 1000
```

## Training

`Run` (`src/train.rs`) holds a run's directory: `spec.json`, `checkpoint.ckpt` (cfr's
checkpoint: every regret and strategy sum) and `log.jsonl` (one line per session: iterations,
seconds, speed, memory, saves). It trains with `cfr`'s `Mccfr` as configured by the spec's
`training`:

| Setting | Meaning | Default |
| --- | --- | --- |
| `seed` | cfr's seed | 1 |
| `threads` | Lock-free threads sharing the tables, as Pluribus ran it. May change on resume | 4 |
| `compact_scale` | Regrets as 32-bit integers, `round(regret * scale)`. Regrets are in big blinds, so 100 is one unit a chip at blinds 50/100 | 100 |
| `regret_floor` | Regrets never go below this many big blinds (Pluribus: -310 million chips, which is -3.1 million big blinds at 100 chips a big blind) | -3.1 million |
| `linear` | `[interval, until]`: linear weighting every `interval` iterations up to `until` | none |
| `pruning` | `{warmup, threshold, probability}`: Pluribus's negative-regret pruning, the threshold in big blinds (Pluribus: -300 million chips, -3 million big blinds). The river is never pruned (`abstract_game`). `"importance_weighted": true` adds cfr's importance weighting (the cfr README, "Pruning"): it changes the strategy wherever pruning fires, so it is off unless asked for | none |
| `dense` | `{}`: Pluribus's memory layout for a table run (below), the same run as the index's. Left out of the JSON when off, so specs and files are as before. The first version's `first_snapshot` and `snapshot_every` are refused (dropped on 2 Dec 2026) | none (the index) |

A stop asked for with SIGTERM saves and returns (`Session::stopped`). The strategy file is
written from the run at any point (`Run::export`), so a stage of a long run can be measured
while it goes on.

### Pluribus's memory layout (`training.dense`, Phase 8b's S1a)

`src/dense.rs`, on cfr's dense layout (`cfr::DenseLayout`, cfr's README); ROADMAP 4.1 item 4,
and the full average everywhere as Kevin decided on 2 Dec 2026 (ROADMAP section 13). An
efficiency change, judged on section 13's conditions, never a strength claim. Table runs only
(a heads-up spec with `dense` is refused). A spec turns it on with `"dense": {}`.

- **Regrets and strategy sums** are laid out by the betting tree, a group per decision point
  and a member per bucket of its street, so there is no index: 4 bytes a slot for the regret
  with integer regrets and 8 for the strategy sum, on every street. The arrays cover the whole
  tree, but pages training never writes take no memory (by page: 4 KiB, or 2 MiB under huge
  pages, where a long run soon writes them all).
- **The run is the index's.** On one thread every regret, every strategy sum, every draw and
  every counter is the index run's, bit for bit, so the strategy file and its weights are the
  index run's byte for byte, and the change between stages is measured as for the index. With
  more threads a run isn't repeatable to the bit, with either layout (the threads' order).
- **Checkpoints** hold the whole arrays (cfr's version 2), 12 bytes a slot whatever was
  reached. A dense checkpoint is refused by a run with the index and the other way round.
- **The memory** (`size`'s `dense`): 12 bytes a slot and 24 a decision point, 2.09 GB for
  `six-lean` at 100 big blinds with six players and k10, 35.46 GB with k200. Everyone's limps
  (`limp: everyone`) make that tree 7.3 times larger: 15.32 GB with k10. An export holds the
  file and the weights (2 bytes a slot, 8 an information set) on top of training, as with the
  index.
- **The first version** kept the average preflop only, as Pluribus did, and averaged
  snapshots of the current strategy after the flop (`first_snapshot`, `snapshot_every`).
  S1a's free check on k10 lab files (`docs/research/runs/phase8b/s1a/NO_WORSE.md`) found it
  far more exploitable: BR6 won +38 to +43 bb/100 against means of 12 to 16 snapshots,
  against +3.9 and +5.5 for two index runs' files. Its LBR6-wide-T reading, +25 ± 10 against
  one index run, turned out to be within the spread of two index runs
  (`runs/phase8b/s1a/full_average/RESULT.md`). It was dropped on 2 Dec 2026. Its settings are
  refused with a message saying so; its files (a header with `snapshots`) still load and
  play.

`tests/dense.rs` checks it (below). Measured on `six-lean` at six players with k10 against
two index runs of the same spec, 64M iterations on 4 threads
(`docs/research/runs/phase8b/s1a/full_average/RESULT.md`, 2 Dec 2026):
- BR6 and LBR6-wide-T within their pre-registered tolerances.
- 1.56 to 1.61 times as many iterations a second.
- 2.44 GB resident at the end of training and 3.09 GB at the export's peak; the index's were
  1.10 GB and 1.72 GB. The model: 2.09 GB of arrays plus a 0.50 GB base.
- Checkpoints of 1.92 GB, against 0.56 GB.

At k200 that projects to about 37.5 GB in training and 54.5 GB at an export's peak, against
Mark 3's index at 11.65 GB and 32.6 GB.

### Every hand at once (`training.every_hand`)

`"every_hand": true` beside `"dense": {}` in a table spec trains with `cfr`'s every-hand traversal:
each walk of the tree updates every hand the trained player could hold, not the one it was dealt.
The game, the tree, the tables, the checkpoint and the strategy file are the same, and everything
that reads a strategy file reads these.

```json
{"players": 6, "stack_bb": 100, "menu": "six-lean", "abstraction": "/root/abstraction/k200",
 "training": {"seed": 1, "threads": 64, "compact_scale": 100.0, "regret_floor": -3100000.0,
              "linear": [20000, 800000], "dense": {}, "every_hand": true}}
```

- **Iterations don't compare** between the two ways: compare time, and how the files play. Linear
  weighting's two numbers are iterations too, so they are chosen again for it.
- `"hands_per_deal": 32` beside it updates only 32 of the hands in each walk, drawn at random (all of
  them without it). For the lab so far: `docs/research/runs/trainer_hands/`.
- `"tremble": {"chance": 0.01}` beside it: at each decision of the *others*, the move is drawn evenly from all moves with that chance (the
  plain form of `cfr::Tremble`; `"corrected": 0.1` in it asks for the corrected one, with that least weight). Off without it, bit for bit.
  The first line says what a run trembles with, and so does each session in `log.jsonl`. A run keeps its hand: going on with another, or
  with none, is refused. `speeds` takes it in a leg. `docs/research/runs/trainer_hands/tremble_full/`.
- Refused: a heads-up spec, a spec without `dense`, pruning, and more than 256 buckets on a street.
- `train --snapshots N1,N2,...` and the cloud trainer's `"strategies": {"at": [N1, N2, ...]}` write
  the strategy at iterations fixed in advance, without a save first. `--report-minutes R` and
  `"report_minutes"` set how often a line reports iterations a second, the situations visited, the
  bytes of their numbers (`row_bytes`), the memory of the whole process, and how often a thread found
  a row taken (`lock_waits`). An every-hand run reports each minute unless told otherwise.
- With several threads no update is lost (`cfr`'s README); one thread repeats bit for bit.
- Early work, speeds and the agreement test's tolerances: `docs/research/runs/fast_trainer/README.md`.

- **Weak seats** (`blueprint::WeakSeats`, off, an experiment and not in any spec): at the start of a deal each other seat is, with
  some chance and for the whole hand, a weak player of a population (`WeakPlayers`; the council's models are one,
  `council::population`). `src/weak_seats.rs` plays the tree's line out as a real hand for them, and reads their bets as play reads
  real ones. `docs/research/runs/trainer_hands/weak_seats/`.

### Players who want the wrong thing (`training.goal`)

`"goal": {"curious": 0.3, "scared": 1.0}` in a table spec bends what a hand's result is worth to everybody at the table (`abstract_game::Goal`).
The file then plays well for a wrong goal. **It makes models of weak players for the council, never a file of ours.** Off unless a spec names it.

| Name | What it bends | From, to |
| --- | --- | --- |
| `curious` | this part of a loss doesn't hurt if the cards were shown | 0 to 0.99 |
| `bored` | every fold hurts by so many big blinds more | 0 to 10 |
| `stubborn` | what was put in and folded counts for this much more | 0 to 10 |
| `scared`, `greedy` | every big blind lost (won) beyond ten counts for this much more | 0 to 10 |
| `proud` | a pot won without a showdown counts for this much more | 0 to 10 |
| `blind` | a big result counts for less than its size | 0 to 0.99 |
| `slip` | no goal: how often the others at the table do just anything during the training. Needs `every_hand` | 0 to 0.99 |

A strategy file names the goal it was trained for (`info`). Forty-eight such players: `docs/research/runs/council/kinds/goals.py`.

A strategy file's **fingerprint** (`info`, `train`'s and the stages' lines,
`StrategyFile::fingerprint`) is a hash of the file without its training time. The file's own checksum
covers the time, so two runs with the same result differ in it; their fingerprints are the same.

### On a rented machine (`tools/cloud`)

```bash
blueprint --config trainer.json --checkpoint-dir DIR [--resume] [--threads 64]
```

is the trainer contract of `tools/cloud/README.md` ("The trainer"). `trainer.json` is
`{"spec": {...}, "until": N, "every_minutes": M}`. It trains in `DIR` in sessions of about `M`
minutes, each ending with a save of `checkpoint.ckpt` (written to a temporary name, then
renamed) and a progress line (`{"iterations": ..., "target_iterations": ...}`, with the speed
and memory). On SIGTERM it saves, prints `{"event": "saved on SIGTERM", ...}` and exits with
75; with `--resume` it carries on from the checkpoint; at `N` it writes `strategy.bps` and
exits with 0. `--resume` with no checkpoint is an error, not a fresh start.

With `"strategies": {"first": F, "factor": K}` in `trainer.json` it also writes the strategy at
fixed stages, `F`, `F x K`, `F x K x K`, ... and `N`, as `strategy-<iterations>.bps` in `DIR`
(the last one is also `strategy.bps`, a hard link). A session never runs past the next stage.
`"stage_prefix": "P"` names them `P-<iterations>.bps` instead (a plain name: letters, digits,
`-` and `_`), so a run can keep its stage files beside another run's `strategy-*.bps` in the
same folder (S1b Route L's job, where tools/cloud puts Mark 3's files beside the new run's).
At each stage a line goes to `stages.jsonl` in `DIR` (and to standard output) with:

- `change` and `change_from`: how far the average strategy moved since the latest earlier
  stage file in `DIR` (`StrategyFile::change_from`, each information set weighted by how often
  it is reached). It needs the solver's weights, so it is measured here, when the file is
  written, not afterwards; on a new machine `tools/cloud` puts the earlier files back first.
- `regrets`: by street, the share of regret slots below -1,000, -10,000, -100,000 and
  -1,000,000 big blinds, below the pruning threshold and at the floor, and the lowest;
- `pruning`: the solver's counters (traversals and actions pruned, states visited);
- the time the export and the measures took, and the process's memory.

Every-hand runs only: `"sharing": {"patient": true, "merge_every": 64}` sets how the threads share the busiest
rows (`cfr::Sharing`), `"written_first": true` has the arrays take their memory before the first round. Neither
is part of the run's spec, so a restart may change them. The `started` line says both. For measuring only,
`"cores": 4` in `sharing` has the run's threads take turns on 4 real ones (`cfr::Mccfr::take_turns`).

`"goes_on_from": {"iterations": N, "compact_scale": S, "regret_floor": F, "linear": [I, U]}` lets a run start from
another run's last checkpoint with a unit, a floor or discounts of its own: the checkpoint must stand at exactly N with exactly those
settings, and is then turned into the spec's. Without it, and on every later start, the checkpoint's settings must
be the spec's (only the threads may differ). `docs/research/runs/trainer_hands/full_size/LONGER.md`.

With `"streamed_export": true` the stage files are written block by block, as `train --streamed-export on`
writes them: the same files and the same lines, without the file and its weights in memory (for `six-mwi` at 200
groups 47 GB less at the peak). It needs `training.dense` and `strategies`.

A stop between a stage's save and its file is caught up when the run resumes. The export
reads the tables in place (no copy of them), one part of cfr's index a thread on all the
run's threads (`Mccfr::for_each_set_in`); each information set writes only its own
probabilities, so the file is the same byte for byte on any number of threads. The change
measure runs on all threads too, over fixed groups of decision points added in order, so it is
the same on any number of threads. The file is saved and loaded in blocks of 512K
probabilities, hashed as they go, so neither holds a second copy of it (`tests/file.rs` checks
both, and that a load refuses every damaged file that reading the bytes refuses). The Phase 6
game peaks at about 8 GB in an export. On a six-lean run at 6M iterations (a 5.9 GB file, from
its checkpoint with `export`), 29 Nov 2026: 40.1 s and 11.9 GB at the peak before; 37.9 s on 1
thread and 30.3 s on 4 (the export 3.7 s, the save 20.6 s on this machine's disk, about
350 MB/s), 6.1 GB at the peak, the same file. `export` reports `threads`, `resume_seconds`,
`export_seconds` and `save_seconds`. Most of a save is the disk: the conversion and the hash
take about 2 of the 20 seconds.

Checked end to end with the real supervisor (`docs/research/runs/phase5_gate/cloud_local_test.py`):
machine 1 trains, every process gets SIGTERM, the trainer saves at 2,558,692 iterations and
the supervisor uploads it; machine 2 starts with an empty disk, downloads it, resumes at
exactly 2,558,692 and finishes; the run's state is "done". The Phase 6 run copies the tables
in the bundle (`TRAINER_FILES`, at `/opt/pscloud/bundle/files/k200`), and its dress rehearsal
on this machine (`docs/research/runs/phase6/README.md`) runs the stages through a SIGTERM, a
new machine and a stop. `tests/tables.rs` checks the stages on a small game: a SIGTERM after
the first stage, a resume, every stage once, the change measured from the second on, pruning
counted, and `export` from the last checkpoint giving the same strategy.

## The strategy file

`src/file.rs`. Every information set of the abstract game is a decision point of the betting
tree and a bucket of its street, so the strategy is one block per decision point, `buckets x
actions` probabilities each, in decision point order, with no keys:

| Bytes | What |
| --- | --- |
| 8 | `PSBLUEP` and a newline |
| 4 | Format version: 1, or 2 for a game that shares storage (design B: a block per storage group, the header's `game.groups` records them) |
| 4 | Length `H` of the header |
| `H` | The header as JSON: the game (stack, blinds, menu in words, decision points, actions, buckets), the spec, the tables' bucket counts, checksums and river feature, information sets, how many were reached, iterations and training seconds |
| slots x 2 | Each probability times 65,535 as a little-endian `u16`. An information set's numbers sum to exactly 65,535, or are all 0 when training never reached it (it is then played uniformly) |
| 8 | XXH64 of every byte before it |

- It holds the average strategy. Information sets reached only while their own player was
  traversing have no strategy sums; they get the current strategy (regret matching). Files of
  the dense layout's first version (above) hold the mean of snapshots after the flop, and
  their header's `snapshots` lists them; they still load, and nothing writes the field now
  (left out of other files, which are as before).
- Two bytes a probability: 5.5 MB for standard-k200 at 20 big blinds, 0.50 GB for the Phase 6
  game (251.7M slots).
- Loading checks the magic, version, length and checksum, that the file fits the game, and
  that the tables are the ones it was trained with (their checksums), so a strategy is never
  played with other tables.

### The small form

`src/small.rs` (the layout, byte by byte) and `src/small/make.rs` (making, checking, undoing). The same numbers in a fraction
of the room: a decision has a record only if training reached it, the record only the card groups that were reached, and of a
group's numbers only those that can't be worked out from the others. Nothing is rounded.
`docs/research/runs/small_own_file/RESULTS.md` has the sizes, the proofs and the speed.

- **The same name.** `StrategyFile::open` sees from the first bytes (`PSBLUES`) which form a file has, so `blueprint:FILE`, the
  matches, the exam, the council, LBR, the search and the play table take both. The header stands in the same place and is the
  same, and so is `StrategyFile::fingerprint`.
- **Reading.** A question reads one entry of the index and one record, from memory or from the mapping. Ask by decision and card
  group: `Probs::row`, or `Probs::rows` for every group at once. `Probs::with`, which asks by place, takes only ordinary files.
- **Who needs every number in one array.** `respond` (BR6), `respond-value` and `post-process` lay a small file out in memory
  first (`load_table_file`), and take as much of it as with the ordinary file. The rest (`StrategyFile::load`: `pack`, a response,
  the stages of a gate) stops with an error that names `small undo`.
- **What it can't hold** is refused by `make`, with the decision: a row that adds up to neither 65,535 nor 0 (no program here
  writes one), more than 56 moves, more than 65,536 card groups, a record above 65,535 bytes.

### Antes and the rake (Phase 10)

A spec (heads-up or table) takes `ante` (chips each seat posts before the blinds) and `rake`
(a `format::Rake`, in big blinds: `{"percent": 5.0, "cap_bb": 3.0, "no_flop_no_drop": true}` is
K1), both left out of the JSON when there are none, so every spec and file written before
reads and writes the same. With them the game is trained with them (`abstract_game`'s raked
payoffs), and the file's header records both in chips (`game.ante`, `game.rake`, again left out
when there are none). A file is refused by a game with another ante or rake.

A strategy trained with a rake plays only at a table with the same rake, unless asked
(`blueprint::check_rake`; section 3.2 of `docs/research/runs/phase10/README.md`); an unraked
strategy plays anywhere. The ante the same way (`blueprint::check_ante`): a strategy trained
with an ante plays only at that ante unless asked, one trained without plays anywhere. `lbr`
and `table-match` play at tables with no rake and no ante, so they refuse a raked file unless
`--any-rake 1` and an anted one unless `--any-ante 1`; `search` refuses a raked file at a
table with another rake (its `--rake`) and an anted one (its tables have no ante) the same
way. The gate (`gate --plan`) plays LBR at each spec's rake (`gate::lbr_table`, the rake in
`lbr.jsonl` and `final.jsonl` when there is one), and refuses a spec with an ante before any
training, as LBR plays without antes. The Python bindings refuse a raked file, and an anted
one at a table with another ante.

### Read or memory-mapped (IDEAS.md A4)

A strategy file is played from memory (`Load::Read`, the default everywhere, as before) or
memory-mapped (`Load::Map`): `Blueprint::open`, `TableBlueprint::open`, `StrategyFile::open`
(`src/probs.rs`). Mapped, the probabilities stay in the file and the system reads the pages a
decision needs, keeps them while there is room and drops them when memory is short, so the
six-max 1,024M file (5.9 GB) plays on a machine with less memory to spare than that. The play
is the same to the last bit: `Probs::with` gives the same `u16`s from the mapping as from
memory (in place where the file's numbers are aligned, else copied a decision point at a
time; the header's length decides).

- Opening a mapped file checks exactly what loading checks, in the same order and with the
  same messages (magic, version, header, length, checksum, game, tables): it reads the file
  once to check the XXH64 and maps it after. The read goes around the page cache on macOS
  (`F_NOCACHE`), so the check doesn't fill memory with the file.
- The mapping is of the file that was checked (same device, inode and length). A file
  replaced on disk afterwards (a new export renamed over it) leaves the mapping on the old
  one; a file changed in place while mapped is not supported (no command does that).
- `--map on` on `lbr` and `table-match`; `blueprint:<file>?map=1` in the Python bindings and
  `--map on` in `search` (their READMEs). Read is the default, so the cloud runs are
  unchanged.
- `resident_split()` gives the memory split into private memory (`anon`) and mapped file
  pages (`file`), from `/proc/self/status` (Linux; `None` elsewhere).

## Playing in the real game

`Blueprint` (`src/play.rs`) answers `lbr`'s `Strategy`: for a public state and a hand, a
probability for each legal action. It walks the real betting through the abstract tree, one
action at a time:

- fold, check and call are the abstract fold and check or call;
- a real all in is the menu's all in where the menu has one;
- any other raise is read as one of the two menu raises around it, with
  `abstract_game::map_size` (the pseudo-harmonic mapping) on sizes measured as shares of the
  pot. The draw comes from a hash of the betting and public cards up to that raise, so the
  same public state is always read the same way, and the strategy LBR reads is the strategy
  that plays;
- a raise smaller than every menu raise is read as the smallest (the mapping's rule as
  written, and the default), or, with `SmallBets::CheckOrCall`, between a check or call and
  the smallest raise (the mapping with 0 first on the menu, as `map_size`'s documentation
  suggests). A raise read as a check or call that ends the abstract street is answered with
  a call before the abstract game moves on.

The answer is the stored strategy at the decision point reached for the hand's bucket on this
street, each menu raise turned back into a real one: the same share of the real pot (all in
stays all in), rounded and kept in the legal range, with raises that land on the same amount
merged. Where the abstract game can't follow (a raise where the menu has none, or a hand over
in the abstract game but not in the real one) it checks or calls for the rest of the hand;
`off_tree_share` counts how often.

## The Phase 5 gate

Run on 27 Nov 2026 with this crate (`docs/research/experiments.md`, "Phase 5: the gate"; plan,
logs, scripts and tables in `docs/research/runs/phase5_gate/`). Heads-up at 20 big blinds, two
menus (small, standard) and three bucket counts (10, 50 and 200 per postflop street, OCHS on the
river), plus 50 buckets with equity on the river; each run trained until LBR was flat and the
strategy changed by at most 8% over a doubling of the iterations, then measured on the same
100,000 deals (seed 778) with five LBR settings. M is the largest.

| Run | Information sets | Iterations | M, bb/100 |
| --- | ---: | ---: | ---: |
| small-k10 | 14,828 | 8M | 120.4 ± 1.8 |
| small-k50 | 66,028 | 16M | 125.3 ± 1.8 |
| small-k200 | 258,028 | 64M | 128.9 ± 1.9 |
| standard-k10 | 64,580 | 32M | 105.1 ± 1.8 |
| standard-k50 | 282,340 | 64M | 111.7 ± 1.9 |
| standard-k200 | 1,098,940 | 64M | 112.3 ± 1.9 |
| small-k50eq (equity river) | 66,028 | 32M | 127.9 ± 1.8 |
| standard-k50eq (equity river) | 282,340 | 64M | 107.3 ± 1.8 |
| Always call (reference) | | | 320.8 ± 2.1 |
| Random kind of action (reference) | | | 353.3 ± 3.5 |
| Random action (reference) | | | 465.4 ± 3.8 |

- **The gate fails: 3 of its 7 conditions hold.** More bet sizes lower M by 13.6 to 16.6
  bb/100 at every bucket count (8.5 to 10.5 paired SE). More buckets don't: from 10 to 50, M
  rises on both menus (+4.9 and +6.6, 3.2 and 4.6 SE), and from 50 to 200 it rises again on
  the small menu (+3.6, 2.5 SE) and stays flat on the standard one (+0.6 ± 1.4).
- **OCHS against equity on the river:** neither is better on both menus (on M, over both deal
  sets, equity +0.2 ± 1.1 on the small menu and -5.2 ± 1.0 on the standard one), so Phase 6
  keeps OCHS, as pre-registered. Equity on the standard menu is worth checking again deeper.
- **Small bets** are best read as the smallest menu size (the default). Reading them as a check
  or call is worse on every run (by 14 to 32 bb/100 with `b56_34`).
- **What LBR wins comes mostly from bets that are not on the menu.** With the 56 bet sizes,
  about 18% of the blueprint's decisions are off the tree, where it checks or calls whatever it
  holds, and LBR wins 105 to 129 bb/100. With pot and all in only (fcpa) it is under 0.5% and
  LBR wins -1 to 16.

Checks added after the gate (not pre-registered; `docs/research/runs/phase5_gate/checks.md`):

- **Fresh deals**: all eight runs again on a third deal set (seed 779, `b56_14`). The verdict is
  the same. Pooled over both deal sets, more sizes lower M by 14.3 to 17.6 bb/100, and more
  buckets raise it by 4.9 and 4.6 from 10 to 50, then move it by +2.3 and -0.6 from 50 to 200.
- **Longer training**: small-k10 trained to 8 times its stop and small-k200 to 4 times. Both rose
  further (+4.6 and +2.5), and small-k200 stayed 6.4 ± 1.4 above small-k10.
- **Repeatability**: the same strategy file, setting and seed give the same result deal by deal,
  in another process.

## Table games (Phase 8)

The six-max blueprint is trained, saved and played as the heads-up one is, on
`abstract_game`'s `TableGame` (3 to 6 seats, or 2 with a table menu). The plan, the sizes and
the gate: `docs/research/runs/phase8/README.md`.

- **Spec**: a `TableSpec` is a spec with `players` (`src/spec.rs`). Its menu is a table menu
  by name (`six-lean` and the others in `abstract_game::TABLE_MENU_NAMES`) or a heads-up menu
  used at every pot size. A run's `spec.json` says which kind of run it is: a heads-up spec
  never opens a table run, and the other way round. `limp` (`nobody`, `small_blind` or
  `everyone`; ROADMAP 4.1 item 1, off by default) sets who may limp in place of the menu's
  own rule (in `six-lean` the small blind only). Left out, it is left out of the JSON, so
  every spec and file written before reads, writes and builds the same game. With
  `everyone` every seat may limp first in and limp behind, and the big blind may check
  after limps; the hands without such a limp are the menu's own tree, node for node, and the
  tree grows 7 to 8 times at six players (`size --players 6 --limp everyone`). A run
  directory refuses a spec with another rule, as any other change to the spec.

  ```json
  {"players": 6, "stack_bb": 100, "menu": "six-lean", "abstraction": "/root/abstraction/k200",
   "training": {"seed": 1, "threads": 64, "compact_scale": 100.0, "regret_floor": -3100000.0,
                "linear": [1750000, 70000000],
                "pruning": {"warmup": 35000000, "threshold": -3000000.0, "probability": 0.95}}}
  ```

- **Training**: `Trainer<S>` (`src/train.rs`) is generic over the spec (`RunSpec`); `Run` is
  the heads-up trainer and `TableRun` the table one, with the same directory, checkpoint,
  sessions, stages and export. `train`, `export` and the cloud trainer contract take either
  spec, so `tools/cloud` runs a table game with no change to its contract (its `started` event
  says `players`, and `huge_pages` in `trainer.json` can turn the marking off).
- **Strategy file**: the same format. The header's `game` adds `players` (left out at 2, so
  heads-up files are byte for byte as before) and the menu in words; `table` holds the table
  spec (`spec` holds a heads-up one). Loading checks the game as for heads-up files: a table
  file never loads into another table, nor into the heads-up game. `load_table_file` loads one
  with its tables.
- **Playing**: `TableBlueprint` (`src/table_play.rs`) is `lbr`'s `Strategy` for a table file,
  as `Blueprint` is for a heads-up one, and the Python agent `blueprint:<file>` loads either
  kind (`engine/crates/py`). Real seats map to the abstract game's by their place after the
  button, so any button works. Bets off the menu are read by the pseudo-harmonic mapping as in
  "Playing in the real game" (the smallest-raise reading of small bets only). A limp where the
  tree has no call (the first to act may only fold or open) is read as the smallest open;
  with `limp: everyone` the tree has one, and a limp is read as the limp.
  Where the abstract game can't follow it checks or calls, counted by `off_tree_share`.
  **Read rules** (`ReadRules`, `with_read_rules`; ROADMAP 4.1 item 2, play-time settings,
  each off by default): `never_all_in` (2a, G4's counterfactual) never reads a raise that
  isn't all in as the menu's all-in where the node has another raise: the mapping chooses
  among the other raises instead. A real all-in is still the menu's all-in, and a node whose
  only raise is all in (every multiway raise in `six-lean`) still reads any raise as it.
  `last_node` (2b): where the abstract game can't follow, the seat to act plays the stored
  strategy of the last decision point of the tree where it acted (the one where its own
  action left the tree included), for its bucket on that point's street, each action carried
  over by kind (a fold stays a fold, or a check with nothing to call; a raise the same share
  of the real pot; all in stays all in), instead of checking or calling; a seat that never
  acted on the tree still checks or calls (`fallback_point` names the point). `limp_hu`
  reads a heads-up pot after one limp the tree has no room for as the tree's limped pot
  after the flop. `near_all_in` (the salvage review, `docs/research/runs/phase8b/s1a/
  SALVAGE.md`): a raise above every other raise of the menu that leaves the raiser at most a
  quarter of the pot behind once called (`commits`, `NEAR_ALL_IN_BEHIND`) is read as the
  menu's all-in, as a real all-in is; without it `never_all_in` reads such a raise (an open
  to 95 of 100 big blinds) as the menu's largest other raise. By name:
  `FILE?read=never-all-in`, `last-node`, `limp-hu`, `near-all-in`, joined by `+`, in
  `table-match`, `lbr6` and the Python bindings.
  For Phase 8b's range updates, `mapped_action_prob_for_range` gives the probability of any
  real action for a list of hands: exact for an action the node plays (as
  `action_prob_for_range`), and for any other the node's reading of it in play averaged over
  the mapping's draw (a raise between two menu raises, a limp read as the smallest open, the
  menu's all-in). Play and this reading share one function (`read`), so they can't drift.
  `decision_points_mapped` gives every decision point a public state can be read as, with
  its probability over the mapping's draws (each raise between two menu raises followed both
  ways, by the same read rules), as the heads-up `decision_points_mapped` does: the table
  preflop search values its flop starts with it (`engine/crates/search`, ROADMAP 4.1 item 2c).
  `mapped_readings_of` keeps those readings apart and says how the real action taken there is
  read at each (the edges, with weights: 1 on each edge that lands on an action the node
  plays exactly, else play's reading, one edge or the mapping's two), leaving out a reading
  with no edge of the action's kind: L3's six-max observer (`engine/crates/oppmodel`).
  It keeps the file's probabilities as they were loaded (no copy), so a process holding a
  six-lean file peaks at about the file's size. Against B0: `tools/b0_arena.py
  blueprint:<file> --players 6` (one blueprint among five B0, `--b0-seats 1` for one B0 among
  five) and `tools/compare.py blueprint:<file>` (the blueprint in the simulator's app seat,
  against B0 in that seat on the same seeds), Phase 8's B7 and B8.
- **BR6** (`src/respond.rs`): the exploiter of the gate. `ResponseGame` is the table game with
  every seat but one playing a fixed strategy file, as chance nodes with the file's
  probabilities: a one-player game, the trained seat drawn at the start of each hand (or
  fixed). MCCFR's average strategy then tends to a best response within the abstract game.
  It uses the table game's own information sets, so the response is an ordinary strategy file
  of that game. `response_value` plays it against the file, every hand's seat drawn as in
  training: a lower bound on how far the file can be beaten in the abstract game. Against a
  file that shares storage (design B) the responding seat trains on exact decision points
  (perfect recall) while the fixed seats play their group's numbers, so the response is a file
  of the exact game (format 1, no groups) and BR6 measures what forgetting costs.
- **Matches** (`src/seat.rs`, `blueprint table-match`): table strategy files against each
  other in `arena`'s six-max match, for Phase 8's calibration and gate on a machine that has
  this binary and no Python. Each file is seated as the Python agent `blueprint:<file>` seats
  it (the py crate's adapter, copied: the same draws from the same seed, the same answers to
  AIVAT), and a file named twice is loaded once. The files must be for the same number of
  players and the same stack; the match is played at that stack, blinds 50 and 100.
  Duplicate, all-in equity and AIVAT (2,000 boards) are on by default. On the 5.9 GB six-lean
  file of 6M iterations here (4 cores), against itself over 1,000 deals: one copy, loaded in 8
  to 12 seconds, served both agents (6.35 GB at the peak), 15,100 hands a second, and AIVAT
  corrected all 7,703 of the seat's decisions.
  The command is a library module (`src/table_match.rs`, `table_match::command` and `run`) so
  that the search crate's `search table-match` plays the same match with the same flags and
  line, where an agent may also be Mark 4's six-max searcher (`search6:FILE?OPTIONS`, Phase 8b,
  S5): another crate seats the names it knows through a `SeatHook`, each such name loaded once
  however many places it has and named `I:LABEL` in the report, and the line then lists their
  own reports under `other_seats` (the files keep `off_tree`). With no such name the line is
  what it was.
- **Decision speed** (`src/latency.rs`, `blueprint latency record|run|hardest`): the arena's
  latency harness (its README, "Latency") with table strategy files as agents,
  `blueprint:FILE[?read=R]` (each file and rule set opened once, its opening timed apart as
  initialization; `--tables`, `--map on|off`). It too is a library module
  (`latency::command`) with a hook, so that `search table-latency` times Mark 4's searcher by
  its `search6:` name; a hook's agents are opened once a name and their counts added to
  `run`'s report under `seats`.
- **Huge pages** (`cfr`'s README, "Huge pages"): the regret, strategy-sum and index arrays are
  marked for transparent huge pages where the kernel offers them (Linux, `madvise` or
  `always`). On the six-lean bench game at 100bb (a 1.07 GB table, the process 1.77 GB, 4
  threads, 90 seconds a run in the order on, off, off, on) 0.77 GB was marked and 0.50 to 0.57
  GB backed, and training was 4% faster with them: 9.92 and 10.18 million states a second
  against 9.56 and 9.75.

## Speed and memory

At 20 big blinds, 4 threads (this machine: 4 Intel Xeon cores at 2.1 GHz):

| Menu | 10 buckets | 50 buckets | 200 buckets |
| --- | ---: | ---: | ---: |
| small, iterations/s | 160,289 | 145,148 | 122,991 |
| standard, iterations/s | 76,890 | 64,522 | 53,464 |

- An iteration visits about 190 game states on the small menu and 360 to 380 on the standard
  one, so in states the speed is 18 to 30 million a second, falling as the table grows.
- **Threads** (standard-k200, linear weighting): 15,027 iterations/s on 1 thread, 28,042 on 2
  (1.87 times), 45,055 on 3 (3.00), 56,058 on 4 (3.73, 93% of linear).
- **Memory**: 60 to 65 bytes an information set (12 bytes a slot, 2.5 slots a set, and about 30
  bytes of index). standard-k200 at 20bb: 1.1M information sets, a 67 MB table, 424 MB for the
  process with the bucket tables and LBR's tables, a 54 MB checkpoint, a 5.5 MB strategy file.
- **Pruning** (Pluribus's, thresholds of -10,000 and -100,000 big blinds from 10M iterations):
  2% faster at 17M iterations, because few regrets are that low yet.
- **The Phase 6 game** (200bb, `rich`, 200 buckets: 97.2M information sets, 251.7M slots),
  trained here for 25 minutes on 4 threads and 5 on 1 through the cloud trainer contract:
  10 to 11 million states a second on 4 threads, 2.7M a thread, the same as on 1
  thread; 1,134 states an iteration by 15M iterations, with 93.3M information sets met. The table
  was 5.06 GB (7.22 GB after the resume then, which sized the index at twice its share; since
  29 Nov 2026 a resume sizes it as the fresh run had it, cfr's README), the process 6.4 to 7.4
  GB, the checkpoint 4.69 GB.

## Phase 6 projection

`docs/research/runs/phase5_gate/projection.py` (output in `projection.md` there); the method
and the caveats are in `docs/research/experiments.md`, "Phase 6 projection".

- **Size**: 97.2M information sets, 251.7M slots.
- **Memory**: a 5.2 GB table in a fresh run, 7.3 GB after a resume; the process 6.4 to 7.4 GB
  here; a 4.9 GB checkpoint and a 0.5 GB strategy file. The 512 GB of a c4a-highmem-64 is about
  60 times that. A c4a-highcpu-64 (the same 64 cores, 128 GB) is enough, at $1.45 an hour spot
  against $2.25 (Google's prices, 27 Nov 2026; the projection used $1.31 and $2.05). The run's
  plan: `docs/research/runs/phase6/README.md`.
- **Hours on 64 threads**: at the central speed, 2.5 (a power law in iterations fitted to the
  gate's runs) to 13.9 (states per information set as at 20bb), about $5 to $28 spot. Across all
  the ranges, 0.5 to 47 hours ($96 at the high end).
- **The uncertainty is a factor of about 100**, mostly in the work: convergence is read off 20bb
  games of up to 1.1M information sets and extrapolated 88 times, to a 200bb game. The speed of
  an Axion core and the scaling to 64 threads are guesses (no Arm machine here). A few hours on
  the rented machine, with LBR and the change measure at each doubling, would narrow it.

## Tests

```bash
cargo test --release -p blueprint
BLUEPRINT_TABLES=~/abstraction/k10 BLUEPRINT_OTHER_TABLES=~/abstraction/k50 \
    cargo test --release -p blueprint --test tables -- --include-ignored
```

The first takes about 40 seconds. The tests use a small card abstraction of their own (169
preflop classes, then the 9 hand categories), so they need no built tables:

- `tests/file.rs`: the file holds the average strategy (or the current one where there is no
  average), survives a round trip, and is refused when damaged or for another game; the change
  between two strategies.
- `tests/play.rs`: on the menu the blueprint plays exactly the stored strategy, from either
  seat; off the menu every answer is legal, sums to one, and is the same from both interfaces
  of `Strategy`, with both readings of small bets; bets between two menu sizes are read with
  the mapping's probabilities (within 4 standard errors over 4,000 seeds); small bets read as
  a check or call follow the mapping too, and the street goes on as described; when the
  abstract hand is over the blueprint checks or calls.
- `tests/lbr.rs`: LBR wins much less against a trained strategy than against the same menu
  played uniformly (more than 5 standard errors).
- `tests/tables.rs`: the adapter gives the tables' own buckets, and tables for a smaller deck
  are refused. With `BLUEPRINT_TABLES`: a run trains, stops, resumes, saves and plays, and
  refuses another spec and other tables; the cloud trainer keeps its contract (progress lines,
  75 on SIGTERM, `--resume`, 0 and a strategy at the end); a small gate plan trains in stages,
  logs everything, stops by its rule, and reads its results back when started again; `table-match`
  plays a small table run's stage files against each other (no illegal action, every decision
  corrected by AIVAT, the same match on 1 and 3 threads, a file against itself, a file with
  read rules as a second agent, and what it refuses). Without `BLUEPRINT_TABLES` these pass without checking anything. The nightly "Rust slow tests"
  workflow builds k10 and k50 first (cached until `abstraction`'s code changes) and sets
  `BLUEPRINT_TABLES` and `BLUEPRINT_OTHER_TABLES`, so it checks them.
- `tests/mapped.rs`: a mapped file plays exactly as the loaded one (every information set
  of a heads-up file, 500 hands of answers and the three range readings, and a six-player
  file), with the numbers aligned and not; a damaged file is refused with the same message
  as by loading, whatever the damage, and a file of another game is refused; a file
  replaced while mapped keeps the old numbers.
- `tests/dense.rs`: Pluribus's memory layout with the full average. On one thread, with the
  cloud trainer's settings (integer regrets, the floor, linear weighting, pruning that fires)
  and with floats, on tables of 2, 3 and 6 seats, limps off and on, with the test bucketer's
  counts and with k200's bucket count: the dense run has the index run's counters, draws,
  regrets and strategy sums bit for bit and no other sets, and its file and weights are the
  index run's byte for byte. A dense run stopped and resumed twice ends with the checkpoint
  and the file of the run in one session, byte for byte, and the index layout refuses its
  checkpoint. The first version's settings are refused and its files still load. With
  `BLUEPRINT_TABLES`, the trainer itself: two sessions are one, the index run of the same spec
  is the same run, `export` from the checkpoint is the trainer's file, the cloud trainer's
  stages, the first version's settings refused by `train` and `export`, and a heads-up spec
  refused; and at full size, `six-lean` with six seats (100 big blinds without limps, 50 with
  everyone's), the index run bit for bit.
- `tests/big_tree.rs`: `six-mwi`, the bigger tree of `docs/research/runs/big_tree/PLAN.md`. It is the lab's
  tree, the bot reads each of its lines as itself and a limp never as a raise, and it trains, stops, resumes and
  plays at a table with today's.
- `tests/every_hand.rs`: runs that update every hand at once, and a wrong goal named in a spec. The same seed gives the same file, and
  a resume the run in one session, byte for byte; a spec without `hands_per_deal` trains the file and
  the checkpoint that `main` trained before the setting was there (hashes recorded on it, at 2, 3 and 6
  seats); situations never visited or never averaged are
  exported by today's rule; the files load, map, play in the arena and are answered by BR6; the
  fingerprint leaves out the time and nothing else; on a small hold'em game the file ties with
  today's trainer's within a tolerance written down first (a fast test, and a slow one that is
  ignored). With `BLUEPRINT_TABLES`: the trainer watched, stopped and resumed is the plain run, and
  the cloud trainer, `export`, `table-match`, `respond` and `train --snapshots` take it.
- `tests/table_file.rs`: a table file holds the table game's average strategy, says how many
  seats, is refused by other tables and by the heads-up game, and measures change; heads-up
  headers are unchanged (no `players`, no `table`), and old ones still read.
- `tests/table_play.rs`: on the menu a table blueprint plays exactly the stored strategy,
  whatever seat the button is in; off the menu every answer is legal and the same through
  both interfaces, at deeper stacks too; a limp where the tree has none is the smallest open;
  raises between two sizes follow the mapping (within 4 standard errors over 2,000 seeds);
  the range reading (`mapped_action_prob_for_range`) is play's own number for every action
  play chooses, on and off the tree, the mapping's average of the two sizes for a raise
  between them, the smallest open for a limp, and check or call off the tree; every reading
  of a line (`decision_points_mapped`, decisions of 240 hands with raises of any size) is a
  decision point of the street with the seat to act, and over 300 translation seeds each
  is the one drawn as often as its probability says (within 5 standard errors), with the
  default rules and with `never_all_in`.
- `tests/mapped_readings.rs` (L3): over 400 random hands with raises of any size,
  `mapped_readings_of` grouped by node is `decision_points_mapped`, a node left out has no
  edge of the action's kind, each reading's edges are weight 1 on edges landing on the action
  or one or two edges summing to 1, and with a single reading the action's likelihood for
  any hand is `mapped_action_prob_for_range`'s.
- `tests/limps.rs`: limps in the tree (`limp: everyone`): every seat may limp and limp behind,
  and every hand without such a limp is the menu's own tree, node for node and ending for
  ending (2, 3, 4 and 6 seats); the dense layout trains it with every regret and
  strategy sum of the index's run, bit for bit; play reads a real limp as the limp and plays
  the stored strategy at every decision, limps included. The ignored test trains a run on
  built tables: the file records the rule and plays it, and a run directory refuses the
  other rule. `src/spec.rs` tests that a spec without the rule is as before.
- `tests/read_rules.rs`: the read rules' names, and `never_all_in` on a trained three-seat
  table over 400 random hands with raises of any size: until the first raise it reads
  differently, the reading, the node and play are the default's bit for bit; that first
  difference is always a raise that isn't all in, read as the menu's all-in by default at a
  node with another raise; with the rule no such raise is ever read as the all-in, a real
  all-in still is, and the range reading is play's own number. `last_node` on the same
  table: on the tree play is the default's bit for bit; off it the point played is the
  seat's last on the tree (found by walking the reading's line through the tree), and play
  is that point's strategy for the bucket on its street, carried over by kind (the fold and
  raise shares checked), every action legal; the range readings are play's numbers. A real
  all-in of any size (under the smallest raise, under a full raise, above the others' stacks,
  after the flop) is the menu's all-in under every rule; `never_all_in` and `near_all_in`
  leave the blueprint's own play bit for bit (300 self-play hands, its shoves included); a
  raise to 90 to 99% of the stack is the open with `never_all_in` and the all-in with
  `near_all_in`, which changes the reading only at raises that commit the raiser (400 random
  hands).
- `tests/table_arena.rs`: a six-max table blueprint in the arena (one seat against a bot in
  five, duplicate, with AIVAT): no illegal action, every decision corrected by AIVAT and none
  unexplained, AIVAT and the main figure agree, the same seed gives the same match on 1 and 3
  threads, and it beats the rule bot and the random bot. The seat of `src/seat.rs` plays
  exactly as the Python bindings' seat (the same report on the same seed, against a bot and
  against itself).
- `tests/table_match.rs` (Phase 8b, S5): seats a `SeatHook` makes (in memory) play as the
  files do: named `I:LABEL`, a name loaded once however many places it has, the same match on
  1 and 3 threads, every action legal and every decision corrected by AIVAT, their reports
  once each under `other_seats` and nothing of theirs in `off_tree`; a seat at another stack,
  a hook's error, a missing file and a single agent are refused; the flags read as before
  (defaults, every option, the errors).
- `tests/post.rs`: thresholding drops every action under the threshold and nothing else
  (the most likely always kept), purification plays the most likely action, unreached sets
  stay uniform, the same bytes on 1 and 3 threads, a playable file with `post` in its
  header, and files as trained written without it.
- `tests/respond.rs`: the response game draws the seat and the file's actions and keeps the
  table's keys; a response trained against a weak table strategy beats it by more than 5
  standard errors in the abstract game, where the strategy against itself wins nothing, and
  the measure repeats.
- With `BLUEPRINT_TABLES`, `tests/tables.rs` also trains a table run: stopped and resumed it
  gives exactly the strategy of a straight run, and refuses a heads-up directory (and a
  heads-up run a table one); the cloud trainer trains a table game in stages, and `export`
  from its checkpoint gives the same strategy.
- `tests/rake.rs` (Phase 10): a heads-up and a table file record their ante and rake in the
  header (and leave them out when there are none), read back the same, and are refused by a
  game with another ante or rake; the blueprint plays real hands with an ante along its tree
  from the root; a raked strategy plays only at its own rake unless asked, an unraked one
  anywhere, and an anted one only at its own ante unless asked; the gate's LBR plays at the
  spec's rake, and a plan with a spec with an ante stops before opening the run; without them a heads-up file, a table file and three of the repository's specs
  are the same byte for byte as on the commit before (a pinned hash). `tests/table_file.rs`
  checks that a table header without them has neither key.
- Unit tests: quantizing, the spec's JSON and menus (table specs too, antes and the rake only
  in the JSON when there are some), and paired differences on the same deals.

## Layout

| File | What |
| --- | --- |
| `src/buckets.rs` | The adapter: `abstraction`'s tables as `abstract_game`'s `Bucketer`, with what identifies them |
| `src/spec.rs` | A run's game and training settings (heads-up and table), and the menus by name |
| `src/train.rs` | `Trainer` (`Run`, `TableRun`): training with threads and checkpoints, the session log, export |
| `src/dense.rs` | Pluribus's memory layout for table runs (what it is; the layout is `TableGame::dense_layout` on cfr's `DenseLayout`) |
| `src/file.rs` | The strategy file, for heads-up and table games |
| `src/probs.rs` | The probabilities read into memory or memory-mapped (`Load`, `Probs`), and memory split into private and mapped |
| `src/play.rs` | `Blueprint`: the strategy in the real game, as `lbr`'s `Strategy` |
| `src/table_play.rs` | `TableBlueprint`: a table strategy in the real game, as `lbr`'s `Strategy` |
| `src/respond.rs` | BR6: the response game and its measure |
| `src/post.rs` | Thresholding and purification for play (`post-process`) |
| `src/before_flop.rs` | A file cut down to its play before the flop, and who may open it |
| `src/pack.rs` | Such a file packed: an arithmetic coder that knows the chart of starting hands |
| `src/seat.rs` | A strategy seated in the arena, as the Python bindings seat it (`table-match`) |
| `src/latency.rs` | `latency` as a library: table strategy files in the arena's latency harness, and the `LatencyHook` other crates seat their agents through (`search table-latency`) |
| `src/table_match.rs` | `table-match` as a library: its flags, the match, the line, and the `SeatHook` other crates seat their agents through (`search table-match`) |
| `src/matches.rs` | LBR matches that keep each deal's result, for paired differences |
| `src/gate.rs` | The gate procedure |
| `src/bin/blueprint.rs` | The command |
| `examples/play_bench.rs` | A strategy file's decisions timed one by one, read or mapped, with a fingerprint of every answer (A4) |
| `examples/six_max_lab.rs` | Small table blueprints (the real betting tree, 169 classes then 9 hand categories a street) trained in minutes, for local checks of the arena's estimators (`docs/research/runs/variance/`); `respond` trains BR6 against one, measured at each stage (`docs/research/runs/s0/lbr6.md`) |
| `examples/standin_strategy.rs` | A stand-in strategy file: a spec's real game and layout with made-up numbers, for memory and speed only (A4) |
