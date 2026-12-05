# (b)'s judged runs on a rented machine (plan)

4 Dec 2026, the S4/S5 worker for Manager Fred. The manager moved the judged runs of S1b.0 (b) on
lab_n (`../PREREG_N.md`) off the worker's container at 05:07 UTC, with Kevin's approval of about
$5. Launch brief for Kevin's Mac: `LAUNCH.md`. **The first launch refused at the equivalence,
by the machine's Python (see "The first launch"). The second passed it and was stopped for lack
of memory 12 minutes into the shards (see "Memory"). LAUNCH.md is the third's, on
c4a-highmem-64, which waits on Kevin's yes to the experiment's total.** Decided (the manager, 05:10
UTC): cap (b), $5 and 3 hours, enforced by the tool; the equivalence step first; the files
through GitHub, checked by sha256 on the Mac and deleted once the run is merged (a
branch, not a release: Kevin, about 13:35 UTC; see "The files").

## Objective

Finish E (LBR6-wide-T against R and against S), A (the arena) and T (the seven tuning tables)
sooner than the container can. At the registered pilot's rates the container needs about two
and a half days for them. Nothing about the runs changes: the same build (4add526), files,
agents, seeds, sizes and shard layout as `PREREG_N.md`. The machine runs the shards the
container hadn't run, and `tools/shards.py` merges both sets into each condition as if one
machine had run them. Shards are whole units with their own first deal or hand, so a shard's
result doesn't depend on where it ran, or on how many threads it had (PR #57's tests).

## Method

The job `tools/s1b_b/job.py` (its docstring has every step) on a tools/cloud machine
(`cloud-s1b-b.env.example`): one c4a-highcpu-64, Spot, 64 of the project's 72 vCPUs.

| | |
| --- | --- |
| Build | 4add526. tools/cloud builds `search` from the Mac's `engine/`, and the job builds the bindings from the same source. The job refuses (exit 2) unless that source is 4add526's (a digest of every file, walked as tools/cloud's bundle walks them: 377 files) and the 88 Python files the comparison can import are 4add526's (`app/`, `tools/compare.py`, `hidden.py`, `luck.py`, `simulate.py`; sha256 each). main hasn't changed any of them since 4add526 |
| Files | `lab_n.bps` (320,796,945 bytes, sha256 `f9d4ea25...f3dc97b`), `lab_n.bps.leaf` (294,751,206 bytes, `3948899e...a584675d`), the k10 tables (`flop.abs`, `turn.abs`, `river.abs`). Checked by size and sha256 on the machine. The tables are also linked at `/root/abstraction/k10`, where the file's header names them |
| Agents | PREREG_N.md's, as the container's driver names them: R, RL, RT and S with `read=never-all-in+near-all-in` |
| Shards | the container's layout: E against R 2 of 6,000 deals; E against S 100 of 120; A 20 of 405; T 20 of 540 hands a table. Seeds 1,301,536 (E), 1,301,537 (A), 1,301,526 + the table's place (T). Each shard on one thread, 62 at once, the longest first (E against S, then A, T and E against R) |
| What runs there | the 252 shards of `job.json`'s `run` list: E against S from es-008 (92), all of A (20) and all of T (140). The container keeps the other ten (see "The split") |
| Results | each shard's files as the container writes them (`.json`, and `.csv`, `.rows` or the comparison's lines), its log, and `s1b-b-<shard>.done.json` with the command, seconds, CPU and sha256s |

### The equivalence check, first

Kevin asked for a dry run that checks one short real shard to every digit. It is the first thing
the job does, before any judged result counts. Four pieces run with the same commands, seeds and
thread counts they had in the container:

