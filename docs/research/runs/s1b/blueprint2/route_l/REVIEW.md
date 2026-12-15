# Route L: independent review (PR #261)

Quality safeguard 4 (`CLAUDE.md`), 15 Dec 2026, $0. A fresh session, given only `../PLAN.md` and
the code on `claude/s1b-route-l-prep` at 153863b (PR #261): `tools/s1b_bp2/` (the job, the frozen
reader, `make_config` and their tests), this folder (`LAUNCH.md`, the five configs, the two
settings examples, `dry_run/`, `free_check/`), and the engine and `tools/cloud` changes in
`git diff origin/main...origin/claude/s1b-route-l-prep`. Nothing was launched and nothing was
spent. Line numbers are at 153863b.

## Verdict

- **Blocking: none found in the code.** The job, the frozen reader and the configs carry out
  PLAN.md sections 6 and 7 as written (the table below, rule by rule), the seeds are the
  registered ones, no held-out table is played, the cap and the clean-up hold, and every test
  run here passes.
- Two launch conditions that `LAUNCH.md` already names are still open, and they stay blocking
  until they hold: the free check has not run its readings (at 153863b Vlm had trained to 256M of
  1,024M), and the PR has not merged.
- **Seven should-fix items, S1 to S7.** S1 changes the frozen reader, so it has to be settled
  before the reader's sha256 and the configs are final. S3 is a decision for the owner, raised
  once.
- Eleven minor items, M1 to M11.

## Should fix

**S1. The frozen reader never looks at illegal actions.**
- Where: `tools/s1b_bp2/read.py:261-285` (`lbr6_rows`, `arena_rows`) and `:340-342`
  (`exploiter`).
- What: each lbr6 report carries `illegal_lbr6` and `illegal_opponents`
  (`engine/crates/lbr6/src/runner.rs:123-124`). The reader loads every report but keeps only the
  seed, settings and deal numbers. `arena_rows` calls `tools/shards.py`'s `merge_arena` without
  the reports, so the arena's `illegal_actions` are not read either. No reading (A0, M4, the
  doublings, the final reading) reports them or stops on them. The free check stops on an
  illegal action (`free_check/plan.json`, items (ii) and (iii)), and the previous launch's reader
  counted them (`tools/s1b_launch/read.py:358-382`). An exploiter that plays illegal lines
  against a new merged-limp file at k200 would give a De that steers M4 and every doubling,
  silently.
- Fix: sum the two lbr6 counts over each condition's shards, and pass the arena's `.json`
  reports to `merge_arena` as `lines`; put the counts in every reading; make any count above 0 a
  `ReadError` (the job then exits 2: stop and report, as for a stage it can't read). Add a test
  with a fake lbr6 that reports one illegal action. Then write the five configs' sources and
  `LAUNCH.md` step 1's sha256 again. This has to happen before launch, since the reader is
  frozen then.

**S2. The dry run is older than the sources the configs pin.**
- Where: `dry_run/README.md` (`rehearse.py` at 5fb8065, `a0_local.py` at 1ebe1b8); the configs
  pin 3c57276 (`route-l.json`, `build` and `sources`).
- What: after both runs, `tools/compare.py` and `tools/simulate.py` changed (counts by strategy
  name, `agent_by_name`), the search crate changed with #264 (pot-unit leaf values; the bindings
  that `compare.py` imports compile it in), and `engine/crates/py/build.rs` was added. The job
  and the reader did not change, and the new keys only add to `compare.py`'s output, so a break
  is unlikely. But the pipeline that will run (the real `compare.py` output through the frozen
  reader, on bindings the job builds) has not run end to end at the pinned sources, and
  `CLAUDE.md` makes the dry run mandatory for a new pipeline.
- Fix: run `rehearse.py` and `a0_local.py` again at the launch commit (after S1 and the merge,
  $0, under an hour) and record that commit in `dry_run/README.md`.

**S3. M4 lets Route L go on when merged limps show no gain (a decision for the owner).**
- Where: `../PLAN.md:547-551`, and section 4's per-dollar note at `:325-329`;
  `tools/s1b_bp2/read.py:434-436`.
