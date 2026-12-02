# Phase 8: six-max blueprint and search (Pluribus), the plan

Pre-registered 29 Nov 2026, before any six-max run. Written by a worker session for Manager
Fred. Nothing has been launched and nothing spent. B0 and the rules are unchanged.

**Kevin's decisions, 29 Nov 2026** (relayed by Manager Fred):

1. **The gate in Phase 6's shape** (section 4, "The gate"): the last checkpoint beats the first by
   2.5 SE; no checkpoint loses to the one before by 2.5 SE; BR6 wins less against the last than
   against the first by 2.5 SE; the last beats B0 in the arena and on the held-out tables; each
   repeated on fresh seeds. It replaces the roadmap's first wording (row 8 of
   `docs/research/README.md`, changed to match).
2. **`six-lean` first**; bigger menus only if measured to help. The dense layout waits.

The calibration ran on 30 Nov 2026 (section 5, `results/calibration/`, about $6.75): the stop
rule says stop at 1,024M, a stage it reached, so no more training. **Kevin approved the gate's
cap, $55 for its two parts together, on 30 Nov 2026** (relayed by Manager Fred; section 6).
Both parts are built, each a `tools/cloud` job with its launch brief (section 4, "The gate in
two parts"). **The gate ran on 30 Nov and 1 Dec 2026: part 1 passed, part 2 (G4) failed, so the
1,024M file is not promoted** and B0 stays the six-max agent (`results/gate1/`,
`results/gate2/`, about $12.14 of the $55). The file is ahead of B0 head to head but takes far
less than B0 from the held-out bots; no bug was found, and about a quarter of the loss comes
from how the bots' off-menu bets are read (`g4_diagnosis/`; `docs/research/experiments.md`,
"G4: the diagnosis").

The sizing comes from tools built for this plan and tested here: `blueprint size --players 6`
and `blueprint bench --players 6` (`engine/crates/blueprint/README.md`), on the six-max table
game in `abstract_game` ("Tables of 2 to 6 players" in `engine/crates/abstract_game/README.md`).
"Reproduce" at the end has the commands.

## In short

- **The game**: six players, 100 big blinds, blinds 0.5 and 1, no ante, equal stacks. First
  menu `six-lean`: 1.385 billion information sets, 2.94 billion regret slots at 200 buckets,
  about 1/45 of Pluribus's tree by actions. Off-menu bets are mapped pseudo-harmonically, as
  heads-up; limps by any seat but the small blind are off the tree (a known risk).
- **Memory**: 70 GB on a fresh run with today's store, 87 GB at its worst moment, 104 GB after a
  resume: a c4a-highcpu-64 (128 GB, $1.53 an hour all in). Bigger menus need Pluribus's layout
  (regrets only after the flop): `six-rich` 72 GB, `six-wide` 178 GB.
- **Speed**: six-max training runs at 0.87 to 0.93 of the heads-up states a second per thread
  here. Projected on 64 Axion threads: 1.9e8 states a second (1.1e8 to 2.2e8), about 320,000
  iterations a second.
- **Training time**: 3 to 42 hours to the point of the four work estimates; 7 to 12 hours
  ($11 to $19) for the two central ones, and up to twice that to the stage where the stop rule
  can say stop (stages double).
