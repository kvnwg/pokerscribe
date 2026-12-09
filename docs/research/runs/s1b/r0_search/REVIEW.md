# Independent review: (b) at full scale on R0-P, the judged run

8 Dec 2026. A fresh session, CLAUDE.md quality safeguard 4, given only the plan and the code: `PLAN.md`
(all of it), `judged.json`, `cloud-s1b-r0s-judged.env.example`, `dry_run/README.md`,
`tools/s1b_r0s/job.py` and its tests, on `claude/s1b-r0-search-plan` at 29ed85a. To answer the
findings, I also read what the plan leans on: `tools/compare.py`, `tools/shards.py`,
`tools/cloud/` (supervisor, control, settings), the `search leaf` CLI and `leaf_job.rs`,
`seat6.rs`, the lab's results (`../b_lab/results_n/`, `../b_lab/cloud/CLOUD.md`), `../mac_r0p/RESULT.md`,
`../S1B0_DECISION.md` and ROADMAP 4.2. $0: nothing was launched. The job's 34 tests pass here
(after `pip install treys`). The [P] values were not judged, only the rules that fill them.

bb/100 throughout, ± one standard error.

## Verdict

The statistic is sound: H, the per-deck sum of (R+ minus B0) and (S minus R+) on the same
decks, is unbiased for S minus B0, and its SE from the per-deck sums counts the two runs'
correlation. Seeds, tables, B0 and S's string are as the plan says and are tested. Two things must
change before the launch, though: the memory gate doesn't do what the plan says it does, and the
judged run's download step, copied from the pilot's, would pull the 119 GB of kept tables to Kevin's
Mac. Seven more should be fixed before the launch. Most of them are rules that are missing, or that
would leave choices to be made after the data is in.

| # | Severity | Finding |
| --- | --- | --- |
| B1 | blocker | The memory gate admits all 64 shards before any of them has grown, so the shards can push the leaf tables out of the page cache |
| B2 | blocker | A download step copied from the pilot's LAUNCH.md would fetch the 117.8 GB leaf (about $14 of egress outside the cap, onto a Mac with about 12 GB free) |
| S1 | should fix | A Spot "recreate" in another zone deletes the disk, and with it the leaf's parts: a rebuild probably exhausts the cap |
| S2 | should fix | N_T is sized for SE_G, but the decision reads H, whose SE is larger. At f = 1, "can't tell" is the most likely outcome |
| S3 | should fix | No code reads H, and the partial-read rule can select shards by how long they took |
| S4 | should fix | t and p shards alternate, so a stop takes hands from the decision (H) to give them to a reported-only figure (P) |
| S5 | should fix | The rule that keeps or drops S_pf is circular with the cap |
| S6 | should fix | What happens after the R+ minus B0 check (\|z\| > 3) isn't fixed in advance |
| S7 | should fix | Unknown-cost trade-offs a to d go to Kevin after the result. Safeguard 1 says before they are adopted |
| M1 to M8 | minor | Below |

## Blockers

### B1. The memory gate admits all 64 shards at once

