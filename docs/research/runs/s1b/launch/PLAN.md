# S1b's full run on search: the launch plan (draft, 8 Dec 2026)

A worker for Manager Fred. **$0: nothing here is launched, rented or paid.** Option 1 of the
S1b.0 decision note (the full S1b run) is on hold by Kevin's decision of 7 Dec
(`../b_lab/pf/NEXT.md`). This plan and its pipeline exist so that, if he says go, the run can
start the same day. bb/100 throughout, ± one standard error. Placeholders are in **[brackets]**
and listed in "Switches and placeholders".

## In short

- **What runs.** Candidate (b) at full scale, as ROADMAP 4.3's (b) row has it: the searcher on
  R0-P (Mark 3 with the never-all-in and near-all-in read), with no new blueprint. It runs in
  three launches on one rented machine type: **A** the bench, **B** the leave-one-out, **C** the
  gate with its repeat and the reported rows. The searcher is a switch, S or S_pf, and
  **[B]** option B's result picks it.
- **The pipeline is ready at $0.** `tools/s1b_launch/` (make_config, job, read) runs under
  `tools/cloud`'s trainer contract. It has 113 tests on stand-in tools (with q, j, r and s,
  8 Dec) and a dry run of every step on the real engine in a container, at the launch commit
  (`dry_run/README.md`). The steps that still need the rented machine's image are listed under
  "The pipeline", with a proposed image dry run, D0 (about $2.30).
- **Its engine part is PR #228, held** (8 Dec): r0_search's pilot.json and judged.json pin the
  digest of the whole `engine/` tree, so every engine change of this work (`first_deal` for the
  B0 arena's shards, `mcache`, A6's tests, row u) is in #228, merged only once r0_search's runs
  have launched or its configs are remade. No launch here runs before #228 is in main.
- **It does not fit the money.** At the central rate the cheapest form is about **$168**
  (bench $2.77, pilot-sized leave-one-out $33.88, the gate with the exploiters read by row s
  $131.11; $184 with row j's paired sizing alone). The run as
  registered is about **$2,760**, and about **$78 or less** is left. 89% of the gate's CPU is
  the three exploiters reading the searcher. ROADMAP 4.3's (b) estimate ($20 to $65 at
  10 bb/100) left the exploiters out. Kevin's options are in "The money".
