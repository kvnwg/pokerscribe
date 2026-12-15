# S1b (b) on R0, the judged run: report

Written 13 Dec 2026 by the local launch session (LAUNCH_JUDGED.md, with the manager's recovery plan
and play-run instructions). Names of the project, bucket and service account are left out
(`<project>`, `<bucket>`, `<account>`). The comparisons' results were not read or added up: the
manager's session reads the shards with `tools/s1b_r0s/read.py`, once.

The judged run measures how much of the lab's search gain transfers to Mark 3 at the seven
training tables. It promotes nothing.

## At a glance

- **Build run**: the job finished (leaf tables at 16M deals, preflop leaf tables, `"event":"done"`,
  exit 0), but GCE's time limit (the $8.40 cap) stopped the machine before the last four files
  went up: the supervisor uploaded the 117.8 GB leaf table twice. The four, and the preflop
  build's `.err`, were recovered from the stopped machine's disk by a helper VM, checked against
  the disk and uploaded (manager's plan, Kevin approved, cap $0.50).
- **Play run**: complete, 3,851 of 3,851 shards, none failed, 21 rows (b, t, p at seven tables)
  at 30,000 hands each, every shard's results file present. No preemption, restart, retried shard,
  warning or failed upload. It ran on main with the upload-once fix (#246).
- **Mark 3's sha256** in both runs' `s1b-r0s-sources.json` equals
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`.
- **No t- or p- row has max_major_faults over 5,000** (the largest is 16, t-lags).
- **Cost**: about $21.08 for the judged run against Kevin's $26 (build $9.85, recovery $0.05,
  play $11.18). The build run went $1.45 over its $8.40 cap, all from its stopped disk.

## Launches, ends and commits

| | Build run (`s1b-r0s-judged-build`) | Play run (`s1b-r0s-judged`) |
| --- | --- | --- |
| Launch (machine created) | 2026-12-11 22:53:13 UTC | 2026-12-12 21:45:43 UTC |
| Trainer exited (code 0) | 2026-12-12 03:23:01 UTC | 2026-12-13 02:30:41 UTC |
| Machine stopped | 2026-12-12 04:17:44 UTC (GCE max-run-duration) | about 2026-12-13 02:31 UTC (run done) |
| Machine and disk deleted | 2026-12-12 21:32:41 UTC (after the recovery) | 2026-12-13 03:06:55 UTC (`cleanup --yes`) |
| `git rev-parse --short HEAD` at launch | `2396d01c` | `e8f7e623` (includes #246) |
| Machine | c4a-highcpu-64 (64 vCPUs, 128 GB), Spot, 320 GB hyperdisk-balanced | c4a-highmem-64 (64 vCPUs, 512 GB), Spot, 320 GB hyperdisk-balanced |
| Spot price used | $1.445888/h (Kevin: keep) | $2.2508/h (the file's, Kevin's figure of 5 Dec) |
| Cap (`BUDGET_USD`) | $8.40 | $15.80 ($26 minus $9.90, limited to $15.80 by the manager) |

## Phases (UTC)

Build run:
- 22:53:13 machine created; 22:57:26 `reusing strategy-1024000000.bps (5881958696 bytes) from run six-lean-1`; 22:57:30 trainer started.
- 22:57:34 to 22:58:15 first small records up, batched (#236): `s1b-r0s-job.json` (63 B, 1.3 s), `s1b-r0s-sources.json` (8968 B, 1.3 s), `s1b-r0s-pokerscribe_engine.abi3.so` (3143288 B, 1.5 s) and `s1b-r0s-bindings.json` (540 B, 1.5 s) in the same second.
- about 22:58 `"step":"leaf"` running (resuming false; 16M deals, seed 1301831, 64 threads, 16 lanes).
- 03:19:22 leaf done (15,666.5 s); `s1b-r0s-leaf.err` and `s1b-r0s-leaf.json` up, batched. Then leaf-keep done, pfleaf done (27.0 s), pfleaf-keep done, pool 0 shards, `"event":"done"`; trainer exited 0 at 03:23:01.
- 03:48:38 and 04:16:00 kept leaf table uploaded, twice; 04:16:01 "artifacts not all uploaded before the deadline; the disk keeps them"; about 04:18 GCE stopped the machine.

Play run:
- 21:45:43 machine created; 21:49:55 supervisor up (0 earlier sessions).
- 21:49:59 to 21:53:19 reused files (below); 21:53:20 trainer started.
- Job: started, sources done, bindings done, **no leaf or pfleaf line** (the kept tables linked), speed-record done, warm done (125,000,072,923 bytes, 13.1 s), pool 3,851 shards; first shard 21:55:31.
- b (blueprint against B0) first; t (S) running by 22:16; p (S_pf) running by 00:28.
- Last shard ended 02:30:41; trainer exited 0; 02:30:48 run done.

## The kept tables: uploads and reuse

Build run, supervisor log:
- `2026-12-12T03:48:38Z uploaded artifacts/r0s-kept-strategy-1024000000.bps.leaf (117757797630 bytes, 1563.9 s)`
- `2026-12-12T04:16:00Z uploaded artifacts/r0s-kept-strategy-1024000000.bps.leaf (117757797630 bytes, 1641.8 s)` (the second time: the bug #246 fixed)
- The `.pfleaf` (1360316597 bytes) did not go up from the run; the helper VM uploaded it on 2026-12-12 at 19:36:41 UTC (23 s).

The kept tables' sizes are 117,757,797,630 and 1,360,316,597 bytes, as the job's records give
them (`bytes` and `kept` in `s1b-r0s-leaf.json` and `s1b-r0s-pfleaf.json`). The brief's figures
(117,757,797,624 and 1,360,316,604) were off by +6 and -7 bytes; the files are the records'.

Play run, supervisor log:
- `21:49:59 reusing strategy-1024000000.bps (5881958696 bytes) from run six-lean-1`
- `21:50:03 reusing r0s-kept-strategy-1024000000.bps.leaf (117757797630 bytes) from run s1b-r0s-judged-build` (about 3 min, to 21:53:15)
- `21:53:15 reusing r0s-kept-strategy-1024000000.bps.pfleaf (1360316597 bytes) from run s1b-r0s-judged-build`
- `21:53:18 reusing s1b-r0s-leaf.json (542741 bytes)`, `21:53:19 reusing s1b-r0s-pfleaf.json (21206 bytes)`

Build records (`build/`): `leaf done 16000000 1301831 117757797630 r0s-kept-strategy-1024000000.bps.leaf 90e1639f4f2d`
and `pfleaf done 20000 1301832 1360316597 r0s-kept-strategy-1024000000.bps.pfleaf c1d4ed4d0499`.

### Build run: s1b-r0s-summary.json

| Field | Value |
| --- | --- |
| complete | True |
| shards | planned 0, done 0, failed none |
| peak_bytes | 0 (0.00 GB) |
| peak_private_bytes | 0 (0.00 GB) |
| least_available_bytes | 124082745344 (124.08 GB) |
| machine | 64 cores, 134814457856 bytes (134.81 GB) |
| warm | none (builds only) |
| pool | {"first_start": null, "last_end": null} |
| expected_private_bytes | bindings 44907520 (0.04 GB), leaf 10464358400 (10.46 GB), pfleaf 8649200640 (8.65 GB) |
| builds.leaf | seconds 15666.536173843, cpu_seconds 894782.605387, bytes 117757797630, kept r0s-kept-strategy-1024000000.bps.leaf sha256 90e1639f4f2df8574f06638ba8f28898a4bff4e638ae167296aa9d9778dd8dc7 |
| builds.pfleaf | seconds 27.0139565770005, cpu_seconds 349.190083, bytes 1360316597, kept r0s-kept-strategy-1024000000.bps.pfleaf sha256 c1d4ed4d0499b1f53b3732be4364ca16ae02a0568a0a2d14b1315f9b4a013a7a |
| Mark 3 sha256 (s1b-r0s-sources.json) | 0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445 (equals the expected value) |

### Play run: s1b-r0s-summary.json

| Field | Value |
| --- | --- |
| complete | True |
| shards | planned 3851, done 3851, failed none |
| peak_bytes | 4582133760 (4.58 GB) |
| peak_private_bytes | 4126666752 (4.13 GB) |
| least_available_bytes | 434322452480 (434.32 GB) |
| machine | 64 cores, 539781070848 bytes (539.78 GB) |
| warm | 125000072923 bytes (125.00 GB), 13.1 s, files strategy-1024000000.bps, strategy-1024000000.bps.leaf, strategy-1024000000.bps.pfleaf |
| pool | first start 2026-12-12 21:55:31 UTC, last end 2026-12-13 02:30:41 UTC |
| expected_private_bytes | b 2000000000 (2.00 GB), bindings 47559680 (0.05 GB), p 5158333440 (5.16 GB), speed 5000000000 (5.00 GB), speed-record 5524480 (0.01 GB), t 5055764480 (5.06 GB) |
| builds.leaf | seconds 15666.536173843, cpu_seconds 894782.605387, bytes 117757797630, kept r0s-kept-strategy-1024000000.bps.leaf sha256 90e1639f4f2df8574f06638ba8f28898a4bff4e638ae167296aa9d9778dd8dc7 |
| builds.pfleaf | seconds 27.0139565770005, cpu_seconds 349.190083, bytes 1360316597, kept r0s-kept-strategy-1024000000.bps.pfleaf sha256 c1d4ed4d0499b1f53b3732be4364ca16ae02a0568a0a2d14b1315f9b4a013a7a |
| Mark 3 sha256 (s1b-r0s-sources.json) | 0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445 (equals the expected value) |

### Play run: by_comparison_table

No t- or p- row has max_major_faults over 5,000.

| Row | done | hands | cpu_seconds | max_private_bytes | major_faults | max_major_faults |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| b-fish247 | 50 | 30000 | 6136.5 | 486268928 | 1 | 1 |
| b-lags | 50 | 30000 | 3792.9 | 488669184 | 14 | 4 |
| b-maniacs | 50 | 30000 | 3930.0 | 496865280 | 0 | 0 |
| b-mixed | 50 | 30000 | 4420.9 | 489234432 | 9 | 4 |
| b-nits | 50 | 30000 | 2503.5 | 485699584 | 1 | 1 |
| b-stations | 50 | 30000 | 6715.8 | 497430528 | 2 | 2 |
| b-tags | 50 | 30000 | 2915.3 | 486486016 | 1 | 1 |
| p-fish247 | 250 | 30000 | 123858.0 | 3218657280 | 21 | 6 |
| p-lags | 250 | 30000 | 55215.6 | 1932496896 | 0 | 0 |
| p-maniacs | 250 | 30000 | 22833.8 | 1789657088 | 8 | 6 |
| p-mixed | 250 | 30000 | 65769.3 | 2053296128 | 9 | 7 |
| p-nits | 250 | 30000 | 78276.4 | 1588465664 | 7 | 4 |
| p-stations | 250 | 30000 | 106660.7 | 4126666752 | 25 | 7 |
| p-tags | 250 | 30000 | 62705.9 | 1648291840 | 11 | 5 |
| t-fish247 | 250 | 30000 | 117230.0 | 3199909888 | 20 | 5 |
| t-lags | 250 | 30000 | 47702.2 | 1926475776 | 29 | 16 |
| t-maniacs | 250 | 30000 | 19265.2 | 1790803968 | 22 | 7 |
| t-mixed | 250 | 30000 | 60547.4 | 2048659456 | 15 | 6 |
| t-nits | 250 | 30000 | 71543.4 | 1593663488 | 25 | 7 |
| t-stations | 250 | 30000 | 100737.0 | 4044611584 | 29 | 9 |
| t-tags | 250 | 30000 | 55692.6 | 1652432896 | 26 | 9 |

Notes on the summaries: the build run plays no shards, so its `peak_bytes` and
`peak_private_bytes` are 0 (they are measured over shards); its `builds` are copied into the play
run's summary from the reused records.

## Downloaded files and their sha256

- `build/`: the build run's 9 `s1b-r0s-*` files (downloaded after the recovery).
- `results/`: the play run's 15,410 `s1b-r0s-*` files, 110 MB: 3,850 table shards with
  `.json`, `.out`, `.err` and `.done.json` each, the speed run's five files (`speed.json`,
  `speed.ms.json`, `speed.err`, `speed.done.json`, `speed-set.json`; it writes no `.out`), and
  `job.json`, `sources.json`, `bindings.json`, the engine `.so` and `summary.json`.
- Every planned shard of the 21 rows has its results file; the downloaded summary is byte for byte
  the bucket's.
- Nothing `r0s-kept-*` was downloaded.
- `sha256.txt`: the sha256 of all 15,419 downloaded files (paths relative to the home folder).
  The summaries: build `c0dcb54462f9d46f103896fd431b51101887185ce57398b125aed793feab4b7c`
  (equal to the file on the build disk), play
  `0201fe84ccd21cb27cdeee0d21f2f63fde8db75ced74513adc23348231ce1ff4`.

## Costs

Estimates from the tools' cost lines and Google's list prices; billing lags and was not read.

| | Estimate | Cap |
| --- | ---: | ---: |
| Build run, running (22:53:13 to 04:17:44 UTC, 5.41 h at $1.5374/h) | $8.31 | |
| Build run's disk while stopped (04:17:44 to 21:32:41 UTC, 17.25 h at $0.089/h) | $1.54 | |
| **Build run** | **$9.85** | $8.40 |
| Recovery (two c4a-standard-1 helpers, 1 h and 2 min) | $0.05 | $0.50 |
| **Play run** (final cost line: machine $10.69, IP $0.01, disk $0.42 at its last report) | **$11.18** | $15.80 |
| **Judged run** | **$21.08** | $26.00 |

GCE's max-run-duration stops the machine, not its disk, so the build run's stopped disk was not
covered by its cap.

## The kept tables' deletion date

The kept tables (`r0s-kept-*`, 119.1 GB in the build run's folder) stay in the bucket until
**12 Jan 2027**, 30 days after this report, unless S1b's (b) launch on R0-P is approved by then
(Kevin's decision; not deleted by this session).

## Leftovers after each cleanup

- After the build run (its machine and disk deleted after the recovery, 21:32 UTC on 12 Dec): no
  machine, no disk; the bucket, 254.86 GB, about $5.10 a month.
- After the play run's `cleanup` (03:07 UTC on 13 Dec): no machine, no disk; the bucket,
  255.09 GB, about $5.10 a month.
- Nothing in the bucket was deleted at any point.

## Incidents (UTC)

- 11 Dec, 23:23 onwards: the recovery loop (`recover`) was never started for either run. No
  preemption happened, so it made no difference.
- 12 Dec, 01:46 to 15:47: the session missed its 30-minute watches (the Mac asleep); the build
  run's end was read from the logs afterwards.
- 12 Dec, 03:48 and 04:16: the supervisor uploaded the 117.8 GB kept leaf table twice, then hit
  the deadline. Not uploaded: `r0s-kept-...pfleaf`, `s1b-r0s-pfleaf.json`, `s1b-r0s-summary.json`,
  the final `s1b-r0s-leaf.json` (the bucket's copy predated `kept`), and `s1b-r0s-pfleaf.err`.
  Reported to Kevin; nothing touched.
- 12 Dec, 19:34 to 21:32: recovery, by the manager's plan (Kevin approved, cap $0.50):
  - the build VM was never started again;
  - a helper VM (c4a-standard-1, 1 h limit, deletes itself) mounted the build disk read-only
    (`ro,norecovery`; GCE refuses a read-only attach for hyperdisk-balanced, so it was attached
    read-write with auto-delete off and mounted read-only); nothing on it ran;
  - the records on the disk agreed with the files (sizes, deals, seeds, the preflop table's
    sha256); the summary said `complete: true`;
  - 19:36:41 to 19:36:43 the four files uploaded; size and MD5 equal on the disk and in the bucket;
  - the manager then asked for `s1b-r0s-pfleaf.err` too; the first helper had deleted itself at
    its 1 h limit (about 20:35), so an identical second helper uploaded it at 21:31:56 (2,112 B,
    MD5 equal);
  - 21:32:33 to 21:32:41 the helper, the build VM and its disk deleted;
  - `gcloud compute ssh` had added an SSH key to the project's metadata; that entry was removed
    (the local key files were left).
- 12 Dec: the play run's dry run printed "would create bucket": a dry-run artifact (read-only
  gcloud calls return nothing in a dry run); the bucket exists and the real launch created none.
- 13 Dec, 00:59: one fetch of the trainer's log came back empty; the next was normal.
- 13 Dec, 02:48 to 04:44: the play run's download was very slow (the Mac on battery at 10% and
  lower, throttled); it finished with all 15,410 files. Because of it, the final cost line and
  `cleanup` ran before the download finished (03:06 to 03:07), with every result already in the
  bucket; only the order changed.
- Play run: no retried shard ("attempt 1 exited": none), no failed shard, no warning, no failed
  upload, no `r0s-kept-*` upload, restarts 0. Memory peaked at about 102 GB of the machine's 540 GB.

Session notes, with every watch: `notes.md`.
