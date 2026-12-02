# Phase 8 checks: more iterations, and A5 (pre-registration)

Pre-registered 1 Dec 2026, before any launch. Kevin approved two cheap checks of Mark 3 (the
six-max `six-lean` blueprint, the 1,024M file certified by Phase 8's gate part 1), and a third
question, on 1 Dec 2026 (relayed by Manager Fred):

1. **Check 1, more iterations.** Do the calibration's 4,096M and 2,048M files (they are in the
   bucket, in the `six-lean-1` run) beat the 1,024M one? Under $5. It matters before Phase 8b's
   C1 builds its leaf tables on Mark 3's file (`IDEAS.md`, the Mark 7 note).
2. **Check 2, A5.** Does Mark 3 thresholded or purified beat Mark 3 as trained? Under $3
   (`IDEAS.md`, A5).
3. **Question 3.** Should either change which file Mark 4 builds on? Answered below, as a rule
   fixed before the results.

Kevin's condition: any sacrifice is reported to Manager Fred before it is applied, so that Kevin
can decide. Manager Fred approves each launch. The job is `tools/phase8_checks/job.py` (its
docstring has every step), the configs `checks-iterations.json` and `checks-a5.json` in this
folder, the launch brief `LAUNCH_CHECKS.md`.

**G4's result came after this was written** (1 Dec 2026, `experiments.md`, "The gate, part 2
(G4): the result"): failed, so the 1,024M file is not promoted and B0 stays the six-max agent.
The checks are unchanged. They compare each candidate with the 1,024M file, not with B0, so a
pass promotes nothing past B0; on the held-out tables they measure whether longer training or
post-processing narrows the 1,024M file's gap there. Question 3 below is about which file
Phase 8b and Mark 4 would build on; whether they go on after G4 is Kevin's call.

## What a pass is

Rule 1's shape (`CLAUDE.md`): a strength claim needs 2.5 standard errors in paired simulation,
the exploiter not winning more, and a repeat on fresh seeds. A candidate passes only if all
three conditions hold, each in a run and in its repeat on fresh seeds:

| Condition | Measure | Passes |
| --- | --- | --- |
| Arena | `blueprint table-match`: the candidate at one seat among five of the base, 3,000,000 duplicate deals | z >= 2.5 on the plain figure (Phase 8's gate reads it: AIVAT's agreement check failed in part 1), run and repeat |
| Held-out tables | `tools/compare.py`: the candidate in the app's seat against the base in the same seat on the same hands, the four held-out tables (`heldout`, `regulars`, `switchers`, `wildcards`), 100,002 hands each | the four pooled on the "replayed 6 times" figure (each deck of each table one unit, as `tools/compare.py`'s ALL line and G4), z >= 2.5, run and repeat |
| BR6 | `blueprint respond` then `respond-value` at each seat, against the candidate and against the base, the same iterations and seeds for both | BR6's win against the candidate (the mean of six seats) is below its win against the base, run and repeat (the point estimate: rule 1 says "wins less") |

The held-out tables judge (`HELD_OUT_TABLES` in `tools/simulate.py`) and nothing is tuned on
them: Check 1 has nothing to tune, and Check 2 chooses its variant on a selection match in the
arena (the file against copies of the base), never on a table.

