# S1a: the repair screen on Mark 3 (pre-registration and plan)

Pre-registered 3 Dec 2026, before any launch (`experiments.md`, "S1a: the repair screen on Mark
3, pre-registered", holds the same rules). Kevin decided on 3 Dec 2026 (relayed by Manager
Fred) to run the S1a repair screen on Mark 3 on the cloud: ROADMAP 4.1 items 2a, 2b and 6, the
gates table's row "S1a, play-time fixes". Kevin approved its $9.50 cap and it ran once, on 3
Dec 2026: the result is the next section; everything after it is the plan as pre-registered.
The job is `tools/s1a_screen/job.py` (its docstring has every step), the config `screen.json`,
the settings example `cloud-s1a-screen.env.example`, Kevin's Terminal brief `LAUNCH.md`, the
free check `free_check/`.

## Result (3 Dec 2026)

Run once, as pre-registered, from Kevin's Mac with the $9.50 cap: launched about 18:35 UTC, the
job done 19:33 UTC; 76 of 76 steps, no crash, restart, preemption or warning; about $1.17.
Mark 3's sha256 in `screen-plan.json` is the registered `0b20bc0b...17445`; the purified file's
is `a78da712...6b3f3`. Source: `screen-summary.md` as Kevin pasted it to Manager Fred (the
bucket's name removed). The 92 result files and their `sha256.txt` (92 lines) are on Kevin's
Mac in `~/s1a-screen/`, not yet in `results/`. To commit there when Kevin sends them (Manager
Fred, 3 Dec 2026): `screen-summary.md`, `screen-summary.json`, `screen-plan.json`,
`screen-post.json`, `screen-job.json`, `screen-arena-*.json`, `screen-lbr6-*.json` (not the
CSVs), `screen-latency-*.json` except `screen-latency-set.json`, `screen-memory.json`,
`screen-peaks.json`, and `sha256.txt` (the sha256s of all 92). The rest, about 0.3 GB (mostly
the 49 `screen-tables-*.json` of about 6.5 MB each, too large for git), stay in the bucket,
which keeps all 92.

**The screen's rule recommends NP (`never_all_in` with purification) for S1b's combination.
P's pooled tables are not shown no worse (rule 3's flag, safeguard 1), so P went to Kevin.
Kevin's decision, 3 Dec 2026 (Option A, relayed by Manager Fred): N and P go into S1b's
combination; L is screened out.** His words: "Prioritize strategic robustness over marginal
gains against our existing practice opponents." His conditions, verbatim:

- Evaluate P independently through ablation.
- Measure performance against each opponent type separately, not just the aggregate.
- Test against all available exploiters.
- Repeat results on fresh seeds.
- Preserve the existing 2.5 SE promotion requirement.
- Investigate any opponent-specific regression exceeding 2 bb/100.
- Do not permanently promote P unless its robustness improvements justify the performance trade-off.

Nothing is promoted: S1b's gate and leave-one-out judge the combination, under these
conditions.

LBR6-wide-T against Mark 3: +344.1 ± 3.5 bb/100 on all-in equity (A6 +345.4 ± 2.7), 50,000
deals. Purification changed 94,107,380 of 144,732,879 information sets, mean moved 0.197.

| Arm | Tables, arm - Mark 3 | LBR6 De (equity) | Arena | Verdict |
| --- | ---: | ---: | ---: | --- |
| N | +21.79 ± 0.74 | -13.4 ± 3.4 | +0.22 ± 0.29 | survives |
| L | -1.25 ± 0.31 | +14.6 ± 1.4 | | screened out |
| P | -0.41 ± 0.76 | -11.0 ± 2.4 | +2.49 ± 0.25 | survives; flag: tables not shown no worse |
| NL | +20.37 ± 0.78 | -8.9 ± 3.4 | | survives |
| NP | +21.15 ± 1.04 | -23.8 ± 3.9 (A6 -27.3 ± 3.2) | +2.49 ± 0.25 | survives |
| LP | -0.42 | -11.0 | | survives; flag as P |
| NLP | as NP | as NP | as NP | survives |

