# (b) at full scale: search on R0-P, measured at the seven training tables

8 Dec 2026, a worker for Manager Fred. ROADMAP section 13's "(b) Search on R0" row. bb/100
throughout, ± one standard error. Pre-registered before any hand: the statistic, its reading,
its reader (`tools/s1b_r0s/read.py`) and the sizing rule below are fixed. The pilot is a small
paid run under Kevin's rule of 3 Dec ($5 or less, within 3 hours); the judged run's cap goes to
Kevin after the pilot. Revised the same day after the independent review (`REVIEW.md`); the
answers to it are at the end. Amendment 1 (9 Dec, before any launch) moved the seeds.

## Why

S1b.0's projection against B0 starts from R0-P (Mark 3 + N), which loses to B0 by **18.3 ± 2.5**
at the seven training tables (`../mac_r0p/RESULT.md`). The bar is about **+1.5**, so a candidate
must add about 19.8. (b)'s searcher S gains **+13.44 ± 2.14** at lab scale (`../b_lab/results_n/`,
S minus R on the 64M lab file, 10,800 hands a table). The decision note (`../S1B0_DECISION.md`)
projects that gain with an assumed transfer factor of 0.5 (about -9.8 with everything else at its
most; -1.7 at a factor of 1.0). This run replaces the assumption with a measurement: S on Mark 3
itself, at the same tables, the same way the lab measured it.

## What is played

Mark 3 is `strategy-1024000000.bps` (5,881,958,696 bytes, sha256 `0b20bc0b...75817445`,
`../../roadmap/r0_minus_p.json`), with Phase 6's k200 tables.

| Arm | Name (`tools/compare.py`; F is Mark 3, T the k200 tables) |
| --- | --- |
| **R+** | `blueprint:F?tables=T&read=never-all-in+near-all-in&map=1`: R0-P with `near-all-in`, as Amendment 3 has every agent built from now read (`../AMENDMENT_NEAR_ALL_IN.md`). It is the lab's R on Mark 3. At the training tables the rule fired on 9 of 13,603 bot raises |
| **S** | `search6:F?tables=T&read=never-all-in+near-all-in&iters=400/300/1000&min=32&multi=average&miters=6976/33984/4096&mmin=4096&leaf=F.leaf&map=1`: the lab's S (`../b_lab/PREREG_N.md`) letter for letter, with Mark 3, its leaf tables and k200 in the lab file's place |
| **S_pf** | S with `&preflop=two` (`../b_lab/PREREG_PF.md`), needing `F.pfleaf` |
| B0 | compare.py's base `{}` |

Mark 3's leaf tables: `search leaf --lanes 16` (both players choose, as S plays), one table per
two-player turn-start node: 45,999 nodes, 200 x 200 cells, **117.8 GB** in f32
(`../../phase8b/leaf_starts/RESULTS.md`). Memory-mapped, not loaded. The pfleaf (1,701 flop
starts, 169 x 169 cells, 7 lanes, 1.36 GB) is the lab's size: its cells are starting hands, not
buckets.

## The statistic (fixed)

At each of the seven training tables (`TUNING_TABLES`, never the held-out ones), on one fresh seed
a table, the same N_T hands:

1. **G = S minus R+**: `compare.py S N_T --base R+`, duplicate deals, the "replayed 6 times"
   figure, pooled over the seven tables with each deck of each table one unit (compare.py's ALL
   line; `tools/shards.py tables` gives the same). This is exactly the lab's x_T, on Mark 3.