**Order and early stops.** For each check: the arena (every candidate's run, then the repeats),
then the held-out tables (the runs, then the repeats), then BR6 (the base, then each candidate
left, on the run's seeds; then all again on the repeat's). A candidate that fails the arena or
the tables is not stronger as shown, and is measured no further. If no candidate is left after
the tables, BR6 isn't run at all. A candidate that passes the arena and the tables but not BR6
is measured to the end (both BR6 runs) and is a **sacrifice**: stronger, but easier to exploit.
It is never a pass; the job's summary names it and the report goes to Manager Fred for Kevin.

**Fixed once a run starts.** Nothing here is changed or measured again after a launch: a
result that misses is not run again with more deals, hands or other seeds. The job fingerprints
its config and inputs and refuses another (`checks-job.json`), and keeps each result once
written (`checks-*.json`).

## Opponent coverage of each condition (added 2 Dec 2026)

Kevin's rule of 2 Dec 2026 (relayed by Manager Fred): before a paid run that trains or
certifies an agent, state each gate condition's opponent coverage. Added after the
pre-registration; nothing above changes. In every condition the candidate and the base meet the
same opponents on the same deals, so each figure is a difference between two files of the same
menu, read the same way.

| Condition | Opponents | Bets off the menu | Not covered |
| --- | --- | --- | --- |
| Arena (and A5's selection match, not judged) | five copies of the 1,024M file, the candidate at one seat | almost none: every bet is a menu size (G4's diagnosis: 0.11% of a blueprint's decisions off the tree even among five B0, whose sizes are on the menu) | anything but the base itself |
| Held-out tables | four tables of rule bots, nine styles: `heldout` (an overbettor at 1.1 to 1.8 times the pot, a minbettor at a quarter to a third, a trapper, a mimic, a switcher), `regulars` (five bots at the HandHQ population's action shares), `switchers` (calling station for 30 hands, then maniac for 30, out of step), `wildcards` (five random styles from a fixed seed) | the most: 12.6% to 25.8% of the 6M file's decisions were off the tree (G4's diagnosis, table (b)), 96% to 98% of them after a raise read as all in, where it checks or calls | B0; people; bots that adapt |
| BR6 | at each seat, a best response trained against the candidate in the other five seats (the six seats' mean), in the abstract game, on its information sets (buckets) | none: BR6 bets only menu sizes | exploitation through bets off the menu or limps, which no tool here measures for six-max (LBR is heads-up only); a lower bound on the abstract game's exploitability, not the real game's |

**Nothing in these checks measures exploitation through bets off the menu.** The arena and
BR6 bet only menu sizes; the held-out tables bet off the menu but don't exploit (fixed rule
bots); no six-max tool here searches for the best way to beat a file with off-menu sizes (LBR
is heads-up only). That is the gap G4's diagnosis found (a raise read as all in, then calling
everything off the tree): a candidate that passes is no better covered there than the base.

Covered by none either: B0, the six-max agent today (G4 measured the 1,024M file against it and
it failed; the checks don't measure the candidates against B0); the tuning tables, by design
(used only for the free small version below); people.

## Check 1: 4,096M and 2,048M against 1,024M

- **Base**: `strategy-1024000000.bps`, part 1's certified file. The job checks its sha256
  against part 1's `gate-plan.json` (`0b20bc0b...7445`) and its size against the calibration's
  `stages.jsonl` (5,881,958,696 bytes) before it measures anything.
- **Candidates**, in this order: `strategy-4096000000.bps` (the primary question) and
  `strategy-2048000000.bps`, the calibration's later stages of the same run (sizes from
  `stages.jsonl`; their sha256 recorded at the first start and checked at every restart).
- **Verdict**: the most-trained candidate that passes is the answer. None passes: Mark 3 stays
  on 1,024M.
- This judges the files as blueprints, the way Mark 3 plays today. `IDEAS.md`, Mark 7 note 8,
  asks that longer training be judged finally under search; that is for Mark 4's gate, not for
  this check.

## Check 2: A5, Mark 3 thresholded or purified

- **Variants** of the 1,024M file (`blueprint post-process`, new in this PR,
  `engine/crates/blueprint/src/post.rs`): thresholded at 5, 10 and 15% (every action played
  less often than that dropped, the rest renormalized, the most likely action always kept) and
  purified (only the most likely action; exact ties share). Information sets training never
  reached stay as they are (uniform). Each information set is changed on its own, so the file is
  the same bytes on any number of threads (tested); the job writes the variants on the machine,
  records their sha256 and, on a new machine, writes them again and refuses if a byte differs.
  The header records what was done (`post`), and a second post-processing is refused.
- **Selection, never judged**: each variant at one seat among five of the base, 500,000 deals
  on the selection seed. The variant with the highest plain figure is chosen (the first in the
  order above on a tie), if it is above 0. None above 0: no variant is judged and A5 fails
  there (the check then costs about $0.15).
- **Judged**: the chosen variant alone, on the three conditions above, on seeds of its own.
- The threshold is chosen on that selection match alone, a match that is never judged, with
  seeds never used in a judged step.

## Question 3: what each outcome would change

Fixed now, before any result; each is a recommendation, and Kevin decides.

| Outcome | Mark 3 | Phase 8b and Mark 4 |
| --- | --- | --- |
| Check 1: 4,096M (or 2,048M) passes | Its file becomes the most-trained file that passed (rule 1: a version that beats the one before replaces it) | C1 builds its leaf tables on that file, and Mark 4 builds on it; better known now than after C1's 21.8 GB of tables (`IDEAS.md`, Mark 7 note 1) |
| Check 1: nothing passes | Stays on 1,024M | No change |
| Check 2: the variant passes | Plays post-processed where the blueprint plays alone: the app's six-max decisions until Mark 4, and Mark 4's preflop while preflop search is off | No change: Mark 4's search builds its leaf tables and ranges from the file as trained. Post-processing is for play, not the search's model of the blueprint (Libratus post-processed the blueprint's own play) |
| Check 2: no variant above 0, or the variant fails | Plays as trained | No change |
| Either: a sacrifice | Reported to Manager Fred for Kevin; nothing applied | Nothing applied |
| Both pass | Mark 3 becomes the passing file, played as trained until A5 is checked on that file (the variant was chosen and judged on 1,024M; the same job checks it with the new file as base) | As Check 1 |

## Sizes and power

- **Arena.** Part 1's plain figure had an sd of 307 to 359 bb/100 a deal (G2's 1,024M pair and
  G1). At 3,000,000 deals the SE is 0.18 to 0.21 bb/100, so z >= 2.5 has 80% power at an edge
  of 0.59 to 0.69 bb/100. `IDEAS.md` expects about +1.4 bb/100 for 4,096M (G2's gains fell
  about 2.4 times per 4 times the iterations); the same trend gives about +0.9 for 2,048M. A
  match of 18,000,000 hands takes about 9 minutes on 8 cores (part 1: 270,000 hands a second
  on 64).
- **Held-out tables.** 100,002 hands a table (whole decks of 6), 400,008 pooled, each run.
  Their power on files this close is not known: Phase 8 measured the tables only against B0. On
  a small stand-in here (6-max, 10 buckets, a 2M-iteration file thresholded at 10% against
  itself as trained, 7.7% of hands differing), the pooled SE was 10.3 bb/100 at 1,200 hands,
  which would be about 0.56 at 400,008 hands. This is the condition most likely to miss a true
  edge of about 1 bb/100; a fail here reads "not shown stronger", not "weaker".
- **BR6.** H = 1,000,000 hands a seat, as part 1, whose BR6 against 1,024M read 6.09 ± 0.49
  and 5.56 ± 0.49 bb/100 (two training seeds): the SE of a difference is about 0.7.

## Sacrifices in this design (for Kevin, before the launch)

These are where the checks are weaker than the gate's own measures, chosen to fit the caps
Kevin set. Each can be changed before a launch.

1. **BR6 trains a sixth of G3's budget.** G3 trained 600 s a seat on 64 cores. Here each seat
   trains for a fixed number of iterations: part 1's iterations against 1,024M at that seat
   (training seed 1) divided by 6, rounded to a million: 460M, 199M, 254M, 482M, 470M and 459M
   (2,324M a file and seed, about 1.3 hours on 8 cores). The job derives these from part 1's
   result files and refuses a config that differs. Iterations, not seconds, so the budget is
   the same on any machine, and both sides of each comparison get the same budget and seeds.
   A weaker exploiter wins less against every file; what matters is whether it ranks them as
   the full one would. On a small stand-in, once (6-max, 10 buckets, seat 3, 12 s of training
   against 60 s on 4 threads), BR6 with a fifth of the training won 77% and 73% of what the full
   training won against a 2M and an 8M file (120.3 against 156.5, and 22.3 against 30.7
   bb/100), and the ratio between the two files stayed about the same (0.185 against 0.196). G3's full budget would cost about $12.60 for Check 1 and $8.40 for
   Check 2 on this machine: over both caps.
2. **The BR6 condition is the point estimate**, as rule 1 words it ("LBR wins less"). With an
   SE of about 0.7 on the difference, a candidate exactly as exploitable as the base passes one
   run half the time, and both a quarter of the time.
3. **The held-out tables may lack power** (above). They judge, as the rules ask; the arena is
   the more sensitive measure, and a candidate must pass both.
4. **Early stops**: a candidate that fails the arena or the tables gets no BR6 figure, and no
   repeat of what it failed. That is less to read, for less money.
5. **One A5 variant is judged.** The selection picks one on a match against the base; a variant
   that would do better on the tables or against BR6 but not in that match is not judged.

## Seeds

All in the block 14101 to 14999. A BR6 value seed is V + K at seat K. Checked unused with
`python -m tools.phase8_checks.seeds docs/research/runs/phase8/checks-iterations.json
docs/research/runs/phase8/checks-a5.json --refs HEAD origin/main pr/82 pr/84 pr/87 pr/88 pr/90
pr/91 pr/92 pr/93 pr/94`, on 1 Dec 2026: main at `ea94224` and the open pull requests 82
(`fd58726`), 84 (`f4f8d56`), 87 (`7d4ba4a`), 88 (`1abd17c`), 90 (`8b290bd`), 91 (`982dd2d`),
92 (`ea21774`), 93 (`28b8e59`) and 94 (`6e165e3`). It looks for each seed as a whole number
(not inside a longer number or a decimal) in every file of each ref, leaving out these checks'
own files: all 37 were "unused". Three picks were found and replaced: 14902 and 14906 (figures
in another document), then 14936, Check 2's BR6 value seed at seat 5 with V = 14931 (a count in
pull request 90's data), so V is 14971. Checked again, all unused, once pull request 82 was
merged (main at `03693d1`), and once 90 and 97 were (main at `df5aff4`, with the open pull
requests 84, 87, 88, 91 to 95 and 98). The configs use no seed twice (`derive_plan` refuses
one, and a test checks it).

| | Check 1 | Check 2 |
| --- | ---: | ---: |
| Selection (arena, never judged) | | 14501 |
| Arena, run and repeat | 14101, 14151 | 14601, 14651 |
| Held-out tables, run and repeat | 14201, 14251 | 14701, 14751 |
| BR6 training, run and repeat | 14301, 14351 | 14801, 14851 |
| BR6 value V, run and repeat (seat K: V + K) | 14401, 14451 | 14971, 14961 |

## Machines, quota and timing

The project's quota is 136 vCPUs (Kevin, 2 Dec 2026; 72 before). Phase 8's gate part 2 used 64
until it ended (1 Dec 2026, 20:30 UTC; its machine and disk are deleted); Phase 9 Stage 1 has 64
now; the Phase 7 Slumbot run uses 8 until about 8 AM EST on 2 Dec. **The order** (Kevin, relayed
by Manager Fred), each on Manager Fred's launch message, **gated by the quota check**: the
variance run first (64 vCPUs, `../variance/LAUNCH_CLOUD.md`, beside Stage 1 and Slumbot), then
Check 1 as soon as there is room (the Slumbot machine gone, or the variance run ended), then
Check 2 once Check 1 has launched, beside it if there is room. The variance run launches before
any check, so its brief (which stops on a machine it doesn't name) never meets one.

- c4a-standard-8 (8 vCPUs, 32 GB), Spot, $0.2415 an hour all in by `tools/cloud`'s count
  (the machine about $0.2138, worked out from the Spot prices of c4a-highcpu-64 and
  c4a-highmem-8; the IP; a 100 GB Hyperdisk Balanced at 400 MiB/s).
- Memory: BR6's `respond` peaked at 24.0 GB in part 1; the job refuses a machine under 26 GB
  (`memory.need_gb`), and `TRAINER_MEMORY_GB` is 26 (at most 0.9 times 32).
- Both checks at once take 16 vCPUs, which the quota of 136 allows once there is room; smaller
  machines don't hold BR6 (c4a-standard-4 has 16 GB) or cost more (two c4a-highmem-4 at $0.17 an
  hour each, twice as long: Check 2 would pass $3).

## Cost

Central estimates on that machine, for the whole plan (every candidate measured to the end;
early stops only save). The speeds: BR6 at an eighth of part 1's 64-core rate (3.87M iterations
a second there), compare.py at 25 hands a second a worker (30 measured here with two small
blueprints), the arena at 34,000 hands a second.

| | Check 1 | Check 2 |
| --- | ---: | ---: |
| Start: boot, Rust build, the files from the bucket, sha256 | 0.35 h | 0.3 h |
| Bindings; A5's four variants | 0.05 h | 0.2 h |
| Selection: 4 matches of 500,000 deals | | 0.1 h |
| Arena: 3,000,000 deals a match | 4 matches, 0.6 h | 2 matches, 0.3 h |
| Held-out tables: 400,008 hands a run | 4 runs, 2.2 h | 2 runs, 1.1 h |
| BR6: 2,324M iterations and 6M value hands a file and seed, about 1.48 h | 6 (base and two candidates, two seeds), 8.9 h | 4 (base and the variant), 5.9 h |
| **Total** | **12.1 h, $2.92** | **7.9 h, $1.91** |
| **Cap (`BUDGET_USD`)** | **$4.40** (1.5 times; under $5; 18.2 h) | **$2.85** (1.5 times; under $3; 11.8 h) |

If BR6 runs slower than assumed, the cap stops the run in the last BR6 steps; the summary then
says what was measured, and the verdict stays "pending" (never a pass).

## Tested before launch, at $0

- `cargo test -p blueprint` (the post-processing's unit and integration tests: thresholds,
  purification, ties, unreached sets, the same bytes on 1 and 3 threads, a playable file, files
  as trained unchanged); `cargo clippy -D warnings` and `cargo fmt`.
- `tools/phase8_checks/tests/`: the configs against this page, the plan from the repo's own
  inputs (part 1's sha256 and BR6 files, the calibration's `stages.jsonl`), every refusal, both
  jobs in order on stand-ins (a pass, early stops, a sacrifice, the A5 choice and none above 0,
  the variants written again on a new machine, a failed command, SIGTERM during BR6 and during a
  table, the restarts), the settings files through `tools/cloud`'s own checks, and the seed
  check.
- **Both jobs for real**, here, on small files (6-max, 10 buckets, 2M and 8M iterations,
  321 MB each; the real `blueprint` binary, the bindings built by the job with cargo, the real
  `tools/compare.py`; small deals, hands and BR6 budgets):
  - Check 1 with 8M against 2M: the arena +53.98 ± 3.08 and +51.68 ± 3.13; the held-out tables
    pooled +41.97 ± 12.27 (z 3.42) and +70.15 ± 20.00 (z 3.51); BR6 won 39.64 against 2M and
    -14.11 against 8M (and 41.17 and -14.62 in the repeat): passed, 551 s.
  - Check 2 on the 2M file: the four variants written (purify the same sha256 as an earlier
    run), the selection +10.48, +19.01, +29.58 and +53.15 (5%, 10%, 15%, purify): purify chosen;
    the arena +47.58 ± 3.06 and +44.38 ± 3.09; the held-out tables pooled +29.71 ± 11.97, z
    2.48: failed, and BR6 was not run.
  These small files say nothing about Mark 3; they show the job runs as written.

## The free small version (2 Dec 2026, $0)

Kevin's rule of 2 Dec 2026 (relayed by Manager Fred): before a paid run that trains or
certifies an agent, a free small version against the tuning tables (never the held-out ones)
and bets off the menu. The small runs above don't meet it: they ran the held-out tables (600
hands, a test of the job, nothing chosen on them) and didn't measure the reading. Kevin approved
both checks on 2 Dec 2026 on condition that this looks right.

**What ran.** The held-out tables' comparison as the job runs it (`tools/compare.py`'s
`run_paired`: duplicate deals, replays from the split, 6 replays, 100bb even stacks, the
candidate in the app's seat against the base in the same seat on the same hands), on all seven
tuning tables (`TUNING_TABLES` in `tools/simulate.py`: `mixed`, `stations`, `nits`, `tags`,
`lags`, `maniacs`, `fish247`), 3,000 hands each, seed 14991 (unused, checked; not one of the
checks' seeds), here on 4 cores (about 20 minutes in all). Every decision of either file was
read by `Strategy.reading` (`g4_diagnosis/reading_binding_after_f0.patch`): on the tree or off
it, and whether a raise before it was read as all in. The files are the small `six-lean` ones
(10 buckets): the base 2M; for Check 1, 8M; for Check 2, the 2M file purified (the variant the
small run's selection chose). Script, summary and records: `checks_free/`.

Check 1's analogue, 8M against 2M:

| Table | Hands | Cand minus base | z | Base off the tree | Cand off the tree | Base, river | Cand, river |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| mixed | 3,000 | +14.07 ± 11.83 | +1.19 | 8.6% | 3.8% | 20.8% | 8.4% |
| stations | 3,000 | +80.10 ± 23.14 | +3.46 | 1.8% | 1.0% | 3.7% | 2.3% |
| nits | 3,000 | +22.30 ± 6.44 | +3.47 | 4.9% | 1.4% | 18.7% | 5.6% |
| tags | 3,000 | +27.15 ± 7.86 | +3.46 | 9.1% | 2.8% | 27.9% | 8.8% |
| lags | 3,000 | +46.07 ± 11.20 | +4.11 | 13.7% | 5.4% | 33.6% | 13.6% |
| maniacs | 3,000 | +48.37 ± 16.35 | +2.96 | 19.9% | 12.6% | 57.8% | 37.7% |
| fish247 | 3,000 | +43.16 ± 11.66 | +3.70 | 1.4% | 0.5% | 3.1% | 1.0% |
| **pooled** | 21,000 | **+40.17 ± 5.17** | **+7.77** | 8.2% | 3.6% | 17.9% | 7.0% |

Decisions read: base 59,411, cand 60,579; not replayable (the app checks, or folds facing a bet): base 42, cand 38.

Check 2's analogue, the 2M file purified against the 2M file:

| Table | Hands | Cand minus base | z | Base off the tree | Cand off the tree | Base, river | Cand, river |
| --- | ---: | ---: | ---: | ---: | ---: | ---: | ---: |
| mixed | 3,000 | +20.05 ± 11.91 | +1.68 | 6.7% | 4.0% | 16.6% | 8.4% |
| stations | 3,000 | +88.12 ± 21.61 | +4.08 | 1.6% | 1.5% | 3.5% | 3.0% |
| nits | 3,000 | -10.43 ± 5.51 | -1.89 | 3.6% | 1.8% | 15.0% | 5.2% |
| tags | 3,000 | +6.48 ± 7.34 | +0.88 | 7.4% | 3.2% | 24.3% | 8.3% |
| lags | 3,000 | +21.52 ± 11.28 | +1.91 | 12.1% | 7.4% | 31.6% | 17.8% |
| maniacs | 3,000 | +33.77 ± 15.48 | +2.18 | 17.4% | 15.4% | 51.4% | 41.8% |
| fish247 | 3,000 | +33.58 ± 12.90 | +2.60 | 1.2% | 0.6% | 2.8% | 1.3% |
| **pooled** | 21,000 | **+27.58 ± 5.01** | **+5.51** | 6.9% | 4.6% | 15.2% | 8.5% |

Decisions read: base 54,181, cand 57,510; not replayable (the app checks, or folds facing a bet): base 69, cand 17.

(The base's own share differs between the two comparisons because the replays follow where the
two files part.)

**What it says.**
- **Nothing systematic.** No reversal across the tables like G4's, no crash, and at most 0.13%
  of a file's decisions couldn't be read (the engine couldn't replay the hand; the simulator
  then checks, or folds facing a bet).
- **Off the menu, neither candidate is more exposed than the base.** Both are off the tree less
  often at every table (pooled 3.6% and 4.6% against the base's 8.2% and 6.9%); the shares are
  highest at `maniacs` (12.6% to 19.9%) and lowest at `fish247` and `stations` (under 2%), and
  90% to 100% of them follow a raise read as all in, as in G4's diagnosis.
- **One table where a candidate is behind:** purification at `nits`, -10.43 ± 5.51 (z -1.89),
  not clear at 2.5; Check 2's analogue is ahead at the other six (pooled +27.58 ± 5.01). Worth
  watching in Check 2's held-out results; nothing is chosen or changed for it.
- **What it can't say.** These files are far from Mark 3 (10 buckets against 200; 2M against
  1,024M, where four times the iterations is a large step, against G2's +3.45 bb/100 at the last
  step). The free version shows the comparison runs as intended for a blueprint against a
  blueprint and how the reading behaves on the tuning tables; it says nothing about the size of
  the checks' effects.
