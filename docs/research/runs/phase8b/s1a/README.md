# S1a: Pluribus's memory layout for table blueprints (2 Dec 2026)

ROADMAP 4.1 item 4 (PR #118's `docs/research/ROADMAP.md`), for Manager Fred. $0: this
container (4 cores, 15 GB); nothing launched or downloaded. An efficiency change, judged on the
no-worse bar, never a strength claim. The cloud no-worse run (its $10 cap) waits for Kevin.

## What was built

- **`cfr`: the dense layout** (`src/dense.rs`, `Mccfr::dense`, `Mccfr::resume_dense`; cfr's
  README, "The dense layout"). Information sets are found by arithmetic on their keys
  (`member * groups + group`) instead of through the index; strategy sums are kept only for the
  groups that ask for them. The arrays are the store's segments, all allocated zeroed when the
  solver is made, so pages never written take no memory. Checkpoint version 2 (the index's
  version 1 is unchanged).
- **`blueprint`: `training.dense`** in a table spec (`src/dense.rs`; blueprint's README,
  "Pluribus's memory layout"). A group per decision point, a member per bucket, the average
  kept preflop only. After the flop, snapshots of the current strategy at
  `first_snapshot + k * snapshot_every`, each a strategy file `snapshot-<iterations>.bps` in the
  run's directory; every export (stages, `strategy.bps`, `blueprint export`) holds the mean of
  the snapshots after the flop, in the existing file format, its header listing them
  (`snapshots`). The trainer, the cloud trainer, `export`, `bench` and `size` all take it.

## The proof, exact, on lab games

| Asked | Shown by |
| --- | --- |
| Training bit for bit where the algorithm is unchanged | `cfr/tests/dense.rs`: Leduc, four settings (floats, integers, linear weighting, pruning, a floor), the average kept everywhere and on the first round only: every regret, every kept strategy sum, every generator draw and counter equal to the index run's. `blueprint/tests/dense.rs`: a three-seat table, floats and the cloud trainer's settings (pruning fires): regrets, preflop sums and counters equal. With built tables (k10), the trainer itself: the same regrets and preflop sums as the index run of the same spec |
| Where it differs, exactly what differs, and play reads the same strategy | No sums after the flop and nothing else. The file is the index run's byte for byte preflop; after the flop a snapshot holds the index run's own regrets matched (the current strategy); each snapshot is the solver at its iteration and taking it changes nothing; the export is the mean of the snapshots, equal to an independent integer computation and within one unit of 65,535 of a mean in floats; `TableBlueprint` plays exactly the file's strategy at every information set (bit for bit) |
| Peak memory against the model | `cfr/tests/dense_memory.rs` (16M unreached sets add at most 160 MB through training, a save, a resume and the discounts; writing them adds 262 to 787 MB, and four such mutations fail it); the lab below |
| Checkpoint and resume bit for bit | cfr: the checkpoint bytes of a resumed run equal an uninterrupted run's (four settings). blueprint: three sessions, one stopped between the save at a snapshot and its file, give the same checkpoint, snapshot files and strategy, byte for byte; the trainer on k10, two sessions equal one. The real cloud supervisor, below |
| Export to the existing file format | The same format (version 1). Dense files add the header's `snapshots`; files of index runs are unchanged byte for byte (`tests/rake.rs`'s pinned hashes pass) |

Mutations, all caught: in cfr, four that write the unreached arrays (training, discounting,
saving, loading); in blueprint, five (the first snapshot left out of the sums, a snapshot not
written, the catch-up never writing, sums kept on the flop too, the snapshot due at the export's
own iteration left out). The fifth survived at first; `the_snapshot_due_now_is_the_solver_itself`
now compares that case with the independent mean.

## Lab measurements

`lab.sh` (logs `lab.jsonl`, `bench.jsonl`, `bench2.jsonl`; `summary.txt` from `summarize.py`):
`six-lean`, six players, 100bb, the k10 tables, the cloud trainer's settings
(`runs/phase8/trainer.json`) on 4 threads, huge pages on as on the cloud. The full `six-lean`
tree with 10 buckets after the flop: 6,929,570 decision points, 75,470,624 information sets,
160,397,865 slots. Model (`blueprint size`): dense 0.92 GB (regrets 0.64, preflop sums 0.11,
records 0.17), its checkpoint 0.75 GB (`lab.jsonl`'s `size` line says 0.92: it ran before the
checkpoint's figure was corrected to leave out the records, which a checkpoint doesn't hold); the index 1.92 GB of regrets and sums plus 1.61 to
3.22 GB of index once every set is reached. Each layout trained to 16M iterations in two
sessions (8M, then resumed to 16M).