- **The $0 profile and savings** (8 Dec, `PROFILE.md`): the exploiters' cost is the searcher's
  re-solves for the bets LBR6 weighs, nothing left to share. Two exact savings are built (the
  manager's, 8 Dec): the strength conditions first (row q, option 8), which makes a failed
  gate cost about $41 in C instead of $253 with every condition as registered, and the
  solver's matched strategy kept (row u, in held PR #228), bit for bit, which cuts C's CPU on
  LBR6 by 2.6% (fcpa6) to 5.0% (wide-T). **Kevin approved rows j, r and s and declined t**
  (8 Dec 2026, on the manager's recommendation); j, r and s are built (`--exploiters`), and the
  C2 command applies the manager's rule: the cheapest of the three at A's measured sds,
  correlation and rates, fixed in the pre-registration (at the planning figures, s, the
  control variate on j's pairs). v is unmeasured. "The money" opens
  with all of them on one screen.
- **Scope** (the manager confirmed it, 8 Dec): (b) at full scale on R0-P, with the searcher
  switch and the gate-size switch. The decision note's option 1 quotes $67 to $89, which are
  ROADMAP 4.3's (a) and (c) training rows. This plan trains nothing.
- **r0_search is its input** (the manager, 8 Dec; PR #224, `runs/s1b/r0_search/`). Its pilot
  and judged run measure search on R0-P against B0 at the training tables at full scale. That
  result sets the transfer factor (what (b)'s lab gain becomes on Mark 3) and the cost per hand,
  and its judged run builds and keeps Mark 3's leaf tables, which every launch here reuses
  ("Switches and placeholders", [R0S]).

## Switches and placeholders

| Switch or placeholder | What it sets | Decided by | Default in `make_config` |
| --- | --- | --- | --- |
| **[B]** `--searcher S\|S_pf` | C: the lab's S, or S_pf (S with the two-player preflop search) | option B's result ($16, cap $20, on hold) | none: it must be given |
| **[EDGE]** `--edge 5\|10` | the strength conditions' size, bb/100 | Kevin, ROADMAP question 29 | none: it must be given for the gate |
| **[PAIRED]** `--exploiters unpaired\|paired\|neyman\|control`, `--sd-from` | the exploiters as registered (47,000; 43,000; 43,000 deals a side, unpaired), or sized and read from the bench's sds: paired (row j), neyman (row r) or control (row s) | Kevin: j, r and s approved, t declined (8 Dec 2026, on the manager's recommendation); the manager: `cheapest` of the three at A's measured sds, correlation and rates, the rule fixed in the pre-registration (`LAUNCH.md`) | unpaired (the registered sizing; the launch command names `cheapest`) |
| **[LOO]** `--loo-hands`, `--loo-deals`, `--loo-arena` | the leave-one-out's sizes | Kevin (registered sizes unaffordable, safeguard 1, row f) | 10,800 hands a table, 12,000 deals, no arena |
| **[REG]** `--regression-hands` | C against R0 at every table | Kevin (registered 100,000 a table, safeguard 1, row g) | 6,000 |
| **[R0S]** | r0_search (PR #224): (1) the transfer factor, its full-scale gain of C against R0-P at the training tables over (b)'s lab +13.44; (2) the cost per hand, its CPU seconds a hand of S on Mark 3 over the lab's 2.46, which replaces `--factor` until A measures every kind; (3) Mark 3's leaf tables, kept by its judged run (`--kept`) | r0_search's runs | the factor 2 (5 slow); build the leaf in A if not kept |
| **[BENCH]** | the measured CPU seconds a unit, private memory peaks and paired sds, replacing the lab's | launch A | the lab's rates times `--factor` (central 2, slow 5) |
| **[SPEND]** | money left of the $100 | `MANAGER.md`, "Spend" | about $78 (below) |
| **[CAP]** | each launch's `BUDGET_USD` | Kevin, launch by launch | none |

Anything that depends on option B or on r0_search's direct measurement is a placeholder above
and nowhere fixed below.

## The agents

> **Correction, 22 Dec 2026: C must not launch as this table writes it.** C's multiway setting
> (`multi=average` with 6976/33984/4096 and exact-hand keys) is defective: a median of 3 regret updates
> for the played hand, and 24.0 ± 7.4 bb/100 lost among copies of its blueprint
> (`../multiway_fix/RESULTS.md`, 17 Dec; diagnosis in `../blueprint2/route_l/free_check/diag/`). The
> same goes for CN and CP, which keep that setting, and for S_pf. `make_config --searcher S|S_pf`
> refuses to write it since 23 Dec 2026, and the job and the reader refuse a config that has it
> (`tools/multiway_guard.py`; until then the tool still wrote it). `--multiway off|fix` writes a
> repaired one. No config may be launched until C has the setting that
> `../searcher_check/PLAN.md` chooses (S_off, `multi=off`, or S_fix, `mcache=32&mfocus=on&mkeys=bucket`)
> and this plan's exploiter budget is redone for it. The rest of this plan stands as written.
>
> **23 Dec 2026:** Mark 3's 4,096M file is S1b's base candidate (`../blueprint2/m4r/`), so
> C's file and leaf tables change with it if a searcher goes forward. `../searcher_check/PLAN.md` offers two ways to
> choose the setting: on that file, with its own leaf tables, or first on R+, whose tables exist until
> 12 Jan 2027. On either, C is named only once LBR6 has read S_off on the file S1b would use.

`make_config.agents()`. Every searcher plays on Mark 3 (`strategy-1024000000.bps`, 5,881,958,696
bytes, sha256 `0b20bc0b...75817445`) with its k200 tables and Mark 3's leaf tables
(`<Mark 3>.leaf`, 16M deals, seed 1,301,831, 16 lanes: r0_search's build, so C is bit for bit
the searcher r0_search measures).

| Name | Agent | Role |
| --- | --- | --- |
| C | S or S_pf: read never-all-in+near-all-in, two-player iterations 400/300/1000 (min 32), multiway average with 6976/33984/4096 (min 4096), `mcache=32`, `map=1`; S_pf adds `preflop=two` with `<Mark 3>.pfleaf` (20,000 deals, seed 1,301,832, 7 lanes) | the candidate |
| CN, CM, CP | C without the read rules (N with near-all-in, together), without the multiway search, without the preflop search (S_pf only) | the leave-one-out's C-x |
| R0 / R0L | Mark 3 with never-all-in (the anchor Kevin chose, 3 Dec) | exploiter anchor; C against R0 at every table |
| R / RL / RT | R0-P: Mark 3 with never-all-in+near-all-in | beside the anchor; the bench's T |
| M3T | Mark 3 as a table-match field | the equilibrium board |
| B0 | the frozen baseline, `tools/b0_arena.py` and the tables' `compare.py` | the strength gate |

`mcache=32` bounds the multiway cache's rounds; the engine test checks the same play bit for bit
(commit 908e2992). `--without n,m,p` takes components out of the gate's C after a DROP.

## The three launches

All three run on c4a-highmem-64 Spot (64 vCPUs, 512 GB, aarch64), with a 320 GB disk and
`tools/cloud`'s build mode. That means `search` is built from the launch commit's `engine/`, and
the module is `tools.s1b_launch.job`. Every shard is one thread, at most 62 at once, and a shard
starts only while the memory budget holds it (the job's step 6). Mark 3 comes from the
`six-lean-1` run (REUSE_ARTIFACTS). The leaf tables come from r0_search's kept copy
(`r0s-kept-*`, **[R0S]**) or are built in A, and their parts are uploaded so that B and C
rebuild the file without solving anything.

### A. The bench (`--phase bench`)

Every kind of shard the later launches run, a few each, on the bench's own seeds (`s1b-launch-
bench`, 1,302,841 to 1,302,880): the training tables C against R (7 × 120 hands) and C against
B0 (7 × 120); the arena among five B0 (4 × 30 deals); among five Mark 3 (4 × 30); fcpa6 and
wide-T on C and on R0 (8 × 15 deals each, paired by deal); latency (30 decisions); and the
leave-one-out's pilot, C against each C-x at the training tables (paired by hand) and wide-T on
each C-x (paired with C's deals). Outputs: the CPU seconds a unit by kind, the private memory
peaks, the paired sds for [PAIRED] and [LOO], and the leaf tables' sha256 that B and C must
reproduce (the tables sha256: see "The pipeline"). **The bench's figures decide nothing about
C**: they size and cost B and C, and feed the stops below.

### B. The leave-one-out (`--phase loo --bench DIR`)

AMENDMENT.md section 3, step 2, before the gate, run and repeat (`s1b-leave-one-out`, run 1 from
1,302,401, run 2 from 1,302,451). For each component x in N, M and P (P with S_pf only): C
against C-x at the seven training tables (paired by hand) and LBR6-wide-T on C-x (paired by deal
with C's). The arena among five C-x only with `--loo-arena` ([LOO]).

### C. The gate (`--phase gate --edge 5|10 --bench DIR [--without ...]`)

The gates table's S1b rows with the amendments, run (`g-`) and repeat (`r-`) on their own seeds:

| Condition | Opponents | Size at edge 10 (at 5) | Seeds |
| --- | --- | --- | --- |
| Arena | C at one seat among five B0 | 10,700 deals (42,900) | 1,302,001; repeat 1,302,051 |
| Held-out tables | C against B0 at heldout, regulars, switchers, wildcards, pooled | 49,300 hands (197,000) | 1,302,011 + place; 1,302,061 + place |
| Equilibrium | C at one seat among five Mark 3 | 14,500 deals (58,000) | 1,302,101; 1,302,151 |
| Exploiters | fcpa6 (Te 10), wide-T and wide-H (Te 20) on C, on R0 (the anchor) and on R beside it, paired by deal (R0 from deal 0 on more deals than C under r and s); fcpa6 plays R0-P's preflop against every target (`--play`, safeguard 1, row p) | 47,000 / 43,000 / 43,000 deals a side unpaired; [PAIRED]: control at the planning sds and lab rates plays C on about 18,400 deals for each exploiter, R0 on 216,000 (fcpa6) and 162,000 (wide) | 1,302,201 + 0/1/2; 1,302,251 + 0/1/2 |
| Reported: C against R0 | all 11 tables | [REG] hands a table | 1,302,701 + place; 1,302,751 + place |
| Reported: rake K1 | C among five B0, rake 5% capped at 3 bb, no flop no drop | 10,700 deals | 1,302,501 |
| Reported: decision speed | the latency harness, fallback RL | 300 decisions | 1,302,502 |

All seeds are in `docs/research/seeds.json` (`roadmap-s1b-*`, `s1b-leave-one-out`,
`s1b-regression`, `s1b-launch-bench`).

**The gate's power, as a whole.** Each strength condition is sized so that a true edge equal to
[EDGE] passes it with chance 0.80 in one run (z ≥ 2.5); a true +5 at edge 10 passes one run with
chance 0.20 (ROADMAP question 29). The gate needs all three strength conditions in both runs, six
readings on disjoint seeds, and the six exploiter readings, whose family-wise false-fail rate is
0.20 when C is no more exploitable than R0 (Te = 3.753 SE). If C's true edge is the same in every
strength condition, the whole gate passes with chance:

| True edge | Sized for 10 | Sized for 5 |
| --- | ---: | ---: |
| +5 | 0.0001 | 0.21 |
| +10 | 0.21 | 0.80 |
| +15 | 0.77 | 0.80 |
| +20 | 0.80 | 0.80 |

So at the size's own edge the gate passes about one time in five, and 0.80 is its ceiling (the
exploiters' false fails). This follows from the registered rule (every condition at z ≥ 2.5 in
both runs); it goes to Kevin with [EDGE] (safeguard 1, row k).

**In two launches (row q, built 8 Dec).** C runs as C1 (`--part strength`: the six strength
readings and the reported rows) and C2 (`--part exploiters`: the six exploiter readings),
from the same make_config call but for `--part`. C2 is launched only if C1's reading says
NEXT, that is, all six strength readings pass; otherwise C1 reads FAIL and the gate has failed.
`read.py` reads C1 and C2 together as the one gate: the same conditions, sizes, seeds, bars and
verdict, which the tests check against the whole gate in one launch, file by file
(`test_the_gate_in_two_launches_reads_as_the_whole_gate`), and so does the dry run
(`dry_run/README.md`). `--part all` keeps the single launch.

**Pre-registration.** Before B and before C (before C1, with both parts' configs), an entry in
`experiments.md` fixes what the launch reads: the config's sha256, the commit, Mark 3's sha256, the leaf tables' sha256s (A's tables
sha256 and bytes, or the kept copy's file sha256), the seeds, the sizes, every switch's value
and the reading above. The launch goes only after it is committed. A's bench decides nothing
about C and needs only the plan.

## The reading, fixed before any data

`python -m tools.s1b_launch.read --config F --results DIR --out R.json`, once a launch is done.
Nothing is read early and nothing is read twice.
- **Bench**: rates and peaks by kind; the paired sds (`exploiters`, and `loo_sd` per component:
  tables bb/100, SE and sd a hand; wide-T bb/100, SE and sd a deal); the figures beside them,
  for the stops only.
- **Leave-one-out**: each component's figures, C minus C-x, at the tables (pooled) and on wide-T
  (C's exploitability minus C-x's, negated so that positive favours C), in each run. **KEEP** if
  every figure is above 0 in both runs; **DROP** otherwise. That is ROADMAP 2.9 as written, which
  AMENDMENT.md applies to N ("N's rule"): the component stays only if the combination's point
  estimate is above the version without it. A mixed reading (some figures above 0, some not) is
  flagged beside the DROP. Referring a mixed reading to Kevin instead, as AMENDMENT section 6 did
  for P, would be his change to the rule: proposed, not adopted. A DROP takes the component out
  of the gate's C (`--without`). The leave-one-out reads the training side only (ROADMAP 2.6 and
  2.9: development opponents judge and report, never choose). Per-table regressions as below.
- **Gate**: the arena, the held-out tables pooled and the equilibrium board each pass at z ≥ 2.5;
  each exploiter passes when Δe + 1.96 SE < Te, where Δe is what the exploiter wins against C
  minus against R0 (all-in equity, a deal's value a hand), and R's figure beside R0's. Δe and
  SE are as the config's `exploiters` reads them (`read.estimate`), the others beside:
  - *unpaired* (registered): C and R0 on the same n deals, SE of two independent sides;
  - *paired* (row j): the same deals, the SE of the per-deal difference;
  - *neyman* (row r): C on n deals, R0 on N ≥ n from deal 0 (its first n are C's), Δe = C's
    mean minus R0's over all N, SE of two independent sides; where the two sides' sample
    covariance on their common deals is below 0, the SE with it (larger) instead, and where
    the bench's correlation is below 0 R0's deals are sized with it;
  - *control* (row s): C and R0 paired on n deals, R0 alone on N - n more; Δe = mean(c) -
    β mean(r0 on C's deals) - (1 - β) mean(r0 on all N), β fixed in the config before any
    data (ρ sd_c / sd_r0 from the bench's sds), so it is unbiased whatever β is; with
    a = β + (1 - β) n / N and b = (1 - β)(N - n) / N, SE² = Var(c - a r0) / n + b² Var(r0
    beyond C's) / (N - n), the two parts on disjoint deals. With N = n it is the paired figure.

  The bar, Te = 3.753 SE and the false-fail rate are the registered ones; only the deals and
  the estimator change. **PASS only if every condition passes in both runs.** Every condition is read once at
  its fixed size: no looks are registered here (the 3 Dec group-sequential reading is optional,
  and adding looks to the strength conditions is a change for Kevin; the exploiters are read
  once by rule).
- **Per-table regressions** (AMENDMENT.md section 5): in every leave-one-out and in C against
  R0, a table triggers when x_t - 1.96 SE_t < -2 in either run. The two runs are then pooled,
  which rules the trigger out, confirms it or leaves it unresolved. Each trigger opens
  `runs/s1b/investigations/<comparison>-<table>.md`. A confirmed one, or an unresolved one with
  the pooled mean under -2, goes to Kevin before any promotion.
- **Promotion**: a PASS makes C the S1b agent against B0 (CLAUDE.md: 2.5 SE, repeated, exploiter
  condition). The decision speed is reported, never a gate.

## Stops before the next launch

Any of these stops the sequence and goes to the manager, then Kevin:
1. an illegal action, a crash pattern, or a shard failing twice (the job records it, starts no
   other shard, and exits 2 once the running ones finish);
2. fallbacks over 1% of the searcher's decisions (the bench's latency and search6 counts);
3. at the bench: C against B0 pooled over the training tables at z < -2, or a table under -2.5
   SE, or a table where C trails R by more than 3 SE: a systematic problem (safeguard 2);
4. fewer than 32 wide-T or fcpa6 shards fitting in memory at once (the projection assumed 62),
   or a shard with more than 10,000 major page faults (the mapped files read back from the disk);
5. the next launch's projection, from the bench's measured rates, over its cap;
6. after B: any DROP, mixed or not (the gate's C changes with `--without`, and the plan's
   projection is redone), and any per-table regression that goes to Kevin;
7. after C1: a FAIL (a strength reading under its bar). The gate has failed; C2 is not
   launched, and C's exploiter figures are not measured.

`read.py` checks stops 1 to 4 on the bench's results and prints each with its figure, its bar
and PASS or STOP, then a verdict (GO or STOP). Stop 5 is `make_config --cap` (exit 2 over the
cap). Stop 6 is the leave-one-out's reading, and stop 7 C1's (NEXT or FAIL).

Stop 3 reads 120 hands a table. With C level with B0, it fires by chance about 7% of the time
(normal figures: 2.3% pooled, 4.3% for one of seven tables under -2.5 SE, 0.9% for one
trailing R by 3 SE), and more if 120 hands understate a table's SE. A STOP goes to the manager
with its figures, who may judge it noise and say so; it is not a verdict on C, and nothing
about C is chosen from it. The dry run shows why it can't be read at tiny sizes: at 12 hands a
table it stopped on fish247 at -331 ± 11.6 bb/100 (`dry_run/README.md`).

## The money

### On one screen, for Kevin (8 Dec)

What the gate (launch C at edge 10, [REG] 6,000, S, central rates) costs, from
`profile/price.py` (`profile/results/price.txt`; rows j, r and s sized by make_config's own
`exploiter_sizes`). **q and u are built** (u in held PR #228) and change nothing the gate
tests. **Kevin approved j, r and s and declined t** (8 Dec 2026, on the manager's
recommendation): j, r and s are built and change the exploiters' deals and estimator, never
Te, the bar or the false-fail rate. "Fails": a strength reading fails, so the gate has failed
and stops after its first launch. "Passes": all six strength readings pass and the exploiters
run. "Expected": weighted by the chance that all six pass, 0.26 at a true +10 bb/100 against B0
and 0.87 at +13.44 ((b)'s lab gain, before any transfer to Mark 3; [R0S] says which applies).

| The gate | Fails | Passes | Expected at +10 | Expected at +13.44 |
| --- | ---: | ---: | ---: | ---: |
| As registered, in one launch | $252.52 | $252.52 | $252.52 | $252.52 |
| **q**, strength first | $40.97 | $254.28 | $96.88 | $226.22 |
| **q + u** (both built) | $40.97 | $245.55 | $94.60 | $218.64 |
| q + u + j, paired sides | $40.97 | $144.64 | $68.14 | $131.00 |
| q + u + r, a Neyman split | $40.97 | $163.31 | $73.04 | $147.21 |
| **q + u + s**, a control variate on j (the rule's pick here) | $40.97 | **$128.74** | **$63.98** | **$117.20** |
| q + u + s, fcpa6's paired sd 470 instead of 410 | $40.97 | $134.36 | $65.45 | $122.08 |

- **q, strength first (built).** The same gate in two launches. C1 plays the six strength
  readings and the reported rows ($40.97). C2 plays the six exploiter readings, and is launched
  only if all six pass, plus $1.76 for a second boot. The verdict is the same AND of the same
  readings. A gate that fails on strength stops at $41; one that goes on costs $1.76 more than
  in one launch.
- **u, the solver's matched strategy kept (built, PR #228, held).** The searcher's solver
  worked each player's strategy out twice an iteration; it now keeps the first. The results
  are the same bit for bit (the solver's tests, and the same deal rows on 40 deals of each
  exploiter). C's CPU a deal of LBR6 is 2.6% lower on fcpa6 and 5.0% on wide-T (wide-H priced
  at wide-T's), and its peak memory about 4% higher, which still leaves 62 LBR6 shards at once.
  It saves $8.73 when the exploiters run. It is in #228 with the engine part every launch here
  needs, so it is in every launch.
- **v, a build for the rented machine's core (not measured).** Exact, but no ARM machine is
  available at $0 to time it. D0 or the bench can time both builds on one shard.
- **j, paired sides (approved, built: `--exploiters paired`).** C and R0 play the same deals,
  so each exploiter needs about half the deals for the same error, if the bench's paired sds
  hold.
- **r, a Neyman split (approved, built: `--exploiters neyman`).** Unpaired, but C's costly side
  gets 0.53 to 0.59 of the registered deals and R0's cheap side 9.4 to 9.5 times, at the same
  standard error. R0's deals start at deal 0, so its first are C's; its SE is that of two
  independent sides, or the larger one with the sides' covariance if that is below 0.
- **s, a control variate on j (approved, built: `--exploiters control`).** C and R0 paired on
  C's deals, R0 alone on more: R0's mean over all its deals corrects part of C's luck. The
  weight β is fixed in the config from the bench's sds, so Δe is unbiased whatever β is; the
  SE comes from the gate's own deals. The split between C's deals and R0's is r's rule (each
  side in proportion to its sd over the root of its cost), not a fixed 6 times: at the
  planning sds C plays 0.39 to 0.43 of the registered deals and R0 3.5 to 4.0 times. Where R0's
  extra deals wouldn't pay, it is j (β 1).
- **Which one runs: the cheapest (the manager's rule, 8 Dec).** `make_config --exploiters
  cheapest` takes, of j, r and s, the one whose exploiter condition costs least at A's
  measured sds, correlation and rates, and records the rule and every reading's cost in the
  config; the job refuses a config whose reading isn't the cheapest in its own projection.
  The rule is fixed before any gate data, in C's pre-registration. At the best β, s's
  variance is at most r's on the same deals (smaller by ρ² sd_c² (1/n - 1/N)), and s is j
  where R0's extra deals wouldn't pay, so the rule picks s unless A's figures say otherwise.
- **t, A6 decides (declined, 8 Dec).** The exploiters stay on all-in equity; A6 is reported
  beside it.

In plain words: with q, u and s, C costs about $41 if C's strength falls short and about $129
if it holds, about $64 expected at a true +10. These are C alone: A and B come on top, and
about $78 is left ([SPEND] below), so a failing C fits and a passing one doesn't, on any row.
The figures use lab rates; the bench's measured rates and sds replace them, and make_config
prints the exploiter condition's cost under each reading with the bench's figures.

### The cost model

The cost is the lab's cloud CPU seconds a unit (`b_lab/cloud/CLOUD.md`: a hand at the
tables 2.46, a deal in the arena 6.56, LBR6 against S 32 a deal, a blueprint side 0.2) times a
full-scale factor. That factor is Mark 3's file and k200 tables against the lab's: **central 2,
slow 5** until A measures it. On top: 62 slots at 0.85 packing, concurrency by memory (compare
32, the rest 62), 0.75 h of overhead, and $2.342 an hour (Spot $2.2508 plus IP and disk). The
leaf, if built, is 4.5 h at 1.4 µs a node-deal (6.9 h at 2.2).

| Launch, with its switches | Central | Slow | Machine hours (central) |
| --- | ---: | ---: | ---: |
| A, the kept leaf, S (S_pf) | $2.77 ($3.07) | $4.30 ($5.03) | 1.2 (1.3) |
| A, the leaf built here, S (S_pf) | $13.25 ($13.54) | $14.77 ($15.50) | 5.7 (5.8) |
| A, the leaf built at 2.2 µs | $19.23 | $20.76 | 8.2 |
| B, pilot-sized (2,400 hands, 3,000 deals), S | $33.88 | $78.86 | 14.5 |
| B, `make_config`'s defaults (10,800; 12,000), S (S_pf) | $129.87 ($184.43) | $322.03 ($458.44) | 55.5 (78.8) |
| B, as AMENDMENT.md section 7 registered (300,000 hands; 60,000 deals), S | $2,264.96 | $5,656.42 | 967 |
| C, edge 10, control (row s, the rule's pick at the planning figures), [REG] 6,000 | $131.11 | $317.02 | 56.0 |
| C, edge 10, paired, [REG] 6,000 | $147.54 | $362.30 | 63.0 |
| C, edge 10, unpaired (registered), [REG] 6,000, S or S_pf | $252.52 | $624.32 | 108 |
| C, edge 10, paired, [REG] 100,000 (registered) | $390.79 | $971.19 | 167 |
| C, edge 10, unpaired, [REG] 100,000 (both as registered) | $495.77 | $1,233.21 | 212 |
| C, edge 5, paired | $206.61 | $510.51 | 88.2 |
| C, edge 5, unpaired | $311.59 | $772.53 | 133 |

The paired figures assume a paired sd a deal of 410 for fcpa6 (the pilot's sd of one side
against Mark 3, `../pilot/README.md`: no paired fcpa6 sd has been measured), 783 for wide-T (the
lab's paired sd) and 783 for wide-H (wide-T's as a stand-in: wide-H is never run before a
gate). A paired sd is likely above a one-side sd (at the pilot's correlation of 0.31 to 0.37
between trainings, about 1.15 times, so about 470). C at edge 10, paired, [REG] 6,000:
**$147.54** at 410, **$159.43** at 470, **$247.31** at 783 for every exploiter. [BENCH]
measures fcpa6's and wide-T's paired sds; wide-H stays on wide-T's. **Combinations**, central (slow):
- the cheapest: A kept, B pilot-sized, C edge 10 read by s (control): **$168 ($400)** at the
  planning sds; with j alone (paired): $184 ($445) at fcpa6's 410,
  $196 at 470, $284 at 783;
- `make_config`'s defaults: A kept, B 10,800/12,000, C edge 10 unpaired: $385 ($951);
- as registered: A kept, B as section 7, C edge 10 unpaired with [REG] 100,000: about $2,760
  ($6,890).

**Where the money goes.** At edge 10, unpaired, the six exploiter conditions on C are 4,731 of
the gate's 5,327 CPU-hours: about 18 CPU-hours for each 1,000 deals of LBR6 against the searcher.
The strength conditions are 330 CPU-hours (about $20). ROADMAP 4.3's (b) row priced the strength
conditions only. AMENDMENT.md section 7 priced its sizes at blueprint rates (a hand that differs
at 0.46 s), and a searcher plays every hand at its own cost.

**[SPEND].** `MANAGER.md`'s Spend line ($2.20) is stale. experiments.md records $8.08 by 4 Dec
(the menu-error job) and (b)'s cloud runs at about $13.64 (5 and 6 Dec). That is about $21.70
spent and **about $78 left**, before r0_search's pilot (cap $4.80) and judged run (about $12
central). Bucket storage is extra (about $2.65 a month, plus about $2.40 for the 119 GB of kept
tables).

**Options for Kevin** (each changes something he approved, so each is his; my recommendation
last):
1. **Paired exploiter sizing: approved** (rows j, r and s, Kevin, 8 Dec, on the manager's
   recommendation; t declined). The same Te and the same false-fail rate if the bench's sds
   hold. With s, saves about $121 at edge 10 against the registered sizing.
2. **Pilot-sized leave-one-out**: point-estimate KEEP or DROP at 2,400 hands a table and 3,000
   deals, with more REFERs. Saves about $96 against the defaults, and about $2,230 against
   section 7.
3. **The kept leaf** from r0_search's judged run: saves about $10.50 (A drops to 1.2 hours).
4. **Edge 10** rather than 5: at 10, a real +5 passes about one time in five (ROADMAP,
   section 11).
5. **His registered values, listed only**: Te (10, 20, 20), the exploiter repeat, the exploiter
   set (fcpa6, wide-T, wide-H). The model scales with Te⁻².
6. **More money** for this run (the $1,000 envelope is planning, not authorization).
7. **Engineering, $0: done** (8 Dec, `PROFILE.md`). The cost is the searcher's turn and river
   re-solves for the bets LBR6 weighs (79% of the CPU answers its questions, 9.5% is C's own
   play); one solve already serves every hand at a public state, so nothing more is shared,
   and the solves can't be made cheaper without changing C. The exact speed-ups left are small:
   row u is built (PR #228, held; 2.6% on fcpa6 and 5.0% on wide-T, bit for bit, $8.73 when the exploiters run); row v is unmeasured.
8. **The strength conditions first: built** (row q, the manager's yes, 8 Dec; `LAUNCH.md`, C1
   and C2). The exploiters run in a second launch only if all six strength readings pass: a
   failed gate costs $40.97 instead of $252.52, and at a true +10 the expected cost is $96.88
   ($94.60 with u), with every condition, size and bar as registered. Rows j, r and s, the
   sizing and reading changes, are approved and built; t is declined (the summary at the top
   of this section).

**The gain-per-dollar bar** (ROADMAP, "How a new version is promoted": 1 bb/100 per $40). At
$168 the run needs an expected gain of about 4.2 bb/100 against B0, and at $385 about 9.6. The
expected gain is [R0S]'s full-scale figure (its transfer factor), so the bar is read once r0_search
reports, before any launch here.

**Proposed caps** (Kevin's, launch by launch, never raised by a session): for B, C1 and C2, the
launch's central estimate from the bench's measured rates, times 1.25, rounded up to the dollar.
A has no measured rate yet, so its cap covers its slow estimate: **$5** with the kept leaf (2.1
hours at $2.34) and **$21** if A builds the leaf. The $5 assumes the kept copy passes its
whole-file sha256. If it doesn't, the job refuses (exit 2) and builds nothing: that costs the
boot, the builds, the 119 GB copy and the sha256, about 30 minutes or $1.20, and A then needs
Kevin's $21 cap to build the leaf in a new launch (or a sound copy). The job never rebuilds on
its own, so a bad copy can't turn a $5 launch into a $21 one.

**The small-run rule.** A with the kept leaf ($2.77 to $5.03, 1.2 to 2.1 hours) is at the rule's
numbers (S_pf's slow figure is just over $5). A is part of this run, so I don't count it as a
small run: never subdivide to qualify. The manager or Kevin may judge it a separate costing
measurement, as r0_search's pilot was. It would turn the factor 2 to 5 range into a measurement,
which is what the choice between options 1 to 6 and 8 needs.

## Safeguard 1: the trade-offs

Each choice that saves money, time or memory at a possible cost to play. **Over the line** means
over 2 bb/100 against some group, or a cost no gate would detect, or an unknown cost: it goes to
Kevin before adoption.

| | Choice | Saves | Estimated cost to play, bb/100 | How measured | Status |
| --- | --- | --- | --- | --- | --- |
| a | S's iteration counts as the lab's (400/300/1000; multiway 6976/33984/4096), calibrated by time on the lab file | search time a decision | **unknown**: at k200 a solve may need more iterations to the same precision | not measured: the solves' exploitability at the end of their budget isn't reported (r0_search's PLAN.md, trade-off a, the same) | **over the line: Kevin** |
| b | Leaf tables at 16M deals (r0_search's build) | about 4.5 h of building | unknown, small: Modicum-style leaf values are sampled; r0_search measures the searcher built on them | r0_search's judged run against B0 | as r0_search's (it goes to Kevin there) |
| c | S_pf's preflop settings (two-player pots only, the pfleaf at 20,000 deals, 7 lanes), heads-up defaults not tuned for six players | tuning work | **unknown** (three settings; the decision note's "four of S_pf's choices") | option A's lab reading only | **over the line: Kevin, with [B]** |
| d | `mcache=32` | memory (a shard's multiway cache) | 0: the same play bit for bit | the engine test; the dry run's done files | listed |
| e | Memory admission (shards wait for room) | the machine's memory | 0: the same commands, fewer at once | the bench's peaks; the job's records | listed |
| f | Leave-one-out at 10,800 hands a table and 12,000 deals (or pilot-sized), not section 7's 300,000 and 60,000 | $2,000 or more | none to play directly; a component kept or dropped wrongly, with more REFERs. At 10,800 hands SE_t is about 6 at sd 665, against section 7's 0.77 | the figures' SEs; REFER covers the ambiguous | **over the line: Kevin** |
| g | C against R0 at 6,000 hands a table, not 100,000 | about $243 | none to play; SE_t about 8.6 against about 2, so nearly every table triggers on noise and stays unresolved | the investigations' outcomes | **over the line: Kevin** |
| h | The leave-one-out without the arena among five C-x (ROADMAP 2.9's row has the arena) | five searchers a table: unpriced, large | unknown: a component that helps at the tables but hurts in a searcher field is missed | `--loo-arena N` puts it back | **over the line: Kevin** |
| i | The two-player search is not left out alone (C without all search is R0-P, which the gate reports as C against R0) | one C-x | none: reported | C against R0 | listed |
| j | Paired exploiter sizing ([PAIRED], `--exploiters paired`) | about $105 | none if the paired sd holds; a power loss if the bench's sd (8 × 15 deals) understates it | the gate's own SE (the reading's `sized` says whether it reached Te / 3.753) | **approved** by Kevin, 8 Dec 2026, on the manager's recommendation; **built** (8 Dec) |
| k | Edge 10 instead of 5 ([EDGE]) | about $59 | none to play directly, but a real gain can be missed: a real +5 passes one run in five and the whole gate about one time in 10,000; even a real +10 passes the whole gate about one time in five ("The gate's power, as a whole") | the gate's SEs; the power table | **over the line: Kevin** (question 29); `make_config` has no default |
| l | No fresh development tables (ROADMAP's reported row; F1's bots, new parameters) | building them | none to the gate (reported only); a loss outside the held-out families goes unseen | not built | listed for Kevin |
| m | Latency on 300 decisions, reported | time | 0 (speed is never a gate) | the harness | listed |
| n | fcpa6 against the searcher priced at wide-T's rate | nothing; a cost risk | 0 | the bench; at k10 here fcpa6 costs 0.60 of wide-T's CPU a deal (40 deals each, `PROFILE.md`), so the registered gate would be about $223, not $253 | listed |
| o | Spot machines (preemption restarts shards from their start) | about 70% of the price | 0 | the job's records | listed |
| p | LBR6 fcpa6 plays R0-P's preflop (`--play`) against every target, not its default (the first opponent's strategy, which differs between C, C-x, R and R0 in their read rules) | nothing | 0 to play; delta e then compares one exploiter. The registration fixes no `--play`; the pilot's sd (410) used the default against Mark 3 | the reports' `plays` field; a test | listed for Kevin |
| q | The strength conditions first: the exploiters in a second launch, only if all six strength readings pass (`PROFILE.md`) | $211.55 when a strength reading fails; expected 62% at a true +10, 10% at +13.44 | 0: the same conditions, sizes, seeds, bars and verdict; a failed C's exploiter figures go unmeasured | **built** (8 Dec): `make_config --part`, `read.py` across two launches, both configs pre-registered before C1 | **the manager** (yes, 8 Dec) |
| r | Neyman split of the unpaired sides (`--exploiters neyman`; at the planning sds and lab rates C 0.53 to 0.59 of the deals, R0 9.4 to 9.5 times, from deal 0) | about $86 | 0 bias; the SE of two independent sides, or with their covariance where that is below 0 (so never under the covariance-aware SE); efficiency only if the cost or sd ratio is off | the gate's own SE, `sized`; the tests check the SE against the estimate's spread over 400 simulated gates | **approved** by Kevin, 8 Dec 2026, on the manager's recommendation; **built** (8 Dec) |
| s | A control variate on j (`--exploiters control`): C and R0 paired, R0 on more deals of its own, β fixed in the config from the bench's sds, the split by r's rule (C 0.39 to 0.43 of the registered deals, R0 3.5 to 4.0 times at the planning sds) | about $16 on top of j | 0 bias for any fixed β; a new estimator, its SE from the gate's own deals (checked against its spread over 400 simulated gates); a power loss only if the bench's sds are off | the gate's own SE, `sized`; the paired and unpaired figures beside it | **approved** by Kevin, 8 Dec 2026, on the manager's recommendation; **built** (8 Dec); the manager's rule (the cheapest of j, r and s at A's figures) picks it at the planning figures |
| t | A6 deciding the exploiter condition, all-in equity beside it | about $69 unpaired, $29 on top of j | none by construction if the searcher's range answers are its play (now tested exactly, `PROFILE.md`); measured against S at k10, wide-T: A6 minus all-in equity −1.29 ± 3.40; fcpa6 and wide-H on a searcher **unknown** | a validation against the searcher first (CLAUDE.md, AIVAT) | **declined** by Kevin, 8 Dec 2026: all-in equity decides, A6 reported |
| u | Exact: the solver keeps each player's current strategy between its two walks | measured: 2.6% of C's CPU on fcpa6, 5.0% on wide-T; $8.73 when C2 runs | 0: bit for bit (the solver's tests, the same deal rows on 40 deals of each exploiter) | **built** (8 Dec, `subgame`, in PR #228, held with the engine part); peak memory about 4% higher | the manager (yes, 8 Dec) |
| v | Exact: the image built for the c4a core, or profile-guided | unmeasured: no ARM machine at $0 | 0 if the deal rows match bit for bit (A1: aarch64 builds exact under qemu) | D0 or the bench times both binaries | the manager |

## Safeguard 2: the free check

Before any paid run that certifies an agent, a small version at $0 against every kind of
opponent the gate uses. The tuning tables only, never the held-out ones.

| Opponent kind in the gate | Measured at $0 | Result |
| --- | --- | --- |
| Training tables (bots, off the menu) | (b) on lab_n against the lab R0, #218 | +13.44 ± 2.14, every table gains |
| LBR6-wide-T (bets off the menu) | (b), #218; S_pf, option A | -170.37 ± 7.15; S_pf a further -85 ± 7 |
| B0 at the training tables | not at lab scale | **[R0S]** r0_search's pilot and judged run measure C on R0-P against B0 at full scale |
| The arena among five B0; among five Mark 3 | not yet | the free check below |
| fcpa6; wide-H | never before the gate: both are in the Development set (ROADMAP 2.6: gates and reports only; wide-H "never run before a gate") | wide-T stands in: its grid holds fcpa6's sizes (pot, all in) and is the registered stand-in for wide-H (ROADMAP, review item 3) |

**The free check to run** (about 5 container-hours at $0, before A): launch A's own config on a
lab file in a container, `make_config --phase bench --tiny --tiny-units ...` on lab_n with k10
(the dry run's layout, `dry_run/README.md`), with the training set only (ROADMAP 2.6): the
training tables 1,000 hands each against B0, the arena among five B0 and among five lab_n at
1,000 deals each, and LBR6-wide-T at 500 deals on S and on the lab R0. No fcpa6 and no wide-H on
the candidate before the gate. This is sized to show a systematic problem (an illegal action,
fallbacks, a clear loss, wide-T winning far more against S than against R0), not the gate's
edge.

**The bench and the Development set.** A plays fcpa6 on C and on R0-P (8 × 15 deals) for two
things only: its CPU seconds a deal and its paired sd, which size and price the gate. Neither
chooses anything about C. `read.py` never prints fcpa6's mean against C at the bench, and no
stop reads it. A plays no wide-H and no held-out table. The retrained lab_n here (`33513e35...`) is not
the registered one (`f9d4ea25...`: four threads aren't repeatable to the bit), so its figures
sit beside (b)'s and are never pooled with them. If it loses clearly or shows a systematic
problem, everything stops and goes to the manager.

## Safeguard 3: coverage

| Condition | Opponents it meets | Their bet sizes against C's menu |
| --- | --- | --- |
| Arena (gate, rake) | five B0 | B0's own sizes, off the menu: N's reading is exercised |
| Held-out tables (gate) | four families of bots, never tuned on | off the menu |
| Equilibrium | five Mark 3 | on the menu (`six-lean`, C's own) |
| fcpa6 | LBR6 with fold, call, pot, all-in | partly off |
| wide-T, wide-H | LBR6 with the wide grids | off the menu, by design |
| C against R0 (reported), leave-one-out tables | the training and held-out bots | off |

The first conditions to report (A's) already meet B0, the training bots and two exploiters, so
the candidate meets play off its own menu before any gate money.

## Safeguard 4: the independent review

This plan leads to more than $10, so a fresh session gets only this plan and the code
(`tools/s1b_launch/`, its tests, `dry_run/README.md`) and looks for quality risks. Its findings
and the answers go in `REVIEW.md` here, before any launch.

## The pipeline

- **`tools/s1b_launch/make_config.py`** writes one launch's config. It holds the commit's engine
  and Python digests, the agents, the conditions with their shards and seeds, the leaf's
  sha256 (A's tables sha256, or the kept copy's file sha256), the memory by kind and the
  projection. It needs only the
  standard library, so it runs on Kevin's Mac.
- **`tools/s1b_launch/job.py`** is the trainer: it checks the sources, the bindings, the leaf
  tables (built by the search crate's leaf job, taken from A's parts, or linked from r0_search's
  kept copy) and the pfleaf, then runs the pool of shards with memory admission, one retry, a
  fail-fast record and a SIGTERM stop that resumes. The steps are in its docstring.
- **`tools/s1b_launch/read.py`** is the reading above. It reads the gate from one launch, or
  from C1 alone (NEXT or FAIL) and from C1 and C2 together (`--config` and `--results` twice),
  and refuses C2 alone, two parts that differ in anything but their conditions, or parts that
  share a condition.
- **The tables sha256.** A leaf table file's header records the build's wall seconds and the
  strategy file's path, so the same tables built again, or put together from the same parts in
  another folder, have another file sha256 (and another size). The dry run showed it: four
  builds of lab_n's leaf, four file sha256s. So the job records two digests: the file's, and
  the tables' (the same bytes with those two header fields left out, with the bytes after the
  header). B and C check a leaf they put together, and a pfleaf they build again, against A's
  tables sha256 and bytes; a kept copy is the same file, so it is checked by its file sha256.
- **Reused**: `tools/cloud` (machine, bundle, build mode, REUSE_ARTIFACTS, continuous upload,
  recover) and `tools/s1b_b` (the source digests, the bindings build, the shard helpers). Both
  were validated by (b)'s four cloud runs.
- **r0_search's code (`tools/s1b_r0s`, PR #224), partly reused.** Its leaf build is reused as
  its output: Mark 3's leaf tables and pfleaf at its deals, seeds and lanes, taken from its kept
  copies by their sha256 (`--kept` reads its records: `state`, `deals`, `seed`, `bytes`,
  `kept.name`, `kept.sha256`). Its job module is not imported. It plays one shard kind
  (compare.py at the training tables) in one launch. The launches here need five kinds, three
  phases, the leaf rebuilt from uploaded parts on a new machine, and the reading, so this job is
  its own module on the same `tools/s1b_b` base. It follows r0_search's review where the two
  meet (`r0s-kept-*` names, memory kept back beside the mapped files). Both jobs carry a leaf
  step and a memory gate. Proposed, now that #224 is merged (8 Dec): those two parts move into
  one shared module, with both jobs' tests kept, as a $0 change before any launch here. Its
  kept copies match this job's `--kept` route as merged: `r0s-kept-<Mark 3>.leaf` and
  `.pfleaf`, both kept by its judged config, and records with `state`, `deals`, `seed`,
  `bytes` and `kept` (`name`, `sha256`, `bytes`), the file sha256 of the same file.
- **Tests**: `tools/s1b_launch/tests`, 82 with q (counting each parametrized case; 78 at
  8bc5dbf3), on stand-in tools (`fake_tools.py`). They cover the configs at full scale,
  malformed configs, every phase end to end with the reading, the leaf refused or reused (and
  its tables sha256), failures and fail-fast, SIGTERM in the leaf and in the pool, the memory
  budget, the kept copy, the bench's stops, the leave-one-out rule, the paired sides' deals,
  the per-row prices, and the gate in two launches read as the whole gate.

**Dry runs done at $0** (`dry_run/README.md`): every phase on the real engine, with lab_n and k10
in Mark 3's place at `--tiny` sizes, S_pf (every component). The bench builds both leaf tables
with the leaf job, then the leave-one-out runs on a new folder with the bench's parts, and the
gate is stopped by SIGTERM mid-pool and started again. Each is read. The run of record is at
the launch commit, 9febcadb, on a clean checkout, after the review's fixes; the leaf job and
r0_search's `search leaf --work` give the same tables sha256 for both files.

**Still needing the rented machine's image** (D0 covers each):
1. `tools/cloud`'s bootstrap with this module (TRAINER_PYTHON_MODULE) on aarch64, and the
   bindings built there;
2. REUSE_ARTIFACTS of Mark 3 (5.9 GB) and its sha256 on the machine;
3. the leaf tables by A's route: r0_search's kept copies (119 GB) reused, linked and checked
   (about 2 minutes), or, without them, the leaf job at k200 (its resume is tested here; the
   upload of its parts is tools/cloud's ordinary artifact upload, which Phase 7's leaf parts
   used);
4. the memory budget on the machine's real MemTotal, with the real mapped files;
5. every shard kind at k200 on Mark 3: `compare.py`, `b0_arena.py`, `table-match`, `lbr6` and
   `table-latency`.

**D0, proposed**: one machine, the real image, Mark 3 and k200, `--tiny` sizes with the full
run's memory budget (`--full-memory`), every kind of shard, and A's route to the leaf tables:
the kept copies, or 2,000-deal tables built there (a full-size 118 GB file: its sampling is
small, its size isn't) whose parts are never uploaded.
About 1 hour, about $2.30, cap $3. It is a pipeline check that decides nothing. Dry runs are
mandatory for a new pipeline (the small-run rule); whether D0 fits that rule is the manager's
call. Its commands are in `LAUNCH.md`.

## Not built, or not applicable

- **Fresh development tables**: not built (row l). Reported only, and the gate doesn't need them.
- **BR6**: applies to changes in how a strategy is stored. C changes no storage, and BR6 can't
  read a searcher.
- **ABR6**: not built (S0-later), so not in the exploiter set (ROADMAP trade-off T22, which
  went to Kevin: S1b's gate doesn't wait for it).
- **AIVAT**: not for searchers (CLAUDE.md). Every figure here is plain duplicate.
- **P (purification)**: off by Kevin's decision (AMENDMENT_P_OFF.md). The amendment's P rows
  don't apply.

## For Kevin, each once

1. The scope: (b) at full scale with no training (above).
2. [B]: S or S_pf, after option B.
3. [EDGE]: 5 or 10.
4. [LOO], [REG]: the sizes, against the registered ones (rows f, g). [PAIRED]: decided, j, r
   and s approved (8 Dec); the C2 command takes the cheapest of the three at A's figures (the
   manager's rule).
5. The trade-offs over the line: a, c, f, g, h (t declined, 8 Dec).
6. The money: the cheapest form is about $168 central against about $78 left (options 1 to 8;
   with option 8, now built, a failed gate costs about $41 in C).
7. The caps, launch by launch (C1 and C2 each have their own), and whether A or D0 may run as
   separate small runs.
8. The $0 savings over a registered value: decided 8 Dec (j, r and s approved, t declined;
   "The money", on one screen).
