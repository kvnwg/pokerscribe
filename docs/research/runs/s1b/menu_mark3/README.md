# Mark 3's menu error and card-bucket error, one cloud job (plan)

3 Dec 2026, S1b - 1 for Manager Fred. ROADMAP S0-min item 5 on Mark 3 itself, for candidate (c)
(more bet sizes, `ROADMAP.md` section 9, (c)(i)), with the card-bucket error for (d)(i), as one
paid run under Kevin's small-run rule (3 Dec 2026: a run capped at $5 or less and expected within
3 hours is pre-authorized within the $100, with a short plan; a dry run when the pipeline is new;
every scientific standard and safeguard 2 still hold). Launch brief for Kevin's Mac: `LAUNCH.md`.
The same measurement by hand on the Mac, the fallback: `MAC.md`. **Ran on 4 Dec 2026, complete,
$2.56: `results/README.md`** (menu error 0.121 ± 0.027 bb/100, bucket error 0.259 ± 0.064, so (d)
ranks on its prior and (d)(ii) isn't built; before the turn, wide-T's off-menu sizes gain 126.3
bb/100 over fcpa, 88.9 of it before the flop, and the rule's candidates are listed there).

## Objective

Place S1b's wider menu (candidate (c)) on Mark 3's own play rather than S0's stand-in, and read
whether the card abstraction costs enough at the decision to build (d)(ii). The measurement and
its reading are S0's (`../../s0/menu_error.md`, "On Mark 3", written before any Mark 3 data) and
`MAC.md`'s, step for step, with the same seeds: about 300 of Mark 3's turn and river decisions
against the training set, each solved against the rich reference menu, the bots' and
LBR6-wide-T's sizes before the turn, and `bank buckets` on the same solved spots.

## Method

The job `tools/s1b_menu/job.py` (its docstring has every step) on a tools/cloud machine
(`cloud-s1b-menu.env.example`): c4a-highcpu-64, Spot, the machine BR6 on Mark 3 uses.

| | |
| --- | --- |
| Agent | Mark 3, `strategy-1024000000.bps`, 5,881,958,696 bytes, sha256 `0b20bc0b...75817445`, from the `six-lean-1` run's artifacts, with its k200 tables |
| Harvest | Mark 3 against the training set's five lineups (S0's), 200,000 hands each, one in 20 of its on-tree turn and river decisions kept, the bots' actions before the turn tallied; the five at once. Seeds 1,302,681 to 1,302,685 |
| Before the turn | the tally (`menu_error/tally.py`); LBR6-wide-T, 200 deals to time it (seed 1,302,688) then 2,000 (seed 1,302,687), on every core, with `stats.by_size` (`menu_error/lbr6_sizes.py`) |
| Menu error | `bank menu --per t2=100,r3=100,r2=100 --seed 1302686`, in shards: one spot a shard for the turns and three-way rivers (4 threads each), four for the two-player rivers (1 thread), run in a pool that keeps every core busy, the turns first and the largest first (`bank menu --list`). The shards merged, then the unsharded command on them fills a failed spot's place. **The result is the unsharded run's, and so `MAC.md`'s, to the bit but for the solves' seconds** (`engine/crates/bank/tests/sample.rs`, `tools/s1b_menu/tests`) |
| Bucket error | `bank buckets` with the k200 tables on the solved spots, and its check that the recorded play agrees inside every bucket |
| Weighted | the menu error and the bucket error in bb/100, each stratum's mean weighted by how often Mark 3 meets it (S0's `menu_error/merge.py`, here from this harvest's counts: `s1b-menu-kinds.json`); in the job's summary |
| Seeds | `s1b-menu-error-mark3`, 1,302,681 to 1,302,700 (`docs/research/seeds.json`): 1,302,681 to 1,302,688 used |

