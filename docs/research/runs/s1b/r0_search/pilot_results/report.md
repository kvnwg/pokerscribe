# S1b, (b) on R0: the pilot of search on Mark 3, run report

Run `s1b-r0s-pilot`, machine `ps-s1b-r0s-pilot` (c4a-highmem-64, Spot, us-central1-a, 320 GB
hyperdisk-balanced). Launch commit `0cd5baa8`. Cap $4.80 (Kevin's small-run rule), Spot price
kept at $2.2508 (Kevin's figure of 5 Dec 2026; he had no newer one).

Mark 3's sha256 (`s1b-r0s-sources.json`, `mark3.sha256`):
`0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`, equal to the expected one.

No `t-` or `p-` row has `max_major_faults` over 5,000 (the highest is 8).

## Outcome

- `complete`: true; `"event":"done"` logged; trainer exit code 0, crashes 0.
- `shards`: planned 155, done 155, failed none.
- Final cost line: about $1.87 (at the last report: machine $1.77, IP $0.00, disk $0.07); cap
  $4.80 (39%). Restarts 0 of 10.

## Summary fields (`s1b-r0s-summary.json`)

| Field | Value |
| --- | --- |
| `peak_bytes` | 3,971,547,136 |
| `peak_private_bytes` | 3,714,445,312 |
| `least_available_bytes` | 470,165,438,464 |
| `machine` | cores 64, memory_bytes 539,781,079,040 |
| `warm` | bytes 125,000,072,924; files `strategy-1024000000.bps`, `.leaf`, `.pfleaf`; seconds 8.0 |
| `pool` | first_start 1796793435.78 (05:17:15Z), last_end 1796794973.57 (05:42:53Z) |
| `expected_private_bytes` | b 2.0e9, bindings 47,452,160, leaf 10,481,182,720, p 8.0e9, pfleaf 8,491,310,080, speed 8.0e9, t 8.0e9 |
| `builds.leaf` | seconds 939.23, cpu_seconds 14,594.66, bytes 117,757,797,624 |
| `builds.pfleaf` | seconds 24.01, cpu_seconds 346.93, bytes 1,360,316,604 |

## `by_comparison_table`

| Row | done | hands | cpu_seconds | max_private_bytes | major_faults | max_major_faults |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| b-fish247 | 2 | 1200 | 259.75 | 486,764,544 | 0 | 0 |
| b-lags | 2 | 1200 | 140.86 | 485,892,096 | 0 | 0 |
| b-maniacs | 2 | 1200 | 153.54 | 489,902,080 | 0 | 0 |
| b-mixed | 2 | 1200 | 188.92 | 491,053,056 | 0 | 0 |
| b-nits | 2 | 1200 | 102.02 | 481,697,792 | 0 | 0 |
| b-stations | 2 | 1200 | 278.74 | 490,266,624 | 0 | 0 |
| b-tags | 2 | 1200 | 129.62 | 483,135,488 | 0 | 0 |
| p-fish247 | 10 | 1200 | 5,050.77 | 3,069,190,144 | 10 | 8 |
| p-lags | 10 | 1200 | 2,469.11 | 1,559,629,824 | 1 | 1 |
| p-maniacs | 10 | 1200 | 1,176.31 | 1,266,589,696 | 5 | 4 |
| p-mixed | 10 | 1200 | 2,970.34 | 1,595,695,104 | 4 | 3 |
| p-nits | 10 | 1200 | 4,185.01 | 1,367,359,488 | 3 | 3 |
| p-stations | 10 | 1200 | 3,994.15 | 3,506,335,744 | 3 | 3 |
| p-tags | 10 | 1200 | 3,053.72 | 1,448,591,360 | 1 | 1 |
| t-fish247 | 10 | 1200 | 4,714.52 | 3,074,019,328 | 0 | 0 |
| t-lags | 10 | 1200 | 2,246.96 | 1,533,587,456 | 0 | 0 |
| t-maniacs | 10 | 1200 | 1,083.38 | 1,267,568,640 | 0 | 0 |
| t-mixed | 10 | 1200 | 2,307.17 | 1,527,635,968 | 12 | 8 |
| t-nits | 10 | 1200 | 4,366.49 | 1,323,298,816 | 1 | 1 |
| t-stations | 10 | 1200 | 3,871.36 | 3,714,445,312 | 0 | 0 |
| t-tags | 10 | 1200 | 2,767.10 | 1,265,700,864 | 5 | 2 |

## Phase times (UTC, 9 Dec 2026)

- 04:45:13 launch command started (bundle 148 MB, 217 trainer files, uploaded file by file);
  04:55:50 machine created; launch exited 04:55:55.
- about 05:00 trainer started (boot, Rust build, k200 tables, wheel, Mark 3 reused before it).
- about 05:01 `sources` and `bindings` done, `leaf` running (939.2 s).
- about 05:06 Kevin's `recover` loop started.
- 05:16:42 `leaf` done; 05:17:08 `pfleaf` done (24.0 s); 05:17:12 `speed-record`; `warm` 8.0 s
  (125.0 GB); `pool` 155 shards on 64 cores.
- 05:17:15 first shard started; 05:42:53 last shard ended; 05:43 `"event":"done"`, recover
  logged "finished: the run is done"; machine TERMINATED by 05:44.
- 05:44 to 06:03 artifacts downloaded (630 files); 06:04:09 `cleanup --yes` (machine and disk
  deleted, bucket kept); 06:05 leftovers listed.

Times marked "about" are inferred from the trainer's uptime and the artifacts' upload times; the
job's own step lines carry no timestamps.

## Incidents

None: no preemption, no restart, no retried shard ("attempt ... exited"), no failed upload, no
warning, error or refusal. Machine memory seen by `watch` peaked at 64.1 GB used (05:28 check);
`least_available_bytes` 470 GB. Kevin's one decision: keep the Spot price at $2.2508 and launch.

Pre-launch notes: `~/abstraction/k200` held one extra file, `build_log.jsonl` (2,930 bytes),
uploaded with the bundle (harmless). Leftovers before launch: the bucket only, no machines,
static IPs, snapshots or images.

## Leftovers after cleanup

- bucket: 135.58 GB stored, about $2.71 a month (kept, as planned). Nothing else.

## Files

- `results/`: 630 downloaded `s1b-r0s-*` artifacts.
- `sha256.txt`: sha256 of every downloaded file (630 lines).
- `recover.log`, `notes.md`: the recovery loop's log and the watch notes.

The comparisons' results were not read or added up here; the manager's session reads the shards.