- What: M4's first condition is the no-worse form, x4 - 2.5 SE > -2.0. With SE(x4) about 0.5,
  every true x4 above about -0.75 continues, x4 = 0 included. At 0 the menu buys nothing over
  Mark 3's game at matched iterations, while Route L costs 1.31 times as much an iteration, 2.5
  times the memory and 2.6 times the leaf tables. Section 4 rests Route L's case over A1 on the
  menu's +1.7 ("0.03 a dollar, above the bar but not by much") and says M4 measures it "before
  most of it is spent", but no rule uses that measurement: the third condition (g0 >= 0.61) is
  the gain from more training, not from the menu. In `CLAUDE.md` the no-worse form is the bar for
  a change that saves memory or time; this menu costs more of both. The plan names the form as
  the owner's (`:548-549`), so this is raised once, for the owner to confirm with this in view.
- Fix: either add a fourth M4 condition (x4 > 0, or an x4 large enough that the menu's
  projected part at 16,384M pays its extra cost at 0.025 bb/100 a dollar), with A1 as the
  alternative; or record in section 7 that a null x4 continues Route L by choice. A1 needs Mark
  3's 4,096M checkpoint, which is not verified yet (`LAUNCH.md` step 2 lists the checkpoints).

**S4. A0's memory gate may hold it to about 45 of its 64 cores.**
- Where: `a0.json:287-296` (reserve 30 GB; priors compare 2.0, lbr6 3.0, arena 2.0 GB) on a
  128 GB c4a-highcpu-64; `tools/s1b_r0s/job.py:302-323` (a shard's expected peak is the larger
  of its prior and 1.25 times the largest seen).
- What: the priors, not the measured peaks, set how many shards run at once. With about 120 GB
  available (the kernel counts the three mapped Mark 3 files as cache) and the 30 GB reserve,
  about 45 compare shards or 30 lbr6 shards run together, while the measured private peaks are
  under 0.5 GB (4 Dec; 0.3 GB in the dry run). If section 6's 1.5 hours (2.8 slow) assume 64 at
  once, A0 takes up to about 1.4 times as long, and its slow case passes what the $4.80 cap
  buys (3.2 hours, less the 15-minute margin). A cap stop would leave d4, d4' and d2 unread (the
  job plays the arena and the exploiters first, so Route L's rows would be there), and a relaunch
  is the owner's.
- Fix: set the priors near the measured peaks (0.8 GB, say; the gate still learns 1.25 times
  what it sees), or show from a full-scale shard's time that A0 fits the cap at 45 cores. Either
  way, say in `LAUNCH.md` step 5 how many shards run at once on a healthy machine.

**S5. M4 pairs exploiter rows from two separate builds, possibly by two compilers.**
- Where: both settings examples leave `RUST_TOOLCHAIN` at its default, `stable`
  (`tools/cloud/settings.py:94`), which each machine that builds installs at boot
  (`tools/cloud/vm/startup.sh:116-129`); `tools/s1b_bp2/read.py:324-337` pairs the rows deal by
  deal.
- What: M4's De treats A0's LBR6 rows against R+ and Route L's rows against L4096 as one
  exploiter on the same deals. `PAIRED_KEYS` checks the seed and the settings, not the build.
  Each run builds its own lbr6 from the same source, with whichever stable Rust is current that
  day. A Rust release between A0 and Route L (or A0 on the Mac's path, another platform) makes
  them two builds whose floating point may part in rare ties: noise nobody measured, inside a
  paired figure.
- Fix: pin `RUST_TOOLCHAIN` in both examples to the version the dry run used, and compare the
  two runs' `cargo_version` (in each `s1b-bp2-lbr6.json`) in `LAUNCH.md` step 12's report. The
  alternative: play fr and wr inside Route L's M4 (100 shards, minutes on 64 cores, well under
  $1) and drop the reuse, with its REUSE_ARTIFACTS dependency on A0.

**S6. The $30 run is not built, so this review can't cover it.**
- Where: `../PLAN.md:290-298` and `:689-697`; `tools/s1b_bp2/job.py` (kinds `route-l` and
  `readings` only).
- What: the plan puts the final reading and a conditional leaf build in one $30 run, and asks
  this review to cover "the leaf build's path on a merged (graph) tree". The job has the final
  reading (`make_config final`) but no leaf build step, and that run has no brief. What exists
  is the leaf walk's fix (`engine/crates/search/src/table_leaf.rs`) and
  `engine/crates/search/tests/merged_graph.rs`, at small scale. Two figures that size that run
  rest on things outside the repo: 120,922 two-player turn starts from an uncommitted scratch
  walk, and 310 GB of f32 tables on a 500 GB disk, with little room if the build keeps its parts
  beside the finished file.