- **Search** (Phase 8b, after the blueprint's gate): Pluribus's rules, with the Phase 7 search
  for pots of two and MCCFR with rollouts for pots of three or more.
- **Evaluation**: six-max duplicate in the arena with AIVAT (after a six-max check), a
  best-response exploiter in the abstract game (BR6; LBR is heads-up only), B0 six-max in the
  arena, and the held-out tables in the simulator.
- **Calibration**: about $15, cap $20 (ran 30 Nov 2026: $6.75). **Full run**: cap $55 on top
  (training to the stop rule and the gate's evaluation with its repeats), $75 for Phase 8a in
  all. Since the calibration, no training is left and the $55 is the gate's, in two parts
  (section 6: about $8.30 for part 1, measured; about $1.50 to $3 for part 2, from speeds
  measured on a smaller machine); approved 30 Nov 2026.
- **To build first** (none of it built in this PR): the six-max trainer and strategy file, a
  six-max blueprint agent, a parallel export, huge pages, B0 six-max, a blueprint seat in the
  simulator, BR6 ("What must be built", section 2).

## 1. The game

### The table

Six seats, each 100 big blinds, blinds of 50 and 100 chips, no ante, every stack equal. The
button is seat 0, as in the arena: seat 1 is the small blind, seat 2 the big blind, then UTG,
HJ and CO. 100 big blinds is what Pluribus played, the simulator's default
(`tools/simulate.py`) and the depth of the arena's six-max variance figures. 247 Free Poker's
tables run deeper (`simulate.py --deep` is 500 big blinds); a deeper game is a later decision
for Kevin. At 200 big blinds `six-lean` already has 3.09 billion information sets (150 GB on
today's store, 219 GB after a resume).

### The menus

Lists are by raise: preflop the open, the 3-bet, the 4-bet, then all in; after the flop the
first bet, the raise, the next raise. "Two players" applies while exactly two are still in the
hand, on every street; "three or more" otherwise. Sizes after the flop are shares of the pot,
preflop multiples of the last bet (the big blind for an open). Every list also offers all in.

| Menu | Preflop | After the flop, two players | After the flop, three or more | Information sets | Slots |
| --- | --- | --- | --- | ---: | ---: |
| `six-lean` | Open 2.5x (small blind 3x), 3-bet 3x, 4-bet 2.25x, then all in; the small blind may complete, nobody else limps | Flop 0.33, 0.75 or 1.5; turn and river 0.5, 1 or 1.5; then 0.75; then all in | Flop 0.5; turn and river 0.66; then all in; no third raise | 1.385B | 2.94B |
| `six-rich` | Opens 2.25x or 3x (small blind 3x or 4x), 3-bets 3x or 4x, then as `six-lean` | As `six-lean` | Flop 0.33 or 0.75, then 0.75, then all in; turn and river as `six-lean` | 8.55B | 17.98B |
| `six-wide` | Opens 2x, 2.5x or 3x; 3-bets 3x or 4x; 4-bet 2.25x | 0.33, 0.75 or 1.5 on every street, then 0.75, then all in | Flop as `six-rich`; turn and river 0.5 or 1, then all in | 20.7B | 44.27B |
| `six-test` | For tests and quick benches | | | 11.1M | 23.1M |

Counted at 100 big blinds with 169 buckets preflop and 200 a street after (`blueprint size`).
Pluribus offered 1 to 14 sizes, the most preflop, and its tree had 665M action sequences, 413M
of them met in training [PS]. Our comparable count is the actions summed over the decision
points (the slots before buckets; 413M of them at 200 buckets and 4 bytes is the 330 GB that fits
Pluribus's 512 GB): `six-wide` 221M, `six-rich` 90M, `six-lean` 14.7M.

**`six-lean` first (Kevin, 29 Nov 2026).** It fits today's store on a 128 GB machine, so the
first six-max run needs no new memory layout; the trainer, the agent and every measure built for
it carry over to bigger menus unchanged. Bigger menus come only if measured to help: Phase 5
found that more sizes, not more buckets, lowered LBR, so `six-rich` is the natural second run,
and it needs the dense layout ("What must be built"), which waits until then.

What moves the size (`examples/table_sizes.rs` on variants of the menus above):

- Letting every seat limp multiplies the tree by 7 to 8. Limps by the small blind only cost
  nothing measurable. Pluribus's blueprint found limping a mistake for every seat but the small
  blind [P], which is the menus' rule.
- A second open size multiplies it by 1.9 (2.3 to 2.4 on other menus tried); one more size in
  pots of two after the flop adds 2 to 9% (6% for a third of the pot on the turn).
  `variants.txt` has the commands and counts.
- Two thirds of the slots (66% in `six-lean`) are in pots of three or more, so the multiway
  lists are kept short.

### Buckets

169 starting hands preflop and 200 buckets a street after: the k200 tables of Phases 5 to 7,
the same files (a bucket depends on the hand and the board, not on the number of players).
Pluribus's blueprint also used 200 [PS]. The tables were built from equity against one
opponent; in pots of three or more they are a cruder guide, a limit of the first run.

### Off-menu actions

- **Bets and raises** off the menu are read as one of the two menu sizes around them by the
  pseudo-harmonic rule (`abstract_game::map_size`), drawn with a hash as heads-up, at the
  real chips. Pluribus did the same before the flop [PS].
- **Limps** by UTG, HJ, CO or the button are not in the tree: they are read as the smallest open
  (2.5x). This is the plan's main known weakness: bots that limp a lot (the tuning tables'
  stations, many 247 tables) put the agent in pots its tree mis-sizes. It is measured, not
  guessed: the evaluation reports the blueprint on the `stations` and `mixed` tuning tables
  (section 4). If limpers gain against it, the fix is a menu with limps (7 to 8 times the tree,
  so with the dense layout) or preflop search, which covers limps once four or fewer players
  are left (section 3).

## 2. Sizing

### Memory

Today's store (`cfr` with `compact_scale`): 12 bytes a slot (a 4-byte regret and an 8-byte
strategy sum) and a key index of 16-byte cells in 1,024 shards that double when three quarters
full; a resumed run sized each shard at twice its share, rounded up to a power of two, until
B6 (built, below) made it the size the fresh run had. The model gives 5.2 GB fresh and 7.3 GB
resumed for the Phase 6 game, which measured 5.06 and 7.22 GB, so it is trusted for the others;
with B6 the "after a resume" column is the fresh one. "Dense" is Pluribus's layout, not built: regrets only,
laid out by the tree (no index), with strategy sums kept preflop only.

| Game | Information sets | Slots | Today, fresh (worst moment) | Today, after a resume | Dense | Checkpoint today | Strategy file | Fits |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | --- |
| `six-lean`, 100bb | 1.385B | 2.94B | 69.7 GB (86.8) | 104.0 GB | 11.9 GB | 61.6 GB | 5.9 GB | c4a-highcpu-64 (128 GB) |
| `six-rich`, 100bb | 8.55B | 17.98B | 491 GB (628) | 491 GB | 72.4 GB | 378 GB | 36 GB | dense only: c4a-highcpu-64 |
| `six-wide`, 100bb | 20.7B | 44.27B | 1,081 GB | 1,631 GB | 177.8 GB | 925 GB | 89 GB | dense only: c4a-standard-64 (256 GB) |
| `six-lean`, 200bb | 3.09B | 6.81B | 150 GB (185) | 219 GB | 27.3 GB | 140 GB | 13.6 GB | c4a-standard-64 |
| Heads-up `rich`, 200bb (Phase 6) | 97.2M | 252M | 5.2 GB (6.2) | 7.3 GB | 1.0 GB | 4.9 GB | 0.5 GB | measured 5.06 and 7.22 GB |

The worst moment of a fresh run is when the shards have just doubled and the old cells are not
yet freed (they are freed between training chunks). After a resume `six-lean` holds 104 GB plus
the tree (0.24 GB), the bucket tables (0.14 GB) and an export (two strategy files, 12 GB): about
116 GB of the c4a-highcpu-64's 134.8 GB. Tight but inside; the calibration measures it.
With B6 and B3 (built) a resume holds what the fresh run held, 34 GB less, and an export holds
one strategy file, not two: about 76 GB after a resume with an export, so the peak is the
worst moment of training, about 87 GB, whether the run was resumed or not.

### Speed, measured here

`blueprint bench`, 4 Intel Xeon cores at 2.1 GHz, the Phase 6 training settings (`trainer.json`'s
`compact_scale`, `regret_floor`, linear weighting and pruning), 20 to 60 seconds of warmup then
40 to 120 seconds measured. "States" are every node a traversal visits (chance, betting and
endings), the trainer's own counter.

| Game | Threads | Iterations a second | States a second | States an iteration | Information sets met | Bytes an information set |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Heads-up `rich`, 200bb, k200 | 1 | 3,855 | 2.71M | 703 | 38.1M | 61.2 |
| Heads-up `rich`, 200bb, k200 | 4, 120 s | 16,023 | 10.65M | 665 | 70.2M | 62.5 |
| `six-lean`, 100bb, k200 | 1 | 6,188 | 2.37M | 382 | 15.0M | 67.4 |
| `six-lean`, 100bb, k200 | 4, 120 s | 18,766 | 9.86M | 526 | 28.1M | 69.3 |
| `six-lean`, 100bb, k10 | 1 | 6,680 | 2.82M | 422 | 4.4M | 59.9 |
| `six-lean`, 100bb, k10 | 4 | 22,873 | 12.1M | 529 | 5.6M | 53.2 |

The 1-thread and k10 rows measured 40 seconds after 20 of warmup; the "120 s" rows 120 after
60, with nothing else running (a first 40-second pass on 4 threads gave 9.34M and 9.02M, the
same ratio within 3%).

- **Per thread six-max runs at 0.87 (1 thread) to 0.93 (4 threads) of heads-up**, at the same
  bucket tables and the same settings. An iteration (one traversal per seat) is cheaper: 382
  to 526 states early on, rising (526 by 1.5M iterations), against 198 under uniform play (144
  betting nodes and 54 chance nodes: each traversal deals 9 times). Heads-up rose from 697
  states an iteration at 1M to 1,134 by 15M, against 1,125 under uniform play; 600 is assumed
  below and the calibration measures it. The cost model is in states, so this only
  converts states to iterations.
- **The heads-up run on the rented machine**: 183,096 iterations a second at 1.33B iterations
  on a c4a-highcpu-64 (`runs/phase6/calibration/notes.md`), about 2.1e8 states a second at
  1,134 states an iteration (its own states per iteration weren't kept).
- **Projected for `six-lean` on 64 Axion threads**: central 1.9e8 states a second (the heads-up
  figure times 0.9), about 320,000 iterations a second. Slow 1.1e8: the table is 14 times the
  heads-up one, so more of its reads miss the caches and the TLB than either bench shows here
  (0.6 of central). Fast 2.2e8: huge pages (1.145 times, below).

### Work to a useful blueprint

Four estimates of the states the run needs, for 1.385B information sets:

| Estimate | How | States | Iterations at 600 states each |
| --- | --- | ---: | ---: |
| W1, low | Phase 5's power law: the visits an information set needs fall as the game grows (N^-0.47), so 1,700 states an information set | 2.4e12 | 3.9e9 |
| W2, Pluribus's rate | 12,400 core hours for 413M met action sequences at 200 buckets [P], [PS], scaled to our 2.94B slots: 441 core hours, 6.9 hours on 64 threads if one of our cores does the work of one of theirs | 4.7e12 at the central speed | 7.9e9 |
| W3, as heads-up | The Phase 6 run to its stop stage: 5.8e11 states for 97.2M information sets, 6,000 states each | 8.3e12 | 1.4e10 |
| W4, high | Twice W3: lines with four or more players are reached rarely, so they may need more | 1.7e13 | 2.8e10 |

The stop rule (section 6) decides when the run really ends; these say what to budget.

### Time and cost

The machine: c4a-highcpu-64 Spot in us-central1, $1.4459 an hour, an IP at $0.0025, and a 300
GB Hyperdisk Balanced at 1,000 MiB/s ($0.0329 for the GB and $0.0471 for the throughput above
the free 140 MiB/s): **$1.53 an hour**. Stages double from 16M (16M, 32M, ... up to `until`
32,768M = 16M x 2^11, 2.0e13 states at 600 an iteration, past W4), so the run ends at the
first stage past the point: up to twice the time the point needs, depending on where it falls
between two stages.

| Estimate | Speed | Hours to the point | Cost | Hours to the stop stage (up to) | Cost (up to) |
| --- | --- | ---: | ---: | ---: | ---: |
| W1 | Fast, 2.2e8 | 3.0 | $4.54 | 6.0 | $9.08 |
| W1 | Central, 1.9e8 | 3.4 | $5.26 | 6.9 | $10.51 |
| W2 | Central | 6.9 | $10.55 | 13.8 | $21.10 |
| W3 | Central | 12.1 | $18.56 | 24.3 | $37.13 |
| W3 | Slow, 1.1e8 | 21.0 | $32.07 | 42.0 | $64.15 |
| W4 | Slow | 42.0 | $64.13 | 49.6 (`until`) | $75.85 |

On top: the stage pauses (an export and a change measure each, a few minutes with the parallel
export B3, over 10 minutes each without it), the bucket (about 200 GB of checkpoints and
strategy files while kept, $4 a month), and one strategy file downloaded to Kevin's Mac (5.9
GB, about $0.70). A preemption costs the minutes to restart and up to one save interval.

### Huge pages (kept for six-max)

Measured on x86 heads-up in ABBA order: 1.145 times as fast with
`GLIBC_TUNABLES=glibc.malloc.hugetlb=1` (`runs/phase6/calibration/huge-pages.md`), 1.35 on a
random read-modify-write test of 6 GB. Not measured on Arm. The six-max table is 70 to 104 GB, so
the TLB matters more than in the 7 GB heads-up one. Plan: `madvise(MADV_HUGEPAGE)` on the
regret and sum arrays and the index cells in `cfr` (B4, engine side, no `tools/cloud` change),
with the glibc tunable as the fallback (an environment variable in the trainer's service, a
`tools/cloud` change to agree with the Phase 7 sessions working there). The calibration measures
it in ABBA order on the rented machine; the fast row above assumes the x86 gain.

### Saves and disk

A `six-lean` checkpoint is 61.6 GB. At Phase 6's 400 MiB/s a save takes about 2.5 minutes, 8%
of the training at 30-minute saves; at 1,000 MiB/s about one minute. Proposed: 1,000 MiB/s
(`DISK_THROUGHPUT_MBPS=1000`, if the machine allows it; checked in `tools/cloud` before launch),
saves every 45 minutes (about 2% of the time; a preemption loses up to 45 minutes), a 300 GB
disk (two checkpoints, the strategy files of the stages, the system and the build).

As built (B5, 29 Nov 2026): `cloud.env.example` and `trainer.json` in this folder. Two things
differ from the paragraph above, both found in building it. Hyperdisk Balanced gives at most a
quarter of its IOPS in MiB/s, so 1,000 MiB/s needs 4,000 IOPS, not the free 3,000 ($0.007 an
hour). And `tools/cloud` sizes the disk for 4 checkpoints (the trainer's `.tmp`, the new one, the
one being uploaded, a spare), not 2: 4 of 61.6 GB, the 12 stage files of 5.9 GB and 30 GB is
347 GB, so the disk is 350 GB ($0.005 an hour more). In all $1.54 an hour, not $1.53; the
caps are unchanged. The c4a-highcpu-64 takes up to 4,400 MiB/s from Hyperdisk Balanced
(Google's per-machine limits, now checked by `check` and `launch`), so 1,000 is allowed.
The 350 GB disk at 4,000 IOPS is approved (manager's sign-off, 29 Nov 2026).

### What must be built

Before the calibration (B1 to B6, B9) and before the gate (B7, B8). Engine work is xhigh effort.

| | What | Where | Why |
| --- | --- | --- | --- |
| B1 | The six-max trainer: a spec with `players`, `Run` and the cloud trainer contract on `TableGame`, checkpoints and resume, stages and their change measure | `blueprint` | Training at all |
| B2 | The six-max strategy file and a blueprint agent for tables (the real state to the abstract node with the mapping above, the bucket lookup, the file memory-mapped so processes share it), with the chances of each action for AIVAT | `blueprint`, `arena`, `py` | Every match |
| B3 | Export and change measure on all threads | `blueprint` | A 2.94B-slot export on one thread takes over 10 minutes a stage |
| B4 | Huge pages on the big arrays | `cfr` | Speed (above) |
| B5 | `tools/cloud` settings for the run: the disk, its throughput, the machine (agree with the Phase 7 sessions there) | `tools/cloud` | The run |
| B6 | The resumed index sized at 4/3 of the information sets met, not 2 to 4 times | `cfr` | 34 GB of room after a resume; optional |
| B7 | B0 six-max: lineups of one blueprint and five B0, one B0 and five blueprints | `tools/b0_arena.py` | The gate's B0 condition |
| B8 | A blueprint seat in the simulator, compared with B0 in the same seat on the same seeds | `tools/simulate.py`, `tools/compare.py` | The held-out tables |
| B9 | BR6, the exploiter (section 4): one seat trained against the strategy file at the other five | `blueprint` | The gate's exploiter condition |
| B10 | The dense layout (regrets only after the flop, snapshot averages) | `cfr`, `blueprint` | `six-rich` and beyond; not needed for `six-lean`. Waits (Kevin, 29 Nov 2026) |

Status, 29 Nov 2026 (the build PR after this plan's): B1, B3, B4, B6 and B9 are built and
tested, and B2 apart from the memory-mapped file (an arena process loads the file once and every seat
shares it; separate processes each load their own copy, 5.9 GB for `six-lean`). The table
agent reports its chances, and in arena tests AIVAT corrects every one of its decisions; the
pre-registered check above still needs the real files. B3: the export and the change measure on
all threads, the same file on any number, and the file saved and loaded in blocks (a six-lean
file at 6M iterations: 30 s on 4 threads against 40 s, 6.1 GB at the peak against 11.9). B6: a
resumed index is the size of the fresh one (34 GB less for `six-lean`).
`engine/crates/blueprint/README.md`, "Table games".

B5 is built (same PR, after the Phase 7 `tools/cloud` changes merged): the run's settings
(`cloud.env.example`, "Saves and disk" above) and the check of the disk against the machine.
`trainer.json` is approved as written (manager's sign-off, 29 Nov 2026); it had to be settled
before the calibration because the weighting and pruning schedule is stored in the first
checkpoint and can't change after it. It is Phase 6's training block on 64 threads, with Phase 6's rule for the schedule (fractions
of a nominal run, `runs/phase6/README.md`): a nominal 8e9 iterations, W2 rounded and about the
geometric middle of W1 and W3, so linear weighting to 3.5% (280M, 40 discounts of 7M) and
pruning from 1.75% (140M). The threshold, floor and probability are Pluribus's own, from the
same game (six-max, 100bb). Saves every 45 minutes; a strategy file at 16M and every doubling
to `until`, 32,768M (12 files). It runs as written: here, on the k200 tables, it started
six-max on 64 threads with those 12 stages, saved on SIGTERM and exited 75. The calibration's
steps after training (the resume, the huge-pages ABBA, the arena and BR6 runs, section 5) are
one `tools/cloud` job, `tools/calibration/job.py`, with its launch brief `LAUNCH.md` (section
5, "The calibration as built").

B7 and B8 are built too (same PR). B7: `tools/b0_arena.py --players 6` seats B0 at five places
(`--b0-seats 1`: at one) and splits a match over processes (`--processes`, seeds `--seed` + 0,
1, ...), pooled deal by deal, with the sd a deal and the gate's N; six B0 at a table come out
at exactly 0. Against the 6M-iteration `six-lean` file, 30 deals each way: no illegal action,
and AIVAT corrected every one of the blueprint's decisions (238 of 238 with one blueprint,
1,155 of 1,155 with five). B8: `tools/compare.py blueprint:<file>` puts the blueprint in the
app's seat (`pokerscribe_engine.Strategy`, asked at the hand replayed in the rules engine,
its move drawn with keyed randomness). At every app decision the replay is the simulator's
hand to the chip: 6,674 of 6,674 with B0 in the seat on the four held-out tables. The
simulator lets a player raise again after an all-in for less than a full raise, which the
rules don't; the engine can't follow those, and the blueprint then checks or folds, counted on
each table's line: 3 of 26,161 decisions at even stacks with an app that raises any size and
moves all in (9 of 24,901 uneven, 11 of 22,235 tourney).

## 3. Search for six-max (Phase 8b)

After the blueprint passes its gate, following Pluribus [P], [PS], with Phase 7's machinery
where the pot has two players.

**When it searches.**

- Every decision after the flop.
- Before the flop only when an opponent's raise is more than one big blind off every blueprint
  size at that point and four or fewer players are still in (Pluribus's rule). Otherwise the
  blueprint plays, with the mapping above. Limps (off the tree) count as off-tree here.

**The subgame.**

- It starts at the beginning of the current betting round, with every player's range there,
  kept up to date from the strategies played. The agent's own actions earlier in the round are
  frozen for its actual hand only (Pluribus).
- An off-tree action is added at its node and the subgame solved again from its root (Phase 7
  does this already).
- Two players in the pot: Phase 7's search, adapted to a pot with the folded seats' chips in
  it. The flop is solved to its end with leaf tables of continuation values, turn and river to
  the end of the hand. Both players choose among four continuations at a leaf: the blueprint, and the blueprint biased toward folding,
  calling or raising by a factor of 5. `six-lean` has 8,510 turn starts in pots of two (the
  heads-up 200bb game has 8,669), so its leaf tables are the size Phase 7 built: about 9.5 GB
  at 7 lanes, 22 GB at 16.
- Three or more players: Pluribus's way. Leaves at the end of the round, or after the second
  raise on a multiway flop. At a leaf every player still in picks one of the four continuations.
  Values come from rollouts (the rest of the hand sampled under the picks) during Monte Carlo
  Linear CFR, not tables: a three-way table would need 200³ bucket triples and 4³ picks for
  each of `six-lean`'s 2,216 three-way turn starts, about 4.5 TB. The strategy of the final iteration is played (Pluribus).
- Buckets in search: the blueprint's 200 a street (Phase 7's choice). Pluribus's 500 a round
  per flop is a later step.

**Decision time and machine.**

- Pluribus took 1 to 33 seconds a search on 28 cores and averaged about 20 seconds a hand
  against copies of itself [P]. Phase 7's search took p95 4.5 seconds on the flop, 13.5 on the
  turn and 0.4 on the river on 4 threads.
- Proposed bounds for Phase 8b, to pre-register then: p95 under 15 seconds a decision on 16
  threads, with an anytime stop at the bound.
  *Superseded: every decision at most 10 s on 16 threads (Kevin, 1 Dec 2026), and the
  roadmap's latency objective (2 Dec 2026, `docs/research/README.md`, "Decision latency").*
- Memory: the `six-lean` strategy file (5.9 GB), the leaf tables (9.5 to 22 GB) and the
  subgames, so 30 to 45 GB, as Phase 7's 40.3 GB. Not Kevin's 8 GB Mac. Playing on the Mac
  later needs a smaller file (one action an information set, or the information sets play
  reaches), a separate decision.
- A match with one searching seat among five blueprints searches only that seat's decisions.
  It is costed in the Phase 8b plan once the blueprint exists; at about 4 seconds of search a
  hand on 4 threads it is about 12 hours of a 64-thread machine for 30,000 deals.

**Proposed gate for 8b** (not in the roadmap row; Kevin decides): search beats its blueprint
by 2.5 SE in six-max duplicate, one search seat among five blueprints, repeated on fresh seeds,
as Phase 7's first condition.

## 4. Evaluation

### Six-max duplicate in the arena

`arena` plays six-max with lineups: `[b, a, a, a, a, a]` plays every deal six times, `b` in each
seat in turn and `a` in the other five; the result is `b`'s, in bb/100, with its SE. For two
versions of one agent, duplicate with all-in equity halved the six-max SE in the arena's
variance table (tag-loose against five tag: 0.51 bb/100 against 1.00 plain over 600,000 hands).
Pluribus's AIVAT figure against professionals, 48 ± 25 mbb/g over 10,000 hands, is an sd of
about 2.5 big blinds a hand. Every match below reports the plain figure (duplicate, all-in
equity) and, once the check below passes, AIVAT beside it.

### AIVAT on six-max blueprints (pre-registered check)

AIVAT is built for six-max (`tests/aivat.rs`) and shown unbiased heads-up, not yet on six-max
blueprints. The 28 Nov 2026 decision asks for "mean about 0 on identical agents, and agreeing
with the plain figure on a large run". Here:

- Identical agents: the 64M file against five of itself, 20,000 deals, seeds 8601 on. Passes if
  the AIVAT figure is within 2 SE of 0.
- Agreement: the 256M file against five of the 64M file, 50,000 deals, seeds 8651 on. Passes if
  AIVAT minus plain, deal by deal, is within 2 SE of 0.
- Both pass: gate SEs may come from AIVAT, the plain figure beside it. Either fails: the gate
  reads the plain figure.

### Exploiters

LBR is heads-up only (`lbr`), and a six-max LBR needs equity against five ranges at every
decision: a later build. The exploiter for Phase 8 is **BR6**: in the abstract game, one seat
is trained by MCCFR while the other five play a fixed strategy file. The five become chance
nodes drawn from the file, so the seat's average strategy tends to a best response to them,
within the abstraction: a lower bound on how far the blueprint can be beaten. Six such runs,
one a seat, each with about a sixth of the slots;
a fixed budget of 10 minutes a seat on 64 threads (an hour a file), the same for every file
measured, so the figures compare. Measured at each seat in the abstract game (`respond-value`,
G3 as amended, "The gate" below); first planned as `[BR6, file, file, file, file, file]` in the
arena, 20,000 deals, seeds 8401 on, which what was built can't run.

### B0 six-max

B0 plays six-max in the arena through `tools/b0_arena.py` (B7). Two lineups: one
blueprint among five B0 (judged), one B0 among five blueprints (reported). Sized as Phase 6's B0
match: a sizing match of 4,000 deals (seeds 8201 on) measures the sd a deal; the gate's match
is N = (2.5 x 100 x sd / (6 x 10))² deals, the deals a 2.5 SE result needs at an edge of 10
bb/100 (a deal is six hands), rounded up to a multiple of 1,000 and at least 10,000, seeds 8301
on; the repeat on fresh seeds 8351 on. On the planned machine:

```bash
python tools/b0_arena.py blueprint:F --players 6 --deals 4000 --processes 16 --seed 8201 --out b0-size.json
python tools/b0_arena.py blueprint:F --players 6 --deals N --processes 16 --seed 8301 --out b0-gate.json
python tools/b0_arena.py blueprint:F --players 6 --deals N --processes 16 --seed 8351 --out b0-repeat.json
python tools/b0_arena.py blueprint:F --players 6 --b0-seats 1 --deals N --processes 16 --seed 8301 --out b0-one.json
```

The sizing match prints the gate's N ("a gate match at this sd"). Each process loads its own
copy of the strategy file (5.9 GB, 6.2 GB at the peak, measured), so 16 processes fit in the
c4a-highcpu-64's memory; more need the memory-mapped file (B2's remainder). B0 plays about 11
hands a second a process with five B0 at the table, so the four matches at N = 10,000 (about
200,000 hands) take about 20 minutes on 16.

### Held-out tables

`HELD_OUT_TABLES` (`heldout`, `regulars`, `switchers`, `wildcards`): never tuned on, and
promotions are judged on them. With B8, the blueprint takes the app's seat and is compared with
B0 in the same seat on the same seeds, 100 big blinds, with `tools/compare.py`'s "replayed 6
times" figure; each table 20,000 hands, seeds 8501 on, the four pooled for the result and each
reported. The tuning tables `stations` and `mixed` are measured the same way and reported (the
limp check of section 1), never judged:

```bash
python tools/compare.py blueprint:F 20000 --tables heldout,regulars,switchers,wildcards --seed 8501 --jobs 64
python tools/compare.py blueprint:F 20000 --tables heldout,regulars,switchers,wildcards --seed 8551 --jobs 64
python tools/compare.py blueprint:F 20000 --tables stations,mixed --seed 8501 --jobs 64
```

The difference is the blueprint minus B0. With `--jobs` the file is loaded once and the
workers share it (they fork, on Linux).

### Checkpoints

The stage files from 16M on. The gate uses every second stage, 4 times apart (16M, 64M, 256M,
1,024M, ...), and the stage where the stop rule says stop (or the last before the cap). Heads-up
Phase 6 shows why not every doubling: late in the run each doubling gained less, +6.9 ± 2.3
bb/100 for 256M against 128M (z +3.0), +3.4 ± 2.2 for 512M against 256M (z +1.5), +2.3 ± 2.1
for 1,024M against 512M (z +1.1). A 4x step adds two doublings' gains.

**Decided by these rules (30 Nov 2026, agreed by the manager session), before the gate ran.**
The calibration trained to 4,096M, and the stop rule (a change of at most 0.08) is first met at
1,024M (0.0641). As in Phase 6, whose calibration trained past 512M and whose gate used 512M,
the stop stage ends the gate's files: **16M, 64M, 256M and 1,024M**, and **1,024M is the
certified file**, the one Phase 8b and the app use. No more training: the full run's training
step is not needed. The 2,048M and 4,096M files stay in the bucket; a later pre-registration
may use them. The gate job derives these files from the calibration's `stages.jsonl` and
refuses to run if they differ.

### The gate (Kevin, 29 Nov 2026)

> The last checkpoint beats the first by 2.5 SE in six-max duplicate, and no checkpoint loses to
> the one before by 2.5 SE. BR6 wins less against the last checkpoint than against the first by
> 2.5 SE. The last checkpoint beats B0 six-max by 2.5 SE, in the arena and on the held-out
> tables. Each is repeated on fresh seeds.

Pre-registered here, before the run:

| Condition | Exactly |
| --- | --- |
| G1, the last beats the first | The last gate checkpoint among five of the first (16M): z ≥ 2.5, read on AIVAT if its check passed, else on the plain figure. Deals: a sizing match of 4,000 deals (64M among five 16M, seeds 8001 on) gives the sd a deal; then N = (2.5 x 100 x sd / (6 x 3))², the deals for 2.5 SE at an edge of 3 bb/100, rounded up to 1,000, at least 20,000; seeds 8101 on. Repeat: the same N on seeds 8151 on |
| G2, no checkpoint loses to the one before | Every pair of consecutive gate checkpoints, the newer among five of the older, the same N deals on seeds 8101 on: no pair at z ≤ -2.5; every pair's figure reported. Repeat: every pair again on seeds 8151 on |
| G3, BR6 wins less against the last | **Amended before any run (29 Nov 2026, the manager session; option A of "G3's measure" below).** Against the first and against the last gate checkpoint, BR6 trained at each seat on its own: six runs `respond --seat K`, K = 0 to 5, 10 minutes each on 64 threads, training seed 1, each measured by `respond-value --seat K`, H hands on seed 8401 + K. BR6's win against a file is the mean of its six seats' bb/100, with SE sqrt(SE_0² + ... + SE_5²) / 6. It passes if the win against the first minus the win against the last is at least 2.5 x sqrt(SE_first² + SE_last²) (unpaired). H is 1M hands a seat, raised before the gate run if the calibration's one-seat SE at 1M hands is over 2 bb/100 (to bring it to 2, rounded up to the million). The middle gate checkpoint and every seat reported. **Amended before the gate ran (30 Nov 2026, the manager session):** with four gate files there are two between the first and the last, and the middle one measured is **256M**. Repeat: training seed 2, value seeds 8451 + K. It replaces "each among five of the file it was trained against, 20,000 deals on seeds 8401 on, the paired difference", which what was built can't run (below) |
| G4, the last beats B0 | Arena: the last checkpoint among five B0, N deals from a sizing match (4,000 deals, seeds 8201 on) at an edge of 10 bb/100, N = (2.5 x 100 x sd / (6 x 10))², rounded up to 1,000, at least 10,000; seeds 8301 on; z ≥ 2.5 on the plain figure, as Phase 6's B0 match; repeat on seeds 8351 on. Held-out tables: the blueprint minus B0 in the app's seat, the four held-out tables pooled, 20,000 hands a table on seeds 8501 on, z ≥ 2.5 on the "replayed 6 times" figure; repeat on seeds 8551 on |
| Reported, not judged | The reversed lineups (one first among five last, one B0 among five blueprints), each table on its own, the tuning tables `stations` and `mixed` (the limp check of section 1) |
| Fixed once the run starts | The seeds, the deals, the sizing rules, the edges (3 and 10 bb/100), which files are checkpoints, the stop rule. A result that misses is not run again with more deals or other seeds; a new test is a new pre-registration in `experiments.md` |

**The wording it replaces.** Roadmap row 8 first read "Each checkpoint beats the last by 2.5 SE
in six-max duplicate; exploiters win little; beats B0 six-max". Near convergence each step gains
too little for 2.5 SE, as Phase 6's late doublings did (z +1.5 and +1.1 above), so a good run
could fail it at its last pair, and "little" had no number. The new gate has Phase 6's shape,
with the exploiter and the held-out tables that rule 1 and `CLAUDE.md` ask for.

### G3's measure (proposed 29 Nov 2026; option A chosen by the manager session the same day)

G3 above reads: BR6 "each among five of the file it was trained against, 20,000 deals on seeds
8401 on", judged on "the paired difference (the same deals)", trained "10 minutes a seat". As
built (#62, #63), that can't be run as written:

- `respond --seat K` trains one seat (with the button 0) and its file holds only that seat's
  strategy. The duplicate arena (`table-match`) moves every agent through every seat, so a
  one-seat response would play five of its six places untrained. An arena match needs a
  response trained with the seat drawn every hand (`respond` without `--seat`), one run.
- Neither `table-match` nor `respond-value` gives results deal by deal, so the paired
  difference can't be computed from either today. `respond-value` plays plain sampled hands
  (cards and both strategies' actions from one random stream), so two files on the same seed
  don't get the same deals either.

**A, a fixed seat in the abstract game (recommended).** For each file measured (first, middle
and last gate checkpoints): six runs `respond --seat K`, K = 0 to 5, 10 minutes each on 64
threads (G3's budget, an hour a file), training seed 1; each measured by `respond-value
--seat K`, H hands on seed 8401 + K. BR6's win against the file is the mean of the six seats'
bb/100, with SE sqrt(SE_0² + ... + SE_5²) / 6. **G3 passes** if (win against the first) minus
(win against the last) is at least 2.5 times sqrt(SE_first² + SE_last²): the two treated as
independent, which only makes the test harder than a paired one. The middle checkpoint and
every seat reported. Repeat: training seed 2, value seeds 8451 + K. H: 1M hands a seat
(`respond-value`'s default). The calibration's `br6` step measures one seat's SE and time at
1M hands; if that SE is over 2 bb/100, H is raised to bring it to 2, rounded up to the
million, and fixed before the gate.
- For: it measures what BR6 was trained to win, in the game it was trained in, with no arena
  or card mapping between; each run has about a sixth of the table, the size the calibration
  measures; and everything it needs is built.
- Against: it is unpaired, so it needs more hands than a paired test, though they are cheap.
  And its bb/100 are the abstract game's plain sampled hands, not on the arena scale of G1,
  G2 and G4.

**B, rotating in the arena (G3 as worded).** For each file, one `respond` run with the seat
drawn every hand, 60 minutes on 64 threads; then `table-match --strategies F,R` (R at one
place, F at five, every place in turn), duplicate with AIVAT, 20,000 deals on seeds 8401 on.
Repeat: training seed 2, seeds 8451 on.
- For: it keeps G3's wording and the arena's scale. Duplicate deals and AIVAT lower the
  variance, and the same seeds deal the same cards to both files.
- Against, three things to build or check first:
  - The paired difference needs results deal by deal out of `table-match`, paired as
    `tools/b0_arena.py` pairs them; without that build, the unpaired SE as in A.
  - One response holding every seat's information sets may need up to the blueprint's
    own table. That is not measured: the calibration trains one seat.
  - Alternatively, A's six seat files could be merged into one, since each tree node belongs
    to one seat. That is a small build, not yet written.

**Decided (the manager session, 29 Nov 2026): A.** G3's row above is amended to it before any
gate run, as Part B's seeds were amended in Phase 7 (`experiments.md`). The gate's cost is
unchanged: section 6 already counts an hour of BR6 training a file.

### The gate in two parts (30 Nov 2026, the manager session)

- **Part 1**: the AIVAT check, G1, G2 and G3, each with its repeat, and the reversed lineup
  (reported). One job, `tools/phase8_gate/job.py`, with `gate.json`, on one c4a-highcpu-64 in
  a run of its own (`six-lean-1-gate1`, `cloud-gate1.env.example`) that reads the four gate
  files from the `six-lean-1` run's folder; Kevin launches it with `LAUNCH_GATE1.md`.
- **Part 2**: G4, the last checkpoint against B0 in the arena and on the held-out tables,
  with the Python bindings built on the machine and B0's processes within its memory. One job,
  `tools/phase8_gate/g4.py`, with `gate2.json`, on the same machine type in a run of its own
  (`six-lean-1-gate2`, `cloud-gate2.env.example`) that reads the certified file from the
  `six-lean-1` run's folder; Kevin launches it with `LAUNCH_GATE2.md`, after part 1's machine
  is gone (the CPU quota holds one 64-core machine with the Slumbot run's).
- **Promotion needs both parts to pass. Part 1 alone decides nothing.**
- **One cap for both**: $55, approved by Kevin on 30 Nov 2026. Each part's run has
  its own `BUDGET_USD` inside the $55, so one part can't spend the other's money: part 1 $15,
  part 2 the other $40.

Part 1's job, step by step (its docstring has the details):

| Step | What | Result |
| --- | --- | --- |
| Plan | Derives from the calibration's results (the repo's copies, shipped as trainer files), by the rules above, what `gate.json` states, and refuses to run on any difference: the stop stage and the gate files (from `stages.jsonl`), N on AIVAT and on the plain figure (from the sizing match, which must be 64M among five 16M, 4,000 deals, seed 8001), and H (from the one-seat BR6 SE). Each gate file must have its stage line's size; its sha256 is recorded, and checked again at every start | `gate-plan.json` |
| AIVAT check | Identical (64M, 20,000 deals, seed 8601) and agreement (256M among five 64M, 50,000 deals, seed 8651); the measure, and N 46,000 on AIVAT or 96,000 on the plain figure | `gate-aivat-identical.json`, `gate-aivat-agreement.json`, `gate-aivat.json` |
| G1 | 1,024M among five 16M, N deals, seeds 8101 and 8151 | `gate-g1.json`, `gate-g1-repeat.json` |
| G2 | 64M among five 16M, 256M among five 64M, 1,024M among five 256M, N deals, seeds 8101 and 8151 | `gate-g2-<newer>.json`, `gate-g2-repeat-<newer>.json` |
| Reversed | 16M among five 1,024M, N deals, seed 8101 (reported; the plan gave it no seed, so it takes G1's, agreed by the manager session on 30 Nov 2026) | `gate-reversed.json` |
| G3 | BR6 at each of the six seats, 600 s, then `respond-value`, 1M hands: 16M and 1,024M on training seed 1 (value seeds 8401 + K), both again on seed 2 (8451 + K), then 256M on seed 1 (reported). The judged runs come first, so a cap stop loses the reported one first | `gate-g3-<file>-t<seed>-seat<K>.json` |
| Summary | Every figure, each condition passed, failed or pending, part 1's state, and "Part 1 alone decides nothing". Rewritten after every step | `gate-summary.json`, `gate-summary.md` |

A result is never measured again (a new machine gets it back as an artifact, `gate-*`). On
SIGTERM the command running is killed (its BR6 response, 5.9 GB, is scratch) and the job exits
75; the restart runs only what is left. Tested in `tools/phase8_gate/tests` (13 tests, on the
calibration's fake engine): the plan from the real calibration results, every refusal, the
whole job in order with its exact seeds, deals, seats and hands, a gate that fails measured to
the end on the plain figure, SIGTERM in BR6 and the restart, a failed command, and the
verdicts; `tools/cloud/tests/test_units.py` checks the settings example.

Part 2's job, step by step (its docstring has the details). The commands are the ones in "B0
six-max" and "Held-out tables" above, with `F` the certified file:

| Step | What | Result |
| --- | --- | --- |
| Plan | The gate's files by part 1's rule from `stages.jsonl`, refused unless the certified one is 1,024M; the file in D at its stage line's size, its sha256 recorded and checked at every start; the machine's memory enough for the biggest step (16 arena processes at 6.2 GB each, measured, and 8 GB for the rest: 107.2 GB of a c4a-highcpu-64's 128), else refused before anything runs | `g4-plan.json` |
| Bindings | `pokerscribe_engine` built on the machine with the Rust and the engine source tools/cloud's build leaves there (`cargo build --release --locked -p py --features python`, PYO3_BUILD_EXTENSION_MODULE set, so the module doesn't link libpython: the py crate's own maturin build does the same), kept as an artifact so a new machine needn't build it; every command imports it from a folder first on its path, and the job checks that they do | `g4-bindings.json`, `g4-pokerscribe_engine.abi3.so` |
| Sizing | The file among five B0, 4,000 deals, 16 processes, seeds 8201 on; N by `tools/b0_arena.py`'s rule | `g4-b0-size.json` |
| Arena | The file among five B0, N deals, seeds 8301 on and 8351 on; z ≥ 2.5 on the plain figure in both | `g4-b0-gate.json`, `g4-b0-repeat.json` |
| Held-out tables | The blueprint in the app's seat against B0, 20,000 hands a table (20,004, whole decks), each of the four tables on seed 8501, then each on 8551: one command a table, the same hands as one command for the four (a table's hands depend only on the table, the seed and the hand; checked on two tables). The four pooled as `tools/compare.py` pools them, on the "replayed 6 times" figure; z ≥ 2.5 in both | `g4-tables-<seed>-<table>.json` |
| Reported | One B0 among five of the file, N deals, seed 8301 on; the tuning tables `stations` and `mixed`, seed 8501 | `g4-b0-one.json`, `g4-tables-8501-stations.json`, `g4-tables-8501-mixed.json` |
| Summary | Every figure, G4 passed, failed or pending, B0's illegal and always-wrong counts, the strategy's unreplayable decisions, the machine's memory in use at each step's peak, and "Part 2 alone decides nothing". Rewritten after every step | `g4-summary.json`, `g4-summary.md` |

B0 is the repo's own code: tools/cloud ships the Python files of `app` and `tools`, and installs
treys, the one package B0 needs that isn't Python's own, pinned by sha256
(`tools/phase8_gate/requirements-cloud.txt`), into the venv the job runs in. On SIGTERM the
running command's whole process group is killed (the arena's 16 processes, the comparison's
workers) and the job exits 75; the restart runs only what is left. Tested in
`tools/phase8_gate/tests/test_g4.py` (15 tests): the config against this pre-registration and
against where tools/cloud's build leaves the source and Rust, the plan and every refusal, the
whole job in order on stand-ins with its exact commands, seeds, deals, processes and hands, a
G4 that fails measured to the end, a failed command, SIGTERM with the group killed and the
restart, the bindings built once and checked, the pooled figure against `tools/compare.py`'s
own, and once for real: the bindings built with cargo, and the real `tools/b0_arena.py` and
`tools/compare.py` (against a Rust agent in the file's place, a few deals) run from a copy of
the files tools/cloud ships, in a venv with only treys. `tools/cloud/tests/test_units.py`
checks the settings example.

### Two checks of Mark 3's file (1 Dec 2026, pre-registered, not run)

Approved by Kevin on 1 Dec 2026 (relayed by Manager Fred), each with its own cap: whether the
calibration's 4,096M or 2,048M file beats Mark 3's 1,024M one (under $5; cap $4.40), and A5,
Mark 3 thresholded or purified (under $3; cap $2.85). Each candidate is judged against the
1,024M file in the arena, on the held-out tables and against BR6, in a run and a repeat on
fresh seeds. The pre-registration, with what a pass changes for Phase 8b and Mark 4, the
sacrifices for Kevin and the seeds: `CHECKS.md`. The launch brief: `LAUNCH_CHECKS.md`. One
job runs either check: `tools/phase8_checks/job.py`, on c4a-standard-8 Spot machines beside
Phase 9's Stage 1 once Slumbot's machine is gone.

## 5. The calibration run (cap $20, for Kevin to approve)

The first hours of the full run itself, on its machine and settings, as Phase 6's calibration
was: if it projects well, the full run carries on from its checkpoint. After B1 to B6 and B9.

| Step | Time | Cost at $1.53 an hour |
| --- | ---: | ---: |
| Boot, build, copy the bucket tables | 0.5 h | $0.77 |
| Train for 6 hours, to the 4,096M stage or a little past it at the central speed (1,024M takes under an hour): speed, states an iteration, memory as the table fills, save and export times, the change curve over 9 stages or more | 6 h | $9.17 |
| A resume from the last checkpoint: memory after the resume, against the 104 GB above | 0.25 h | $0.38 |
| Huge pages, ABBA (plain, huge, huge, plain), 10 minutes each from the same checkpoint | 0.75 h | $1.15 |
| Arena on the stage files: the AIVAT check's identical agents (5,000 deals, a dry run; the check itself is part of the gate), sd a deal for the G1 and G2 sizing (64M among five 16M, 4,000 deals), arena speed | 1 h | $1.53 |
| BR6 on one file (the 64M file), one seat for 10 minutes and the arena match: its speed and memory | 0.5 h | $0.77 |
| Bucket and downloads (the summary, logs, one strategy file) | | about $1 |
| **In all** | **about 9 h** | **about $14.80; cap $20** |

It decides:

1. **The speed on 64 Arm threads** in states and iterations a second, so the cost table above
   can be redone with measured numbers.
2. **Memory**: the peak while training and after the resume. Over 120 GB: B6 before the full
   run, or a c4a-standard-64 (about $1.80 an hour all in).
3. **Huge pages**: kept for the full run if faster in both pairs.
4. **The change curve** over the stages it reaches: falling, and by what factor a doubling,
   gives the stage where the stop rule can first say stop. At the low estimate (W1) the stop
   rule may already say stop inside the calibration.
5. **The gate's sizes**: the sd a deal for G1 and G2, and the arena's hands a second, so the gate's
   evaluation can be costed.

A budget stop at the cap keeps the last checkpoint, as Phase 6's did.

### The calibration as built (29 Nov 2026)

One `tools/cloud` run, `six-lean-1`, the full run's own: the same machine, disk and run folder
(`cloud-calibration.env.example` is `cloud.env.example` with only the trainer keys changed).
The trainer is a job, `tools/calibration/job.py` (`python3 -m`, standard library only), with the
built `blueprint` binary as its engine; its sizes are in `calibration.json`, and it trains on
the approved `trainer.json`. Kevin launches and watches it from his Mac with `LAUNCH.md`, and
sets the $20 cap at launch (`BUDGET_USD` is empty in the example, so `check` and `launch`
refuse until then). Its steps, each with a result file in the run folder:

| Step | What | Result |
| --- | --- | --- |
| `train` | The blueprint trainer on `trainer.json`, exactly as the full run runs it, until the 4,096M stage is written or 6 hours of training are done (the trainer's own count in `log.jsonl`), then SIGTERM: it saves and exits 75 | `calibration-train.json` |
| `resume` | The trainer resumed from that checkpoint for 5 minutes after its first progress line: the load time and the memory after a resume | `calibration-resume.json` |
| `abba` | The same, 10 minutes a part, huge pages off, on, on, off: each part's iterations and states a second from its long session, saves left out | `calibration-abba-K-MODE.json`, `calibration-abba.json` |
| `arena` | `blueprint table-match` (new in this PR) on the stage files: the AIVAT check's identical agents (the 64M file at all six seats, 5,000 deals, seed 8901, a dry run) and G1's sizing (the 64M file among five of the 16M, 4,000 deals, seed 8001), with the sd a deal and the gate's N on the main figure and on AIVAT | `calibration-arena-identical.json`, `calibration-arena-sizing.json` |
| `br6` | BR6 trained against the 64M file at seat 0 for 10 minutes, then its value there (`respond-value`, 1M hands): speed, memory, the measure's time | `calibration-br6.json` |
| summary | Section 5's five decisions, from the files above | `calibration-summary.json`, `calibration-summary.md` |

How it keeps the run safe:

- **The full run's checkpoint.** Steps 2 and 3 run in scratch folders under `calibration/` in
  the run folder, each from a hard link to `checkpoint.ckpt`. The trainer saves to a new file
  and renames it over the old name, so the run's checkpoint is never changed after training,
  and the supervisor uploads only the run folder's own files, so nothing in a scratch folder
  reaches the bucket. A scratch folder is removed when its step ends and at every start.
- **Restarts.** Every result is written whole (a temporary name, then a rename) and is an
  artifact (`calibration-*`), so a new machine gets it back and a step done is never run again.
  On SIGTERM (a preemption, a stop, the cap) training saves and the job exits 75 once it has;
  any other step is killed at once and runs again on the restart. A finished job (its summary
  written) exits 0 at once. `calibration-job.json` holds a fingerprint of `calibration.json`
  and `trainer.json`; another config is refused.
- **Memory.** Each engine command's peak (`ru_maxrss`) is in its result and in
  `calibration-peaks.json`; `watch`'s trainer figure is the job's own small process, so the
  brief reads the machine's figure.

Tested (`tools/calibration/tests`, 14 tests, on a fake engine with the trainer contract): the
whole run, the hours stop, SIGTERM in training and in a scratch step with their restarts, a
failed command and its retry, a finished job, refused configs, the huge-pages rule, the sizing
rule (against `tools/b0_arena.py`'s), and the readings. `tools/cloud/tests/test_units.py`
checks the settings example against `cloud.env.example`, the patterns and the standard-library
rule. A rehearsal on the real binary (three players, 10bb, the minimal menu, k10 tables, 4
threads, minutes a step): training stopped at its stop stage; the resume, the four ABBA parts,
both matches (AIVAT corrected all 11,049 and 10,822 of the seat's decisions, no illegal action),
BR6 and the summary ran; a SIGTERM in an ABBA part exited 75 in 21 ms and the restart ran only
the steps after the ones done; a fourth start exited at once; the earlier results and the
checkpoint kept their modification times. `table-match` on the 6M six-lean file (4 cores):
loaded once in 8 to 12 s for both agents, 15,100 hands a second.

Notes for the manager session:

1. **Huge pages' rule may be noisy.** In the rehearsal (nothing big enough to be marked, so no
   real difference) 15-second parts on a shared 4-core machine differed by 6 to 12%, more than
   the 4% gain measured on the bench game. The rule stays as pre-registered ("faster in both
   pairs"); the 10-minute parts on a dedicated 64-core machine should vary much less, and the
   summary gives both pairs' ratios.
2. **G3's measure needs settling before the gate.** BR6 at one seat with the file at the other
   five can't be played in the duplicate arena, which rotates every agent through every seat;
   the calibration measures it with `respond-value` at its seat. Settled (the manager session,
   29 Nov 2026): option A of section 4's "G3's measure", and G3's row is amended to it.
3. **Quota.** The machine needs 64 C4A CPUs in us-central1, plus what live Phase 7 machines
   hold: 64 for the checks run's c4a-highcpu-64, 8 for the Slumbot run's c4a-highmem-8, so 128
   or 136. Where `check` can't read the quota's usage it passes at 64 all the same, so the
   brief compares the limit itself (`LAUNCH.md`, step 2).
4. **The full run carries on** with `cleanup`, then `launch --force` on `cloud.env.example`'s
   settings in the same run folder: it builds the engine again and downloads the checkpoint and
   the stage files. The run's cost counts every session, so its `BUDGET_USD` is the
   calibration's cost plus the full run's cap ($55 proposed). It needs its own brief, after
   the manager session has read the calibration's report. **Not needed (30 Nov 2026)**: the
   stop rule was met at 1,024M inside the calibration, so nothing more is trained; the $55 is
   the gate's, in runs of their own (section 4, "The gate in two parts"; section 6).

## 6. The full run: cost table and cap

**Measured (30 Nov 2026), replacing the table of 29 Nov.** The stop rule was met inside the
calibration (section 4, "Checkpoints"), so the full run trains no more: what is left is the
gate's evaluation, in two parts (section 4, "The gate in two parts"), on a c4a-highcpu-64 Spot
machine at $1.5133 an hour (part 1's settings: a 100 GB disk at the calibration's speed). The
times are the calibration's (`results/calibration/`) unless marked.

| Part | Time | Cost |
| --- | ---: | ---: |
| Training after the calibration | none | $0 |
| **Part 1**: boot, the Rust build and the bucket tables (about 15 minutes in the calibration), then the four gate files from the bucket (23.5 GB; not measured, a few minutes) | about 0.3 h | $0.45 |
| The AIVAT check, G1, G2 and their repeats, the reversed lineup: 11 matches of 20,000 to 96,000 deals, each about 7 s to load two files and then 245,000 hands a second (the sizing match) | about 3 minutes | $0.08 |
| G3: 30 BR6 seats (16M and 1,024M on both training seeds, 256M on one), each 612.8 s to train and save and 5.2 s to measure (the calibration's one seat) | 5.15 h | $7.80 |
| **Part 1 in all** | **about 5.5 h** | **about $8.30; its cap, $15, buys 9.9 h** |
| **Part 2** (G4; estimated 30 Nov 2026 from speeds measured on a 4-core development machine, not on the c4a): the boot, the Rust build and the tables as part 1 (about 15 to 25 minutes), the bindings' build (about a minute), B0's sizing match (24,000 hands on 16 processes at 8.6 to 11 hands a second each: about 3 minutes), the gate's match and its repeat (about 7 minutes each at N = 10,000, three times that at N = 30,000), one B0 among five (faster: B0 plays one place), the ten table runs (20,004 hands each on 64 workers at about 3.9 hands a second each: about 1.5 minutes a table) | about 1 to 2 h | about $1.50 to $3; its cap, the other $40, buys 26.4 h |
| The bucket while kept: `six-lean-1`'s nine stage files (53 GB) and up to two checkpoints (123 GB), at about $0.02 a GB a month | | about $3.50 a month |
| **The gate in all** | **about 6.5 to 7.5 h** | **about $10 to $11.50 of the $55 cap**, the bucket on top |

A preemption in part 1 costs the step it was in (at most one G3 seat, 10.3 minutes) and the
restart (about 20 minutes, the files downloaded again): about $0.75, so part 1's cap leaves
room for about 8. The plan's table of 29 Nov estimated $28 to $54 (central) for the full run:
0.9 to 18.3 h of training after the calibration, none needed, and 13.5 h for the gate's
evaluation, of which the arena (3.5 h planned) takes minutes at the measured speed.

**Cap: $55 for the gate, both parts together, approved by Kevin on 30 Nov 2026** (relayed by
Manager Fred): part 1's `BUDGET_USD` is 15, part 2's the other 40. It sits well above the
measured part 1 and the estimated part 2. At a part's cap its run stops and keeps every result
written; going on is Kevin's decision, not the cap's.

Later runs, for scale (dense layout, central speed, W2's rate): `six-rich` about 2,700 core hours,
42 hours on a c4a-highcpu-64 ($64); `six-wide` about 6,650, 104 hours on a c4a-standard-64
(about $1.82 an hour with a 500 GB disk, $190).

## 7. Risks and open questions

1. **Limps** (section 1): measured on the tuning tables; the fixes cost 7 to 8 times the tree or
   need preflop search.
2. **The work estimate** spans 7 times (W1 to W4). Six-max's rare multiway lines may need more
   visits than heads-up's lines did; the change curve in the calibration is the first evidence.
3. **The change measure** weighs information sets as the heads-up one does. If most of them are
   rarely reached, it may fall slowly while play has settled; the calibration shows its curve,
   and the head-to-head between stages is the check.
4. **Memory after a resume** is 104 GB of 134.8 GB on the planned machine; B6 or a bigger machine
   if the calibration shows less room.
5. **Not zero-sum**: with six players there is no equilibrium guarantee. Pluribus's practice (its
   blueprint and search beat professionals) is the evidence, as for us the measures in section 4.
6. **Deeper stacks** (247 runs deeper than 100 big blinds): a separate game, decided later.
7. **Kevin's Mac** can't hold the strategy file (5.9 GB) with the app, or search (30 to 45 GB):
   the app's six-max play needs a smaller file, decided after the gate.

## Reproduce

```bash
cd engine
cargo build --release -p blueprint -p abstraction
./target/release/abstraction-build build --out ~/abstraction/k200 --buckets 200
for m in six-test six-lean six-rich six-wide; do
  ./target/release/blueprint size --players 6 --stack 100 --menu $m --buckets 200
done
./target/release/blueprint size --players 6 --stack 200 --menu six-lean --buckets 200
./target/release/blueprint bench --spec spec-six-lean.json --players 6 --threads 1,4 --warmup 20 --seconds 40
cargo run --release -p abstract_game --example table_sizes -- 6 100 \
  2.5x,a/3x,a/2.25x,a/a 2.5x,a/3x,a/2.25x,a/a \
  0.33,0.75,1.5,a/0.75,a/a 0.5,a/a/- 0.5,1,1.5,a/0.75,a/a 0.66,a/a/- \
  0.5,1,1.5,a/0.75,a/a 0.66,a/a/- all
```

`spec-six-lean.json` is the Phase 6 training block (`runs/phase6/trainer.json`) with 100 big
blinds, the `six-lean` menu, the k200 tables and 4 threads (the `abstraction` path is where the
tables were built here):

```json
{"stack_bb": 100, "menu": "six-lean", "abstraction": "/root/abstraction/k200",
 "training": {"seed": 1, "threads": 4, "compact_scale": 100.0, "regret_floor": -3100000.0,
  "linear": [1750000, 70000000],
  "pruning": {"warmup": 35000000, "threshold": -3000000.0, "probability": 0.95}}}
```

The heads-up rows used the same block with `"stack_bb": 200, "menu": "rich"`, the k10 rows
`"abstraction": "/root/abstraction/k10"`. Outputs of this plan's runs, here: `sizing.jsonl`
(`blueprint size`), `bench.jsonl` (`blueprint bench`, both passes; each line has its spec) and
`variants.txt` (`table_sizes`).

## Sources

- [P] Brown and Sandholm, "Superhuman AI for multiplayer poker", Science 365 (2019).
- [PS] Its supplementary materials.
- `docs/research/STATE_OF_THE_ART.md` (28 Nov 2026) for what each system did, and
  `experiments.md`, Phases 5 to 7, for our numbers.