2. **R+ minus B0**: `compare.py R+ N_T` on the same seeds and hands.
3. **H = S minus B0**: for each deck, its "replayed 6 times" value in (2) plus its value in (1),
   pooled the same way (each deck of each table one unit; the SE from the per-deck sums, so the
   two runs' correlation is counted). Both terms are unbiased for their difference on that deck,
   so the sum is unbiased for S minus B0. One searching run gives both G and H.
4. **P = S_pf minus R+** on the same seeds and hands, if Kevin's cap takes it (The cap, below);
   reported beside G.
5. **Reported with P, deciding nothing**: H_pf = S_pf minus B0 (per deck, (2) plus P's value), so
   the figure exists if Kevin picks S_pf for S1b; and S_pf minus S (per deck, P's value minus
   G's), paired on Mark 3, the question the lab's option B was to answer.

**The transfer factor** f = G / 13.44, with a 95% interval by Fieller's method from SE_G and the
lab's 2.14 (independent runs). S_pf's own, reported: P against its lab figure, +13.2 ± 2.2.

**The reader**: `tools/s1b_r0s/read.py` computes all of the above from the downloaded shards:
the figures per table and pooled, f with its interval, the reading, the check and the pattern
below, and which shards it read. It is tested (`tools/s1b_r0s/tests/test_read.py`: its figures
equal compare.py's summary, H pairs the decks, the prefix rule, a shard of another run refused)
and agrees with `tools/shards.py tables` on the dry run's shards. Frozen for the judged run: its
sha256 at the launch commit is recorded under "Before the launch", and the judged report gives
the sha256 of the file it ran.

## The reading (fixed; read once, no repeat)

- **The measured gain enters the projection as it is.** Kevin's rule of 7 Dec (`../b_lab/pf/NEXT.md`)
  takes a transfer factor of 1.0 for what is measured on Mark 3 itself, so (b)'s projected result
  against B0 becomes H, and S's gain is G. f is reported beside them.
- **Against the bar** (+1.5 at the training tables):
  - **Closes the gap**: H ≥ +1.5.
  - **Falls short**: H + 1.96 SE_H < +1.5.
  - **Can't tell**: anything else.
- **Reported, deciding nothing**: f and its interval; G, H and R+ minus B0 at each table; P, H_pf,
  S_pf minus S and P's factor; the hands that differ; the searcher's counts (solves, fallbacks,
  off-tree); the decision speed (below).
- **A check, reported beside H**: R+ minus B0 against R0-P's -18.3 ± 2.5 from Kevin's Mac (other
  decks, so independent; they differ only by `near-all-in`). **H stays the reading whatever the
  check gives**: S and B0 are compared here on the same decks, the Mac's figure on other decks. If
  |z| > 3, the report gives the check with a diagnosis (the per-table figures beside the Mac's,
  and `near-all-in`'s firings), and it goes to the manager with the result; it changes nothing in
  the reading.
- **A pattern, not a gate**: a table where G + 2.5 SE_t < 0 goes to Kevin with the result.
- **What f is not**: a factor for the other candidates' lab gains. Whether to use it in place of
  0.5 for (a), (c) or (d) is Kevin's call. Raised here once: (b) is the only candidate whose gain
  is a play-time component, so its factor may not carry to a retraining.
- Nothing is promoted, adopted or tuned on this run.

## Sizes (fixed rule, applied to the pilot's figures)

- **N_T**: the same at each table, a multiple of 600, at least 3,000 and at most 12,000: the
  smallest whose projected **SE_H** is at most **3.0**, from the pilot's per-deck sd of H (the
  pilot plays b and t on the same decks, so it measures H's spread directly); 12,000 if none.
  **Amendment 2 (10 Dec) replaces this rule for the judged run: 30,000 hands a table, sized for
  a clear answer.**
  - Why SE_H: the reading decides on H, whose SE includes R+ minus B0's own spread.
  - Why 3.0: a 95% interval of about ± 5.9, inside the 5 to 10 bb/100 a 19.8 gap needs.
  - At the lab's spreads (588 a hand for G, 2.14 x sqrt(75,600); 512 for R0-P minus B0 on the
    Mac, 2.5 x sqrt(42,000)), N_T is 5,400 if the two terms' correlation is -0.5, **10,200** if
    it is 0 and 12,000 (SE_H 3.29) if it is +0.5. `judged.json` holds 10,200 until [P] sets it.
  - **The outcome odds go to Kevin with the cap**, from the reader (`--pilot`): each reading's
    probability if f = 0.5 (H about -11.6) and if f = 1.0 (H about -4.9), at N_T and at 12,000,
    each with its cost, so he buys the precision knowingly. At SE_H 3.0 they are:

    | True f | Closes the gap | Can't tell | Falls short |
    | --- | --- | --- | --- |
    | 0.5 | 0% | 1% | 99% |
    | 1.0 | 2% | 42% | 56% |

    At 12,000 hands with no correlation (SE_H 2.69), f = 1.0 gives 1%, 33% and 66%. So the run
    settles the question clearly if the transfer is poor; if it is good, "can't tell" stays
    likely at any size the rule allows.
- **The leaf tables**: 16M deals (Phase 7's count, and Phase 8b's plan for Mark 3), seed 1,301,831.
- **The pfleaf**: 20,000 flop deals, as the lab's, seed 1,301,832.
- **The decision speed**: `search table-latency` on S, record then run, one thread, guard 60 s:
  300 deals, as the lab's, seed 1,301,840. It runs beside the shards, so on a loaded machine
  (63 other processes), unlike the lab's run on the container alone; the report says so. Speed
  is reported, never a gate.
- **The judged memory reservation**: `memory.shard_gb` for t, p and speed [P] is the pilot's
  largest private peak among its S and S_pf shards and the speed run, times 1.25, rounded up to
  half a GB (the gate, "The pilot"). The searching slots follow: the machine's memory less 10 GB
  and the 174 GB reserve, over shard_gb, at most 64.
- **The judged cost** is projected from the pilot's measured rates by the reader (`--pilot`):
  - the leaf's CPU times 64 (16M deals over 250,000), over 64 cores, plus the pilot's writing
    time, plus the sha256 of the kept files; an upper bound, since each part's fixed work is
    scaled with the deals too (it may overstate the build by tens of percent; named in the
    report, not corrected);
  - each arm's core-seconds a hand at each table, times N_T, over the slots the gate allows at
    85% packing;
  - the pfleaf's time, the warm step's, the boot and the bindings, as the pilot's;
  - the speed run's seconds a deal (fewer deals only if it would outlast the shards);
  - the machine's price.
- **To the manager before any judged hand**, as written for the lab's pilot (`PREREG_N.md`):
  - an illegal action;
  - a fallback share over 1%;
  - a table where S loses to R+ by more than 3 SE at the pilot's size;
  - a shard that failed twice;
  - a private peak that would leave fewer than 32 searching slots in the judged run (shard_gb
    over about 11.4 GB, a peak over about 9.1 GB);
  - an S or S_pf shard with more than 5,000 major page faults (after the warm step the mapped
    files should be in the page cache, so a count like that means the run timed disk reads);
  - a projected judged cost over $20 (central) for S alone.

## Where it runs, and why not at $0

A rented machine, through the existing tools/cloud pipeline (Kevin launches from his Mac). This
is a technical limitation, not a rule: there is no $0 route for S as defined.
- **Disk and memory**:
  - S needs the 16-lane leaf tables, 117.8 GB on disk.
  - A container has about 60 GB of disk and 15 GB of memory; Kevin's Mac 8 GB of memory and
    about 12 GB free.
  - f16 halves them only once loaded. The 7-lane file (51.5 GB) belongs to the opponent-alone
    searcher B, which isn't S (its no-worse check stopped, `../../phase8b/leaf_load/`).
- **The file**: Mark 3 is only in Kevin's bucket and on his Mac.
- **Time**: the build alone at 16M deals is about 137 to 450 core-hours, 1.4 to 4.7
  container-days, before any table.

The machine: c4a-highmem-64 (512 GB). Every shard maps the leaf tables and Mark 3, so they stay
in the page cache once, shared, beside the shards; the job's memory gate ("The pilot") keeps the
room for them. The lab's largest shard peaked at 8.35 GB; a 256 GB machine would leave the cache
too little. Mark 3 comes from the `six-lean-1` run's artifacts in the bucket (REUSE_ARTIFACTS,
as BR6 on Mark 3 did): nothing leaves the region. The k200 tables come from the Mac.

## The pilot (a small paid run: Kevin's rule of 3 Dec)

**Objective**: measure the judged run's cost instead of guessing it, and check that S on Mark 3
plays without a systematic problem before money goes into the judged run.

**Method**: one tools/cloud job (`tools/s1b_r0s/job.py`, config `pilot.json`, settings
`cloud-s1b-r0s.env.example`, launch brief `LAUNCH.md`):
1. Mark 3's sha256, the k200 tables' sizes, the engine source and the comparison's Python files
   against the launch commit's.
2. The bindings, built on the machine.
3. Mark 3's leaf tables at **250,000 deals** (seed 1,301,821): the full 117.8 GB file, every
   node, 1/64 of the judged deals. The build's lines give its speed a part, and the judged build
   is projected from it (Sizes).
4. The pfleaf at 20,000 deals (seed 1,301,822).
5. The warm step: Mark 3, the leaf tables and the pfleaf read once, in order, so the page cache
   holds them before any shard maps them (its bytes and seconds recorded).
6. At the seven training tables, 1,200 hands a table (seeds 1,301,823 + i):
   - b, R+ against B0, in shards of 600, first;
   - t, S against R+, in shards of 120 (20 decks), every t shard before any p shard;
   - p, S_pf against R+, in shards of 120.
7. 12 deals of the latency harness on S (seed 1,301,830), beside the shards.

**Memory.** The job records each command's CPU, clock, peak resident memory, private peak (read
from `/proc/<pid>/smaps_rollup`, since the mapped files are shared) and major page faults
(`ru_majflt`), in its done file and the summary. It starts a shard only if

> MemAvailable - (each running shard's expected peak - its private memory now) - the new shard's
> expected peak ≥ 174 GB,

where a kind's expected peak is the larger of its `memory.shard_gb` (pilot: 2 GB for b, 8 GB for
t, p and the speed run, the lab's peaks at stations) and 1.25 times the largest private peak seen
so far for that kind; it never falls. The kernel counts the page cache as available, so the 174
GB is the mapped files (the leaf tables 117.8 GB, Mark 3 5.9, the pfleaf 1.4, the k200 tables 0.1)
plus 48 GB. A shard's growth is reserved when it starts, so the shards together can't take the
memory the mapped files need, however many start at once. On 512 GB that allows about 45
searching shards at the 8 GB prior, fewer if a shard grows past 6.4 GB. A shard that grows past
its reservation is not stopped; its kind's expectation rises for the next starts, and the major
faults show it (a stop above).

**Zones.** The pilot keeps four zones: a recreate in another zone loses the leaf's parts, but the
pilot's build is 0.15 to 0.30 hours, inside the cap's margin, and the done shards come back from
the bucket. The judged run uses one zone ("The judged run").

**Its figures are never pooled and never read as a result.** The leaf tables at 250,000 deals
are noisier than the judged ones, so the pilot's S plays a little differently; it serves for
cost, memory, the per-deck spreads of G and H, and the stops above. The leaf file isn't uploaded
(it stays on the machine's disk and goes with it). The reader with `--pilot` gives the [P] values.

**Cost**: c4a-highmem-64 Spot at Kevin's $2.2508 of 5 Dec, $2.342 an hour with the IP and the
320 GB disk.

| Part | Hours |
| --- | --- |
| Boot, the Rust build of `search`, Mark 3 from the bucket, the k200 tables, the wheel (15 to 25 minutes on earlier runs) | 0.25 to 0.42 |
| The bindings and Mark 3's sha256 | 0.08 |
| The leaf tables: 45,999 x 250,000 walks at 0.67 to 2.2 core-microseconds (the lab's rate at k10 to Phase 7's at k200, an Axion core as 1.15 of the container's threads), plus writing the parts and the file and putting them together (about 350 GB at 1,000 MB/s) | 0.15 to 0.30 |
| The pfleaf, and the warm step (125 GB, mostly in the cache already) | 0.02 to 0.09 |
| The tables: 16,800 searching hands at 2.4 to 7.2 core-seconds (the lab's to three times it) on about 45 slots (the gate) at 85% packing, 8,400 of R+ at about 0.2; the speed run beside them | 0.30 to 0.89 |
| **In all** | **0.8 to 1.8; central about 1.2 h, about $2.80** |

**Cap: $4.80** (`BUDGET_USD`), about 2.05 hours at that price. It stays under $5 so the bill can
differ a little from the supervisor's estimate. At the cap the supervisor stops the job. The done
shards are kept, and the pilot reports what it has, which is enough to cost a table.

**Dry run**: mandatory, since the job is new. Done at $0 in this container before the launch
(`dry_run/README.md`):
- the job's and the reader's tests on stand-in commands;
- the job end to end on the real engine, with a 2M-iteration lab file and k10 in Mark 3's place,
  three times (the first version; `keep`; the memory gate, warm step and order after the
  review), and the reader on its shards;
- the launcher's dry run with placeholder names.

**Spend**: at most $4.80, tracked in `MANAGER.md`'s spend line through the manager. The result and
the actual cost are reported after.

## The judged run (Kevin's cap; reviewed now, the pilot's numbers after)

Written in full before the pilot so the independent review could run beside it (`REVIEW.md`).
**[P]** marks a value the pilot sets by the rule given here, before the launch. Nothing else
changes after the review; if filling a [P] would change anything else, the review sees it again.

Config `judged.json` (the [P] values filled from the pilot on 9 Dec 2026, "The pilot's read"
below; before that a draft with 10,200 hands and 10 GB), with `judged-build.json` for route B's
build run; settings `cloud-s1b-r0s-judged-build.env.example` and
`cloud-s1b-r0s-judged.env.example` (the caps left empty for Kevin).

### What runs

The pilot's job and pipeline, on the same machine type (c4a-highmem-64 Spot, 512 GB, 320 GB
disk), in **one zone**, seeds 1,301,831 to 1,301,840 (1,301,841 to 1,301,845 held; `seeds.json`,
`s1b0-r0-search`):
1. The sources and bindings, as the pilot's.
2. The leaf tables at **16M deals** (seed 1,301,831), and the pfleaf at 20,000 (1,301,832).
   Both are **kept**: their sha256s recorded and hard-linked into the job's folder as
   `r0s-kept-<file>`, so tools/cloud uploads them (119.2 GB) to the run's artifacts, for S1b's
   (b) launch on R0-P to reuse instead of building again (about $5 to $16 saved there). The
   `r0s-kept-` prefix is outside the results' `s1b-r0s-*`, so no download of the results fetches
   them. On a new machine the job uses the copy tools/cloud puts back, its sha256 checked,
   instead of building again.
3. The warm step, as the pilot's.
4. The latency harness on S: **300 deals** (seed 1,301,840), one thread, guard 60 s, beside the
   shards (under load, said in the report). [P]: fewer deals only if the pilot's seconds a deal
   would make it outlast the shards; then the most that fit, reported as a trade-off (none to
   play: decision speed is reported, never a gate).
5. The shards, at each training table on seed 1,301,833 + i, **N_T [P] hands** (Sizes), with
   `memory.shard_gb` [P]:
   - b, R+ against B0, in shards of 600, first;
   - t, S against R+, in shards of 120 (20 decks);
   - p, S_pf against R+, in shards of 120, if Kevin's cap is the one with S_pf (The cap);
   - **every t shard before any p shard**, each in order of shard index across the tables. A stop
     then keeps H at its planned size and loses P first. Within an arm, cheap tables run ahead of
     dear ones (the hands' CPU differs about tenfold between tables), so at a stop the tables
     may be several indices apart; the reader reads a prefix (below).

### Two routes, chosen by cost [P]

- **A, one machine** (the default): everything above on the 512 GB machine.
- **B, the leaf built apart**: the two builds on a c4a-highcpu-64 ($1.54 an hour with its IP and
  a 320 GB disk, against $2.34), as a run of `judged-build.json` (`judged.json` without the
  comparisons and the speed run, written with the [P] values), in one zone too; then the play run
  of `judged.json` on the 512 GB machine with the two kept files and their records reused from
  it, which the job links (their sha256s checked) instead of building. Its settings:
  `REUSE_ARTIFACTS=six-lean-1:strategy-1024000000.bps,<build run>:r0s-kept-*,<build run>:s1b-r0s-leaf.json,<build run>:s1b-r0s-pfleaf.json`
  (never `s1b-r0s-*`, which would bring the build run's `s1b-r0s-job.json`, another config,
  which the job refuses). No code beyond the job's `keep`; the job refuses a reused record of
  another build (deals or seed not the config's). It costs a second boot (about 0.4 hours) and
  the 119 GB back from the bucket with their sha256 (about 6 minutes, the same region).
- Rule: B if its projected saving is over $2, else A (the reader computes both). At 2.1 to 7.0
  build hours the saving is about $0.8 to $4.8, so the pilot's build rate decides. B is the same
  job on the same files, so it changes no play (none of a to g).

### Cost

Projected from the pilot by the reader (the formula fixed now, its rates [P]):
- **Price an hour**: today's Spot price plus the IP and the disk [P, at launch]; $2.342 on
  c4a-highmem-64 at 5 Dec's figure.
- **Fixed**: the boot, the Rust build, Mark 3 from the bucket and the wheel, then the bindings and
  Mark 3's sha256: the pilot's measured times [P] (0.33 to 0.5 hours estimated).
- **The leaf**: the pilot's CPU times 64 over 64 cores, plus its writing time, plus the sha256 of
  the kept files (119 GB, about 2 minutes). An upper bound (Sizes).
- **The pfleaf and the warm step**: the pilot's times [P].
- **The shards**: the sum over the arms in and the tables of N_T x the pilot's core-seconds a hand
  at that table [P] (`by_comparison_table`), over the searching slots the gate allows at
  shard_gb [P] (b at its own 2 GB), at 85% packing.
- **The speed run** runs beside the shards; it adds only what it outlasts them.
- **The upload of the kept tables**: one 117.8 GB object through `gcloud storage cp`, beside the
  shards (it holds the supervisor's upload lock, so shard results wait behind it). Nothing this
  size has gone through the pipeline before: its log line is on the judged watch list, and a
  failed or repeated upload is a stop.
- **Preemptions**: each costs a boot again plus the shards that were running (the leaf goes on
  from its parts, which stay on the stopped machine's disk); reported, not budgeted beyond the
  cap's margin. With one zone the recovery loop only restarts the stopped machine (tools/cloud
  recreates only with more than one zone, and failed starts don't count against MAX_RESTARTS);
  while it waits for capacity, the stopped machine costs its disk, about $0.09 an hour.
- **Not covered by the cap**: a lost disk (a machine deleted outside the recovery loop) during
  the build or before the upload. The build then starts again from nothing, which would most
  likely use up the cap before any judged hand; the run stops at the cap and goes to Kevin.
- **Storage, not in the cap**: the kept files in the bucket, 119.2 GB at about $0.02 a GB a month,
  about **$2.40 a month**, recorded in `MANAGER.md`'s spend line through the manager as it
  accrues. Proposed deletion: 30 days after the judged run's report, unless S1b's (b) launch on
  R0-P is approved by then to reuse them (the deletion is Kevin's, in his bucket).

**Estimate before the pilot** (the pilot replaces it): N_T 10,200 (the rule at the lab's spreads,
no correlation), 2.4 to 7.2 core-seconds a searching hand on 34 to 64 slots (the lab's 8.35 GB
peak to none binding), central at their geometric means on 45 slots.

| Part | Hours on c4a-highmem-64 |
| --- | --- |
| The leaf tables at 16M deals: 7.36 x 10^11 walks at 0.67 to 2.2 core-microseconds | 2.1 to 7.0 |
| S against R+ at 10,200 hands a table (71,400 hands) | 0.9 to 4.9, central 2.2 |
| S_pf against R+, the same | 0.9 to 4.9, central 2.2 |
| R+ against B0, the warm step, the speed run, boot and builds | about 0.6 |
| **In all, S alone** | **3.6 to 12.5, about $8.40 to $29, central about $15.40** |
| **With S_pf** | **4.5 to 17.5, about $10.40 to $41, central about $20.50** |

At the central figures the cap for S alone would be $20 and for S with S_pf $26, and S with S_pf
is about at the $20 stop: the pilot's rates decide.

### The cap

Two caps are proposed to Kevin with the pilot's report, each the projected central cost of the
chosen route times 1.25, rounded up to whole dollars [P]:
- **S alone**;
- **S and S_pf**.

His choice decides p: with the first, `judged.json` leaves p (and S_pf) out (trade-off g). Each
covers the machines only (both runs in B, each with its own `BUDGET_USD`, the two summing to the
cap). A central projection over $20 for S alone goes to the manager instead (a stop, above); for
S and S_pf, that cap is proposed only if its central projection is at most $20 too. Over $10
central, so the review (safeguard 4) answered its findings before the launch (below).

**With the caps, for Kevin to accept before the launch**: the outcome odds at N_T and at 12,000
with their costs (Sizes), and the trade-offs a to d (Safeguards), whose costs to play are
unknown.

### If the cap or anything else stops it before every shard

The stop depends on cost, not on any result. The reader reads a prefix: for each arm, the shard
indices 0 to K-1, where K is the first index not done at all seven tables. An index lost to a
shard that failed twice is left out at every table and named; the indices after it still count.
So the same decks are read at every table, and which ones doesn't depend on which shards had
finished at the stop. G, H and P are read once on those decks (with R+ against B0, which runs
first, on the same decks), reported with the SE reached and as short of N_T. The reading's
thresholds stay. Nothing is topped up without Kevin; a top-up would be a new run on the held
seeds (new decks), pooled only if Kevin says so before it starts.

A shard that fails twice is recorded and the job goes on with the others; a restart after a
preemption also goes on, and the job exits 2 at the end, naming it. A shard that failed twice is
a stop in the judged LAUNCH.md as in the pilot's: reported to the manager at once, the run left
to finish.

### Before the launch

- The pilot read (`read.py --pilot`), no stop above tripped, and its report sent to the manager.
- The [P] values filled by the rules above; `judged.json`'s `build` set to the launch commit
  (40 hex digits, checked) and its sources still this checkout's (the job refuses otherwise).
- The reader's sha256 at the launch commit recorded here, unchanged from this revision's
  `2529c5283fe92ff7423b6fa2fa8b4b8d90d50b7942dabed0c3b2e27795067f0a` (a change would go to the manager and the review first).
- The review's findings answered (below).
- Kevin's cap (with the odds and trade-offs a to d), and his yes to keeping the files in the
  bucket (about $2.40 a month) with the deletion date above.
- The judged run's `LAUNCH.md`, from the pilot's with:
  - the judged names, the route and its `REUSE_ARTIFACTS`, and the leaf's build time in its
    watch times;
  - `ZONES` with one zone (`cloud-s1b-r0s-judged.env.example`);
  - before any download, a listing of the artifacts with their sizes, and downloads of
    `s1b-r0s-*` only: **the kept tables (`r0s-kept-*`) are never downloaded** (119 GB of
    internet egress, about $14 outside the cap, onto a Mac with about 12 GB free);
  - on the watch list: the kept tables' upload line (`uploaded ... r0s-kept-...leaf`), its
    size and seconds; a failed or repeated upload is a stop; the warm step's line; the memory
    line and the major faults.

## The pilot's read (9 Dec 2026)

The pilot ran on 9 Dec 2026 (launch commit `0cd5baa8`, run `s1b-r0s-pilot`): 155 of 155 shards,
no retry, no restart, about $1.87 of its $4.80 cap, the machine deleted after
(`pilot_results/report.md`). The reader read it once (`python3 -m tools.s1b_r0s.read --config
pilot.json --results pilot_results/results --pilot --judged judged.json --price 2.3423
--boot-hours 0.077`, output `pilot_results/read.json`, reader sha256 unchanged). As planned, its
G, H and P are not a result: they are never quoted, pooled or read as one. Only the spreads,
rates and stops below are used.

### The stops: none tripped

| Stop (Sizes) | The pilot |
| --- | --- |
| An illegal action | None. compare.py's problem notes are only its preflop all-in notes at 100bb (for example "all in 100bb deep preflop with AKo"), as many for R+ as for S; 0 hands handed over, 0 unreplayable |
| A fallback share over 1% | 0 of 27 decisions in the speed run (the shards don't count the searcher's fallbacks; the lab used the speed run too) |
| A table where S loses to R+ by more than 3 SE | None |
| A shard that failed twice | None (none failed once) |
| A private peak leaving under 32 searching slots | 3.71 GB at most (t at the stations), so 5 GB reserved and 64 slots |
| An S or S_pf shard with over 5,000 major faults | 8 at most |
| A central projection over $20 for S alone | $8.91 |

### What the pilot measured

- **The leaf tables** at 250,000 deals: 939.2 s on 64 cores, 14,594.7 CPU-seconds, 117,757,797,624
  bytes, 8.4 GB private at the peak. Most of the wall time (711 s) was writing the 117.8 GB file,
  which doesn't grow with the deals.
- **The pfleaf**: 24.0 s, 1,360,316,604 bytes. **The warm step**: 8.0 s for 125.0 GB (already in
  the page cache). **The bindings**: 37.1 s. **Boot to the job's start**: 0.077 hours (machine
  created 04:55:50 UTC, the leaf running about 05:01).
- **Core-seconds a hand**, from `by_comparison_table`:

  | Arm | fish247 | stations | nits | tags | mixed | lags | maniacs | All |
  | --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
  | b, R+ against B0 | 0.22 | 0.23 | 0.09 | 0.11 | 0.16 | 0.12 | 0.13 | 0.15 |
  | t, S against R+ | 3.93 | 3.23 | 3.64 | 2.31 | 1.92 | 1.87 | 0.90 | 2.54 |
  | p, S_pf against R+ | 4.21 | 3.33 | 3.49 | 2.54 | 2.48 | 2.06 | 0.98 | 2.73 |

  S's 2.54 is at the bottom of the 2.4 to 7.2 estimated before the pilot.
- **Memory**: the machine's least available memory was 470 GB; the largest private peak 3.71 GB
  (an S shard at the stations), the speed run's 1.17 GB.
- **The decision speed** (12 deals, 27 decisions, beside the shards; reported, never a gate):
  median 346 ms, p95 6.3 s, p99 and worst 6.4 s, 0 deadline violations against the 60 s guard, 0
  fallbacks. 3.53 seconds a deal.
- **The spreads** (per deck, at the seven tables): H 16.66, G 12.22. They set N_T.

### The [P] values

- **N_T = 7,800 hands a table** (the rule: projected SE_H 2.91, the smallest multiple of 600 with
  SE_H at most 3.0; at 12,000, SE_H 2.35 and SE_G 1.72). The lab's spreads had put it at 10,200.
  **Amendment 2 (10 Dec) sets the judged run's size for a clear answer instead: 30,000.**
- **memory.shard_gb = 5 GB** for t, p and the speed run (1.25 x 3.71 GB, rounded up to half a
  GB), so all 64 slots search.
- **The speed run: 300 deals** (about 0.3 hours on one slot, inside the shards).
- **Route B**: it saves $3.11 against A (in both arm sets), over the $2 line, so the leaf is built
  on a c4a-highcpu-64 (`judged-build.json`, `cloud-s1b-r0s-judged-build.env.example`) and the
  play run reuses it (`judged.json`, `cloud-s1b-r0s-judged.env.example`). The play run keeps
  only `s1b-r0s-*` as its artifacts; the kept tables stay the build run's.
- **build and sources**: the commit the sources are taken from once the engine changes queued
  for after the pilot (#228 and #230) are on main. Both leave S's and S_pf's play bit for bit
  as it was (#228's reuse of the solver's matched strategy is checked against 36 golden
  fingerprints and byte-identical deal rows; #230's new `pf-*` options default to the current
  behaviour). #228 lowers the solver's CPU by 2.6 to 5% for about 4% more peak memory (3.9 GB
  against the 5 GB reserved), so the projection below, from the pilot's engine, is slightly high.

### The judged run's projection

As read on 9 Dec, at the rule's 7,800 hands (Amendment 2's 30,000 has its own table there),
$2.3423 an hour for the play run and $1.537 for the build run (5 Dec's and 27 Nov's prices;
today's go in at the launch), in hours:

| Part | Run | Hours |
| --- | --- | --- |
| Boot (the pilot's) | build | 0.08 |
| The leaf tables at 16M deals, with their sha256 (an upper bound, Sizes) | build | 4.29 |
| The pfleaf | build | 0.01 |
| Boot and bindings | play | 0.09 |
| The kept tables back from the bucket and their sha256 (119 GB at 0.5 and 1 GB/s) | play | 0.10 |
| The warm step | play | 0.00 |
| R+ against B0 | play | 0.04 |
| S against R+ | play | 0.71 |
| S_pf against R+ (if in) | play | 0.76 |

The leaf's figure scales the pilot's CPU, each part's fixed work included, by 64; scaling only
the deals' share would give about 5% less. Not in the reader's figure: the build run's upload of
the kept tables (119 GB, a few minutes, about $0.10, inside its cap's margin).

| Kevin's choice | Build run | Play run | Central | Cap (1.25 x central, rounded up) | Build run's cap + play run's |
| --- | --- | --- | --- | --- | --- |
| **S alone, 7,800 hands** | $6.71 (4.37 h) | $2.20 (0.94 h) | **$8.91** | **$12** | $8.40 + $3.60 |
| **S and S_pf, 7,800 hands** | $6.71 | $3.98 (1.70 h) | **$10.69** | **$14** | $8.40 + $5.60 |
| S alone, 12,000 hands | $6.71 | $3.15 (1.34 h) | $9.86 | $13 | $8.40 + $4.60 |
| S and S_pf, 12,000 hands | $6.71 | $5.89 (2.51 h) | $12.60 | $16 | $8.40 + $7.60 |

Route A (one machine) would cost $12.02 and $13.80 at 7,800 hands. The split: the build run's
cap is 1.25 times its own central ($8.40), and the play run gets the rest of the judged cap,
which is at least 1.25 times its own central in every row. Each run stops 15 minutes of running
before its cap (`BUDGET_MARGIN_MINUTES`), so the build run has about 5.2 hours for its 4.4 (an
upper bound), and the play run 1.3 hours for 0.9 (S alone) or 2.1 for 1.7 (with S_pf). Storage of
the kept tables, about $2.40 a month, is outside the caps (Cost).

### The outcome odds, for Kevin with the cap

From the pilot's spread of H, at the two sizes the first rule allowed (Amendment 2's 30,000 has
its own table there), if the true transfer factor f is 0.5 (H about -11.6) or 1.0 (H about -4.9):

| Hands a table (SE_H) | True f | Closes the gap | Can't tell | Falls short |
| --- | --- | --- | --- | --- |
| 7,800 (2.91) | 0.5 | 0% | 1% | 99% |
| 7,800 (2.91) | 1.0 | 1% | 40% | 59% |
| 12,000 (2.35) | 0.5 | 0% | 0% | 100% |
| 12,000 (2.35) | 1.0 | 0.3% | 22% | 77% |

Neither f closes the 19.8 gap: H reaches the 1.5 line only if f is well above 1. So the run most
likely says "falls short"; if the transfer is good (f near 1), "can't tell" stays likely at
7,800 hands, and 12,000 hands (about $0.95 more for S alone, $1.91 with S_pf) turns about half of
that into "falls short". The rule's size is 7,800; 12,000 is Kevin's to buy.

### For Kevin to accept with the cap

Decided on 10 Dec 2026: "Kevin's decision", below.

- The size and the cap, at Amendment 2's 30,000 hands: **S alone, $18** (central $13.92;
  $8.40 + $9.60), or **S and S_pf, $26** (central $20.76; $8.40 + $17.60); or another of its
  rows (21,600, 36,000, 95,400). With S alone, `judged.json` drops comparison p and agent S_pf
  before the launch and nothing else changes (trade-off g).
- The odds (Amendment 2): at 30,000, f = 1.0 reads "falls short" 99% of the time and f = 0.5
  100%; near the bar (f about 1.25 to 1.5) "can't tell" stays about 40%.
- Trade-offs a to d (Safeguards), whose costs to play are unknown: S's iteration counts kept as
  calibrated on the lab file (a), the leaf tables at 16M deals (b), the pfleaf at 20,000 flop
  deals (c), S_pf's preflop search with its heads-up defaults (d). #230 measured c and d on
  lab_t at $0 (p3 for c, p1 and p5 for d; `../b_lab/pf/tradeoffs/results/README.md`). By its
  reading p5 is under the 2 bb/100 line, p3 has no measured cost but misses the line on
  resolution, and p1 is not under it. Nothing was adopted and the defaults stay, so c and d go
  to Kevin as stated.
- Keeping the two kept tables in the bucket (about $2.40 a month), deleted 30 days after the
  judged run's report unless S1b's (b) launch on R0-P is approved by then to reuse them (Cost).

### Before the launch, where each item stands

- The pilot read, no stop tripped, its report to the manager: **done** (this section).
- The [P] values: **done**; the size: **30,000** (Amendment 2); `judged.json`'s `build` and
  sources: **taken after #228 and #230 merge**, from main (the job refuses other sources;
  `test_the_judged_config_is_the_plan` checks them against the checkout).
- The batched uploads (#236): **merged** (10 Dec).
- The reader's sha256 at the launch commit: `2529c528...` (unchanged).
- The review's findings: **answered** (below).
- Kevin's cap, the odds, trade-offs a to d and the bucket's storage: **decided** ("Kevin's
  decision": S and S_pf, 30,000 hands, $26 as $8.40 + $17.60).
- The judged run's launch brief: **`LAUNCH_JUDGED.md`** (route B: the build run, its kept tables
  listed at their sizes, then the play run; one zone each; `r0s-kept-*` never downloaded; on the
  watch list the kept tables' upload line, the warm step, the memory and the major faults, and a
  stop if the play run builds instead of linking).

## Safeguards (CLAUDE.md, 1 Dec 2026)

**1. Trade-offs.** No agent is trained, adopted or certified here, but rows a to d are adopted
for the measurement itself and their costs are unknown, so they go to Kevin **with the cap,
before the launch**, and he accepts them with it. Each unknown one must also be settled before
full-scale S is adopted anywhere (S1b's plan included), as for S_pf (`../b_lab/pf/NEXT.md`).

| | Trade-off | Cost to play (bb/100) | How measured |
| --- | --- | --- | --- |
| a | S's iteration counts, calibrated by time on the lab file, kept as they are (the factor compares the same searcher) | unknown; at k200 a solve may need more iterations to the same precision, so H could understate (b) | **unmeasured**: the latency harness and compare.py record the solves' times and counts, not their exploitability at the end of their budgets (the six-max searcher keeps that only in records the harness doesn't report); adding it is new engine code, outside this run. The seconds a decision are reported (speed, not play) |
| b | The leaf tables at 16M deals (thin cells smoothed by the 3-deal prior) | unknown, believed small (Phase 7's count at k200) | none here; a fewer-deal build would be a new trade-off for Kevin |
| c | The pfleaf at 20,000 flop deals (the lab's p3) | unknown, small | none here |
| d | S_pf's preflop search with its heads-up defaults (the lab's p1, p5) | unknown | P beside G, reported |
| e | R+ (with `near-all-in`) as the paired base, not R0-P | not a play cost: a misread fix, 9 of 13,603 bot raises | R+ minus B0 against R0-P's figure (the check above) |
| f | N_T for an SE_H of 3.0, not a gate's 2.5 SE edge | none (precision only) | SE_H reported; the odds go to Kevin with the cap |
| g | S_pf left out if Kevin picks the cap without it | none to S; P unmeasured | stated in the judged config |
| h | Route B (the leaf built on a cheaper machine) | none: the same job and files | the files' sha256s, recorded at the build and checked at the play run |
| i | The speed run at fewer than 300 deals, if [P], and under load | none to play (reported, never a gate) | its deals and the load reported |

**2. Free check.** The pilot is the check before the judged run.
- It plays every kind of opponent the measurement uses: the seven training tables' bots, with
  their own sizes off the menu (never the held-out tables).
- It reports S and S_pf against R+ (the current best on Mark 3), the share of decisions off the
  tree and the fallbacks, and any table past the stops above.
- It costs up to $4.80, because no $0 route exists (above).

**3. Coverage.**
- The tables' bots bet their own sizes, off S's menu, and their off-menu preflop actions trigger
  S_pf's search, as in the lab's T.
- Not covered:
  - the held-out tables (never tuned on; reported elsewhere);
  - an exploiter at full scale (LBR6-wide-T against S on Mark 3), so f is the tables' factor
    only, and the lab's exploitability gain (170 ± 7) is not measured here;
  - the arena.

**4. Independent review.** None for the pilot (under $5, Kevin's small-run rule). The judged run
(central over $10) had a fresh session's review of this plan, the job and `judged.json`
(`REVIEW.md`, on the plan at 29ed85a); its findings are answered below, before the launch.

## Answers to the review

Each finding of `REVIEW.md`, and where it is answered.

| # | Answer |
| --- | --- |
| B1 | Fixed in the job, for the pilot too: a per-shard reservation (`memory.shard_gb`, the growth still due from the running shards counted; "The pilot", Memory), major faults in every done file and the summary, the warm step before the shards. The judged shard_gb is a [P] by a fixed rule (Sizes), the shards are projected at the slots it allows, the major-fault stop is added, and the sentence about the reserve is corrected. Tested (`test_the_gate_reserves_each_shards_expected_peak`) and run on the real engine (`dry_run/README.md`, 5) |
| B2 | Fixed: the kept tables are `r0s-kept-*`, outside `s1b-r0s-*`, so no results download fetches them; the judged settings upload both patterns; the judged LAUNCH.md lists the artifacts' sizes before any download and never downloads `r0s-kept-*` ("Before the launch") |
| S1 | Fixed: the judged settings have one zone, as route B's build run will; checked in tools/cloud that one zone never recreates and that failed starts don't count against MAX_RESTARTS; a lost disk is named as the case the cap doesn't cover ("Cost"). The pilot keeps four zones (its rebuild is 0.15 to 0.30 hours; "The pilot", Zones) |
| S2 | Fixed: N_T is sized on SE_H at most 3.0 from the pilot's per-deck sd of H; the outcome odds at f = 0.5 and 1.0, at N_T and 12,000 with their costs, go to Kevin with the cap (Sizes; the reader computes them) |
| S3 | Fixed: `tools/s1b_r0s/read.py` reads G, H, P, H_pf, S_pf minus S, f with Fieller's interval, the reading, the check and the pattern, with the prefix rule; tested, cross-checked against `shards.py tables` on the dry run's shards, its sha256 recorded before the launch. The "within one shard" sentence is replaced ("What runs", 5) |
| S4 | Fixed: every t shard runs before any p shard (the job's order; tested) |
| S5 | Fixed: two caps, S alone and S with S_pf, each central times 1.25; Kevin's choice decides p ("The cap") |
| S6 | Fixed: H stays the reading whatever the check gives; the check and its diagnosis are reported beside it ("The reading") |
| S7 | Fixed: a to d go to Kevin with the cap, before the launch; (a) is stated as unmeasured, since nothing the run calls reports a solve's exploitability at the end of its budget (Safeguards, 1) |
| M1 | Fixed: the arithmetic is the reader's (`size_n`, tested: 5,400 gives SE 3.02, so 6,000 on G alone); the rule is now on SE_H, and the draft and the cost use 10,200 |
| M2 | The speed run stays beside the shards and the report says it ran under full load (Sizes; trade-off i) |
| M3 | Named: the leaf's projection is an upper bound (Sizes, "Cost"; the reader's `leaf_note`). Not fitted: the pilot runs one part size, which gives no fixed and per-deal split |
| M4 | Fixed: the upload's line is on the judged watch list, and a failed or repeated upload is a stop ("Cost", "Before the launch") |
| M5 | Fixed: route B's `REUSE_ARTIFACTS` is written ("Two routes") |
| M6 | Fixed in the job: a failed shard no longer blocks a restart; the job goes on with the others and exits 2 at the end (tested); a shard that failed twice is also a stop in the judged LAUNCH.md |
| M7 | Fixed: H_pf and S_pf minus S are pre-registered, reported only ("The statistic", 5; the reader) |
| M8 | Fixed: the job refuses a build that isn't 40 hex digits (tested); the judged-draft test accepts p dropped, `memory` and `build` set; the storage goes on `MANAGER.md`'s spend line through the manager, with a proposed deletion date ("Cost") |

## Amendment 1 (9 Dec 2026, before any launch): the seeds

**What**: `s1b0-r0-search` moves from 1,301,566 to 1,301,590 to **1,301,821 to 1,301,845**, with
the same split, each seed plus 255:

| Use | Before | Now |
| --- | --- | --- |
| Pilot: leaf tables, pfleaf | 1,301,566, 1,301,567 | 1,301,821, 1,301,822 |
| Pilot: the tables (mixed to fish247) | 1,301,568 to 1,301,574 | 1,301,823 to 1,301,829 |
| Pilot: the latency harness | 1,301,575 | 1,301,830 |
| Judged: leaf tables, pfleaf | 1,301,576, 1,301,577 | 1,301,831, 1,301,832 |
| Judged: the tables | 1,301,578 to 1,301,584 | 1,301,833 to 1,301,839 |
| Judged: the latency harness | 1,301,585 | 1,301,840 |
| Held | 1,301,586 to 1,301,590 | 1,301,841 to 1,301,845 |

**Why**: the old block clashed with two registrations made before it and already run, on their
own branches: S_pf option B (1,301,566 to 1,301,581, `claude/s1b-pf-b-run`) and S_pf's
trade-offs (1,301,582 to 1,301,595, PR #230). Both took their seeds from
`roadmap-s1b0-comparisons` before this plan registered the same span on main. This run's had not
been used (the pilot had not launched), so this run's move (Manager Fred, 9 Dec). The old span
goes back to `roadmap-s1b0-comparisons` in `seeds.json`; the new one was free on main and on
both branches (`tools/seeds.py check` and `scan`).

**What it changes**: only the seed numbers in `seeds.json`, `pilot.json`, `judged.json`, this
plan, the tests, and the S1b launch plan's reference to the judged leaf's seed
(`../launch/PLAN.md`). No pinned source digest changes (`pilot.json`'s and `judged.json`'s
`sources` cover the engine and the comparison's Python files, none touched), and the reader is
unchanged (its sha256 above). The statistic, the reading, the sizes and every rule are as
before. The dry runs (`dry_run/`) played their stand-in files on the old numbers: pipeline
checks at $0, never results, so nothing they did is reused. `REVIEW.md`'s "Seeds" line is the
review of the old block, kept as written.

## Amendment 2 (10 Dec 2026, before the judged run): the size, for a clear answer

**Why.** Kevin raised the project budget from $100 to $2,000 on 10 Dec 2026 (the manager's #235:
CLAUDE.md, `ROADMAP.md` "Money"), and the manager asked for the judged run to be sized for a
clear answer rather than for the old budget. The rule in Sizes (SE_H at most 3.0, at most 12,000
hands) was written to fit $100: at its 7,800 hands, if the transfer is good (f = 1.0), the run
says "can't tell" 40% of the time.

**The rule, in place of N_T's for the judged run.** N_T is the smallest multiple of 600 at which,
if f = 1.0 (H about -4.9), the reading is "closes the gap" or "falls short" with probability at
least 0.99, by the reader's own `odds` and `projected_se` at the pilot's per-deck sd of H (16.66,
`pilot_results/read.json`). That is **30,000 hands a table** (SE_H 1.48, SE_G 1.09). It uses only
the pilot's spread, never its G, H or P, and no judged hand has been played. The reader is
unchanged (its `--pilot` output keeps the first rule's 7,800 as the record);
`test_the_judged_config_is_the_plan` computes the size again from `read.json` with the reader's
functions.

**The odds** at 30,000, and at the two sizes beside it that Kevin can choose instead:

| Hands a table (SE_H) | True f (H) | Closes the gap | Can't tell | Falls short |
| --- | --- | --- | --- | --- |
| 21,600 (1.75) | 1.0 (-4.9) | 0% | 5% | 95% |
| **30,000 (1.48)** | 0.5 (-11.6) | 0% | 0% | 100% |
| **30,000 (1.48)** | **1.0 (-4.9)** | **0%** | **1%** | **99%** |
| 30,000 (1.48) | 1.25 (-1.5) | 2% | 45% | 52% |
| 30,000 (1.48) | 1.5 (+1.9) | 60% | 39% | 1% |
| 36,000 (1.36) | 1.0 (-4.9) | 0% | 0.3% | 99.7% |

What the size doesn't settle: a true H within about 3 bb/100 below the +1.5 bar (f about 1.25 to
1.5). The "can't tell" window, 1.96 SE_H below the bar, narrows from 5.7 bb/100 at 7,800 hands to
2.9 at 30,000, but a true value inside it is still read as inside it about 40% of the time.
Making "falls short" 95% sure at f = 1.25 would take 95,400 hands a table: about $29 for S alone
(a play run of about 9.4 hours) or $50 with S_pf (about 18.7 hours on Spot). Not proposed, since
the plan's anchors are f = 0.5 and 1.0, but Kevin's to buy.

**The cost** at 30,000 (the reader's projection, as in "The pilot's read"; today's prices go in
at the launch):

| Kevin's choice | Build run | Play run | Central | Cap (1.25 x central, rounded up) | Build run's cap + play run's |
| --- | --- | --- | --- | --- | --- |
| **S alone, 30,000 hands** | $6.71 (4.37 h) | $7.20 (3.08 h) | **$13.92** | **$18** | $8.40 + $9.60 |
| **S and S_pf, 30,000 hands** | $6.71 | $14.05 (6.00 h) | **$20.76** | **$26** | $8.40 + $17.60 |
| S alone, 21,600 hands | $6.71 | $5.31 (2.27 h) | $12.02 | $16 | $8.40 + $7.60 |
| S and S_pf, 21,600 hands | $6.71 | $10.24 (4.37 h) | $16.95 | $22 | $8.40 + $13.60 |
| S alone, 36,000 hands | $6.71 | $8.55 (3.65 h) | $15.27 | $20 | $8.40 + $11.60 |
| S and S_pf, 36,000 hands | $6.71 | $16.77 (7.16 h) | $23.49 | $30 | $8.40 + $21.60 |

The play run at 30,000: R+ against B0 0.16 hours, S against R+ 2.73, S_pf against R+ 2.92, plus
0.19 for boot, bindings and the kept tables' fetch. Each play cap is at least 1.25 times its
central (17.60 against 17.56, the closest), and its budget stop (15 minutes before the cap)
leaves 3.9 hours for 3.1 (S alone) or 7.3 for 6.0 (with S_pf). The central for S alone, $13.92,
is under the $20 stop.

**What else changes:**

- **The shards**: b 350, t 1,750 and p 1,750 (with S_pf).
  - t and p keep 120 hands a shard, the size the pilot measured. A bigger shard would fill the
    searcher's caches (1,024 entries each), whose memory the pilot never measured.
  - The job still runs every t shard before any p shard, so a stop costs p first.
- **The uploads**: about 15,400 shard files. tools/cloud sent each artifact alone, at a few
  seconds a file; the pilot's 630 kept pace, but at this size the backlog would outlast the run.
  The small artifacts now go up in batches (**#236**), which must be on main before the play
  run's launch. The build run's few small records are #236's first real use, checked in
  `LAUNCH_JUDGED.md` before the play run.
- **Time on Spot**: the play run with S_pf takes about 6 hours. A preemption restarts the
  machine (tools/cloud), and the job runs only the shards without a done file.
- **The configs**: `tables_run.hands` is 30,000 in `judged.json` and `judged-build.json`.

**Unchanged:**

- the statistic, the reading and its bar, and the stops;
- the memory reservation: 5 GB a searching shard, 64 slots;
- the speed run: 300 deals;
- the seeds: the hands come from each table's seed, so more hands need no new seed;
- the builds and route B;
- the reader (sha256 `2529c528...`).

**Trade-offs (Safeguard 1)**: none added; this buys precision. Kevin chooses the size with the
cap: 30,000 is this amendment's, and 21,600, 36,000 or 95,400 are his to choose instead.

## Kevin's decision (10 Dec 2026)

Relayed by the manager, after Amendment 2 and before any launch of the judged run:

- **Arms**: S and S_pf. `judged.json` keeps comparisons b, t and p and agents R, RL, S and S_pf,
  as it stands.
- **Size**: 30,000 hands a table (Amendment 2). Central cost $20.76.
- **Cap**: **$26** for the judged run, route B as planned: the build run **$8.40**
  (`judged-build.json`, c4a-highcpu-64), the play run **$17.60** (`judged.json`,
  c4a-highmem-64). Both are now in their settings examples' `BUDGET_USD`; never raised.
- **The kept tables** (the leaf tables and the pfleaf, 119.1 GB, about $2.40 a month) stay in the
  build run's folder of the bucket and are deleted 30 days after the judged run's report, unless
  S1b's (b) launch on R0-P is approved by then to reuse them. The launch never deletes them; the
  report gives the date.

Nothing else changes: the statistic, the reading, the stops, the [P] values and the reader.
The launch is from Kevin's Mac, as the pilot's was: `LAUNCH_JUDGED.md`.

## Files

- `pilot.json`: the pilot's config (the job refuses another on a running run).
- `judged.json`: the judged run's config (route B's play run), its [P] values filled from the
  pilot; `judged-build.json`: route B's build run (`judged.json` without play).
- `cloud-s1b-r0s.env.example`: the pilot's tools/cloud settings;
  `cloud-s1b-r0s-judged-build.env.example` and `cloud-s1b-r0s-judged.env.example`: the judged
  run's two runs (route B, one zone each; Kevin's caps, $8.40 and $17.60).
- `LAUNCH.md`: the pilot's commands for Kevin's Mac; `LAUNCH_JUDGED.md`: the judged run's.
- `pilot_results/`: the pilot's report and its 630 downloaded files (the manager's #235), the
  reader's output (`read.json`) and `pilot_results/README.md`.
- `dry_run/README.md`: the dry run.
- `REVIEW.md`: the independent review (from its own branch).
- `tools/s1b_r0s/job.py`, `tools/s1b_r0s/read.py`, `tools/s1b_r0s/tests/`: the job, the reader
  and their tests.
- Seeds: `s1b0-r0-search`, 1,301,821 to 1,301,845 (`../../../seeds.json`).