**Where**: `job.py`, `Job.pool` and `Job.room`; `PLAN.md`, "The pilot" (the 174 GB reserve, "the
shards' private memory can't push the leaf tables out of the cache"); `judged.json`, `slots` and
`memory`.

**What**: `room()` only asks whether `MemAvailable` is at least 174 GB at the moment a shard
starts. `pool()` starts shards in one pass of its loop while cores are free, and a process that
has just been spawned hasn't allocated anything yet. So with about 500 GB available, all 64 slots
fill within the first tick: the R+ against B0 shards first, and then, as they finish a few
minutes later, about 63 S and S_pf shards within a couple of minutes of each other. The test
`test_the_memory_gate_runs_one_at_a_time_when_memory_is_short` shows exactly this: with memory to
spare, every task starts together. After that, nothing limits how much the shards grow. The lab's
T shards peaked at 5.57 to 8.35 GB at stations (`../b_lab/cloud/CLOUD.md`, the fourth launch). At
64 x 6 GB plus the 125 GB of mapped files, the machine runs out of its 512 GB. With no swap,
the kernel then evicts the leaf tables' clean pages. Every leaf lookup becomes a random read on a
4,000-IOPS disk, so the run times disk reads and burns the cap on few hands. Or the OOM killer
takes a shard, and a second kill of the same shard ends the run (exit 2; every later start refuses,
see M6). The plan's stop ("a private memory peak that would leave fewer than 32 shards at once")
does nothing between 33 and 63. The pilot has the same exposure, and thrashing there would also
distort the rates the judged projection is built on. LAUNCH.md's human check at 470 GB is the only
guard.

**Fix**: before the pilot if possible, and in any case before the judged run:
- A per-shard reservation in the gate. Add a config value `memory.shard_gb`, the expected private
  peak of a shard. Start a shard only if `MemAvailable` minus the growth still due from the
  running shards (each shard's `shard_gb` minus its current private memory, from the sampler)
  minus the new shard's `shard_gb` is at least `reserve_gb`. In the judged run, `shard_gb` is a [P]
  value: the pilot's largest private peak among the S and S_pf shards, times 1.25. Fix that rule
  now.
- Or the cruder version: a [P] `pool_slots` = min(64, floor((usable memory - mapped files - 48
  GB) / shard_gb)). It must be separate from the cores the builds use. Today `self.cores` sets
  both the leaf build's `--threads` and the pool, so lowering `slots` would also slow the leaf
  build, which is most of the cost.
- Record each shard's major page faults (`ru_majflt` from the `wait4` usage the pool already
  reads) in its done file and in the summary. Add "major faults on S shards more than a few
  thousand a shard" to the pilot's stops, so that thrashing shows up as a number.
- Correct the PLAN.md sentence that says the reserve protects the cache.
- Project the shards' cost at the slot count this allows.

### B2. The judged run's download would fetch the kept tables

**Where**: `PLAN.md`, "Before the launch" (the judged LAUNCH.md is to be "the pilot's, with the
judged names ..."); `LAUNCH.md` step 6:
`artifacts --download ~/s1b-r0s/results --only 's1b-r0s-*'`.

**What**: with `keep`, the judged run's artifacts include `s1b-r0s-strategy-1024000000.bps.leaf`
(117.8 GB) and `.pfleaf` (1.36 GB), and both match `s1b-r0s-*`. Run on Kevin's Mac, step 6 would
download about 119 GB from the bucket over the internet. That is about $14 at Google's internet
egress price of about $0.12 a GB, outside `BUDGET_USD` and more than the judged run's central
cost. The plan says the Mac has about 12 GB free, so the download would fill the disk and fail
partway.

**Fix**: in the judged LAUNCH.md, keep the kept tables out of every download. `--only` takes one
glob, so use two, `--only 's1b-r0s-[!s]*'` and then `--only 's1b-r0s-s[!t]*'` (the second gets
sources, speed, speed-set and summary). Or add an `--exclude` to `tools/cloud artifacts`. Add a
line saying the kept tables are never downloaded, and a step that lists the artifacts' sizes
before any download.

## Should fix

### S1. A recreate in another zone loses the leaf's parts

**Where**: `cloud-s1b-r0s-judged.env.example` (`ZONES` lists four zones,
`RECREATE_AFTER_FAILED_STARTS` left at its default of 3; the comment "the leaf's parts stay on the
machine's disk (kept through a Spot preemption ...)"); `tools/cloud/control.py`, `decide()` and the
recreate branch (lines 384 to 386 and 1043 to 1053).

**What**: after a Spot preemption, if three starts fail for lack of capacity, the recovery loop
deletes the machine and its disk and creates a new machine in the next zone. The leaf's parts
live in the files folder and are not artifacts. The kept table file reaches the bucket only some
minutes after the build ends. So a recreate during the build, or before the upload, starts the
2.1 to 7.0 hour build again from nothing. With a cap of 1.25 times the central cost, the rebuild
would most likely use up the cap before any judged hand. Capacity for c4a-highmem-64 Spot is not
a given.

**Fix**: set `ZONES` to the one zone (`ZONES=us-central1-a`, or `RECREATE_AFTER_FAILED_STARTS` set
far above `MAX_RESTARTS`), so the loop only ever restarts the stopped machine. While it waits, the
stopped machine costs its disk, about $0.09 an hour. Check that `MAX_RESTARTS` doesn't end the run
while it waits for capacity. Do the same for route B's build machine. In "Cost", name a lost disk
as the case the cap doesn't cover.

### S2. The sizing rule targets SE_G, but the decision reads H

**Where**: `PLAN.md`, "Sizes" (N_T for SE_G at most 3.0) and "The reading" (the three outcomes on H).

**What**: the reading decides on H = S minus B0, and SE_H includes R+ minus B0's own spread. From
the lab's per-hand sd for G (588; 2.14 x sqrt(75,600)) and the Mac's for R0-P minus B0 (512; 2.5 x
sqrt(42,000)), SE_H at 5,400 hands a table lies between about 2.9 and 4.9, depending on the two
terms' correlation (-0.5 to +0.5). At SE_H 4.0, the outcomes would be:
- if f = 1 (H about -4.9): "can't tell" about 58%, "falls short" about 36%, "closes the gap"
  about 6%;
- if f = 0.5 (H about -11.6): "falls short" about 91%.

So the run settles the question clearly only if the transfer is poor. If it is good, the most
likely reading is "can't tell". At 12,000 hands a table (SE_H about 2.7 with no correlation),
"falls short" at f = 1 rises to about 66%. The rule's reason, "f = 0.5 and f = 1.0 are 2.2 SE
apart", is about f, which decides nothing.

**Fix**: the pilot plays b and t on the same decks, so it measures the per-deck sd of H directly.
Either size N_T so that SE_H is at most a stated target, or keep the SE_G rule and give Kevin,
with the cap, the probability of each outcome at f = 0.5 and f = 1.0 at the proposed N_T and at
12,000, each with its cost, so he buys the precision knowingly. Fix the choice now; only the
pilot's sd is a [P].

### S3. H has no reader, and the partial-read rule can select shards by their duration

**Where**: `PLAN.md`, "The statistic", item 3, and "If the cap or anything else stops it";
`tools/shards.py`, `merge_tables`.

**What**:
- `shards.py tables` refuses files whose `other` or `base` differ, and it has no counterpart to
  lbr6's `--minus`. So nothing in the repo computes H, its per-deck SE, Fieller's interval or the
  three-way reading. Whoever writes the reader after the data is in will have choices to make:
  which figure, how to pair, how to treat a missing shard.
- `_contiguous` requires every table's hands to run from 0 with no gaps, so a partial read that
  isn't a prefix raises an error.
- The plan's partial rule, "the shards whose index is done at all seven tables", can pick a set
  that isn't a prefix. The claim that "every table and arm is within one shard of the others"
  doesn't hold. With 64 slots and a per-hand cost that differs about tenfold between tables
  (stations and nits against tags and lags, `dry_run/README.md`), cheap tables run several indices
  ahead, and a slow shard can still be running after later indices have finished. Which indices
  count would then depend on which shards had finished at the stop, and a shard's duration follows
  its hands (more postflop searching takes longer, and is where S gains). That is a possible
  selection bias.

**Fix**:
- Write the reader now. For example, `shards.py tables --plus FILES` (the b files paired to the t
  files deck by deck, as lbr6's `--minus`), plus a summary script that prints G, H, R+ minus B0, P,
  f with Fieller's interval, the per-table pattern and the three-way reading.
- Test it on the dry run's shard files. Record its sha256 in PLAN.md before the launch, as AIVAT's
  estimator is frozen.
- Make the partial rule a prefix: for each arm, the indices 0 to K-1, where K is the first index
  not done at all seven tables. An index lost to a shard that failed twice is left out at every
  table and named, and the indices after it still count.
- Correct the "within one shard" sentence.

### S4. A stop shares its loss between t and p

**Where**: `job.py`, `Job.order` (key `(2, k, ci, rank)`); `PLAN.md`, "What runs", item 4.

**What**: at each index k, the order runs t at every table and then p, so t and p advance
together. P is reported only, and H depends on t. If the cap or a stop ends the run early, about
half of the hands lost come out of the decision's precision.

**Fix**: run every t shard before any p shard (key `(2, ci, k, rank)` for the comparisons after
`first`). A complete run is unchanged. A stopped run then keeps H at its planned size and loses P
first. Say in the plan that this is the order.

### S5. Whether S_pf stays is circular with the cap

**Where**: `PLAN.md`, "Sizes" ("S_pf is in if the projection with it is at most the cap Kevin
sets") and "The cap" (the central projection for "the arms in", times 1.25).

**What**: the cap is computed from the arms that are in, and p is in if its projection fits that
cap. So p always fits. As written, the rule leaves the choice to whoever proposes the cap.

**Fix**: propose two caps to Kevin, S alone and S with S_pf, each the central projection times
1.25, and let his choice decide p. Or fix a number now, for example "p is in if the central
projection with it is at most $16" (times 1.25, that stays within the $20 stop).

### S6. What follows the R+ minus B0 check isn't fixed

**Where**: `PLAN.md`, "The reading", "A check" ("If \|z\| > 3, it goes to the manager as a question
before H is used").

**What**: whether H is then used, replaced (for example by the Mac's -18.3 plus G) or set aside
would be decided after the figures are seen.

**Fix**: decide it now. My suggestion: H stays the reading whatever the check gives, since S and
B0 are compared on the same decks here and the Mac's figure is on other decks. The check is
reported beside H with its diagnosis. If a mismatch should instead downgrade the reading to "can't
tell", say so now.

### S7. Unknown-cost trade-offs go to Kevin after the result

**Where**: `PLAN.md`, "Safeguards", 1 ("Each trade-off below goes to Kevin with the result"), rows
a to d.

**What**: safeguard 1 sends any trade-off whose cost is unknown to Kevin before it is adopted.
Here a to d are adopted for the measurement itself. (a) in particular, S's iteration counts
calibrated by time on the lab file and not re-checked at k200, could make H understate (b). A
"falls short" reading could then retire (b) because of a setting. Its "how measured" column,
seconds a decision, measures speed, not the play cost.

**Fix**: put rows a to d in the cap proposal, so that Kevin accepts them with the cap. If the
engine reports the solves' exploitability at the end of their budgets, report it from the speed
run beside the lab's as a measurement of (a). Otherwise say plainly that (a) is unmeasured.

## Minor

- **M1. The rule's arithmetic.** At the lab's 588 a hand, 5,400 hands a table gives SE_G = 588 /
  sqrt(37,800) = 3.02, over 3.0, so the rule as written gives 6,000, not 5,400 ("Sizes";
  `judged.json`'s placeholder; the cost table). The shards cost about 11% more.
- **M2. The speed run under load.** The lab's speed run was on "the container alone"
  (`../b_lab/results_n/README.md`). The judged run's speed run runs beside 63 shards, so it is not
  "as the lab's". Since speed is reported, not gated, either say in the report that it ran under
  full load, or run it alone after the shards, with its machine time listed as a cost.
- **M3. The leaf's projection from the pilot.** At 250,000 deals a part walks for about 1 to 2 s,
  and `part_seconds` includes each part's fixed work (setting up and reducing about 1 to 2.6 GB of
  sums for 256 nodes at 16 lanes). Multiplying by 64 then overstates the 16M build, perhaps by tens
  of percent. That overstatement could move the route choice, push S_pf out, or trip the $20 stop.
  Name the bias in the projection, and fit a fixed part plus a per-deal part if the pilot's part
  lines allow it.
- **M4. The 117.8 GB upload.** It is one object through `gcloud storage cp` with tools/cloud's
  3,600 s timeout, and it holds the supervisor's upload lock, so shard results wait behind it.
  Nothing this size has gone through the pipeline before. Add the upload's log line ("uploaded
  ... s1b-r0s-strategy-...leaf (..., N s)") to the judged LAUNCH.md's watch list, and treat a failed
  or repeated upload as a stop.
- **M5. Route B's reuse settings.** The play run's `REUSE_ARTIFACTS` isn't written yet. A broad
  `s1b-r0s-*` would also bring the build run's `s1b-r0s-job.json`, and the job would refuse it
  (another config) after a paid boot. Write it now, for example `<build run>:s1b-r0s-*leaf*` (both
  records, both kept files, their `.err` logs) beside Mark 3's entry.
- **M6. A failed shard plus a preemption ends the run.** `check_job` refuses every start once any
  `.failed.json` exists. If a shard fails twice early and the machine is later preempted, the
  restart refuses and the shards not yet played never run. Either let a restart go on with the
  other shards (and still exit 2 at the end), or make "a shard failed twice" a stop in the judged
  LAUNCH.md, as it is in the pilot's.
- **M7. Pre-register two reported figures.** H_pf = (R+ minus B0) + P per deck, so that the figure
  exists if Kevin picks S_pf for S1b. And S_pf minus S = P minus G per deck, paired on Mark 3,
  which is the question option B ($16) was to answer at lab scale, here for free. Both are reported
  and decide nothing.
- **M8. Small checks.**
  - `check_config` accepts `"build": "TO BE SET: the launch commit"`; refuse a build that isn't 40
    hex digits.
  - `test_the_judged_draft_is_the_plan` fixes `differ` to a set without `comparisons` and
    `agents`, so dropping p (a [P] outcome) needs a test change after the review. Write the test
    to accept both forms now, and `memory`/`pool_slots` if B1's fix adds a [P].
  - Storage: record the kept tables' $2.40 a month in MANAGER.md's spend line as it accrues, and
    name when they are deleted (for example, if S1b's (b) launch isn't approved by a given date).

## Checked, no finding

- **H**: with b and t on the same seeds and `--first-hand` in whole decks, `--save` keeps absolute
  deck numbers, so the two runs pair deck by deck. Each per-deck "replayed 6 times" value is
  unbiased for its difference, so their sum is unbiased for S minus B0. The SE from per-deck sums
  is the right cluster SE. Pooling all decks of all tables into one unit set, rather than
  stratifying by table, changes the SE negligibly: the between-table variance is about 0.03% (G)
  and 0.2% (R0-P minus B0) of the per-hand variance.
- **Signs**: `compare.py R` against base `{}` is R+ minus B0, and `compare.py S --base R` is S minus
  R+.
- **B0**: compare.py's base `{}` is `TUNING`'s defaults in `app/poker/advice.py`, which is among
  the hashed sources.
- **Opponents**: training tables only. The pilot test asserts `TUNING_TABLES` and no
  `HELD_OUT_TABLES`, and the judged test ties the judged names to the pilot's.
- **Seeds**: 1,301,566 to 1,301,590 are registered (`s1b0-r0-search`) and disjoint from earlier
  blocks.
- **S**: the lab's S letter for letter (the test compares it with `job-4.json`).
- **Load doesn't change play**: the searcher's budgets are counts (`iters`, `miters`, `min`,
  `mmin`). A seat's options don't offer the clock guard, which is off by default (`seat6.rs`,
  module notes; `six.rs`, `clock: None`).
- **The leaf build**: the same tables bit for bit whatever the threads or parts (`search/README.md`),
  and `search leaf --work` resumes from its checkpoint without a flag (`search.rs`, `leaf`). So
  route B and restarts change no play.
- **Sources**: the job's digests cover everything compare.py imports (compare, simulate, hidden,
  luck, app/).
- **Names and the cap**: no project, bucket, account, email or personal path in the folder or the
  job. `BUDGET_USD` is empty for Kevin. The pilot's cap is $4.80.
- **Safeguard 2**: the pilot is paid because no $0 route can hold the 117.8 GB tables, which the
  plan states as a technical limitation. The lab's $0 T run already played S against every table
  kind with their own sizes.
