# Route L's final run: the dry run (PLAN.md sections 7, 9 and 11)

17 Dec 2026, $0, in a cloud session's container (4 cores, 15 GB, no other work running). The job
(`tools/s1b_bp2/final.py`) on the real engine under the real tools/cloud supervisor, with the
launch configs' reading and leaf build at lab scale, and the leaf build's disk, memory and time
measured on Route L's own betting tree and scaled to Route L at k200. Nothing here is a result
about strength: every figure checks the pipeline or sizes the launch (`../LAUNCH_FINAL.md`,
`../cloud-s1b-bp2-final.env.example`).

```
PYTHONPATH=. python3 docs/research/runs/s1b/blueprint2/route_l/dry_run_final/rehearse_final.py \
    --root /root/finaldry --tables /root/abstraction/k10 --threads 4
```

`rehearse_final.py`'s docstring says what stands in for what and every check; each check raises
if it fails. The k10 tables were built here (`blueprint abstraction`, 59 s); the stand-ins were
trained here at k10, 1M iterations each: **F**, six-lean with merged limps (Route L's tree:
its menu, the merged limps, 100 bb; seed 2; 933,046,175 bytes; 43 s, 7.9 GB peak), named as
Route L's 8,192M stage file; **R+**, six-lean as Mark 3 (seed 1; 320,796,941 bytes; 33 s), named
as R+'s file in a run `six-lean-1` of the local bucket. Route L's records stand in as a doubling's
stop at 8,192M with result L8192 (readings s2048, s4096 and s8192, and F's stage record).

## 1. The job end to end (`rehearse_final.py`, the pass and fail steps)

Run at 60eb7cc, the launch configs' commit (the job's last change is be74419). A first run at
3fad973 passed the same checks before that change; the engine is the same at both
(`git diff 3fad973 60eb7cc -- engine` is empty), so the second run reused the first's binaries.