- Fix: state in PLAN.md section 9 and `LAUNCH.md` that this review covers that run's reading
  config and the leaf walk only, and that its job gets its own dry run and a fresh review before
  launch (it is over $10). Count the starts at $0 with the fixed `TableLeaves` on the k200
  merged game, and size the disk from the build's measured peak.

**S7. PLAN.md's rule for a failed reading is not what the job does.**
- Where: `../PLAN.md:594-599` ("a reading that fails is played again from its start on its own
  seed, and partial outputs are discarded"); `tools/s1b_bp2/job.py:608-620` and `:652-666`.
- What: the job runs a failed shard once more, then records it and ends the run (exit 2), and
  every restart refuses. After a preemption it keeps the finished shards and plays the rest
  (each shard is fixed by its seed and deal numbers, so the figures are those of one
  uninterrupted run). Both are sound, but the pre-registration says something else.
- Fix: change the plan's line to what the job does (after exit 2 a relaunch is the owner's), so
  the pre-registration and the frozen code agree.

## Minor

- **M1. A stage record is reused without its sha256** (`job.py:438-439`). If a machine is lost
  after the stage record reached the bucket but before the checkpoint at the stage did, the
  next machine trains again from an older checkpoint and writes a different stage file of the
  same size (64 threads are not bit for bit), and `stage_record` returns the old record. The
  reading uses the new file, while the summary, and the final run's config made from it
  (`make_config final --f-sha256`), carry the old hash; the final run would then refuse. The
  supervisor's lanes (a checkpoint goes up before the small files behind it) make this unlikely.
  Fix: when a record exists, hash the file again (a minute for 14.7 GB); write the record again
  if the stage has no reading, refuse if it has one.
- **M2. The calibration's speed reads about 3% low** (`job.py:543-553`, with
  `engine/crates/blueprint/src/train.rs:497-511`). The trainer's first session is 1M iterations
  ended by an 88 GB save, and `train.rs` takes the busy time as at least half the session, so
  that session reports about 1M in 57 s; folded in, a true 241,000 reads about 234,000.
  Harmless against a bar of 141,000 unless the speed is near it. Fix: leave out sessions under,
  say, 10M iterations.
- **M3. A preemption in the first minutes can strand the run** (`job.py:295-297`), and with
  `TERMINATION_ACTION=DELETE` every preemption now gives a new machine. Between tools/cloud's
  upload of its build and the job's records of the source and of its own two builds (about 10
  to 20 minutes), a new machine has no engine source and no cargo (`startup.sh` unpacks
  `engine-src.tar.gz` only when it builds), so the run can't go on. `LAUNCH.md` step 9 names the
  case. Fix: unpack the bundle's `engine-src.tar.gz` on every machine, and install the pinned
  toolchain (S5) while the job has no kept builds.