| Piece | Command | Reference (the container) |
| --- | --- | --- |
| tags | `compare.py S 120 --base R --tables tags --seed 1301544 --jobs 1` | the registered pilot's command in the container under Python 3.11, the machine's: `py311/table-tags.json` and its two lines (it was the pilot's own 3.13 run until the first launch) |
| arena | `table-match` RT against S, 50 deals, seed 1,301,545, 4 threads | `pilot_n/near_all_in/arena.json` |
| lbr6 | LBR6-wide-T against S, 20 deals, seed 1,301,539, 4 threads | `pilot_n/near_all_in/lbr6.json` |
| er-00 | the judged shard er-00 (E against R, deals 0 to 5,999), 4 threads | the container's `er-00.json` and its deal rows |

Each piece's digest covers every value of its files. The exceptions are clock and memory fields
(the regex of #196's `eqcheck.py`), the comparison's output path, and LBR6's two float sums by
bet size (`stats.by_size`'s `value` and `over_fcpa`, a diagnostic: its threads add to them in
the order they finish, so they change in the last bit from one run to the next on the same
machine; see "Dry run"). Their counts are compared, and so are the deal rows. The digests are in
`job.json`, so the judged shard's values aren't in the repo before its condition is merged.
Any difference stops the run: exit 2, no shard kept, every later start refuses at once. The
pieces' files are kept as artifacts (`s1b-b-eq-*`), so a difference can be read value by value
here with `eqcheck.py`. While the pieces run (about 15 minutes on 13 cores), the shards start on
the other cores. Their files stay in the scratch folder until the check has passed.

The ARM build has played bit for bit before (an earlier qemu check), and Rust doesn't contract
floating-point operations unless told to. The check is what makes the merge safe.

### The split with the container

- The container keeps er-00 (done), er-01 and es-000 to es-007: about 10 container core-hours,
  done before the cloud run can end. A watcher writes the driver's `hold` file as soon as es-007
  starts, so no new piece starts there after it. `run` lists every other shard, so no shard runs
  in both places, whenever the launch happens.
- The container's 4 cores then go to the leaf-load pilots (C, then B). If the launch doesn't
  happen, the hold is lifted and the container goes on as before.
- If the cap stops the run, the shards it didn't finish run in the container at $0, as the menu
  run planned (a shard is rerun from its start, so a part-done shard is lost, never kept).
- Once every shard of a condition is done in one place or the other, `tools/shards.py` (4add526)
  merges it, and it is read by `PREREG_N.md`'s rules, as if the container had run it all.

## Cost and cap

The work left, in container core-hours (one of the container's 4 cores, under the full load the
pilots ran at):

| Condition | Shards | Core-hours |
| --- | --- | --- |
| E against S | 92 | about 110 (82 at the first pilot's 26.9 core-s a deal, 141 at the registered pilot's 45.8: PREREG_N.md's 30 container-hours pooled, for 92 shards of 100) |
| T | 140 | 47.6 (PREREG_N.md) |
| A | 20 | 12.0 (PREREG_N.md: 2.99 container-hours) |
| **All** | **252** | **about 170 (142 to 200)** |

One c4a core against one of the container's (an Intel Xeon at 2.3 GHz, 4 vCPUs, 15 GB): never
measured. The plan takes 1.15 (0.9 to 1.5). The equivalence check measures it: the summary
gives each piece's CPU seconds against the container's.

| Phase | Time |
| --- | --- |
| Boot, the Rust build of `search`, the 750 MB of files, treys, then the bindings' build | about 0.3 h |
| The pool: 170 / 1.15 = 148 Axion core-hours on 62 slots, the equivalence's 13 cores for the first 15 minutes, and the tail (the last E against S shards take about an hour each) | about 2.6 h |
| The last uploads | a few minutes |
| **Central** | **about 2.9 h, about $4.4** at $1.5133 an hour (machine $1.4459, IP $0.0025, disk $0.0649) |
| Slow cores (0.9) and the slow pilot's rate | about 4.1 h, about $6.2 |
| Fast cores (1.5) | about 2.0 h, about $3.0 |

The central estimate is close to Kevin's 3 hours, and the high end is over $5. So the worker
sent the estimate to the manager for Kevin rather than splitting the run (05:07 instruction).
That estimate (05:2x UTC: about 3.2 h and $4.85 central, 2.0 to 4.9 h) counted all of E against S
and 48 processes at once. This plan's is a little lower: ten shards stay in the container, and
62 processes run at once.

### The cap (decided)

**$5 or 3 hours of the machine at the launch's Spot price, whichever is less.** tools/cloud
enforces it through `BUDGET_USD`: GCE stops the machine once the budget's hours have run
(`--max-run-duration`). LAUNCH.md, step 3, reads the launcher's hourly price from its dry run
and writes `BUDGET_USD = min(5.00, 3 h x price)`: $4.53 at the planned price, 2h59m36s of
running. The shards the cap doesn't reach finish in the container at $0. It isn't a split: each
shard runs once, here or there. At the central estimate (about 2.9 h) the run ends just inside
the cap, and in the slower cases the container finishes the rest.

For the second launch (the manager, 4 Dec, 16:00 UTC) the rule is the same, and the
experiment's total, the refused first launch (about $0.25) included, stays at or under $5: the
second machine's cap is `min(4.75, 3 h x price)`, $4.53 at the planned price.

### The files (decided: a temporary branch, deleted after the merge)

lab_n.bps, its leaf tables and the k10 tables exist only in the worker's container. The manager
first chose a release; the repo is public, so nothing on it can be private, and this session's
token can't create releases (HTTP 403). Kevin chose the branch instead (about 13:35 UTC, through
the manager). The five files are **encrypted** (AES-256-CBC by `openssl enc`, salted), split
into 11 parts under GitHub's 100 MB limit, and pushed to a branch of their own,
`s1b-b-lab-n-files` (one commit with no parent, so it shares nothing with `main`). The key is 64
hexadecimal characters, random, passed to Kevin through the manager and never written to the
repo, GitHub or a file: on the Mac it goes from the clipboard into an environment variable for
one command, which unsets it. LAUNCH.md, step 2, fetches the branch, joins the parts, decrypts
them and checks every file's sha256 (`files.sha256`) before anything is bundled. The job checks
them again on the machine. **The branch is deleted once the run's artifacts are merged in the
container** (the worker does it, and says so in its report). Until then a plain `git clone` of
the repo also fetches it (about 750 MB).

### Risks

- **A Spot preemption** costs a new boot (about 20 minutes, the bindings and the equivalence
  already in the bucket) and every shard then running: up to about an hour of E against S work
  on 62 cores early in the run. One preemption can push the run past cap (b); the container
  finishes what is left.
- **Slower cores than planned** push the run past cap (b) the same way. Under (a) they are
  covered up to 0.9 of the container's speed and the slow pilot's rate together.
- **A difference in the equivalence** stops the run at about $0.5 (boot, builds and 15
  minutes). Then the container goes on with everything, at $0, and the pieces' files are
  compared here value by value.
- **Memory** (found at the second launch): see "Memory". The plan's 1.3 GB a process was
  measured on short runs with 4 threads a process.

## Safeguards

1. **Trade-offs.** None in the measurement: the same runs, seeds and sizes, only on another
   machine. One execution choice: shards on one thread there, four here. Results don't depend
   on the thread count (PR #57's tests), and the equivalence check runs at the container's
   thread counts.
2. **Free checks.**
   - 19 tests of the job on stand-in commands (`tools/s1b_b/tests/`). They cover the config as
     planned, refusals, the digest (it skips clock fields, the output path and LBR6's sums by
     size, and nothing else), and the source walk equal to tools/cloud's bundle. They also
     cover a run end to end with the commands'
     arguments, a difference stopping the run with no shard kept, a shard failing once and
     twice, SIGTERM and the restart, a source refused, and a new machine building nothing again.
   - The job on the real engine in the container (x86) at $0 (see "Dry run"), and
     `tools.cloud launch --dry-run` with placeholder names.
3. **Coverage.** As `PREREG_N.md`: nothing added or dropped.
4. **Independent review.** Not needed: under $10.

## Dry run

4 Dec 2026, in the container, at $0.
- **`tools.cloud launch --dry-run`**, with placeholder names and the real files. The bundle is
  763 MB in build mode: `config/job.json`, `engine-src.tar.gz`, `python-requirements.txt`,
  `run.json`, `supervisor.py` and 209 trainer files under `files/`. Price $1.5133 an hour
  (machine $1.4459, IP $0.0025, disk $0.0649). With LAUNCH.md's step 3 the cap is $4.53, and
  "GCE stops it after 2h59m36s of running".
- **The job on the real engine** (x86, the container's `search` at 4add526, an empty `run`
  list, 13 cores, beside the container's other runs). It checked the sources and files. It
  built the bindings itself (cargo, `PYO3_BUILD_EXTENSION_MODULE`), and the comparison imported
  them. Then it ran the four pieces:
  - tags: the same digest as the registered pilot's (184 s, 118 CPU-s);
  - arena: the same digest as the registered pilot's (400 s, 286 CPU-s);
  - lbr6: the same digest as the registered pilot's (1,131 s, 959 CPU-s);
  - er-00: **differed, and the job stopped (exit 2) as it should.** The deal rows were equal
    byte for byte, and so were 235 of the JSON's 291 compared values, every figure among them.
    The other 56 were the sums of `stats.by_size` (`value`, `over_fcpa`), at most 5.7e-15
    apart (relative). LBR6 adds those under one lock in the order its threads get it
    (`lbr6/src/agent.rs`), so with 4 threads they change in the last bit between two runs of
    the same binary on the same machine, as here. The job now leaves those two sums out of the
    digest and compares their counts (`ORDER` in `job.py`, and its test). With that rule all
    four pieces match their references to every digit (tags and arena unchanged; lbr6 173
    values, er-00 185 values and the deal rows). `job.json` has the two new digests. lbr6's
    pilot run had matched by chance: 20 deals give few sums.
  - **The manager accepted this rule** (08:34 UTC): only `stats.by_size`'s `value` and
    `over_fcpa` are left out, and their counts stay in. The difference is the order of a sum,
    at 6e-15 relative, and every figure and deal row matches. Adding those sums in a fixed order
    in the engine is a later small PR, noted in the lbr6 README's to-do once this run has
    launched (any change under `engine/` before then makes the job refuse the source).

## The first launch (4 Dec 2026): refused at tags, by the machine's Python

- **What happened.**
  - Kevin launched at about 15:19 UTC: bundle 5bf424f51f1ebf13, 211 trainer files, main at
    5c762a65, one c4a-highcpu-64 on debian-12-arm64. The five files' sha256s were OK on the
    Mac.
  - About 8 minutes into the job, the tags piece ended (exit 0, 189 s, 127 CPU-s) with the
    digest 6bd9803c..., not the planned 6ddfb92d.... The job refused (exit 2) with no shard
    kept, as it should, and Kevin stopped the machine. Cost: about $0.21 to $0.25.
  - The refusal's detail was empty: it quotes the piece's stderr, which is empty when a piece
    exits 0 and only its digest differs. The values are in `s1b-b-equivalence.json` and the
    kept `s1b-b-eq-tags.*` files.
- **The cause is the machine's Python, not Arm.** tools/cloud makes the job's venv from the
  image's own `python3`, which is 3.11 on debian-12-arm64. The container ran 3.13. Since 3.12,
  Python's `sum()` of floats is compensated (Neumaier), so a mean of floats can differ in its
  last bit. The worker's checks, in the container (x86), at $0:
  - Under Python 3.11 (with the same bindings, compare.py and treys 0.1.8), the tags piece gives
    6bd9803c..., the machine's digest bit for bit. Under 3.13 it gives the planned one.
  - The two differ in one value of 2,076: `tables.tags.resampled[119]`, 40.721776776776764
    under 3.13 and 40.72177677677677 under 3.11. compare.py's two lines are the same. So on
    Arm the Rust engine played every hand and every replay as it does on x86.
  - With glibc's FMA paths turned off (`GLIBC_TUNABLES`), the digest stays the planned one.
    That rules out the one place libm could have mattered here, in `pow`.
  - All seven tuning tables under 3.11 (the registered pilot's 120 hands each, seed 1,301,544;
    `py311/`) against the pilot's 3.13 runs: every table's lines are the same, and so is the
    play. 55 values of 14,542 differ, by at most 2.8e-14 bb: per-hand results and means added
    in another order (none at nits).
- **The decision** (the manager, 16:00 UTC): option (a) of three (the others: a Debian 13 image
  with Python 3.13, or no relaunch and every shard in the container).
  - tags' reference is the registered pilot's command in the container under Python 3.11, the
    machine's (`py311/table-tags.json` and `.out`; `job.json` names the Python). The check still
    asks for every digit. A test checks that the reference files give the planned digest.
  - **T's shards run on the machine's Python 3.11.** Against 3.13, a per-hand result or a mean
    can differ in its last bit: on the seven tuning tables, 55 values of 14,542, at most
    2.8e-14 bb, and the play is the same. No reading can change by that.
  - The run is renamed `s1b-b-lab-n-2`: the refused run refuses every later start by design.
    Its bucket folder stays as it is. Its machine and disk are deleted before the relaunch
    (LAUNCH.md, step 0); the disk costs about $0.065 an hour while it exists.
  - The cap: see "The cap".

## The second launch (4 Dec 2026)

- Both attempts ran from a detached checkout of 06f1a3e (#204's merge). #203 changed
  `engine/` on main after it, so main fails LAUNCH.md's step 1, which is now written for
  06f1a3e.
- The first machine's final cost was $0.24. Its machine and disk were deleted before the
  launch; its bucket folder stays as it is.
- **The attempt at about 16:55 UTC never finished**: its upload stopped at 17:02 UTC after the
  k10 files (the Mac likely slept). No machine was made, $0.
- **Kevin launched again at about 21:45 UTC, under `caffeinate`**: bundle f0415fc7432aaab9, 211
  trainer files, the machine made in us-central1-a, cap $4.53, "GCE stops it after 2h59m36s".
- **The equivalence passed**: all four pieces the same to the digit (`"equivalent": true`). Its
  speed ratios (the summary's `speed`): arena 1.156, er-00 1.410, lbr6 1.068, tags 0.912.
- **Stopped for memory.** About 12 minutes into the pool (62 E against S shards at once),
  `watch` read 111.6 of 134.8 GB used. The manager had Kevin `stop` the machine before the
  kernel killed shards. No shard had finished. Cost about $2.60; the experiment's total about
  $2.85 (the manager, 23:25 UTC). Why: "Memory", below.

## Memory (4 Dec 2026): why 62 shards don't fit 128 GB

The plan took 1.3 GB a process (`job.json`, "memory"; `TRAINER_MEMORY_GB` 90) from the
container's runs. Two things it missed, both measured in the container at $0
(`docs/research/runs/phase8b/leaf_load/memprobe/` for the first, the worker's scratch logs for
the second):

- **search6's caches grow with a shard's length.** Each keeps its last 1,024 entries for the
  process's life. Its multiway rounds, about 5 to 7 MB each, are the big ones (the search crate's
  README, "To do"). An E against S shard plays 30 to 74 multiway pots (es-000 to es-007 in the
  container), about 4 entries each.
- **Every process has a rayon pool of 64 threads on this machine**, against 4 in the container:
  `search lbr6` and `table-match` don't size it, so its two-player flop solves use one thread a
  core. glibc's per-thread memory arenas then hold more. On es-008's command (one deal thread),
  after 12 CPU-minutes: 1.36 GB with a pool of 1 thread, 2.07 GB with 64, 1.45 GB with 64 and
  `MALLOC_ARENA_MAX=2`. The 2.07 GB matches the machine's reading: 111.6 GB over 62 processes
  is 1.8 GB each.

Each shard's peak on this machine, from those runs (with 64 threads; the first two runs went
about a third of a shard, the last two-thirds):

| Shards | At 12 to 15 CPU-minutes | Projected peak |
| --- | --- | --- |
| E against S (120 deals) | 2.07 GB | about 3.0 to 4.0 GB |
| A (405 deals) | 2.63 GB | about 3.5 to 4.5 GB |
| T (540 hands) | 2.41 GB | about 2.6 to 2.8 GB |

62 at once: about 190 to 250 GB (the shares below are of the memory Linux reports, 134.8 GB on
c4a-highcpu-64). The first wave is 62 E against S shards; later the last 30 of them run with A
and T, up to about 240 GB. Against 15% headroom:

| Machine (64 vCPUs) | Memory | Peak share | |
| --- | --- | --- | --- |
| c4a-highcpu-64 | 128 GB | 140 to 185% | no |
| c4a-standard-64 | 256 GB | 70 to 93% | only with 50 shards at once (`TRAINER_ARGS=--cores 50`): about 80% at the high end, and about 25% more hours |
| c4a-highmem-64 | 512 GB | 35 to 46% | yes, 62 at once |

Setting the pool to one thread a shard (`RAYON_NUM_THREADS=1`, or `MALLOC_ARENA_MAX=2`) would
take about 0.7 GB off each, but it needs a change to `tools/s1b_b/job.py` and a launch commit
built for it. Not done: the third launch changes settings only.

## The third launch (planned: waits on Kevin's yes to the total)

- **Run `s1b-b-lab-n-3`, c4a-highmem-64, Spot, 62 shards at once**, from the same checkout
  (06f1a3e, whose `engine/` is 4add526's). Only the settings change: the run's name, the machine,
  `TRAINER_MEMORY_GB` 256, the prices and the cap (`cloud-s1b-b.env.example`). The equivalence
  runs again (a new run starts clean), about 15 to 20 minutes.
- **Price: an estimate until Kevin reads today's.** Google's pages give C4A's prices only in a
  browser. From c4a-highcpu-64's of 27 Nov ($1.445888 Spot, $2.42432 on demand), with a vCPU at
  7.5 to 9 times a GB of memory (Google's usual split for its C series), c4a-highmem-64's 384 GB
  more cost about $0.81 to $0.91 an hour at Spot: **about $2.26 an hour (2.24 to 2.36)**, $2.33
  with the IP and the disk. c4a-standard-64: about $1.72, $1.78 with them.
- **The cap: 3 hours at the launch's price**, about $6.98 at the estimate ("price $2.3274/h ...
  cap $6.98 buys about 3.0 h", the launcher's dry run with placeholder names in the container).
  The central estimate stays about 2.9 hours, about $6.75. **The experiment's total: about $2.85
  so far plus at most the cap, about $9.83.** That is over the $5 small-run rule: Kevin decides.
- **New risk: the cores may be oversubscribed.** 62 processes with 64 rayon threads each share
  64 cores in their flop solves. The equivalence's pieces ran with 13 cores busy, so its speed
  ratios don't show it. If the shards run slower, the cap stops the machine and the container
  finishes the rest at $0, as before.
- **The cheaper alternative**: c4a-standard-64 with 50 shards at once, cap 3 hours, about $5.35.
  Total about $8.20, but at 50 shards the run needs about 3.5 hours: the cap stops it with about
  80% of the shards done, and the container runs the rest (about a day at $0).
- **Why not `resume` the second run.** The job would skip its passed equivalence and reuse its
  bindings (both are in the bucket; `tools/s1b_b/job.py`, `bindings` and `work`). But its budget
  has about $1.93 left: at most about 1.3 hours of the machine, about 1 hour of shards after the
  boot. An E against S shard takes about 1.2 hours, and the pool starts with them, so few or
  none would finish. The same 128 GB would also stop it again within the hour. LAUNCH.md never
  resumes after the cap; a resume after an operator stop isn't written down, and isn't
  proposed.

## Files

- `job.json`: the config (the job refuses another on a running run).
- `cloud-s1b-b.env.example`: the tools/cloud settings.
- `LAUNCH.md`: the brief for a Claude Code session on Kevin's Mac.
- `tools/s1b_b/job.py`, `tools/s1b_b/tests/`: the job, its tests and its stand-in commands.
- Results, once run: the `s1b-b-*` artifacts, downloaded on the Mac and merged here.