| | Index | Dense |
| --- | ---: | ---: |
| Speed, bench (ABBA, 60 s each after 20 s) | 24,940 and 24,755 it/s | 36,120 and 36,613 it/s (+46%) |
| Speed in the training sessions | 21,714 and 19,560 it/s | 32,907 and 29,171 it/s (+50%) |
| Speed without huge pages (bench) | 22,847 it/s | 33,663 it/s |
| The process before training | 0.41 GB | 0.58 GB (the records, 0.17 GB) |
| Information sets held at 16M | 8,477,634 (11% of the game) | the layout's 75.5M |
| Resident at the end of training, 8M and 16M | 1.17 and 0.90 GB | 1.31 and 1.32 GB |
| Peak with the export | 1.72 and 1.81 GB | 1.88 and 2.19 GB |
| Checkpoint | 0.40 GB | 0.75 GB (the model) |
| Longest save | 0.67 and 0.94 s | 1.71 and 1.74 s |
| Resume and export from the checkpoint | 4.0 s and 0.8 s, peak 1.49 GB | 4.3 s and 1.7 s, peak 1.94 GB |
| Run directory | 1.05 GB | 2.68 GB (four snapshots of 0.32 GB) |

`compare_files.py`: for both layouts the export from the checkpoint alone is the trainer's file
(probabilities and header but for the training seconds), and the dense file averages all four
snapshots.

**Reading.**

- **Dense memory is the model.** 1.32 GB at the end less the index run's 0.41 GB before
  training is 0.91 GB, the model's 0.92. Under huge pages every 2 MiB page of the arrays is
  written within about a million iterations (0.71 GB backed by huge pages after 1.06M), so the
  arrays are resident early whatever play reaches. Without huge pages it holds at 4 KiB pages:
  0.31 GB of the 0.75 GB arrays after 3.06M iterations (resident 0.89 GB, 0.58 before).
- **At this lab scale the index holds less**: it has met 11% of the sets, and dense is about
  0.4 GB more. The gain is only where the index meets more than about a sixth of the game
  (about 52 bytes a met set against 8.7 for every set). **Corrected 2 Dec 2026**: this line
  first set dense's 12.04 GB against the 32.6 GB the index peaked at in Phase 8's
  calibration, but that peak included an export, which dense has too. At Mark 3's 1,024M the
  index held 10.57 GB in training (10.5% of the sets met) and peaked at 31.3 GB with the
  export; dense would hold about 14 GB (12.04 GB modelled plus the process's base) and peak
  about the same. `NO_WORSE.md`, "Memory, measured against the model".
- **Faster**: +46% to +50% iterations a second here (no hash probe, the offset computed). Not
  measured at k200; the cloud no-worse run would show it.
- **Checkpoints are the whole arrays**: 11.88 GB at k200, whatever was reached. At 400 MB/s
  that is about 30 s, at the edge of a Spot machine's warning (cfr's README, "The 30-second
  warning"): a SIGTERM save may not finish, and the run resumes from the last timed save.
- **An export holds the file and the weights on top of training**, as with the index: 2 bytes
  a slot and 8 an information set, about 17 GB at k200, so a dense `six-lean` k200 run peaks
  near 29 GB in an export. Follow-up if it matters at R1's size (7 to 8 times the slots):
  write snapshots streamed and drop the weights after the flop.
- **Disk**: each snapshot is a strategy file, 0.32 GB here, 5.9 GB at k200, 41 to 47 GB for
  R1's tree with limps. The schedule sets the disk: at k200, 8 snapshots are 47 GB. If R1's do
  not fit, a single running sum (4 bytes a slot) is the alternative.

## End to end with the real supervisor

`cloud_local_dense.py` (log `cloud_local_dense.log`), as `runs/phase5_gate/cloud_local_test.py`:
a three-seat table at 10bb on k10, dense with a snapshot every 1M iterations, stages, and the
supervisor's default artifact patterns (`*.bps`, `*.jsonl`). Machine 1 trained, took three
snapshots, uploaded them, and got SIGTERM at 3,087,493 iterations; machine 2 started with an
empty disk, got the checkpoint and the artifacts back (six restored), resumed at exactly
3,087,493 and finished at 8M. All eight snapshots were on its disk and in the bucket, no stage
line reported one missing, the final file averages all eight, and `blueprint export` from the
last checkpoint gave the same strategy. 73 s.

## Next, not run

- **The cloud no-worse run**: not proposed. Its free check on k10 lab files (`NO_WORSE.md`,
  2 Dec 2026) found the mean of snapshots after the flop far more exploitable than the full
  average (BR6 about +33 bb/100 more, whatever the schedule; the arena, the tables and LBR6
  fcpa6 saw little or none of it). Proposed instead, Kevin's call: the full average kept
  everywhere in this layout (the index's file byte for byte; more memory, speed to measure).
- Streamed snapshot writes and weights preflop only, if R1's exports need the memory.
