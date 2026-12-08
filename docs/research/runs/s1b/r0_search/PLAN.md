# (b) at full scale: search on R0-P, measured at the seven training tables

8 Dec 2026, a worker for Manager Fred. ROADMAP section 13's "(b) Search on R0" row. bb/100
throughout, ± one standard error. Pre-registered before any hand: the statistic, its reading and
the sizing rule below are fixed. The pilot is a small paid run under Kevin's rule of 3 Dec
($5 or less, within 3 hours); the judged run's cap goes to Kevin after the pilot.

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
   figure, pooled over the seven tables with each deck of each table one unit (`tools/shards.py
   tables`, compare.py's ALL line). This is exactly the lab's x_T, on Mark 3.
2. **R+ minus B0**: `compare.py R+ N_T` on the same seeds and hands.
3. **H = S minus B0**: for each deck, its "replayed 6 times" value in (2) plus its value in (1),
   pooled the same way (each deck of each table one unit; the SE from the per-deck sums, so the
   two runs' correlation is counted). Both terms are unbiased for their difference on that deck,
   so the sum is unbiased for S minus B0. One searching run gives both G and H.
4. **P = S_pf minus R+** on the same seeds and hands, if the pilot's costs keep the judged run
   within its cap with it (Sizes, below); reported beside G.

**The transfer factor** f = G / 13.44, with a 95% interval by Fieller's method from SE_G and the
lab's 2.14 (independent runs). S_pf's own, reported: P against its lab figure, +13.2 ± 2.2.

## The reading (fixed; read once, no repeat)

- **The measured gain enters the projection as it is.** Kevin's rule of 7 Dec (`../b_lab/pf/NEXT.md`)
  takes a transfer factor of 1.0 for what is measured on Mark 3 itself, so (b)'s projected result
  against B0 becomes H, and S's gain is G. f is reported beside them.
- **Against the bar** (+1.5 at the training tables):
  - **Closes the gap**: H ≥ +1.5.
  - **Falls short**: H + 1.96 SE_H < +1.5.
  - **Can't tell**: anything else.
- **Reported, deciding nothing**: f and its interval; G, H and R+ minus B0 at each table; P and
  its factor; the hands that differ; the searcher's counts (solves, fallbacks, off-tree); the
  decision speed (below).
- **A check**: R+ minus B0 against R0-P's -18.3 ± 2.5 from Kevin's Mac (other decks, so
  independent; they differ only by `near-all-in`). If |z| > 3, it goes to the manager as a
  question before H is used.
- **A pattern, not a gate**: a table where G + 2.5 SE_t < 0 goes to Kevin with the result.
- **What f is not**: a factor for the other candidates' lab gains. Whether to use it in place of
  0.5 for (a), (c) or (d) is Kevin's call. Raised here once: (b) is the only candidate whose gain
  is a play-time component, so its factor may not carry to a retraining.
- Nothing is promoted, adopted or tuned on this run.

## Sizes (fixed rule, applied to the pilot's figures)

- **N_T**: the same at each table, a multiple of 600, at least 3,000 and at most 12,000: the
  smallest whose projected SE_G is at most **3.0**, from the pilot's pooled per-deck sd of G.
  - Why 3.0: the 95% interval is then about ± 5.9, inside the 5 to 10 bb/100 a 19.8 gap needs, and
    f = 0.5 and f = 1.0 (6.7 apart) are 2.2 SE apart.
  - Tighter buys little: the lab's own ± 2.14 (16% of 13.44) bounds f's precision.
  - At the lab's sd (588 a hand, pooled) N_T would be 5,400.
- **The leaf tables**: 16M deals (Phase 7's count, and Phase 8b's plan for Mark 3), seed 1,301,576.
- **The pfleaf**: 20,000 flop deals, as the lab's, seed 1,301,577.
- **The decision speed**: `search table-latency` on S, record then run, one thread, guard 60 s:
  300 deals, as the lab's, seed 1,301,585.
- **The judged cost** is projected from the pilot's measured rates:
  - the leaf's walks a core-second (its per-part lines), times 16M deals;
  - each arm's core-seconds a hand at each table;
  - the speed run's seconds a deal;
  - the machine's price.
  - S_pf is in if the projection with it is at most the cap Kevin sets; otherwise S alone.
- **To the manager before any judged hand**, as written for the lab's pilot (`PREREG_N.md`):
  - an illegal action;
  - a fallback share over 1%;
  - a table where S loses to R+ by more than 3 SE at the pilot's size;
  - a shard that failed twice;
  - a private memory peak that would leave fewer than 32 shards at once;
  - a projected judged cost over $20 (central).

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
in the page cache once, shared, beside up to 64 shards. The lab's largest shard peaked at 8.35
GB; a 256 GB machine would leave the cache too little. Mark 3 comes from the `six-lean-1` run's
artifacts in the bucket (REUSE_ARTIFACTS, as BR6 on Mark 3 did): nothing leaves the region. The
k200 tables come from the Mac.

## The pilot (a small paid run: Kevin's rule of 3 Dec)

**Objective**: measure the judged run's cost instead of guessing it, and check that S on Mark 3
plays without a systematic problem before money goes into the judged run.

**Method**: one tools/cloud job (`tools/s1b_r0s/job.py`, config `pilot.json`, settings
`cloud-s1b-r0s.env.example`, launch brief `LAUNCH.md`):
1. Mark 3's sha256, the k200 tables' sizes, the engine source and the comparison's Python files
   against the launch commit's.
2. The bindings, built on the machine.
3. Mark 3's leaf tables at **250,000 deals** (seed 1,301,566): the full 117.8 GB file, every
   node, 1/64 of the judged deals. The build's lines give its speed a part, and the judged build
   is that speed times 64 plus the same writing.
4. The pfleaf at 20,000 deals (seed 1,301,567).
5. At the seven training tables, 1,200 hands a table (seeds 1,301,568 + i):
   - R+ against B0, in shards of 600;
   - S against R+ and S_pf against R+, in shards of 120 (20 decks).
6. 12 deals of the latency harness on S (seed 1,301,575).

The job records each command's CPU, clock, peak resident memory and private peak (read from
`/proc/<pid>/smaps_rollup`, since the mapped files are shared). It starts a shard only while 174
GB are available: the kernel counts the page cache as available, so the reserve is the mapped
files (the leaf tables 117.8 GB, Mark 3 5.9, the pfleaf 1.4, the k200 tables 0.1) plus 48 GB, and
the shards' private memory can't push the leaf tables out of the cache (about 330 GB for the
shards, 47 to 64 of them at the lab's 5 to 7 GB at stations). Found in the dry run's review.

**Its figures are never pooled and never read as a result.** The leaf tables at 250,000 deals
are noisier than the judged ones, so the pilot's S plays a little differently; it serves for
cost, memory, the per-deck sd and the stops above. The leaf file isn't uploaded (it stays on the
machine's disk and goes with it).

**Cost**: c4a-highmem-64 Spot at Kevin's $2.2508 of 5 Dec, $2.342 an hour with the IP and the
320 GB disk.

| Part | Hours |
| --- | --- |
| Boot, the Rust build of `search`, Mark 3 from the bucket, the k200 tables, the wheel (15 to 25 minutes on earlier runs) | 0.25 to 0.42 |
| The bindings and Mark 3's sha256 | 0.08 |
| The leaf tables: 45,999 x 250,000 walks at 0.67 to 2.2 core-microseconds (the lab's rate at k10 to Phase 7's at k200, an Axion core as 1.15 of the container's threads), plus writing the parts and the file and putting them together (about 350 GB at 1,000 MB/s) | 0.15 to 0.30 |
| The pfleaf | 0.02 to 0.05 |
| The tables: 16,800 searching hands at 2.4 to 7.2 core-seconds (the lab's to three times it), 8,400 of R+ at about 0.2, on 64 slots at 85% packing; the speed run beside them | 0.21 to 0.63 |
| **In all** | **0.7 to 1.5; central about 1.1 h, about $2.60** |

**Cap: $4.80** (`BUDGET_USD`), about 2.05 hours at that price. It stays under $5 so the bill can
differ a little from the supervisor's estimate. At the cap the supervisor stops the job. The done
shards are kept, and the pilot reports what it has, which is enough to cost a table.

**Dry run**: mandatory, since the job is new. Done at $0 in this container before the launch
(`dry_run/README.md`):
- the job's tests on stand-in commands (30 then; 34 with `keep`, the reused-record check and the
  judged draft);
- the job end to end on the real engine, with a 2M-iteration lab file and k10 in Mark 3's place;
- the launcher's dry run with placeholder names.

**Spend**: at most $4.80, tracked in `MANAGER.md`'s spend line through the manager. The result and
the actual cost are reported after.

## The judged run (Kevin's cap; reviewed now, the pilot's numbers after)

Written in full before the pilot so the independent review can run beside it. **[P]** marks a
value the pilot sets by the rule given here, before the launch. Nothing else changes after the
review; if filling a [P] would change anything else, the review sees it again.

Config `judged.json` (a draft: `tables_run.hands` holds 5,400, the rule's value at the lab's sd,
until [P] sets it), settings `cloud-s1b-r0s-judged.env.example` (the cap left empty for Kevin).

### What runs

The pilot's job and pipeline, on the same machine type (c4a-highmem-64 Spot, 512 GB, 320 GB
disk), seeds 1,301,576 to 1,301,585 (1,301,586 to 1,301,590 held; `seeds.json`,
`s1b0-r0-search`):
1. The sources and bindings, as the pilot's.
2. The leaf tables at **16M deals** (seed 1,301,576), and the pfleaf at 20,000 (1,301,577).
   Both are **kept**: their sha256s recorded and hard-linked into the job's folder, so tools/cloud
   uploads them (119.2 GB) to the run's artifacts, for S1b's (b) launch on R0-P to reuse instead
   of building again (about $5 to $16 saved there). On a new machine the job uses the copy
   tools/cloud puts back, its sha256 checked, instead of building again.
3. The latency harness on S: **300 deals** (seed 1,301,585), one thread, guard 60 s, as the lab's.
   [P]: fewer deals only if the pilot's seconds a deal would make it outlast the shards; then
   the most that fit, reported as a trade-off (none to play: decision speed is reported, never
   a gate).
4. The shards, at each training table on seed 1,301,578 + i, **N_T [P] hands** (Sizes):
   - b, R+ against B0, in shards of 600, first;
   - t, S against R+, in shards of 120 (20 decks);
   - p, S_pf against R+, in shards of 120, **if [P]** the projected cost with it is within Kevin's
     cap (otherwise left out, trade-off g);
   - t and p in order of shard index k across the tables (the job's order), so at a stop every
     table and arm is within one shard of the others.

### Two routes, chosen by cost [P]

- **A, one machine** (the default): everything above on the 512 GB machine.
- **B, the leaf built apart**: the two builds on a c4a-highcpu-64 ($1.54 an hour with its IP and
  a 320 GB disk, against $2.34), as a run of `judged-build.json` (`judged.json` without the
  comparisons and the speed run, written with the [P] values); then the play run of
  `judged.json` on the 512 GB machine with the two kept files and their records reused from it
  (REUSE_ARTIFACTS), which the job links (their sha256s checked) instead of building. No code
  beyond the job's `keep`; the job refuses a reused record of another build (deals or seed not
  the config's). It costs a second boot (about 0.3 hours) and the 119 GB back from the bucket
  (minutes, the same region).
- Rule: B if its projected saving is over $2, else A. At 2.1 to 7.0 build hours the saving is
  about $1.7 to $5.6 before the second boot (about $0.5), so the pilot's build rate decides. B is
  the same job on the same files, so it changes no play (none of a to g).

### Cost

Projected from the pilot (the formula fixed now, its rates [P]):
- **Price an hour**: today's Spot price plus the IP and the disk [P, at launch]; $2.342 on
  c4a-highmem-64 at 5 Dec's figure.
- **Fixed**: the boot, the Rust build, Mark 3 from the bucket and the wheel, then the bindings and
  Mark 3's sha256: the pilot's measured times [P] (0.33 to 0.5 hours estimated).
- **The leaf**: 16M x 45,999 node-deals at the pilot's core-microseconds a node-deal [P] (its
  per-part lines), over 64 cores; plus writing the parts and the table file and putting them
  together (about 235 GB at the disk's 1,000 MB/s), plus its sha256 (117.8 GB, about 2
  minutes).
- **The pfleaf**: the pilot's time [P] (the same deals).
- **The shards**: the sum over the arms in and the tables of N_T x the pilot's core-seconds a hand
  at that table [P] (`by_comparison_table`), over 64 slots at the pilot's packing [P] (the
  shards' CPU over 64 x their wall time).
- **The speed run** runs beside the shards; it adds only what it outlasts them.
- **Preemptions**: each costs a boot again plus the shards that were running (the leaf goes on
  from its parts); reported, not budgeted beyond the cap's margin.
- **Storage, not in the cap**: the kept files in the bucket, 119.2 GB at about $0.02 a GB a month,
  about **$2.40 a month** until Kevin deletes them (the S1b launch's reuse is the reason).

**Estimate before the pilot** (the pilot replaces it):

| Part | Hours on c4a-highmem-64 |
| --- | --- |
| The leaf tables at 16M deals: 7.36 x 10^11 walks at 0.67 to 2.2 core-microseconds | 2.1 to 7.0 |
| S against R+ at 5,400 hands a table (37,800 hands, 2.4 to 7.2 core-seconds) | 0.45 to 1.4 |
| S_pf against R+, the same | 0.45 to 1.4 |
| R+ against B0, the speed run, boot and builds | about 0.6 |
| **In all, S alone** | **3.2 to 9.0, about $7.50 to $21, central about $12** |
| **With S_pf** | **3.6 to 10.4, about $8.50 to $24** |

### The cap

Proposed to Kevin with the pilot's report: the projected central cost (the route chosen, the arms
in) times 1.25, rounded up to whole dollars [P]; about $15 at the estimate's central $12. It
covers the machines only (both runs in B, each with its own `BUDGET_USD`, the two summing to the
cap). A central projection over $20 goes to the manager instead (a stop, above). Over $10 central,
so the review (safeguard 4) answers its findings before the launch.

### If the cap or anything else stops it before every shard

The stop depends on cost, not on any result, and the order leaves the same shards done at every
table. G, H and P are read once at the hands done: for each arm, the shards whose index is done
at all seven tables (with R+ against B0 on the same decks, which runs first), reported with the
SE reached and as short of N_T. The reading's thresholds stay. Nothing is topped up without Kevin; a
top-up would be a new run on the held seeds (new decks), pooled only if Kevin says so before it
starts.

### Before the launch

- The pilot read, no stop above tripped, and its report sent to the manager.
- The [P] values filled by the rules above; `judged.json`'s `build` set to the launch commit and
  its sources still this checkout's (the job refuses otherwise).
- The review's findings answered.
- Kevin's cap, and his yes to keeping the files in the bucket (about $2.40 a month).
- The judged run's `LAUNCH.md` (the pilot's, with the judged names, the route, and the leaf's
  build time in its watch times).

## Safeguards (CLAUDE.md, 1 Dec 2026)

**1. Trade-offs.** No agent is trained, adopted or certified here. Each trade-off below goes to
Kevin with the result, and each unknown one must be settled before full-scale S is adopted
anywhere (S1b's plan included), as for S_pf (`../b_lab/pf/NEXT.md`).

| | Trade-off | Cost to play (bb/100) | How measured |
| --- | --- | --- | --- |
| a | S's iteration counts, calibrated by time on the lab file, kept as they are (the factor compares the same searcher) | unknown, leans neither way; at k200 a solve may need more iterations to the same precision | the pilot's and the speed run's seconds a decision, reported; not retuned |
| b | The leaf tables at 16M deals (thin cells smoothed by the 3-deal prior) | unknown, believed small (Phase 7's count at k200) | none here; a fewer-deal build would be a new trade-off for Kevin |
| c | The pfleaf at 20,000 flop deals (the lab's p3) | unknown, small | none here |
| d | S_pf's preflop search with its heads-up defaults (the lab's p1, p5) | unknown | P beside G, reported |
| e | R+ (with `near-all-in`) as the paired base, not R0-P | not a play cost: a misread fix, 9 of 13,603 bot raises | R+ minus B0 against R0-P's figure (the check above) |
| f | N_T for an SE of 3.0, not a gate's 2.5 SE edge | none (precision only) | SE_G reported |
| g | S_pf left out if the cap doesn't hold it | none to S; P unmeasured | stated in the judged config |
| h | Route B (the leaf built on a cheaper machine) | none: the same job and files | the files' sha256s, recorded at the build and checked at the play run |
| i | The speed run at fewer than 300 deals, if [P] | none to play (reported, never a gate) | its deals reported |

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
(central over $10) gets a fresh session's review of this plan, the job and `judged.json` before
it launches, its findings answered.

## Files

- `pilot.json`: the pilot's config (the job refuses another on a running run).
- `judged.json`: the judged run's config, a draft until the [P] values are filled.
- `cloud-s1b-r0s.env.example`: the pilot's tools/cloud settings;
  `cloud-s1b-r0s-judged.env.example`: the judged run's (route A; the cap empty for Kevin).
- `LAUNCH.md`: the pilot's commands for Kevin's Mac.
- `dry_run/README.md`: the dry run.
- `tools/s1b_r0s/job.py`, `tools/s1b_r0s/tests/`: the job and its tests.
- Seeds: `s1b0-r0-search`, 1,301,566 to 1,301,590 (`../../../seeds.json`).