Blank cells weren't in the summary as relayed. The arena can't see N or L, so L and NL play it
exactly as N does, and LP and NLP as P (as in the free check).

| Arm, per table | mixed | stations | nits | tags | lags | maniacs | fish247 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| N | +21.62 | +0.35 | +8.34 | +15.36 | +30.94 | +74.89 | +1.02 |
| NP | +17.56 ± 2.57 | +8.28 ± 3.50 | +2.37 ± 1.22 | +11.32 ± 1.62 | +31.94 ± 2.68 | +78.06 ± 4.42 | -1.49 ± 1.59 |

What it says:

- **N carries the gain**: tables +21.8 ± 0.7 (Kevin's Mac on Mark 3: +24.5 ± 2.8; the free
  check's lab file: +26.1 ± 4.7), most of it at maniacs, lags, mixed and tags, and it makes Mark
  3 harder to exploit (De -13.4 ± 3.4).
- **L regresses**: tables -1.25 ± 0.31, and LBR6-wide-T wins 14.6 ± 1.4 bb/100 more against
  it. It has no discovery and fails the no-loss guard (-1.25 + 1.96 x 0.31 = -0.64, under 0).
  Beside N it costs too (NL +20.37 against N's +21.79; De -8.9 against -13.4); beside P it
  changes almost nothing (LP as P, NLP identical to NP), as in the free check.
- **Te**: L passes the provisional exploiter guard (14.6 + 1.96 x 1.4 = 17.3, under 20) although
  it is clearly more exploitable. It decided nothing here (L had no discovery), but Te = 20 is
  loose against an effect of this size: for Kevin when he fixes Te (ROADMAP 2.2).
- **P trades table results for robustness**. It is harder to exploit (De -11.0 ± 2.4 alone; NP
  -23.8 ± 3.9 against N's -13.4) and wins in the arena against five Mark 3 (+2.49 ± 0.25). Its
  tables are flat to negative: -0.41 ± 0.76 alone, -0.64 ± 0.80 beside N, with 95% lower bounds
  under -2 bb/100 at mixed, nits, tags, lags and fish247. Pooled, x - 2.5 SE = -2.31: not shown
  no worse, a possible cost over 2 bb/100 against the training tables, so safeguard 1 sends it to
  Kevin before S1b adopts it. NP at fish247: -1.49 ± 1.59 (lower bound -4.61; N alone +1.02).
- **Off the tree** in the arena: 0 for every file (as designed).
- **Decision speed** (one thread; reported, never a gate): p50 0.009 ms, p99 0.013 ms, worst
  0.509 ms (NLP), 0 fallbacks, 0 deadline violations.
- **Memory**: the engine's peak 6.4 GB; the machine's 5.5 GB in use at the Python steps' peak.

**Cost against the projection**: about an hour from launch to finish and $1.17, against the
free check's central 2.8 h and $4.22. The tables took 894 s (projected about 3,400) and the
eight LBR6 readings 1,188 s (projected about 4,600): 2.4M hands in 1,188 s is about 32 hands a
second a thread against Mark 3 on c4a's cores, four times the stand-in's 7.9 in a cloud
session's container. For the next projection on this machine, use about 30.

Open: the result files listed above into `results/` when Kevin sends them.

## What it decides

**A screen, never a promotion.** Mark 3 (the 1,024M `six-lean` file) is never promoted with
these fixes. The arm that passes the screen goes into S1b's combination, where S1b's gate and
leave-one-out (ROADMAP 2.9) judge each fix. The development tables never choose them, and the
held-out tables are not used at all (the job refuses them by name).

## The fixes and the arms

Each fix is a play-time setting of Mark 3, off by default:

| Letter | Fix | How the job plays it |
| --- | --- | --- |
| N | `never_all_in` (item 2a): a raise that isn't all in is never read as the menu's all-in where the menu has another raise | `FILE?read=never-all-in` (`blueprint::ReadRules`) |
| L | `last_node` (item 2b): off the tree, play the stored strategy of the last decision point where the seat acted, instead of checking or calling | `FILE?read=last-node` |
| P | purification (item 6, `IDEAS.md` A5): play the most likely action at every information set | `blueprint post-process --how purify` writes `purified-strategy-1024000000.bps` on the machine (never uploaded; a new machine writes it again and its sha256 must be the same) |

Kevin asked for each fix **alone and together**, "so we know which one carries the gain and
whether one regresses". So there are seven arms, every combination: N, L, P, NL, NP, LP, NLP.
Each arm is measured against Mark 3 as built on the same seeds. Read rules are joined in
`ReadRules`' order (`never-all-in+last-node`); an arm with P plays the purified file with its
read rules.

What we know before the run: N on Kevin's Mac, the seven training tables at 6,000 hands each,
**+24.5 ± 2.8 bb/100 pooled** (`runs/s0/mac_mark3/results/split/split.txt`). L and P on Mark 3:
nothing yet. Purification may make Mark 3 easier to exploit (A5's concern), which is why
LBR6-wide-T must read it.

## What is measured

| Condition | Measure | Size | Seed |
| --- | --- | --- | --- |
| T, the training tables | `tools/compare.py`: the arm in the app's seat against Mark 3 in the same seat on the same hands (duplicate, replayed 6 times), Mark 3 memory-mapped. Each of the seven training tables (`mixed`, `stations`, `nits`, `tags`, `lags`, `maniacs`, `fish247`) on its own decks. Pooled on the "replayed 6 times" figure, each deck of each table one unit (as G4) | 40,000 hands a table, 280,000 an arm | table i on 1,301,101 + i |
| E, LBR6-wide-T | `lbr6 --settings wide-t` against Mark 3 and against each arm, on one seed (per-deal keyed randomness, so the eight readings pair by deal). De = (what LBR6 wins against the arm) - (against Mark 3), deal by deal, on all-in equity; A6 beside it | 50,000 deals (300,000 hands) a reading, 8 readings | 1,301,111 |
| A, the arena | `blueprint table-match`: the arm at one seat among five Mark 3, both mapped. The plain figure decides; AIVAT is reported (these settings are outside its validated configurations) | 1,000,000 deals an arm | 1,301,121 |
| Decision speed (reported, never a gate) | `blueprint latency`: one decision set recorded with Mark 3 against the bots `tag`, `tag-loose`, `mixed`, `mixed-loose`, `random` (every street), then each agent (Mark 3 and the seven arms) timed on it: one thread, deadline 10,000 ms, guard 9,500 ms, fallback call. p50, p95, p99, worst, fallbacks, deadline violations | 2,000 deals | 1,301,131 |

## The rules (fixed before the run)

1. **Fourteen p values**, two an arm, one-sided: p_T = 1 - Φ(x_T / SE) (the arm better on the
   tables) and p_E = Φ(De / SE) (LBR6 wins less against the arm). Read together by
   **Benjamini-Hochberg at q = 0.10**: with the 14 sorted, k the largest rank with p_(k) <= k
   q / 14, the k smallest are discoveries.
2. **An arm survives** when at least one of its two p values is a discovery and it passes every
   guard:
   - **tables, no loss shown**: x_T + 1.96 SE >= 0;
   - **the exploiter condition** (ROADMAP 2.2): De + 1.96 SE < Te, with Te = +20 bb/100, Kevin's
     example, **provisional** (Te isn't adopted until the pilot; EVALUATION.md section 6 uses the
     same value for LBR6-wide-T);
   - **arena no worse**: x_A - 2.5 SE > -2.0 bb/100 (the no-worse bar, CLAUDE.md).
3. **The tables' no-worse bar is a flag for Kevin, not a guard.** At 40,000 hands a table the
   pooled SE is about 1.1 (the Mac's 2.8 at 42,000 hands, scaled). An arm with no table effect
   passes x - 2.5 SE > -2 with chance Φ(2 / SE - 2.5), about one in four. A fix that only makes
   Mark 3 harder to exploit would then be lost three times in four, and false exclusions are the
   costly error in a screen (S1b's leave-one-out catches a false inclusion). So an arm whose
   tables don't show no-worse keeps its verdict but carries a flag: **a possible cost over 2
   bb/100, for Kevin before S1b adopts it** (safeguard 1). An arm with a table discovery passes
   the bar automatically.
4. **Fix-level recommendation.** A fix passes when its own arm survives. The arm of every
   passing fix together (for example NL) is recommended for S1b's combination if it survives
   too (the fixes don't spoil each other). If it doesn't, the survivor made only of passing
   fixes with the highest pooled table figure (fewer fixes on a tie). If no fix passes alone,
   none is recommended; a combination that survives without its parts goes to Kevin.
5. **Flags for Kevin**, whatever the verdict: a table whose 95% lower bound is under -2 bb/100,
   the tables' no-worse bar failed (rule 3), LBR6's deal rows not matching its report, any
   illegal action.
6. **Reported, never judged**: each fix's effect in each context on the tables, hand by hand (N
   alone, N given L, N given P, N given LP, and the same for L and P), the per-table figures,
   A6, AIVAT, the off-tree shares in the arena, decision speed.
7. **The figure quoted.** The screen's figure is never quoted as the gain (no winner's curse,
   EVALUATION.md): S1b's gate measures the combination on its own seeds.

**Fixed once the run starts**: nothing is measured again. A result that misses is not run
again with more hands, deals or other seeds; the job refuses another config on the same run
(its `screen-job.json` holds the config's text). A Spot preemption restarts only the step that
was running, from its start, on the same seeds.

## Sizes and power

| Condition | SE an arm (expected) | What it detects |
| --- | --- | --- |
| Tables, pooled | about 1.1 bb/100 (N on the Mac: 2.8 at 42,000 hands; P changes every mixed decision, so its SE may be larger) | at 80% power, a gain of about 3.6 bb/100 when only one p value is a discovery (z 2.45 at 0.10 / 14), about 2.3 when all are (z 1.28); the roadmap's row says about 4. A true loss of 4 is screened out 96% of the time, of 2 about 46% (and flagged, rule 3) |
| LBR6-wide-T, De | unpaired, at the lab's sd a deal (889, `runs/s0/lbr6.md`): 5.6 bb/100. Paired by deal: less, by the correlation the free check reads | the exploiter condition needs SE(De) <= 5.6 for Te = 20 (Te >= 3.6 SE, ROADMAP 2.2). At twice the lab's sd and no pairing gain, SE 11.4, and an arm as robust as Mark 3 would fail it about 58% of the time: the free check reads the pairing on the lab file, and the result is reported with its SE. **The free check**: correlation 0.47 to 0.88 on the lab file, SE(De) at 50,000 deals 1.8 to 3.6 (1.1 to 3.2 on the stand-in's sd), under 5.6 for every arm |
| Arena | about 0.32 bb/100 (G4: a blueprint at one seat, sd 320 a deal) | an arm with no effect passes the no-worse bar with chance about 1 |

## Safeguard 1: the trade-offs

| Choice | Saves | Possible cost to play | Measured how |
| --- | --- | --- | --- |
| 40,000 hands a table (the roadmap's row), not more | about 2 hours of the machine for every doubling | a real gain under about 3.6 bb/100 may be missed; a fix that costs up to about 2 bb/100 on the tables may pass (flagged, rule 3). Not adopted on this: S1b's gate judges the combination | the pooled SE in the summary; the per-table 95% bounds (flags) |
| LBR6-wide-T, 50,000 deals a reading, one seed, no repeat | a second set of eight readings, about 1 to 2 hours | the exploiter condition may fail a robust arm if Mark 3's sd is far above the lab's (above). Never a false pass of robustness by more than Te's provisional 20 at 97.5% | SE(De) and the correlation in the summary |
| Te = 20 bb/100, provisional (Te not adopted, ROADMAP 2.2) | the pilot's time before the screen | an arm that LBR6-wide-T beats by up to 20 bb/100 more than Mark 3 may survive: **an unknown cost, so it goes to Kevin** (CLAUDE.md, safeguard 1). Mitigation: De is reported for every arm, and S1b's exploiter condition uses the Te Kevin fixes | De ± SE per arm |
| LBR6-wide-T, not wide-H | wide-H is never run before a gate (ROADMAP 2.6) | exploitation by sizes outside wide-T's set goes unmeasured | not measured (coverage, below) |
| The arena among five Mark 3 only (no B0 seats) | one arena an arm | play against other blueprints' sizes untested in the arena; N and L never trigger there (every bet is a menu size) | off-tree shares in the arena |
| No repeat on fresh seeds | half the run | a screen, never a promotion: S1b's gate and its repeat judge the combination | n/a |
| Spot machine | about 40% of the price | a preemption repeats the running step (at most an LBR6 reading, about 15 minutes) | the run's log |

## Safeguard 3: coverage

| Condition | Opponents | Bets off the menu | Tests |
| --- | --- | --- | --- |
| T, the tables | the seven training tables of rule bots (`tools/simulate.py`'s `TUNING_TABLES`), including `fish247` (247 Poker's bots as observed), `maniacs`, `lags` | many: G4's diagnosis found 12.6% to 25.8% of the 6M file's decisions off the tree at the held-out tables, most after a raise read as all in; the free check measured the lab file at these seven tables: 2.5% (stations) to 45.7% (maniacs) as built, 0.1% to 5.1% with N and L | N and L (they trigger here), P |
| E, LBR6-wide-T | a local best response at each seat, with the wide-T menu of sizes (limps, opens and raises off Mark 3's menu) | yes, by design: the sizes G4 showed matter | N and L against exploitation through off-menu sizes; P's exploitability |
| A, the arena | five copies of Mark 3 | none: every bet is a menu size, so N and L change nothing there (the free check's arena figures for N and L equal Mark 3's) | P (and that N and L do no harm when nothing is off the menu) |
| Decision speed | the five bots above, on every street | some (the bots' sizes) | every agent's time per decision |

**Not covered**: the held-out tables (by design: they never choose a play-time fix); B0;
people; adaptive opponents; LBR6-wide-H's sizes. Every condition meets opponents that bet off
Mark 3's menu except the arena, so no extra check against other play is needed (safeguard 3's
last sentence).

## Safeguard 2: the free check

At $0 in this container (4 cores, 15 GB), every step of the paid run end to end at small sizes,
on a lab blueprint: `free_check/README.md` (its config `free_check/screen-free.json`, seeds
1,301,201 to 1,301,240, `s1a-repair-screen-free-check` in `seeds.json`), with the timing that
projects the paid run.

## Safeguard 4

The estimate and the proposed cap are below. **Cost** says whether the plan exceeds $10.

## Seeds

`s1a-repair-screen` in `docs/research/seeds.json`: 1,301,101 to 1,301,200 (the roadmap's row,
"1,301,101 on"). Used: the tables 1,301,101 to 1,301,107, LBR6-wide-T 1,301,111, the arena
1,301,121, decision speed 1,301,131. The free check has its own range, 1,301,201 to 1,301,240.

## The machine, the files and the transfer

- **Machine**: c4a-highcpu-64 Spot in us-central1 (G4's machine: 64 cores for compare.py's 64
  workers, LBR6's 64 threads and the arena; 128 GB). It takes 64 of the project's 72 vCPUs (the
  global quota): no other 64-vCPU run may run beside it.
- **Disk**: 100 GB Hyperdisk Balanced, 4,000 IOPS, 1,000 MiB/s (G4's).
- **Files**: Mark 3 (`strategy-1024000000.bps`, 5,881,958,696 bytes, sha256
  `0b20bc0bfff93e8ed8d4398bd6ba47b2c8aa19495aac84e30f483fdb75817445`, from Phase 8's records)
  comes from the `six-lean-1` run's artifacts in the same bucket (`REUSE_ARTIFACTS`), and the
  k200 bucket tables (138 MB) from Kevin's Mac in the bundle, at the path Mark 3's header names.
  The bucket and the machine are both in us-central1: **no transfer charge**.
- **Checksums after transfer**: the job checks Mark 3's size and sha256 at its first start
  (and its size and modification time after a restart) and refuses another file (exit 2); the
  purified file's sha256 is recorded in `screen-post.json` and checked when a new machine writes
  it again; the bindings and the `lbr6` binary are kept with their sha256s
  (`screen-bindings.json`, `screen-build-lbr6.json`). After the download, `LAUNCH.md` step 6
  lists every result file's sha256 in the report.

## Cost

From the free check's timing (`free_check/README.md`, "Projection of the paid run", step by
step):

| Case | Machine hours | Dollars |
| --- | ---: | ---: |
| Central (the stand-in's rates at Mark 3's size) | 2.8 | $4.22 |
| Pessimistic (twice the replayed hands, LBR6 at 5 hands a second a thread, slower boot and arena) | 5.2 | $7.82 |
| Pessimistic and one Spot preemption | 5.8 | $8.79 |
| The lab file's rates throughout | 1.7 | $2.56 |

- **Machine**: c4a-highcpu-64 Spot in us-central1, $1.5133 an hour all in: the machine
  $1.4459, its IP $0.0025, the disk (100 GB Hyperdisk Balanced, 4,000 IOPS, 1,000 MiB/s)
  $0.0649. Google's prices of 27 Nov 2026; `LAUNCH.md` asks Kevin for today's Spot price.
- **Storage**: the results, about 0.35 GB (49 table files of about 6.5 MB, 8 LBR6 files of
  about 1 MB, the decision set, the bindings and `lbr6`), stay in the bucket: under $0.01 a
  month. The purified file is never uploaded; Mark 3 is in the bucket already.
- **Transfer**: the bundle up (148 MB) is free; the machine and the bucket share the region,
  $0; the results down to the Mac, about 0.35 GB of internet egress, about $0.04.
- **Proposed cap: $9.50** (`BUDGET_USD=9.50`; the dry run says it buys about 6.3 h, and the
  supervisor stops the trainer 15 minutes before the cap, so about 6.0 h of machine time). It
  covers the pessimistic case with one preemption. If the cap stops the run, the summary holds
  what was measured, and nothing is resumed or raised without Kevin.
- **Under $10**: the cap, the storage and the transfer come to at most about $9.55. Safeguard
  4's review isn't required by its $10 line; the manager decides whether to ask for one anyway.

## Monitoring and stop criteria

`LAUNCH.md`, steps 4 and 5: the job's progress line counts its 76 steps; the summary
(`screen-summary.md`) is rewritten after every step. Stop and ask Kevin on: a refusal (exit 2),
a failed step (exit 1), no new step for 60 minutes once the job has started, a WARNING or
crash, the machine's memory past 100 GB, or the cap stopping the run.

## Where the results go

On the machine, the job's folder; in the bucket, the run's artifacts (`screen-*`). Kevin
downloads them to `~/s1a-screen/` (`LAUNCH.md`, step 6); they are committed to
`docs/research/runs/phase8b/s1a/screen/results/` (the per-hand table files and the LBR6 deal
rows compressed, as G4's `g4-tables.tar.xz`), and the result goes into `experiments.md`.

Changed after the run (Manager Fred, 3 Dec 2026): only the files listed under "Result" go into
`results/`; the per-hand table files, the LBR6 deal rows and the decision set stay in the
bucket, with every file's sha256 in `sha256.txt`.