Three-way rivers are rare (the stand-in's harvest found 58), so `r3=100` takes all there are,
about 60: the 300 become about 260. Their references stay unsettled (on the stand-in, value
drift 0.3% to 10.2% of the pot); reported as such.

## Reading, fixed before the run

- **(c)**: S0's (item 4 of "On Mark 3"). The menu error by group and the sizes it credits place
  S1b's wider menu: a size credited with a large share of a frequent group's error is a
  candidate; sizes the bots use off the menu that LBR6-wide-T profits from at the same street
  are candidates before the turn. Sizes of the out-of-distribution list (0.15, 0.9 and 2.5
  pots; opens of 2.75 and 7 times) are never chosen from these figures. The weighted menu error
  is reported beside S0's 0.04 bb/100.
- **(d)**: the bucket error weighted as the menu error, **under 1 bb/100: (d) ranks on its
  prior and (d)(ii) (lab runs with multiway-aware buckets) isn't built; 1 bb/100 or more:
  (d)(ii) goes to Kevin as a build.** Read on the point estimate, its SE beside it; not read if
  the bucket check fails (the tables aren't Mark 3's). Written into the job before any data
  (`D_LINE_BB100` and `d_reading` in `job.py`, `test_the_d_reading_is_fixed`): the summary
  prints the reading itself.
- Nothing is measured again with more spots or other seeds once the run starts. A stratum cut
  short (the cap, below) is finished on the Mac from the run's own results, never resampled.

## Cost and cap

| Part | Time |
| --- | --- |
| Boot, the Rust build of `bank`, the k200 tables, Mark 3 from the bucket (15 to 25 minutes on earlier runs of this machine), then the job's build of `lbr6` (a few minutes) | about 0.4 h |
| The harvest, five lineups at once (S0's slowest lineup: 257 s), the tally, LBR6-wide-T (13,200 hands on 64 threads; about 10 hands a second a thread, `runs/s0/lbr6.md`), the list | about 0.15 h |
| The shards. At the stand-in's solve times (S0, "The runs") 100 turns are about 69 core-hours, 100 two-player rivers 2, three-way rivers 42 a hundred of which about 60 exist, 25: about 96 core-hours, 1.5 h on 64 cores, plus the tail while the last turns finish. The slowest stand-in spot (12,567 s on one thread) starts first and takes about an hour on 4 threads (the turn solver splits the river cards among threads) | about 1.75 h |
| The merge, `--summary`, `bank buckets`, the uploads | about 0.1 h |
| **Central** | **about 2.4 h, $3.6** at $1.5133 an hour (machine $1.4459, IP $0.0025, disk $0.0649) |
| Solves 1.3 times slower (Mark 3's ranges, or the machine's cores against this container's) | about 2.85 h, $4.3 |

**Cap: $4.80** (`BUDGET_USD`), which buys about 3.2 h (GCE stops the machine after 3h10m of
running), $0.20 under Kevin's $5 so the bill can differ a little from the supervisor's estimate.

Risks, stated plainly:
- **Mark 3's spots solve much slower than the stand-in's** (its finer buckets change its
  ranges, `../../s0/menu_error.md`): at twice the stand-in's times the shards alone take about
  3.5 h and the cap stops the run with most of it done. Every finished shard is in the bucket
  already (tools/cloud uploads each result once it settles), and `MAC.md` ("Finishing a run
  the cap stopped") solves the rest on the Mac at $0, to the same result. The cap is never
  raised for it.
- **A Spot preemption** costs a new boot and build (about 20 minutes) and every solve then
  running (up to 16 turns of 4 threads, the largest first): early in the shards, up to most of
  an hour of work. One preemption in the slower case can let the cap stop the run; the Mac
  finishes it as above.

This is the whole of (c)'s measurement on Mark 3, not part of a larger experiment: the same
measurement on the Mac (`MAC.md`) is its fallback, not its other half.

## Safeguards (CLAUDE.md, 1 Dec 2026)

1. **Trade-offs.** (a) 100 spots a stratum, not more: the means' SEs, as S0's 30 and 12 were;
   reported. (b) Three-way rivers on unsettled references, about 60 spots: reported as such, as
   on the stand-in; a sharper reference needs more solver stages, not proposed at 0.12 such
   decisions a hundred hands. (c) The bucket error is decision-local, one decision of one player:
   a part of the abstraction's cost, the figure (d)(i) defines. None costs play: no agent is
   trained or changed; the run places sizes and ranks a candidate.
2. **Free check.** At $0 in this container: S0's stand-in run (the same measurement on the
   lab's 16M file, `../../s0/menu_error.md`); 27 tests of the job on a stand-in engine
   (`tools/s1b_menu/tests/test_s1b_menu.py`: the config as planned, refusals, the pool's order,
   the merged shards equal to one unsharded run with failures among the spots, a crash, SIGTERM
   and the restart, a new machine, the bucket check, the weighting and (d)'s reading); 3 engine
   tests (`engine/crates/bank/tests/sample.rs`: merged shards equal the unsharded sample for
   1 to 60 shards with failures, and the command line end to end on real river solves); the job
   on the real engine against the lab's 16M file with k10 tables (see "Dry run"); and
   `tools.cloud launch --dry-run` with placeholder names (bundle 9 MB, 208 trainer files; price
   $1.5133 an hour; cap $4.80 buys about 3.2 h; GCE stops it after 3h10m18s). The brief repeats
   the launcher's dry run on the Mac.
3. **Coverage.** The training set only (ROADMAP 2.6: the arena's `random`, `minraise`,
   `raise`, `mixed`, `tag`, and LBR6-wide-T). Choosing sizes is tuning, so no development,
   held-out, sealed or out-of-distribution opponent is used, and LBR6-wide-H isn't run. The
   reference menu is the bank's rich one, wider than Mark 3's: the off-menu sizes are what is
   measured.
4. **Independent review.** Not needed: under $10.

## Dry run

3 Dec 2026, at $0, in this container (4 cores, shared with the lab P check's runs, so slow).
The job ran on the real engine with a stand-in config: the lab's 16M `six-lean` file with its
k10 tables in place of Mark 3, and every size cut down (1,500 hands a lineup, one in 20 kept,
4 and 6 LBR6-wide-T deals, `per` t2=1, r3=2, r2=4 on 2 cores). The seeds were the plan's.

- **End to end**: exit 0, every step, 33 minutes of wall time. The steps were the build of
  `lbr6`, the five harvests, the tally, both LBR6-wide-T runs, the list, three shards, the
  merge, `--summary`, `bank buckets` and the weighting.
- **Stop and restart**: a SIGTERM during the shards gave exit 75, and `--resume` went on from
  the finished steps. The turn shard running at the stop was solved again from the start, as
  the plan's preemption risk says.
- **The sample**: 16 two-player turns and 5 two-player rivers among the candidates, and no
  three-way river. So `r3=2` took none, and the list holds 1 turn and 4 rivers.
- **The turn**: one spot in its own shard on 2 threads, 1,521 s of wall time (0.85 core-hours),
  1.34 GB at its peak. The four rivers took two shards, 124 s at most.
- **The merge**: the five spots from the shards, none added (no failures), in 1 s. That this
  equals the unsharded run is shown by the tests, not by this run.
- **Figures** (a stand-in, never read):
  - menu error 0.29 bb/100 weighted;
  - bucket error 0.084 bb/100. The bucket check passed: 30 buckets, none played unlike.
  - (d)'s line printed itself: "0.084 ± n/a bb/100, under 1: (d) ranks on its prior; (d)(ii)
    is not built". The SE is n/a because the turn stratum has one spot. A one-spot stratum's
    SE now reads n/a, not 0, a fix made after this run with a test.
- **Projection**: unchanged. On a 4-core machine shared with other runs, one turn at 0.85
  core-hours sits inside the stand-in's range (S0, "The runs": 69 core-hours for 100 turns).

## Files

- `menu.json`: the config (the job refuses another on a running run).
- `cloud-s1b-menu.env.example`: the tools/cloud settings.
- `LAUNCH.md`: the brief for a Claude Code session on Kevin's Mac.
- `MAC.md`: the same measurement by hand on the Mac, and finishing a run the cap stopped.
- `tools/s1b_menu/job.py`, `tools/s1b_menu/tests/`: the job, its tests and its stand-in engine.
- `results/`: the job's summary (`summary.md`), its two before-the-turn files
  (`s1b-menu-wide-sizes.md`, `s1b-menu-tally.md`) and the report with the readings
  (`README.md`). The other 709 `s1b-menu-*` artifacts and their sha256s stay on Kevin's Mac.
