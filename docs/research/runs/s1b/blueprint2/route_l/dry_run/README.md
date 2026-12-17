# Route L's and A0's dry run (PLAN.md section 11, items 1 and 2)

15 Dec 2026, $0, in a cloud session's container (4 cores, shared with the free check's
trainings). The jobs (`tools/s1b_bp2/job.py`) and the frozen reader (`tools/s1b_bp2/read.py`,
sha256 `41387150a60154f03e7ebf36a2dc6a70df269106355c097bb86f2b3ee5e0724f`, the launch's; first
run at `f84b88be...`, before the review) on the real engine,
the launch configs at lab scale. Nothing here is a result: every figure checks the pipeline,
never Route L's or Mark 3's strength. Two scripts:
- `rehearse.py`: A0 and Route L under the real tools/cloud supervisor, the cloud path;
- `a0_local.py`: A0 run directly, with no supervisor, the path of `../LAUNCH.md` steps 2 to 6
  (Kevin's decision of 15 Dec: A0 runs on his Mac).

Their docstrings say what stands in for what (a `six-test` game at k10, a stand-in Mark 3 of 1M,
2M and 4M iterations under Mark 3's file names, a local folder for the bucket, a few hands and
deals a reading) and every check. Each check raises if it fails; both scripts ended with exit 0.

## The tests

- `tools/s1b_bp2/tests`: 88 pass at beee086 and after (52 for the job, 19 for the reader, 17
  for the free check's cloud training). The configs as planned (every launch config equals
  `make_config`'s output but for the commit and the sources; A0's config for the Mac equals
  `a0.json` but for the machine's paths, cargo, bindings and cores), A0 end to end, Route L end
  to end through section 7's branches (the calibration stop on speed, memory or checkpoint time;
  M4's stop; the doublings; the last stage; the curve rule with and without the per-dollar part;
  BR6), SIGTERM in training and in a reading, the restarts, a shard failing once and twice, a
  machine without the engine source, the reader's refusals; and the review's fixes: illegal
  actions stop a reading (S1), M4's x4 > 0 on both sides of zero (S3), a stage record checked
  against its file again (M1), the calibration's speed without the first short session (M2),
  De against R+ at each doubling (M6).
- `tools/cloud/tests`: the launch line names the time limit's action ("deletes" with
  `TERMINATION_ACTION=DELETE`); a Python trainer's next machine gets the engine source and Rust
  (M3).
- `engine/crates/search/tests/merged_graph.rs`: 3 pass (item 3, the leaf build on a merged
  graph; without the fix the first two fail).

## 1. The cloud path (`rehearse.py`)

**Run again at beee086 for the review's S2** (15 Dec, 07:15 to 07:47 UTC, 1,926 s, exit 0): the
launch commit's tools after main's #265, every review fix and Kevin's x4 > 0 (reader sha256
`41387150...`), `--threads 2`, k10, the container shared with Vlm's training.