- **M4. Nothing checks the self-delete's permission before launch.** With
  `DELETE_WHEN_FINISHED` the service account needs `compute.instances.delete`. Without it the
  machine powers off, and its 500 GB Hyperdisk with provisioned IOPS and throughput bills (about
  $0.11 an hour, about $79 a month, by the launcher's own price model) until `recover` or
  `cleanup` runs. Fix: have `check` test the permission (`testIamPermissions` on the project),
  or add a line to `LAUNCH.md` steps 3 and 7 that checks the role.
- **M5. The per-dollar costs assume the central speed** (`route-l.json:147-151`). `next_cost`
  is $24.8 and $48.6 at 241,000 a second; at the slow speed D3 costs about $65, so the rule goes
  on more readily than its own per-dollar logic says. Fix: pre-register `next_cost` scaled by the
  calibration's measured speed (the job has it), or accept it and say so in section 7.
- **M6. De against R+ is not read after M4** (`read.py:453-466`). Each doubling bounds
  De(s) - De(s/2) by Te, so three doublings could add up to about 3 Te against R+ with no stop;
  only the final reading's guard against the base bounds the total. Fix: report De(s) against R+
  at each doubling (A0's fr and wr rows are on the same deals: no new play), as a report, not a
  rule.
- **M7. M4's waived form is not in the plan's text.** `read.py:438-440` reads g0 > 0 when the
  per-dollar part is waived; PLAN.md section 7 states the waiver for the doublings only
  (`:569`). Fix: one line in section 7 and in `LAUNCH.md` step 0.
- **M8. BR6's budgets are Mark 3's** (`route-l.json:413-421`). On a game 2.41 times larger the
  same iterations give a looser lower bound, so Route L's BR6 will read lower partly from less
  training. It is reported only and never compared, but say so beside the figure.
- **M9. Storage after the run is outside the cap.** The bucket keeps two 88 GB checkpoints and
  five or six 14.7 GB stage files, about 250 to 265 GB, about $5 a month. Fix: record it in
  MANAGER.md's spend and set a date to decide on the checkpoints, as was done for the judged
  run's tables.
- **M10. Free check item (v) searches with a build from before #264** (`free_check/README.md`,
  "Binaries": search at 7b86c0f). S1b's searcher will be the later one (pot-unit leaf values).
  Fine as a function check of search through merged lines; say so in its entry.
- **M11. MANAGER.md still records A0 on the Mac.** `LAUNCH.md:12-21` lists A0 on a
  c4a-highcpu-64 under the owner's 15 Dec decisions and cites MANAGER.md, "Latest", whose first
  item says A0 runs on the Mac at $0 cloud. The brief gives the reason (the Mac's free disk),
  calls it decision 3's default under the small-run rule, and keeps the Mac path in its appendix,
  so only the record lags. Fix: record the move and its cap ($4.80) in MANAGER.md, "Latest" and
  "Spend", before A0 launches.

## The reader against PLAN.md section 7 (and section 6)

| Plan | Code | Holds |
| --- | --- | --- |
| Agents `blueprint:<file>?tables=<k200>&read=never-all-in+near-all-in&map=1` | `read.py:99-112`; lbr6 and `table-match` take the tables as `--tables` and map the file (lbr6's default `Load::Map`, `--map on`) | yes |
| Each reading read once, training paused | `job.py:668-679` (the record is kept and never read again); the trainer has exited at its stage (`until`) | yes |
| Calibration after 30 minutes: under 141,000 a second, over 110 GB resident, a checkpoint over 300 s stop it | `job.py:524-535`, `:541-570`; `route-l.json` `calibration` | yes (M2) |
| M2: L2048 against R+, 60,000 a table, table i on 1,302,961 + i; no decision | `s2048.d`; `read.py:563-564` | yes |
| M4 (a): d(4,096) on A0's decks; g0 = d(4,096) - d(2,048), paired | `s4096.d`; `read.py:427`, `:311-321` (deck by deck) | yes |
| M4 (b): L4096 against Mark 3's 4,096M with R+'s read, 120,000 a table on 1,302,961 + i | `s4096.x` | yes |
| M4 (c): fcpa6 20,000 deals on 1,302,968 and wide-T 6,000 on 1,302,969 against L4096; De against R+ paired by deal with A0's rows | `s4096.f`, `.w`, `.fr`, `.wr` (`reuse` of A0's `r`); `read.py:428-430`, `:324-337` | yes (S1, S5) |
| Continue iff x4 - 2.5 SE > -2.0, De + 1.96 SE < 10 and 20, 0.53 g0 >= 0.025 x $13.0 | `read.py:434-446`; `rules` | yes (S3) |
| Otherwise stop: L4096 kept, no BR6; x4 "ahead" iff x4 >= 2.5 SE | `read.py:446-450`; `job.py:790-794` | yes |
| D1 to D3: d(s) against R+ on A0's decks, g_k paired; De(s) - De(s/2) + 1.96 SE < Te, deal by deal | `read.py:453-466` | yes (M6) |
| Continue iff 0.53 g_k >= 0.025 x C_next ($24.8, $48.6) | `read.py:472-476`; `next_cost` | yes (M5) |
| Else stop: s if g_k > 0 and its exploiters hold, else s/2; 32,768M the last | `read.py:479-484`; `s32768` rule `last` | yes |
| The waiver keeps g_k > 0 and the exploiters | `read.py:469-471`; at M4 too (`:438-440`) | yes (M7) |
| BR6 on the result: training 1,302,979, valuation 1,302,980 + seat | `job.py:682-728`; `route-l.json` `br6` | yes (M8) |
| Final reading: y on 1,302,922 + i, y' on 1,302,929 + i, fcpa6 936, wide-T 937, arena 938; F the base candidate iff y and y' >= 2.5 SE and both exploiters hold | `make_config.py:251-271`; `read.py:527-548` | yes |
| Stops: the cap; a sha256 or size mismatch refuses before any hand; unreplayable hands reported | tools/cloud; `job.py:284-354`; `read.py:575-576` | yes |
| A reading that fails is played again from its start | `job.py:652-666` ends the run instead | no (S7) |
| A0 (section 6): d4, d4', d2; exploiters against 4,096M, 2,048M and R+; the arena; the reading order and "not shown stronger" | `a0.json`; `read.py:487-524` | yes |

## Checked and found sound

- **Sources.** All five launch configs match this branch's engine digest and Python files
  (`python3 -m tools.s1b_bp2.job --sources engine`), and `read.py`'s sha256 is
  `f84b88be...14d10d6`, as `LAUNCH.md` step 1 says.
- **Training spec.** Mark 3's (`docs/research/runs/phase8/trainer.json`) with `limp: merged`,
  `dense: {}`, no `pruning` (absent means off: `engine/crates/blueprint/src/spec.rs:194`) and
  seed 1,302,921. Stage files are `route-l-*.bps`, clear of Mark 3's `strategy-*.bps` in the
  same folder (the engine's `stage_prefix`, tested); a stage file already on the disk is kept on
  a resume from an older checkpoint.
- **Seeds.** Every seed in the five configs and in `free_check/plan.json` is inside its range in
  `docs/research/seeds.json` (`s1b-blueprint2`, `s1b-blueprint2-route-l`), and none serves two
  purposes beyond the planned pairing by deck.
- **Held-out tables.** None in any config, and the tests pin it
  (`tools/s1b_bp2/tests/test_s1b_bp2.py:130-131`); the free check plays none.
- **Shard counts.** A0 2,460; Route L 700 at 2,048M, 2,200 at 4,096M, 800 after: as `LAUNCH.md`
  says.
- **Cap and clean-up.** $180 at $2.3621 an hour buys 76.2 hours against the slow case's 63.5.
  The time limit and a preemption delete the machine and its disk (`TERMINATION_ACTION=DELETE`,
  `--boot-disk-auto-delete`); at any final state the supervisor deletes its own machine and
  powers off if it can't; `recover` deletes a finished run's machine. Each has a test. Nothing
  raises `BUDGET_USD`.
- **Calibration's memory bar.** The free check's Vlm logs show resident memory about 1.10 times
  the dense table, and a checkpoint save that streams (the peak about 6% over resident). So about
  90 to 101 GB here against the 110 GB bar.
- **Memory and disk in the readings.** Every reader maps the strategy files (`compare.py`
  `map=1`, lbr6's `Load::Map`, `table-match --map on`), so 64 shards share one copy. The 500 GB
  disk holds a checkpoint and its temporary copy, six stage files and Mark 3's two (about
  290 GB).
- **The safeguards.** 1: trade-offs t1 to t12 with bb/100, the three over 2 bb/100 sent to the
  owner (t1, t2, t4). 2: the free check covers the tables, fcpa6, the arena, BR6, the off-tree
  share, search on the merged base and coverage, with off-menu sizes from the crossover's
  wide-T; it has still to run. 3: the coverage table matches the configs' conditions. 4: this
  review.
- **Strategy storage rule.** Not triggered: the dense full average passed its conditions
  earlier, and `stage_prefix` changes a file name only.
- **The repository.** No project, bucket or account name in the diff; no em dash.

## Tests run here ($0, at 153863b)

- `python3 -m pytest tools/s1b_bp2/tests tools/cloud/tests`: 225 passed (62 and 163).
- `python3 -m pytest tools/s1b_r0s/tests tools/s1b_b/tests tools/s1b_launch/tests
  app/tests/test_agent_seat.py` (the job's base classes, the previous launch's reader, the
  changed app test): 206 passed, none skipped.
- `cargo test --release --locked -p blueprint -p search` (the trainer's `stage_prefix`, the leaf
  walk, `merged_graph.rs`): 422 passed, 0 failed, in 65 test binaries; 26 ignored (the
  `#[ignore]` slow tests, which `rust-slow.yml` runs and this review did not).

## What the answer needs

For each S item, in `LAUNCH.md` as the plan says: fixed (with its commit), or accepted with the
reason. S1 and S2 before the reader's sha256 and the configs are final; S3 is the owner's.