| Step | Seconds | What happened |
| --- | ---: | --- |
| Prepare | 132 (first run) | the engine source as tools/cloud ships it (`git archive` of HEAD's `engine/`), `blueprint` and `search` built from it (`engine-bin` `6e161f6a...`, `search` `4171c89b...`) |
| Pass, machine 1 | 157 | REUSE_ARTIFACTS put F, R+ and Route L's records on the disk (`reusing ... from run s1b-bp2-route-l-dry`); the job read Route L's stop (`"step":"route-l"`: s8192, doubling, L8192), took F's size and sha256 from its stage record and checked F's and R+'s before any hand, built the bindings, lbr6 and search, played the reading's 38 shards and read it by rule final (bars set so that F passes): "F is S1b's base candidate", unreplayable 0 and 0; started the leaf build on F (120,922 turn starts at 10 buckets, 473 parts); SIGTERM to every process of the machine once 64 parts were in the bucket: the stopped attempt recorded with its watch |
| Pass, machine 2 | 132 | new, with an empty disk and no engine source: tools/cloud restored the run's artifacts (the done shards, the 64 parts: `restoring artifacts/bp2-leafpart-NNNNN.leafpart ... from the bucket`) and reused F, R+ and Route L's records again; the job linked the parts into a new work folder (`parts_linked_back` 64, `resuming` true), `search leaf` built only the other 409, wrote the table (774,903,980 bytes, sha256 `eb7f0be8...`), the job recorded its sha256, kept it (`bp2-kept-route-l-8192000000.bps.leaf`), which the big lane uploaded; "done", and the machine deleted itself |
| Fail | 116 | one machine, the bars set so that F fails: the reading only, "reported; the current base stays", `"end":"read"`, no leaf record and nothing `bp2-*` in the bucket; "done", deleted |

Checked by the script: no finished reading shard played again on machine 2; every part's progress
line exactly once over both machines (none built twice); all 473 parts in the bucket; the table
in the bucket has the recorded size and sha256; machine 2 had no engine source and needed none
(the builds came back from the bucket); a stopped machine does not end the run.

**Again after the independent review** (17 Dec 2026, at dcb0673 with `rehearse_final.py`'s new
check, committed in e9380aa): the batched restore (B1), the rebuilt table's refusal (M1), the
stopped attempt's seconds (M2) and the configs written again. The pass and fail steps passed:
machine 1 in 139 s, machine 2 in 120 s, the fail step in 114 s. Machine 2 restored the run's 193
artifacts (the 64 parts, the 38 shards' records, the job's own) in one call: `restoring
artifacts/bp2-leafpart-00000.leafpart and 192 more (119274760 bytes) from the bucket` (a batch
holds up to 500 files or 64 GB). The script now counts those lines: every part restored, in
ceil(N / 500) calls. The table: 774,903,981 bytes, sha256 `380a9a47...` (its header's seconds
differ from the first runs', as below). The compare and lbr6 priors went from 1.8 to 2.0 GB after
this run (e9380aa, the configs at 2f82d70): `make_config.py` isn't among the pinned sources, and
this container (15 GB) runs one shard at a time under either prior, so the steps did not run a
third time.

**The table from its parts** (the case where the cap ends the run during the table's upload,
`../LAUNCH_FINAL.md`, "Cost"): the table's header holds the parts' summed build seconds, so its
bytes differ from one build to the next (774,903,981 in the first run, 774,903,980 in this one),
and the parts carry their own seconds. `search leaf` given the bucket's 473 parts in its work
folder and F under the same file name (`--strategy route-l-8192000000.bps`, from F's folder)
built nothing, wrote the table in 14 s, and its sha256 is the recorded one, `eb7f0be8...`.

`--which` on the stand-in Route L records prints the config to launch and F's stage record, with
no problems (exit 0):
```
python3 -m tools.s1b_bp2.final --which /root/finaldry/bucket/runs/s1b-bp2-route-l-dry/artifacts
{"config": "docs/research/runs/s1b/blueprint2/route_l/final-l8192.json",
 "f": {"bytes": 933046175, "file": "route-l-8192000000.bps", "iterations": 8192000000,
       "sha256": "8f852f735aad...", "stage": "s8192"},
 "problems": [], "stop": {"br6": true, "result": "L8192", "rule": "doubling", "stage": "s8192"}}
```
`LAUNCH_FINAL.md` step 3's scripts (fill the settings, set the config and F's file, the three
checks) were run on a scratch copy of the settings example with that output: `set
.../final-l8192.json route-l-8192000000.bps`, the reuse list with F's file, `same`.

## 2. The leaf build's disk and memory, measured and scaled (`rehearse_final.py`, measure step)

`search leaf` alone, the job's own command (16 lanes, 256 turn starts a part, seed 1,302,957),
2,000 deals, 4 threads, sampled every half second, on each stand-in:

| | F (Route L's tree) | R+ (Mark 3's tree) |
| --- | ---: | ---: |
| Two-player turn starts | **120,922** | 45,999 |
| Nodes under them (`subtree_nodes`) | 3,177,744 (26.28 a start) | 840,992 (18.28 a start) |
| Parts | 473 | 180 |
| Table, bytes | 774,903,991 (values 773,900,800, header 1,003,191) | 294,751,240 (header 357,640) |
| Parts, bytes (every part seen whole before the assembly) | 774,000,472 (values plus 210.7 a part) | 294,431,409 |
| The parts and the table together (the assembly) | 1,550,739,639: **2.0012 times the table** | 589,880,328: 2.0013 times |
| Resident peak (private) | 2,136,190,976 (2,134,155,264) | 868,364,288 |

**The disk's peak is the assembly**: `search leaf` writes the table from the parts in its work
folder (`leaf_job.rs`, `assemble`: streamed, whole, then renamed) and removes the folder only
after the rename, so every part and the whole table are on the disk at once. The half-second
sampler of this step catches only part of an assembly that takes under a second at k10 (1.90 to
1.93 times); the job's own sampler on machine 2 caught it whole: 1,550,745,600 bytes of blocks,
**2.0012 times** the table. The part links in D are hard links (no copy), and the kept table is
a hard link to the table.

**Scaled to Route L at k200** (`report.json`'s `full_scale`; the values are f32 at 16 lanes,
200 x 200 cells a turn start, and the header's size a turn start is k10's, as the check on Mark 3
shows):
- the table: 120,922 x 2,560,000 + 1,003,191 = **309,561,323,191 bytes** (2,560,008 a turn
  start). The same rule on Mark 3's tree gives 117,757,797,640 bytes against the judged build's
  measured 117,757,797,630 (the 10 bytes are the strategy file's path in the header);
- the parts: 309,560,419,672 bytes (473 of 655,360,000 values bytes but the last, plus 211 each);
- **the build's peak: 619,121,742,863 bytes, 619.1 GB: 5,120,009 bytes (5.12 MB) a turn start
  times 120,922** (not the 310 GB estimated before: that was the table alone).

**Memory at k200**: F loaded whole (14.66 GB, Route L's stage file), plus the tree walk's own
(measured: the resident peak less the stand-in file and a k10 part, 1,196,591,201 bytes for
120,922 turn starts, about 9.9 KB a turn start, independent of the buckets), plus one part's
sums, values and bytes at k200 (256 x 200 x 200 x 16 x 16 bytes = 2,621,440,000): **about 18.5
GB**. The same rule on Mark 3 gives 9.04 GB against the judged build's measured 8.37 GB (8% over:
the rule errs high). The c4a-highcpu-64's 128 GB holds it six times over; the reading before it
(F and R+ mapped, 64 shards) is the run's larger use, as A0's was.

**The disk for the launch**: DISK_SIZE_GB 700 (751.6e9 bytes). Beside the build's 619.1 GB: F
(14.66 GB), and what the judged build's machine used with Mark 3, which is R+ (29.1 GB of its 320
GiB disk: 314,512,465,920 bytes free at its build), so about 707.9e9 free at the build. The job
refuses to start the build with less than 640 GB free (the config's `leaf.disk_gb`, 3.4% over
the peak). ARTIFACTS_GB 640: the parts, the table, F and R+. `test_the_settings_example` checks
these numbers against the settings example and the configs.

## 3. The build's time (`rehearse_final.py`, ratio step)

The judged build took 15,666 s and 894,782 CPU seconds for Mark 3's 45,999 turn starts at 16M
deals on 64 cores (19.45 CPU seconds a turn start, 89% of the cores used). The plan scaled it by
the turn starts alone: 11.4 hours for 120,922. A turn start of Route L's tree costs more: the
build walks the nodes under each start for each deal, and F's starts have 26.28 nodes under them
against Mark 3's 18.28 (**1.437 times**). Measured, the same command on both stand-ins, CPU
seconds a turn start of F's over R+'s:

| Deals | R+ CPU seconds | F CPU seconds | Ratio |
| ---: | ---: | ---: | ---: |
| 2,000 (first run) | 131.1 | 504.9 | 1.465 |
| 2,000 (second run) | 151.2 | 519.8 | 1.307 |
| 20,000 | 1,228.4 | 4,620.5 | **1.431** |

At 2,000 deals R+'s run lasts 45 s and its CPU time moved by 15% between two runs; at 20,000
(323 s and 1,204 s) the per-start work dominates, and the ratio lands on the node ratio (1.431
against 1.437). **The build at full scale: 16.37 hours** at the 20,000-deal ratio (the judged
CPU a turn start times the ratio, times 120,922: 3,365,570 CPU seconds, on 64 cores at the
judged use), 16.44 at the node ratio; the plan's 11.4 without either. Not measured here: the ratio at 200
buckets (the walk is over the same tree and the same nodes; a larger file may cost a little more
in memory traffic).

**The run's cost** (`../LAUNCH_FINAL.md`, "Cost", at $1.579 an hour: c4a-highcpu-64 Spot
$1.445888, the IP, the 700 GB disk with 4,000 IOPS and 1,000 MB/s): the boot and builds about
0.3 hours and the reading about 0.4 (A0's whole run took 18 minutes, the independent review's
S1), the build 16.4, the table's sha256 0.1, the table's upload 1.1 (the judged build uploaded
117.8 GB in 1,564 s, 75 MB/s): **about 18.3 hours, $28.9 without a preemption**, inside Kevin's
$30 cap (19.0 hours). Each preemption during the build adds about 0.6 to 1.3 hours with the
batched restore (it was 1.55 hours for the boot, builds and reading and 19.1 hours, $30.2, before
the review). If F does not pass, about 0.7 hours and $1.1.

## 4. The tests

`tools/s1b_bp2/tests`: 154 tests, all passed, none skipped (with `tools/cloud/tests`' 166, 320
in 2 m 43 s here, after the review's fixes). `test_final.py` (43 tests) covers the configs as
planned and as committed, malformed configs refused, the decision on both sides (the leaf tables
only if F passes), unreplayable hands reported, a wrong sha256 of F or R+ refused before any
hand (and every later start refusing), Route L's records (an M4 stop, another result, two stops,
a stage record that doesn't match, none at all), L4096 after a doubling's half, `--which`,
SIGTERM in the reading and in the leaf build with the restart, a new machine from the uploaded
parts, a new machine after the table (takes the kept table), a new machine with the record but
not the table (only the assembly runs again; the table is the recorded one), a table left
without its record (removed before the next attempt), another config refused, the turn starts
checked, a build failing once and twice, a shard failing twice, not enough disk, the frozen
reader, the settings example, and (after the review) a table rebuilt from the parts with another
sha256 (WARNING, refused, nothing kept) and a stopped attempt's seconds. `tools/cloud`'s
`test_supervisor.py` has the batched restore: a new machine puts 105 artifacts back in five
calls bounded by count and bytes, and a short file stops the restore, the retry taking only
what is missing.

## 5. Found and fixed on the way

- The disk's peak: the first scaling took the half-second sampler's peak (1.93 times the table),
  which misses most of a k10 assembly; the peak is the parts plus the table (2.0 times), and the
  script now scales that, from the parts' measured bytes.
- A table left without its record (the job ending between `search leaf`'s rename and its record,
  then restarted on the same machine) would have been assembled a second time beside the first
  and the parts, about 930 GB on a 700 GB disk: the attempt now removes it first (be74419, with
  two tests).
- The build's time: 16.4 hours instead of the plan's 11.4 (section 3), which puts the central
  cost just over the cap: Kevin's decision, `../LAUNCH_FINAL.md` step 0.

## 6. Memory a shard (the independent review's S3)

The job's memory gate starts a shard while the machine's available memory, less the running
shards' expected peaks and the new one's, stays above `reserve_gb` (33 GB: the page cache for F
and R+, 20.5 GB, and a margin). A shard's expected peak is the config's prior for its kind
(`memory.shard_gb`), or 1.25 times the largest private memory the gate has seen for that kind
when that is more: the prior is a floor for the whole reading. The priors were 1.0 (compare), 1.2
(lbr6) and 1.0 GB (arena), from Mark 3's runs; the review asked for a check on F's tree and 2.5 GB
for the arena, which no run has measured at 200 buckets.

Route L's own done records are in the bucket and on Kevin's Mac, neither reachable from here. So
each kind of shard ran here on the stand-ins, alone, with `MALLOC_ARENA_MAX=2` and one thread as
the job runs them, its process sampled every 20 ms (`smaps_rollup`): F's and R+'s files are
mapped, so their pages are the page cache's and shared between shards; what a shard holds on its
own is its anonymous memory, the betting trees it plays and the card tables. Neither depends on
the buckets (the k200 card tables are 138 MB against k10's 133 MB).

| Shard (the reading's command, 10 buckets) | Anonymous, GB | Seconds |
| --- | ---: | ---: |
| compare, F against R+ (nits) | 1.417 | 10.5 |
| lbr6 fcpa6 on F (playing R+) | 1.400 | |
| arena, F and R+, 1,000 deals | 1.384 | 17 (2.4 of play) |
| arena, F and R+, 3,000 deals | 1.384 | 15 (4.7 of play) |
| lbr6 wide-T on F | 0.939 | |
| lbr6 fcpa6 on R+ | 0.929 | |
| lbr6 wide-T on R+ | 0.464 | |
| arena, R+ and R+, 1,000 deals | 0.464 | 3.9 (1.5 of play) |

A shard with both trees holds about 1.4 GB, with F's alone 0.94, with R+'s alone 0.46. F's tree
also makes a shard slower: the arena plays 1.6 times slower with F than with R+ alone, 4.4 times
with the trees' loading. The configs' priors are now compare and lbr6 2.0 GB, 1.25 times a 1.6 GB
peak (the measured 1.42 with a margin for what Route L's records may show: the records' "private"
includes a file page only one shard has touched), and the arena 2.5 GB (`make_config.py`,
e9380aa). On the c4a-highcpu-64, about 45 shards run at once (fewer while the arena's 30 run),
about 63 GB of the shards' own memory beside the 20.5 GB of files. `../LAUNCH_FINAL.md` step 2
reads Route L's done records before launch: compare and lbr6 at most 1.60 GB, the arena at most
2.00, or it stops.

The figures the job recorded for the dry run's 38 shards ("private" 0.47 to 1.42 GB, `pss` as
`rss`) are not these: this container ran its shards one at a time, so a strategy page a shard
touched counted as its own, and the job samples every 10 seconds, which can miss the peak of a
shard lasting 10 to 20. An earlier comment in `make_config.py`
gave "A0's measured private peaks (0.15 to 0.46 GB)" as the source of the old priors; no record
here has those figures, and the comment is replaced by this section.

## Not done here

- Route L's own done records (S3's check against them): the bucket and Kevin's Mac aren't
  reachable from here; `../LAUNCH_FINAL.md` step 2 checks them before launch.
- The speed of a batched restore from the real bucket (the dry run's bucket is a local folder):
  `../LAUNCH_FINAL.md`, "Cost", takes 75 to 250 MB/s.
- `tools.cloud launch --dry-run` with real settings needs the project's gcloud (Kevin's Mac,
  `../LAUNCH_FINAL.md` step 3); its price and time-limit lines were computed here from the
  settings example with tools/cloud's own code ($1.5791 an hour, 18h59m54s for $30).
- The preflop leaf (`.pfleaf`, S_pf's) is not built by this run (the brief's scope; S_pf is S1b's
  plan's decision, PLAN.md section 5, item 6; no seed is registered for it).
