# The k200 speed bench: result (2 Dec 2026)

The plan is `BENCH.md` in this folder. The raw files are in `bench_result/`, with the bucket's
name replaced by `<bucket>`:
- `log.jsonl` and `stages.jsonl`, from the run's artifacts;
- `trainer-log.txt` (`logs -n 60`);
- `final-watch.txt`;
- `recover.log`.

Kevin ran it from his Mac on main after #145. The commit wasn't recorded; the run needs
`bench_k200.json`, which #145 added. It was a c4a-highcpu-64 Spot machine on 64 threads with
huge pages, Mark 3's spec with `"dense": {}`, trained to 64M iterations with stages at 16M, 32M
and 64M.

- Launched about 22:41 UTC; the trainer finished at 22:54 UTC.
- No preemption, no restart, no crash; exit code 0.
- Cost: about $0.42 against the $1 cap ($0.71 expected).
- After `cleanup`, only the bucket is left. The run's folder, which holds the 35.3 GB
  checkpoint, waits for Kevin's yes before it is deleted.

Reported, not judged (`BENCH.md`, "What is read").

## Speed against Mark 3's calibration

The trainer's `iterations_per_second` takes the time without saves. It never takes less than
half the session's seconds (`train.rs`, `busy`). The dense checkpoint saves took 41 to 45 s,
more than half of the first three sessions, so for those it under-reports. The table below
takes the speed over the training alone: (seconds - saves), with one save per session here,
so that time is exact.

| Segment | Mark 3: seconds, saves, training speed | Dense: seconds, saves, training speed | Dense / Mark 3 |
| --- | --- | --- | ---: |
| 0 to 1M | 10.6, 1.7, 113,138 | 41.9, 40.8, (1.1 s of training) | n/a |
| 1M to 16M | 66.3, 3.8, 239,847 | 68.3, 41.7, 562,981 | 2.35 |
| 16M to 32M | 71.5, 5.3, 241,831 | 77.8, 45.1, 488,663 | 2.02 |
| 32M to 64M | 129.9, 6.5, 259,323 | 114.7, 43.1, 446,910 | 1.72 |
| **1M to 64M** | 252.1 s of training, **249,900 a second** | 131.0 s of training, **481,000 a second** | **1.92** |

- On the training alone, dense is about 1.9 times as fast as the index at k200 from 1M to
  64M. At k10 on 4 threads it was 1.56 to 1.61 times (`RESULT.md`).
- The gain shrinks as training goes on: 2.35, then 2.02, then 1.72. Dense's own speed falls
  (563k, then 489k, then 447k) as more of the arrays get touched (resident 7.2, then 8.2,
  then 9.2 GB). The index got faster (240k to 259k, and 463,534 later in Mark 3's run).
  The speed after 64M, and after pruning starts at 140M, was not measured (`BENCH.md`), so
  the gain over a whole run is not known. The trend suggests well under 1.9 times by then.
- With the saves counted, the wall time from 1M to 64M was about the same: 260.8 s dense,
  267.8 s Mark 3. Here a 35 GB save every session cost as much as the training saved. In a
  real run the saves come every so many minutes, not every 16M iterations, so they weigh far
  less.

## Memory

| Stage | Mark 3 peak at export | Dense peak at export | Dense resident in training (session end) |
| --- | ---: | ---: | ---: |
| 16M | 17.01 GB | 20.74 GB | 7.19 GB |
| 32M | 25.27 GB | 27.88 GB | 8.17 GB |
| 64M | 25.95 GB | 29.12 GB | 9.17 GB |

- Everything is far inside the bounds: at most 37.5 GB in training and 54.5 GB at an export
  (`BENCH.md`). The machine's own figure was 2.0 of 134.8 GB after the trainer exited.
- Resident memory is well below the 35.46 GB of arrays, because the kernel backs only the
  pages training has written. At k10, every page was written within about a million
  iterations; at k200, by 64M, it was about a fifth (about 7 GB above the base). Memory will keep rising toward the
  bound as play reaches more of the tree, so the 37.5 and 54.5 GB bounds stay the planning
  figures for S1b.

## Checkpoints

- Each save wrote the whole arrays: 35.3 GB, in 40.8, 41.7, 45.1 and 43.1 s.
- That is longer than 30 s. The Spot warning gives 30 s when there is no 2-minute notice
  (`runs/phase8b/s1a/NO_WORSE.md`, "The 30-second warning"), so on such a preemption a dense
  save may not finish. The run then falls back to the previous checkpoint and loses the
  training since then.
- For a long dense run on Spot, either the save interval bounds that loss, or the save must
  get faster. That is a plan item for S1b, not a defect of this bench.
- The last checkpoint was uploaded about 6 minutes after it was written (`final-watch.txt`).

## Sanity checks

- The change between stages: 0.1392 at 32M and 0.1239 at 64M. Mark 3 had 0.1399 and 0.1232.
  The algorithm is the same, as expected (runs on 64 threads aren't repeatable to the bit).
- Pruning had not started by 64M: `pruned_actions` was 0 at every stage. The regret
  threshold is -3e6, and the lowest regret by 64M was -2.90e6, on the turn. So the bench says
  nothing about how pruning behaves on the dense layout.
  - This bears on the pruning tail found in cfr's Leduc test on 2 Dec (`MANAGER.md`): the
    first chance to see it on the blueprint is after about 64M to 140M iterations.
- Exports: 8.6 to 8.8 s, as for Mark 3.