| Step | Seconds | What happened |
| --- | --- | --- |
| Prepare | 193 | the engine source as tools/cloud ships it (`git archive` of HEAD's `engine/`), `blueprint` built from it, the stand-in Mark 3 trained to 4M |
| A0 | 173 | REUSE_ARTIFACTS put the three files on the disk; sources checked, bindings and lbr6 built, 58 shards played (42 compare, 12 lbr6, 4 arena), read by rule a0 ("neither: R+ stays the comparator"); the run ended "done" and the machine deleted itself |
| Route L, machine 1 | 58 | fresh start; R+, Mark 3's 4,096M file and A0's fcpa6 and wide-T rows against R+ reused; the calibration passed (16,946 iterations a second without the trainer's short first session, M2); SIGTERM to every process of the machine at 1,014,380 iterations, training to 2M |
| Machine 2 | 48 | new, empty disk, no engine source: checkpoint and artifacts back, resumed at 1,014,380, SIGTERM again after 3 of the 2M reading's shards |
| Machine 3 | 1,426 | new and empty: played only the 11 shards left at 2M, resumed from the stage's checkpoint at 2,000,000; read 2M (m2: continue), 4M (m4: continue, its five conditions read, among them x4 > 0; the x4 reading "no clear difference"), 8M and 16M (doubling: continue, each with De against R+ reported, M6), 32M (last: stop); BR6 on the 32M file, six seats; "done", the machine deleted itself |
| Calibration stop | 28 | the speed bar out of reach: the run ended "done" after the calibration with nothing read, and the machine deleted itself |

- Stage files 13,966,856 to 13,966,862 bytes (1M to 32M); the bucket kept the 2 newest
  checkpoints (`KEEP_CHECKPOINTS=2`); no reading counted an illegal action (S1's check ran on
  every reading).
- The calibration's lines on the lab game: 16,946 iterations a second, 0.24 GB resident, a
  0.11 s checkpoint (the launch's bars are 141,000, 110 GB and 300 s at full scale).
- Peak private memory a shard: compare 0.30 to 0.31 GB, arena 0.28 GB. lbr6 shows 0 here: each
  lab shard ran about 1 s, under the rehearsal's 2 s sampling period, so no sample fell inside
  one (the shard's `least_available` was sampled, after its exit). Run by hand and sampled every
  50 ms, the same shard reached 0.27 GB, as the earlier run's 0.15 to 0.29. Not a gate: at full
  scale an lbr6 shard runs for minutes, sampled every 10 s, and A0's gate uses the 1.0 GB prior
  (S4) until a larger peak is seen.
- The rules were set so every stage continues (`no_worse`, x4 > 0 and the per-dollar bar at
  -1e9, Te at 1e9), so this run passes every branch that continues; the stops, M4's x4 > 0 on
  both sides of zero among them, are the unit tests'.

The first run of this script (commit 5fb8065, before the review) passed the same steps
(machine 3 then took 2,038 s, the container busier).

## 2. A0 on the Mac's path (`a0_local.py`)

**Run again for the review's S2** (15 Dec: the first try ended at 07:50 UTC with exit 1 at its
last check, the second at 07:51 with exit 0 in 47 s): the job and the reader as at beee086, `--slots 2`, k10, the job run directly as
`../LAUNCH.md` step M5 (its appendix) runs it. The first try passed every check up to the last,
then stopped in the script itself: S1 made the reader's `lbr6_rows` return the illegal-action
counts too, and `a0_local.py` still unpacked two values. The script now takes the counts and
checks them (0 and 0 for both conditions read from the bucket); the job and the reader are
unchanged. The second try (7f0faa4 and that fix):

| Check | Result |
| --- | --- |
| First start | SIGTERM after 20 of 58 shards: exit 75, no partial file, no process left; 20 s |
| Second start | the first start's builds kept, the 38 shards left played, read by rule a0, exit 0; 23 s |
| Third start | nothing played again, exit 0; 1.3 s |
| The results folder | 182 files, no strategy file and no build; every shard's done record |
| The upload | Route L's patterns pick 12 files; R+ named by file name only; Route L's reader reads fr (4 deals) and wr (2 deals) from the bucket, with no illegal action |

The first run (commit 1ebe1b8, before the review), in more detail:

| Check | Result |
| --- | --- |
| `make_config a0-local` from its command line | the config is `a0.json`'s (reading, conditions, seeds, files, tables) but for the machine's paths, cargo, bindings and slots; the same engine digest and Python files |
| First start, R+ linked (`ln -s`), the other two copied | sources checked, the bindings built by cargo with the new build script and checked, lbr6 built; SIGTERM after 20 of 58 shards: exit 75, no partial file, no process of the run left; 24 s |
| Second start, the same command | the first start's builds kept (same sha256s), the 38 shards left played, read by rule a0, `"event":"done"`, exit 0; 25 s |
| Third start | nothing played again, exit 0; 1.4 s |
| The results folder (step 6) | 182 files (58 shards times 3, and 8 records), no strategy file and no build |
| The upload to the (local) bucket's `runs/s1b-bp2-a0/artifacts/` | Route L's REUSE_ARTIFACTS patterns pick 12 files (2 fcpa6 and 2 wide-T shards against R+, 3 files each); the reports name R+ by file name only (`blueprint:strategy-1024000000.bps?read=...`), so the paired exploiter signature holds no machine path; Route L's reader reads both conditions from the bucket |

Not checked here: macOS itself. This container is Linux. The bindings' build script was run
with a macOS target and printed `cargo:rustc-cdylib-link-arg=-undefined` and
`cargo:rustc-cdylib-link-arg=dynamic_lookup` (and nothing for Linux); the first real macOS build
of the bindings by cargo is the brief's step 5 (built by pip with maturin, as on 4 Dec, it
already worked). macOS has no `/proc`: the job's memory gate and memory figures are off there, so
the slots (6 of the Mac's 8 cores) are the only bound; each shard maps the strategy files.

## 3. The launcher's dry runs

`python3 -m tools.cloud --settings <example, placeholder names> launch --dry-run`, with stand-in
k200 files at their sizes:
- A0 (the appendix's cloud fallback): c4a-highcpu-64 Spot, `--instance-termination-action=DELETE`,
  100 GB hyperdisk-balanced; $1.5133 an hour (machine $1.4459, IP $0.0025, disk $0.0649); the
  $4.80 cap buys 3.2 hours; "GCE deletes it after 3h10m18s of running".
- Route L: c4a-highmem-64 Spot, the same flags, 500 GB; $2.3621 an hour (machine $2.2508, IP
  $0.0025, disk $0.1088); $180 buys 76.2 hours ("GCE deletes it after 3d4h12m15s of running"),
  $100 buys 42.3 hours.

## What the preparation found, all fixed

1. **A machine without the engine source** (found by the rehearsal's second machine, fixed in
   5fb8065):
   tools/cloud builds the engine once a run, so a machine after a preemption has neither the
   source nor cargo, and the job's source check refused there: the run would have failed at its
   first preemption. The first start now records the checked source's digest and the engine's
   sha256; a later start without the source goes on if its engine is one of those.
2. **The leaf walk on a merged graph** (item 3, b8e0e03): limp lines that meet at one flop start
   share a postflop tree, and `TableLeaves::find` found such a start once per line, so the
   production leaf build refused the plan ("keys two tables alike"). It now visits each decision
   point once.
3. **The launch line said "stops"** when the time limit deletes the machine (61cc6f5).
4. **The bindings would not have linked on macOS** (b92e519): the jobs build them with a plain
   `cargo build`, and an extension module on macOS needs `-undefined dynamic_lookup`, which only
   maturin added. `engine/crates/py/build.rs` now adds it (PyO3's own advice for builds without
   maturin); it adds nothing on Linux.
5. **A race in one job test** (`test_sigterm_in_a_reading_and_the_restart_plays_only_what_is_left`):
   it failed once while the container was saturated. Its stage's four shards ran at once on four
   cores and ended together, so the reading's window after the first shard was tens of
   milliseconds and a delayed SIGTERM could land in the next training. It now plays them on one
   core, with the reading about 1.5 s from its end at the SIGTERM; the assertions are unchanged.

## To run again

```
PYTHONPATH=. python3 docs/research/runs/s1b/blueprint2/route_l/dry_run/rehearse.py \
    --root /root/bp2dry --tables /root/abstraction/k10 --threads 2
PYTHONPATH=. python3 docs/research/runs/s1b/blueprint2/route_l/dry_run/a0_local.py \
    --root /root/a0local --mark3 /root/bp2dry/bucket/runs/six-lean-1/artifacts \
    --tables /root/abstraction/k10 --engine /root/bp2dry/engine-bin --slots 2
```
The k10 tables as the free check builds them (`../free_check/README.md`); `a0_local.py` uses
`rehearse.py`'s stand-in Mark 3 and engine. Each writes `report.json` in its root.
